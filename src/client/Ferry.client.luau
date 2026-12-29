--!strict
-- the ferry menu, and the crossing: the boat pulls away with you aboard, the shore fades into mist, and the other
-- island comes out of it. The server moves the body and says when each part starts (FerryService)
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Map = require(Shared.Data.MapLayout)
local Ferry = require(Shared.Rules.Ferry)
local Net = require(Shared.Net)
local CoreScreen = require(script.Parent:WaitForChild("CoreScreen"))
local FerryMenu = require(script.Parent:WaitForChild("FerryMenu"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local make = Theme.make

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local remote = Net.event("Ferry")

local MIST = Color3.fromRGB(206, 219, 226)

local function level(): number
	return (player:GetAttribute("Level") :: number?) or 1
end

-- the menu
local here: Map.Dock? = nil
local function open(dock: Map.Dock)
	here = dock
	FerryMenu.open(dock, level(), function(id)
		FerryMenu.say("Casting off...")
		remote:FireServer(id)
	end)
end

-- whoever asks for the boat rings for it: the bell swings on its hook and settles
local ringing: { [Model]: boolean } = {}
local function ring(post: Instance?)
	local bell = post and post:FindFirstChild("Bell")
	if not (bell and bell:IsA("Model")) or ringing[bell] then
		return
	end
	ringing[bell] = true
	local rest = bell:GetPivot()
	local began = os.clock()
	while bell.Parent do
		local t = os.clock() - began
		if t > 3 then
			break
		end
		bell:PivotTo(rest * CFrame.Angles(0, 0, math.sin(t * 6.5) * 0.45 * (1 - t / 3) ^ 2))
		RunService.RenderStepped:Wait()
	end
	if bell.Parent then
		bell:PivotTo(rest)
	end
	ringing[bell] = nil
end

ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt, who: Player)
	if who ~= player or prompt.Name ~= "FerryPrompt" or player:GetAttribute("UIOpen") then
		return
	end
	local at = prompt.Parent
	if at and at:IsA("BasePart") then
		task.spawn(ring, at.Parent)
		open(Ferry.nearest(at.Position.X, at.Position.Z))
	end
end)

-- the crossing
local scene = make("ScreenGui", {
	Name = "FerryCrossing",
	ResetOnSpawn = false,
	DisplayOrder = 40,
	IgnoreGuiInset = true,
	Enabled = false,
}, playerGui)
local mist = make("Frame", {
	Size = UDim2.fromScale(1, 1),
	BackgroundColor3 = MIST,
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
}, scene)
local title = make("TextLabel", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.fromScale(0.5, 0.52),
	Size = UDim2.new(1, -40, 0, 60),
	BackgroundTransparency = 1,
	Font = Enum.Font.Oswald,
	TextSize = 46,
	TextColor3 = Color3.fromRGB(44, 58, 70),
	TextTransparency = 1,
}, scene)
local under = make("TextLabel", {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.fromScale(0.5, 0.53),
	Size = UDim2.new(1, -40, 0, 44),
	BackgroundTransparency = 1,
	Font = Enum.Font.Gotham,
	TextSize = 17,
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
	TextColor3 = Color3.fromRGB(70, 86, 98),
	TextTransparency = 1,
}, scene)

type Trip = {
	stage: string,
	since: number,
	from: Map.Dock,
	to: Map.Dock,
	boat: Model,
	char: Model,
	-- the boat has just jumped to the other island, its wake must not
	jumped: boolean,
	-- when the moored boat was last hidden: it may stream in at any moment, but looking every frame is wasteful
	hid: number,
	-- at the far shore: the mist still waits for the ground
	waits: boolean,
}
local trip: Trip? = nil
local STEP = "FerryCrossing"
-- past this the server has forgotten the trip, so the camera comes back whatever happened
local LOST = Ferry.DEPART + Ferry.LOAD + 10

local function moored(dock: Map.Dock, shown: boolean)
	local folder = workspace:FindFirstChild("Ferry")
	local model = folder and folder:FindFirstChild(`Boat_{dock.id}`)
	for _, part in if model then model:GetDescendants() else {} do
		if part:IsA("BasePart") then
			part.LocalTransparencyModifier = if shown then 0 else 1
		elseif part:IsA("PointLight") then
			local full = part:GetAttribute("Full") or part.Brightness
			part:SetAttribute("Full", full)
			part.Brightness = if shown then full else 0
		end
	end
end

-- nothing of the game's own screen is seen while the ferry sails. Whoever shows or hides his part meanwhile is
-- remembered and gets his way at the end
type Away = { want: boolean, link: RBXScriptConnection }
local away: { [ScreenGui]: Away } = {}
local coming: RBXScriptConnection? = nil
local function hide(gui: Instance)
	if not gui:IsA("ScreenGui") or gui == scene or away[gui] then
		return
	end
	local one: any = { want = gui.Enabled }
	away[gui] = one
	gui.Enabled = false
	one.link = gui:GetPropertyChangedSignal("Enabled"):Connect(function()
		if away[gui] == one and gui.Enabled then
			one.want = true
			gui.Enabled = false
		end
	end)
end

local function clear(on: boolean)
	-- Roblox's box about the pause while the ground loads. The mist says the same, more kindly
	GuiService:SetGameplayPausedNotificationEnabled(not on)
	if on then
		CoreScreen.hold("ferry")
		for _, gui in playerGui:GetChildren() do
			hide(gui)
		end
		coming = coming or playerGui.ChildAdded:Connect(hide)
		return
	end
	CoreScreen.release("ferry")
	if coming then
		coming:Disconnect()
		coming = nil
	end
	local back = away
	away = {}
	for gui, one in back do
		one.link:Disconnect()
		-- somebody may have shown it in this very frame, and his signal is still on its way
		gui.Enabled = one.want or gui.Enabled
	end
end

-- the ground all round a dock. In the built place every one of these points has land or water under it, so a miss is
-- ground that has not come yet
local LOOK = { 0, 40, 90 }
local function solid(dock: Map.Dock): boolean
	if (player :: any).GameplayPaused then
		return false
	end
	local folder = workspace:FindFirstChild("Ferry")
	if not (folder and folder:FindFirstChild(`Post_{dock.id}`)) then
		return false
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local others: { Instance } = { folder }
	if player.Character then
		table.insert(others, player.Character)
	end
	params.FilterDescendantsInstances = others
	for _, far in LOOK do
		for i = 0, if far == 0 then 0 else 7 do
			local from = Vector3.new(
				dock.x + math.cos(i * math.pi / 4) * far,
				dock.y + 150,
				dock.z + math.sin(i * math.pi / 4) * far
			)
			if not workspace:Raycast(from, Vector3.new(0, -300, 0), params) then
				return false
			end
		end
	end
	return true
end

local function cover(amount: number, words: number)
	mist.BackgroundTransparency = 1 - math.clamp(amount, 0, 1)
	title.TextTransparency = 1 - math.clamp(words, 0, 1)
	under.TextTransparency = title.TextTransparency
end

local function finish()
	local now = trip
	if not now then
		return
	end
	trip = nil
	RunService:UnbindFromRenderStep(STEP)
	now.boat:Destroy()
	moored(now.from, true)
	moored(now.to, true)
	-- under the last white frame, so the screen comes back with the picture
	clear(false)
	-- out of the last white frame, back into the player's own camera
	task.spawn(function()
		for i = 10, 0, -1 do
			if trip then
				return
			end
			cover(i / 10, 0)
			task.wait(0.04)
		end
		if not trip then
			scene.Enabled = false
		end
	end)
end

local function draw()
	local now = trip
	if not now then
		return
	end
	local t = os.clock() - now.since
	if player.Character ~= now.char or t > LOST then
		finish()
		return
	end
	local leaving = now.stage == "sail"
	if now.waits then
		if t < Ferry.HOLD and (os.clock() - now.hid < 0.2 or not solid(now.to)) then
			if os.clock() - now.hid >= 0.2 then
				now.hid = os.clock()
			end
			t = 0
		else
			now.waits, now.since, now.hid, t = false, os.clock(), 0, 0
			remote:FireServer(Ferry.ASHORE)
		end
	end
	local dock = if leaving then now.from else now.to
	local part = math.clamp(t / (if leaving then Ferry.DEPART else Ferry.ARRIVE), 0, 1)
	local x, z, dx, dz = Ferry.lane(dock, if leaving then "depart" else "arrive", part)
	-- a slow swell, so the hull never looks nailed to the water
	local swell = os.clock()
	local boat = CFrame.lookAt(Vector3.new(x, 0, z), Vector3.new(x + dx, 0, z + dz))
		* CFrame.new(0, math.sin(swell * 1.3) * 0.3, 0)
		* CFrame.Angles(math.sin(swell * 0.9) * 0.012, 0, math.sin(swell * 1.1) * 0.02)
	now.boat:PivotTo(boat)
	if now.jumped then
		now.jumped = false
		local trail = now.boat:FindFirstChildWhichIsA("Trail", true)
		if trail then
			trail:Clear()
		end
	end
	if not now.waits and os.clock() - now.hid > 0.25 then
		now.hid = os.clock()
		moored(dock, false)
	end

	local root = now.char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = now.char:FindFirstChildOfClass("Humanoid")
	if root and hum then
		local seat = Ferry.SEATS[player.UserId % #Ferry.SEATS + 1]
		now.char:PivotTo(boat * CFrame.new(seat[1], Ferry.DECK + hum.HipHeight + root.Size.Y / 2, seat[2]))
	end

	-- leaving: ahead of the bow, looking back at the shore. Arriving: behind the stern, with the island ahead
	local ease = part * part * (3 - 2 * part)
	local eye = if leaving
		then Vector3.new(20, 13, -50):Lerp(Vector3.new(30, 20, -68), ease)
		else Vector3.new(-26, 22, 68):Lerp(Vector3.new(-16, 14, 48), ease)
	local flat = CFrame.lookAt(Vector3.new(x, 0, z), Vector3.new(x + dx, 0, z + dz))
	workspace.CurrentCamera.CFrame = CFrame.lookAt(flat * eye, flat * Vector3.new(0, 9, if leaving then 0 else -10))
	workspace.CurrentCamera.FieldOfView = 60

	if leaving then
		local into = (t - (Ferry.DEPART - Ferry.MIST)) / Ferry.MIST
		cover(math.max(1 - t / 0.5, into), (into - 0.4) * 2)
	else
		cover(math.max(1.2 - t / Ferry.MIST, (t - (Ferry.ARRIVE - 0.35)) / 0.35), 1.4 - t / 0.8)
	end
end

-- a flat wake behind the stern
local function wake(boat: Model)
	local hull = boat:FindFirstChildWhichIsA("BasePart")
	if not hull then
		return
	end
	local pivot = boat:GetPivot()
	local left = make("Attachment", {}, hull)
	local right = make("Attachment", {}, hull)
	left.WorldPosition, right.WorldPosition = pivot * Vector3.new(-6, 0.35, 24), pivot * Vector3.new(6, 0.35, 24)
	make("Trail", {
		Attachment0 = left,
		Attachment1 = right,
		Lifetime = 2.6,
		LightInfluence = 1,
		Color = ColorSequence.new(Color3.fromRGB(236, 248, 250)),
		Transparency = NumberSequence.new(0.45, 1),
		WidthScale = NumberSequence.new(0.7, 1.7),
	}, hull)
end

local function begin(from: Map.Dock, to: Map.Dock)
	local template = ReplicatedStorage:FindFirstChild("FerryBoat")
	local char = player.Character
	if trip or not char or not (template and template:IsA("Model")) then
		return
	end
	FerryMenu.close()
	local boat = template:Clone()
	for _, part in boat:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		end
	end
	local x, z, dx, dz = Ferry.lane(from, "depart", 0)
	boat:PivotTo(CFrame.lookAt(Vector3.new(x, 0, z), Vector3.new(x + dx, 0, z + dz)))
	-- beside the moored ones, so its lamps keep the same hours (NightGlow)
	boat.Parent = workspace:FindFirstChild("Ferry") or workspace
	wake(boat)
	title.Text = string.upper(to.name)
	under.Text = Ferry.advice(to, level())
	scene.Enabled = true
	cover(1, 0)
	clear(true)
	trip = {
		stage = "sail",
		since = os.clock(),
		from = from,
		to = to,
		boat = boat,
		char = char,
		jumped = false,
		hid = 0,
		waits = false,
	}
	-- after the game's own camera, which carries on underneath and takes over again at the end
	RunService:BindToRenderStep(STEP, Enum.RenderPriority.Last.Value, draw)
end

remote.OnClientEvent:Connect(function(what: string, a: string, b: string?)
	if what == "refused" then
		FerryMenu.say(a, true)
		return
	end
	local from, to = Ferry.dock(a), Ferry.dock(b)
	if not (from and to) then
		return
	end
	if what == "sail" then
		begin(from, to)
	elseif what == "arrive" and trip then
		moored(trip.from, true)
		trip.stage, trip.since, trip.jumped, trip.hid = "arrive", os.clock(), true, 0
		trip.waits = true
	elseif what == "done" then
		finish()
	end
end)

-- walking off closes the menu
RunService.Heartbeat:Connect(function()
	local dock = here
	if not (FerryMenu.shown() and dock) then
		return
	end
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root or (root.Position - Vector3.new(dock.post[1], dock.y, dock.post[2])).Magnitude > Ferry.REACH then
		FerryMenu.close()
	end
end)
