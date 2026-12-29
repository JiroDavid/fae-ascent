--!strict
-- aim mode on your screen: the colours drain, the camera comes over the shoulder, enemies get an outline and the one
-- under the crosshair turns red. Then a quick shot, or a shadow strike that carries you to it. The server decides
-- (Services/AimService with Rules/Aim); without it in the place the key does nothing. Combat.client runs it.
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Aim = require(Shared.Rules.Aim)
local AimShots = require(script.Parent:WaitForChild("AimShots"))
local Casts = require(script.Parent:WaitForChild("Casts"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local NightSight = require(script.Parent:WaitForChild("NightSight"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local Vitals = require(script.Parent:WaitForChild("Vitals"))

local AimMode = {}

local player = Players.LocalPlayer
local RED, WHITE = Color3.fromRGB(255, 52, 44), Color3.new(1, 1, 1)
-- an outline is not free, and more of them would be a wall of lines
local MOST = 10

-- Combat.client fills these in
AimMode.race = function(): string
	return ""
end
-- a blow of yours landed on somebody, before the server has answered
AimMode.landed = function(_: Model, _: string) end

local held, since, spent = false, 0, false
local grade: ColorCorrectionEffect? = nil
local shown = 0
local target: Model? = nil
local outlines: { [Model]: Highlight } = {}
local due: { [string]: number } = {}
local rested = -math.huge

type Act = { kind: string, time: number, length: number, from: Vector3, to: Vector3, model: Model, done: boolean }
local act: Act? = nil
-- the pose the body is in, eased towards what it should do
local posing: Rig.Pose? = nil
local weight = 0

local function speed(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

local function remote(): RemoteEvent?
	local folder = ReplicatedStorage:FindFirstChild("Remotes")
	local found = folder and folder:FindFirstChild("Aim")
	return if found and found:IsA("RemoteEvent") then found else nil
end

-- whether this place has the server's side of it
function AimMode.ready(): boolean
	return remote() ~= nil
end

local function bodyOf(model: Instance?): BasePart?
	local root = model and model:FindFirstChild("HumanoidRootPart")
	local hum = model and model:FindFirstChildOfClass("Humanoid")
	return if root and root:IsA("BasePart") and hum and hum.Health > 0 then root else nil
end

local function mine(): (Model?, BasePart?)
	local char = player.Character
	return char, bodyOf(char)
end

function AimMode.active(): boolean
	return held
end

-- the body belongs to aiming: held, or a shot or a strike that is still going
function AimMode.busy(): boolean
	return held or act ~= nil
end

function AimMode.striking(): boolean
	return act ~= nil and (act :: Act).kind == "strike"
end

local function say(...: any)
	local r = remote()
	if r then
		r:FireServer(...)
	end
end

function AimMode.stop()
	if held then
		held, rested = false, os.clock() + Aim.REST / speed()
		ShoulderCamera.aim(false)
		say("end")
	end
	target = nil
end

-- wants is the key. free is false while a swing, a roll or a blow has the body
function AimMode.want(wants: boolean, free: boolean)
	if not wants then
		spent = false
		if held then
			AimMode.stop()
		end
		return
	end
	if held or spent or act or not free or os.clock() < rested or not remote() then
		return
	end
	held, since = true, os.clock()
	ShoulderCamera.aim(true)
	say("begin")
end

-- the choice under the crosshair, and who else gets an outline
local function choose(root: BasePart)
	local camera = workspace.CurrentCamera
	local models, seen = {}, {}
	for _, name in { "Mobs", "Dummies" } do
		local folder = workspace:FindFirstChild(name)
		for _, model in if folder then folder:GetChildren() else {} do
			local body = bodyOf(model)
			if body and model:IsA("Model") and (body.Position - root.Position).Magnitude < Aim.WAYS.shot.range then
				local at = camera.CFrame:PointToObjectSpace(body.Position)
				if at.Z < 0 then
					table.insert(models, model)
					table.insert(seen, { at.X, at.Y, at.Z })
				end
			end
		end
	end
	local kept = target and table.find(models, target)
	local best = Aim.pick(seen, 1e4, kept)
	target = if best then models[best] else nil
	local order = {}
	for i in models do
		order[i] = i
	end
	table.sort(order, function(a, b)
		return seen[a][3] > seen[b][3]
	end)
	local wanted: { [Model]: boolean } = {}
	for i = 1, math.min(#order, MOST) do
		wanted[models[order[i]]] = true
	end
	if target then
		wanted[target] = true
	end
	for model, line in outlines do
		if not wanted[model] then
			line:Destroy()
			outlines[model] = nil
			NightSight.taken[model] = nil
		end
	end
	for model in wanted do
		local line = outlines[model]
		if not line then
			line = Instance.new("Highlight")
			line.FillTransparency, line.OutlineTransparency = 1, 1
			line.FillColor, line.OutlineColor = RED, WHITE
			line.DepthMode = Enum.HighlightDepthMode.Occluded
			line.Adornee, line.Parent = model, script
			outlines[model] = line
			NightSight.taken[model] = true
		end
	end
end

local marker: BillboardGui? = nil

local left: Frame? = nil
local hud: ScreenGui? = nil

local function ui()
	local screen = Theme.make("ScreenGui", {
		Name = "Aim",
		ResetOnSpawn = false,
		DisplayOrder = 3,
		ScreenInsets = Enum.ScreenInsets.None,
		Enabled = false,
	}, player:WaitForChild("PlayerGui"))
	-- how long it can still be held, a hair under the crosshair
	local back = Theme.make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, 0, 0.5, 44),
		Size = UDim2.fromOffset(72, 2),
		BackgroundColor3 = Color3.new(),
		BackgroundTransparency = 0.6,
		BorderSizePixel = 0,
	}, screen)
	left = Theme.make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = WHITE,
		BorderSizePixel = 0,
	}, back)
	hud = screen
	-- a mark that keeps its red whatever the grey picture does to the colour on the body
	local board = Theme.make("BillboardGui", {
		Size = UDim2.fromOffset(16, 16),
		StudsOffsetWorldSpace = Vector3.new(0, 1.2, 0),
		AlwaysOnTop = true,
		LightInfluence = 0,
		ResetOnSpawn = false,
		Enabled = false,
	}, player.PlayerGui)
	local mark = Theme.make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(9, 9),
		Rotation = 45,
		BackgroundColor3 = RED,
		BorderSizePixel = 0,
	}, board)
	Theme.make("UIStroke", { Color = WHITE, Thickness = 1.2 }, mark)
	marker = board
end

local function look(dt: number)
	local goal = if held then 1 else 0
	shown += math.clamp(goal - shown, -dt / Aim.OUT, dt / Aim.IN)
	local effect = grade
	if shown > 0 and not effect then
		effect = Instance.new("ColorCorrectionEffect") :: ColorCorrectionEffect
		effect.Name, effect.Parent = "AimGrade", Lighting
		grade = effect
	end
	if effect then
		local calm = GuiService.ReducedMotionEnabled or player:GetAttribute("Effects") == false
		local x = shown * (if calm then 0.5 else 1)
		effect.Saturation, effect.Brightness = -0.85 * x, -0.12 * x
		effect.TintColor = WHITE:Lerp(Color3.fromRGB(222, 234, 255), x)
		if shown <= 0 then
			effect:Destroy()
			grade = nil
		end
	end
	local now = target
	for model, line in outlines do
		if shown <= 0 or not model.Parent then
			line:Destroy()
			outlines[model] = nil
			NightSight.taken[model] = nil
			continue
		end
		line.OutlineTransparency = 1 - 0.75 * shown
		line.OutlineColor = if model == now then RED else WHITE
		-- the red comes in a moment after the grey, so it is seen
		local fill = if model == now then 0.35 else 1
		line.FillTransparency += math.clamp(fill - line.FillTransparency, -dt / 0.1, dt / 0.08)
	end
	local board, screen, bar = marker, hud, left
	if board and screen and bar then
		local body = held and bodyOf(now)
		board.Enabled = body ~= nil and body ~= false
		if body then
			board.Adornee = body
		end
		screen.Enabled = held
		bar.Size = UDim2.fromScale(math.clamp(1 - (os.clock() - since) * speed() / Aim.LONGEST, 0, 1), 1)
	end
end

local function handOf(char: Model, race: string): Vector3
	-- the lute is held in the left hand, she throws with the right one; the others throw past their weapon
	local hand = char:FindFirstChild(if race == "melodin" then "RightHand" else "LeftHand")
	local root = char:FindFirstChild("HumanoidRootPart") :: BasePart
	return if hand and hand:IsA("BasePart") then hand.Position else root.Position
end

local solid = RaycastParams.new()
solid.FilterType = Enum.RaycastFilterType.Exclude
solid.RespectCanCollide = true

-- where a strike ends: at arm's length in front of the enemy, on the floor there. Nothing when the way is not free
local function landing(char: Model, root: BasePart, body: BasePart): Vector3?
	local way = (body.Position - root.Position) * Vector3.new(1, 0, 1)
	if way.Magnitude < 0.5 then
		return root.Position
	end
	local ground = Fx.groundOnly(char)
	solid.FilterDescendantsInstances = ground.FilterDescendantsInstances
	local spot = root.Position + way.Unit * Aim.path(way.Magnitude)
	local under = workspace:Raycast(root.Position, Vector3.new(0, -8, 0), ground)
	local stand = if under then root.Position.Y - under.Position.Y else 3
	local floor = workspace:Raycast(
		Vector3.new(spot.X, math.max(root.Position.Y, body.Position.Y) + 4, spot.Z),
		Vector3.new(0, -24, 0),
		ground
	)
	if not floor then
		return nil
	end
	local place = Vector3.new(spot.X, floor.Position.Y + stand, spot.Z)
	local step = place - root.Position
	if step.Magnitude > 0.5 and workspace:Raycast(root.Position, step + step.Unit * 1.5, solid) then
		return nil
	end
	return place
end

-- kind is "shot" or "strike". says whether it began
function AimMode.fire(kind: string): boolean
	local char, root = mine()
	local model = target
	local body = bodyOf(model)
	local way = Aim.WAYS[kind]
	local now = os.clock()
	if not held or act or not char or not root or not model or not body or now < (due[kind] or 0) then
		return false
	end
	if (body.Position - root.Position).Magnitude > way.range then
		return false
	end
	local place = root.Position
	if kind == "strike" then
		local found = landing(char, root, body)
		if not found then
			return false
		end
		place = found
	end
	local spend = Vitals.spend
	if player:GetAttribute("LabFree") ~= true and spend and not spend(way.cost) then
		return false
	end
	due[kind] = now + way.cooldown / speed()
	say(kind, model)
	local race = AimMode.race()
	act = {
		kind = kind,
		time = 0,
		length = if kind == "strike" then way.delay + 0.3 else 0.3,
		from = root.Position,
		to = place,
		model = model,
		done = false,
	}
	if kind == "shot" then
		Casts.sound("whoosh", 0.6, 1.5)
		AimShots.throw(race, handOf(char, race), body.Position, body, way.delay, function()
			AimMode.landed(model, "shot")
		end)
		ShoulderCamera.punch(0.7, 0, 0)
	else
		Casts.sound("whoosh", 0.8, 0.8)
		AimShots.cloud(race, root.Position)
		Casts.afterImage(char, AimShots.hue(race))
		-- one strike is one hold, the key has to be pressed again
		spent = true
		AimMode.stop()
	end
	return true
end

-- the body is needed for something else: a roll, a blow, a new weapon
function AimMode.drop()
	if held then
		spent = true
	end
	AimMode.stop()
	act = nil
end

-- once a physics step, before the pose
function AimMode.step(dt: number)
	local s = speed()
	local _, root = mine()
	if held then
		local spend = Vitals.spend
		local free = player:GetAttribute("LabFree") == true
		if
			not root
			or (os.clock() - since) * s > Aim.LONGEST
			or (not free and spend and not spend(Aim.DRAIN * dt * s))
		then
			spent = true
			AimMode.stop()
		elseif root then
			choose(root)
		end
	end
	look(dt)
	local a = act
	if not a then
		return
	end
	if not root then
		act = nil
		return
	end
	a.time += dt * s
	if a.kind == "strike" then
		local way = Aim.WAYS.strike
		if not a.done then
			-- fast at once, and slower into the stab
			local x = math.clamp(a.time / way.delay, 0, 1)
			root.CFrame = root.CFrame.Rotation + a.from:Lerp(a.to, 1 - (1 - x) ^ 2)
			root.AssemblyLinearVelocity = Vector3.zero
			if x >= 1 then
				a.done = true
				if bodyOf(a.model) then
					AimMode.landed(a.model, "strike")
				end
			end
		end
	end
	if a.time >= a.length then
		act = nil
	end
end

-- in the terms of Data/Swings. The weapon rests back over the shoulder and the free hand points; the throw; the stab.
-- The camera is on the right, so whatever points forward from the right hand lies across the enemy: keep it upright
local KEYS: { [string]: any } = {
	hold = {
		body = { 0, -0.35, 0.1, 2, -38, 0 },
		chest = { 2, 14, 0 },
		right = { { 1.25, 0.75, -0.35 }, { -0.42, 0.85, 0.35 }, { 0, -0.35, -1 } },
		left = { { -0.35, 0.55, -1.65 }, { 0, 0.1, -1 } },
		grip = 0,
		rightFoot = { 0.75, 0.85, 0, -35, 0 },
		leftFoot = { -0.45, -0.85, 0, 0, 0 },
	},
	shot = {
		body = { 0, -0.45, -0.3, -6, 14, 0 },
		chest = { -8, 26, 0 },
		right = { { 1.2, 0.35, 0.35 }, { -0.5, 0.75, 0.5 }, { 0, -0.35, -1 } },
		left = { { -0.1, 0.35, -1.85 }, { 0.1, -0.1, -1 } },
		grip = 0,
		rightFoot = { 0.7, 1, 0, -25, 20 },
		leftFoot = { -0.45, -1.1, 0, 0, 0 },
	},
	strike = {
		body = { 0, -0.7, -0.45, -14, 26, 0 },
		chest = { -8, 22, 0 },
		right = { { 0.15, 0.25, -1.9 }, { 0, 0.05, -1 } },
		left = { { -1.35, 0.1, 0.55 }, { -0.5, 0.1, 0.8 } },
		grip = 0,
		rightFoot = { 0.45, -1.45, 0, 0, 0 },
		leftFoot = { -0.45, 1.25, 0, 20, 35 },
	},
}

local function mirrored(key: any): any
	local function hand(h: any): any
		local push = h[3] and { -h[3][1], h[3][2], h[3][3] } or nil
		return { { -h[1][1], h[1][2], h[1][3] }, { -h[2][1], h[2][2], h[2][3] }, push }
	end
	local function foot(f: any): any
		return { -f[1], f[2], f[3], -f[4], f[5] }
	end
	local b, c = key.body, key.chest
	return {
		body = { -b[1], b[2], b[3], b[4], -b[5], -b[6] },
		chest = { c[1], -c[2], -c[3] },
		right = hand(key.left),
		left = hand(key.right),
		grip = 0,
		rightFoot = foot(key.leftFoot),
		leftFoot = foot(key.rightFoot),
	}
end

-- what the body does while aiming, blended out of from. Nothing once it has let go
function AimMode.pose(rig: Rig.Rig, from: Rig.Pose, dt: number): Rig.Pose?
	local a = act
	local busy = held or a ~= nil
	weight = math.clamp(weight + (if busy then dt / 0.08 else -dt / 0.14), 0, 1)
	if weight <= 0 then
		posing = nil
		return nil
	end
	local name = "hold"
	if a then
		-- the last part of a throw goes back to holding
		name = if a.kind == "shot" and a.time > 0.2 and held then "hold" else a.kind
	end
	local key = table.clone(KEYS[name])
	if AimMode.race() == "melodin" then
		key = mirrored(key)
	end
	key.chest = table.clone(key.chest)
	local up = math.deg(math.asin(math.clamp(workspace.CurrentCamera.CFrame.LookVector.Y, -1, 1)))
	key.chest[1] += math.clamp(up * 0.5, -20, 25)
	local goal = Rig.pose(rig, key)
	-- the throw is there in two frames, the rest is calmer
	local fast = if a and a.time < 0.1 then 0.02 else 0.05
	posing = if posing then Rig.blend(posing, goal, 1 - math.exp(-dt / fast)) else goal
	return Rig.blend(from, posing :: Rig.Pose, weight)
end

function AimMode.start()
	ui()
	-- what others do
	local function watch(event: Instance)
		if event.Name ~= "AimSeen" or not event:IsA("RemoteEvent") then
			return
		end
		event.OnClientEvent:Connect(function(char: Model?, kind: string, model: Model?)
			local root, body = bodyOf(char), bodyOf(model)
			if not char or not root or not body then
				return
			end
			local by = Players:GetPlayerFromCharacter(char)
			local race = (by and by:GetAttribute("Race") or "") :: string
			if kind == "shot" then
				AimShots.throw(race, handOf(char, race), body.Position, body, Aim.WAYS.shot.delay, function() end)
				Casts.sound("whoosh", 0.4, 1.5, root.Position)
			else
				AimShots.cloud(race, root.Position)
				Casts.afterImage(char, AimShots.hue(race))
				Casts.sound("whoosh", 0.5, 0.8, root.Position)
			end
		end)
	end
	local remotes = ReplicatedStorage:WaitForChild("Remotes")
	remotes.ChildAdded:Connect(watch)
	for _, event in remotes:GetChildren() do
		watch(event)
	end
end

return AimMode
