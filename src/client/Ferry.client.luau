--!strict
-- the ferry menu, and the crossing: the boat pulls away with you aboard, the shore fades into mist, and the other
-- island comes out of it. The server moves the body and says when each part starts (FerryService)
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Map = require(Shared.Data.MapLayout)
local Ferry = require(Shared.Rules.Ferry)
local Net = require(Shared.Net)
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local make = Theme.make

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local remote = Net.event("Ferry")

local MIST = Color3.fromRGB(206, 219, 226)
local WARNING = Color3.fromRGB(190, 82, 40)
local ROW = 76

local function level(): number
	return (player:GetAttribute("Level") :: number?) or 1
end

-- the menu
local gui = make("ScreenGui", { Name = "Ferry", ResetOnSpawn = false, DisplayOrder = 7 }, playerGui)
local window = Screens.window(gui, Vector2.new(460, 110 + ROW * (#Map.docks - 1)))
Theme.text(window, {
	Position = UDim2.fromOffset(20, 14),
	Size = UDim2.new(1, -80, 0, 26),
	TextSize = 22,
	Text = "Where to?",
})
local note = Theme.text(window, {
	Position = UDim2.fromOffset(20, 40),
	Size = UDim2.new(1, -40, 0, 20),
	Font = Enum.Font.Gotham,
	TextSize = 14,
	TextColor3 = Theme.soft,
})
local close = make("TextButton", {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -8, 0, 8),
	Size = UDim2.fromOffset(44, 44),
	BackgroundTransparency = 1,
	Font = Enum.Font.GothamBold,
	TextSize = 20,
	TextColor3 = Theme.soft,
	Text = "X",
}, window)
close.Activated:Connect(function()
	Screens.hide(window)
end)

local FREE = "The crossing is free, and there is always a ferry back."
local rows: { [string]: { button: TextButton, advice: TextLabel } } = {}
local here: Map.Dock? = nil
for i, dock in Map.docks do
	local button = make("TextButton", {
		LayoutOrder = i,
		Size = UDim2.new(1, -40, 0, ROW - 8),
		BackgroundColor3 = Color3.fromRGB(246, 240, 227),
		AutoButtonColor = true,
		Text = "",
	}, window)
	make("UICorner", { CornerRadius = UDim.new(0, 4) }, button)
	Theme.text(button, {
		Position = UDim2.fromOffset(12, 7),
		Size = UDim2.new(1, -24, 0, 18),
		TextSize = 16,
		Text = dock.name,
	})
	Theme.text(button, {
		Position = UDim2.fromOffset(12, 26),
		Size = UDim2.new(1, -24, 0, 16),
		Font = Enum.Font.Gotham,
		TextSize = 13,
		TextColor3 = Theme.soft,
		Text = dock.about,
	})
	local advice = Theme.text(button, {
		Position = UDim2.fromOffset(12, 44),
		Size = UDim2.new(1, -24, 0, 16),
		TextSize = 13,
		TextTruncate = Enum.TextTruncate.AtEnd,
	})
	button.Activated:Connect(function()
		note.Text, note.TextColor3 = "Casting off...", Theme.soft
		remote:FireServer(dock.id)
	end)
	rows[dock.id] = { button = button, advice = advice }
end

local function open(dock: Map.Dock)
	here = dock
	note.Text, note.TextColor3 = FREE, Theme.soft
	local shown = 0
	for _, other in Map.docks do
		local row = rows[other.id]
		row.button.Visible = other ~= dock
		if other ~= dock then
			row.button.Position = UDim2.fromOffset(20, 74 + shown * ROW)
			shown += 1
			local words, warning = Ferry.advice(other, level())
			row.advice.Text = words
			row.advice.TextColor3 = if warning then WARNING else Theme.soft
		end
	end
	Screens.show(window)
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
	if os.clock() - now.hid > 0.25 then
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
	if window.Visible then
		Screens.hide(window)
	end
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
	trip =
		{ stage = "sail", since = os.clock(), from = from, to = to, boat = boat, char = char, jumped = false, hid = 0 }
	-- after the game's own camera, which carries on underneath and takes over again at the end
	RunService:BindToRenderStep(STEP, Enum.RenderPriority.Last.Value, draw)
end

remote.OnClientEvent:Connect(function(what: string, a: string, b: string?)
	if what == "refused" then
		note.Text, note.TextColor3 = a, WARNING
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
	elseif what == "done" then
		finish()
	end
end)

-- walking off closes the menu
RunService.Heartbeat:Connect(function()
	local dock = here
	if not (window.Visible and dock) then
		return
	end
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root or (root.Position - Vector3.new(dock.post[1], dock.y, dock.post[2])).Magnitude > Ferry.REACH then
		Screens.hide(window)
	end
end)
