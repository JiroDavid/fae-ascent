--!strict
-- Shift sprint, Space again to double jump, hold Space to glide, F dash, run along walls in the air
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Status = require(Shared.Rules.Status)
local Map = require(Shared.Data.MapLayout)
local Vitals = require(script.Parent:WaitForChild("Vitals"))

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local WIND = Color3.fromRGB(235, 244, 255)

local context = Instance.new("InputContext")
context.Parent = script
local function action(name: string, keys: { Enum.KeyCode }): InputAction
	local a = Instance.new("InputAction")
	a.Name = name
	for _, key in keys do
		local b = Instance.new("InputBinding")
		b.KeyCode = key
		b.Parent = a
	end
	a.Parent = context
	return a
end
local sprint = action("Sprint", { Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonL3 })
local jump = action("AirJump", { Enum.KeyCode.Space, Enum.KeyCode.ButtonA })
local dash = action("Dash", { Enum.KeyCode.F, Enum.KeyCode.ButtonL1 })

local audio = Instance.new("AudioDeviceOutput")
audio.Parent = script
local function whoosh(speed: number, volume: number)
	local p = Instance.new("AudioPlayer")
	p.Asset = "rbxassetid://7118966167"
	p.PlaybackSpeed, p.Volume = speed, volume
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance, w.Parent = p, audio, p
	p.Parent = script
	p:Play()
	Debris:AddItem(p, 3)
end

local function neon(size: Vector3, cf: CFrame, transparency: number): Part
	local p = Instance.new("Part")
	p.Size, p.CFrame, p.Color, p.Material, p.Transparency = size, cf, WIND, Enum.Material.Neon, transparency
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Parent = workspace
	return p
end

-- expanding ring of short segments facing along `normal`
local function ring(at: Vector3, normal: Vector3, size: number)
	local base = CFrame.lookAt(at, at + normal)
	for i = 1, 24 do
		local spoke = base * CFrame.Angles(0, 0, math.rad(i * 15))
		local p = neon(Vector3.new(0.5, 0.18, 0.12), spoke * CFrame.new(0, 1.2, 0), 0.25)
		local goal =
			{ CFrame = spoke * CFrame.new(0, size, 0), Size = Vector3.new(size * 0.25, 0.04, 0.04), Transparency = 1 }
		TweenService:Create(p, TweenInfo.new(0.4, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), goal):Play()
		Debris:AddItem(p, 0.4)
	end
end

local function flash()
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Saturation, cc.Contrast = -1, 0.15
	cc.Parent = Lighting
	Debris:AddItem(cc, 0.09)
end

local trails: { Trail } = {}
-- runs on spawn, when the appearance loads and after an outfit change; a limb that still has its trail keeps it
local function rig(char: Model)
	table.clear(trails)
	for _, name in { "LeftHand", "RightHand", "LeftFoot", "RightFoot" } do
		local part = char:WaitForChild(name, 10) :: BasePart?
		local had = part and part:FindFirstChild("MoveTrail")
		if had and had:IsA("Trail") then
			table.insert(trails, had)
		elseif part then
			local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
			a0.Name, a1.Name = "MoveA0", "MoveA1"
			a0.Position, a1.Position = Vector3.new(0.18, 0, 0), Vector3.new(-0.18, 0, 0)
			a0.Parent, a1.Parent = part, part
			local t = Instance.new("Trail")
			t.Name = "MoveTrail"
			t.Attachment0, t.Attachment1, t.Lifetime, t.LightEmission = a0, a1, 0.3, 0.8
			t.Color = ColorSequence.new(WIND)
			t.Transparency = NumberSequence.new(0.35, 1)
			t.Enabled = false
			t.Parent = part
			table.insert(trails, t)
		end
	end
end

local stamina, rest = 100, 0
local exhausted = false
local COMBAT_AREAS = { "meadow", "cloister" }
local function inCombatZone(position: Vector3): boolean
	for _, id in COMBAT_AREAS do
		local area = Map.areas[id]
		if (position.X - area.x) ^ 2 + (position.Z - area.z) ^ 2 < area.r ^ 2 then
			return true
		end
	end
	return false
end
-- how much of every stamina cost is left after the skill tree
local function effort(): number
	return 1 - math.min(0.6, (player:GetAttribute("Tireless") or 0) :: number)
end
local function spend(amount: number): boolean
	amount *= effort()
	if stamina < amount then
		return false
	end
	stamina -= amount
	rest = 0.6
	return true
end
Vitals.spend = spend
local speeds: { [string]: Vector3 } = {}
local dashLocal = Vector3.new(0, 0, -1)

local usedDouble, flip, dashTime, rollTime = false, 0, 0, 0
local dashDir = Vector3.zero
local dashReady = 0
local airTime, fallSpeed, land, phase = 0, 0, 0, 0
local wallSide = 0
local wallTime = 0
local pose: { [string]: Vector3 } = {}
local lift = 0
local weight = 0

local function parts(): (Model?, BasePart?, Humanoid?)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	return char, root, hum
end

jump.Pressed:Connect(function()
	local _, root, hum = parts()
	if not (root and hum) or hum.Health <= 0 then
		return
	end
	if wallSide ~= 0 then
		-- kick off the wall
		root.AssemblyLinearVelocity = -root.CFrame.RightVector * wallSide * 38
			+ Vector3.new(0, 55, 0)
			+ root.CFrame.LookVector * 20
		ring(root.Position, root.CFrame.RightVector, 6)
		wallSide, usedDouble, flip = 0, false, 0.45
		whoosh(1.3, 0.5)
	elseif airTime > 0.12 and not usedDouble and spend(15) then
		usedDouble = true
		flip = 0.45
		local v = root.AssemblyLinearVelocity
		root.AssemblyLinearVelocity = Vector3.new(v.X, 62, v.Z)
		ring(root.Position - Vector3.new(0, 2.5, 0), Vector3.yAxis, 7)
		whoosh(1.5, 0.5)
	end
end)

do
	local UserInputService = game:GetService("UserInputService")
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn = "TouchDash", false
	local button = Instance.new("TextButton")
	button.Text, button.Font, button.TextSize = "DASH", Enum.Font.GothamBold, 16
	button.TextColor3, button.BackgroundColor3 = Color3.new(1, 1, 1), Color3.fromRGB(88, 50, 150)
	button.AnchorPoint = Vector2.new(1, 1)
	button.Position, button.Size = UDim2.new(1, -110, 1, -110), UDim2.fromOffset(64, 64)
	button.Parent = gui
	Instance.new("UICorner", button).CornerRadius = UDim.new(1, 0)
	local binding = Instance.new("InputBinding")
	binding.UIButton = button
	binding.Parent = dash
	local function show()
		gui.Enabled = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(show)
	show()
	gui.Parent = player:WaitForChild("PlayerGui")
end

dash.Pressed:Connect(function()
	local _, root, hum = parts()
	if
		not (root and hum)
		or hum.Health <= 0
		or os.clock() < dashReady
		or not spend(if inCombatZone(root.Position) then 40 else 25)
	then
		return
	end
	dashReady = os.clock() + 1.2
	local move = hum.MoveDirection
	dashDir = if move.Magnitude > 0.1 then move.Unit else (root.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit
	dashTime = 0.22
	dashLocal = root.CFrame:VectorToObjectSpace(dashDir)
	rollTime = 0
	ring(root.Position, dashDir, 8)
	flash()
	whoosh(1.8, 0.7)
end)

local function V(x: number, y: number, z: number): Vector3
	return Vector3.new(x, y, z)
end

-- degrees per joint for the current movement state
local function target(state: string): { [string]: Vector3 }
	local s, c = math.sin(phase), math.cos(phase)
	if state == "glide" then
		local w = math.sin(os.clock() * 7) * 4
		return {
			Root = V(-62, 0, w * 0.6),
			Waist = V(8, 0, 0),
			Neck = V(48, 0, 0),
			RightShoulder = V(-10, 0, 92 + w),
			RightElbow = V(8, 0, 0),
			LeftShoulder = V(-10, 0, -92 + w),
			LeftElbow = V(8, 0, 0),
			RightHip = V(-6 + w, 0, 8),
			RightKnee = V(-18, 0, 0),
			LeftHip = V(14 - w, 0, -8),
			LeftKnee = V(-55, 0, 0),
		}
	elseif state == "rise" then
		return {
			Root = V(-8, 0, 0),
			Neck = V(10, 0, 0),
			RightShoulder = V(20, 0, 55),
			RightElbow = V(35, 0, 0),
			LeftShoulder = V(20, 0, -55),
			LeftElbow = V(35, 0, 0),
			RightHip = V(55, 0, 4),
			RightKnee = V(-95, 0, 0),
			LeftHip = V(-12, 0, -4),
			LeftKnee = V(-25, 0, 0),
		}
	elseif state == "fall" then
		return {
			Root = V(-12, 0, 0),
			Neck = V(-6, 0, 0),
			RightShoulder = V(10, 0, 118),
			RightElbow = V(20, 0, 0),
			LeftShoulder = V(10, 0, -118),
			LeftElbow = V(20, 0, 0),
			RightHip = V(20, 0, 14),
			RightKnee = V(-45, 0, 0),
			LeftHip = V(-8, 0, -14),
			LeftKnee = V(-30, 0, 0),
		}
	elseif state == "dash" then
		if math.abs(dashLocal.X) > math.abs(dashLocal.Z) then
			-- side step: lean into it, lead leg reaches out, trail leg tucks
			local side = math.sign(dashLocal.X)
			return {
				Root = V(-10, 0, -side * 30),
				Waist = V(-6, 0, -side * 8),
				Neck = V(6, 0, side * 24),
				RightShoulder = V(-20, 0, if side > 0 then 25 else 70),
				RightElbow = V(20, 0, 0),
				LeftShoulder = V(10, 0, if side > 0 then -70 else -25),
				LeftElbow = V(30, 0, 0),
				RightHip = V(10, 0, if side > 0 then 42 else -12),
				RightKnee = V(if side > 0 then -10 else -85, 0, 0),
				LeftHip = V(10, 0, if side < 0 then -42 else 12),
				LeftKnee = V(if side < 0 then -10 else -85, 0, 0),
			}
		elseif dashLocal.Z > 0 then
			return {
				Root = V(24, 0, 0),
				Waist = V(-14, 0, 0),
				Neck = V(-14, 0, 0),
				RightShoulder = V(55, 0, 25),
				RightElbow = V(30, 0, 0),
				LeftShoulder = V(70, 0, -20),
				LeftElbow = V(30, 0, 0),
				RightHip = V(55, 0, 4),
				RightKnee = V(-70, 0, 0),
				LeftHip = V(-20, 0, -4),
				LeftKnee = V(-55, 0, 0),
			}
		end
		return {
			Root = V(-42, 0, 0),
			Neck = V(36, 0, 0),
			RightShoulder = V(-55, 0, 22),
			RightElbow = V(12, 0, 0),
			LeftShoulder = V(-65, 0, -22),
			RightHip = V(62, 0, 3),
			RightKnee = V(-95, 0, 0),
			LeftHip = V(-32, 0, -3),
			LeftKnee = V(-25, 0, 0),
		}
	elseif state == "wall" then
		local out = wallSide
		return {
			Root = V(-15, 0, out * 22),
			Neck = V(15, out * 15, -out * 12),
			RightShoulder = V(-35, 0, if out < 0 then 95 else 20),
			LeftShoulder = V(-35, 0, if out > 0 then -95 else -20),
			RightHip = V(15 + s * 55, 0, 0),
			RightKnee = V(-20 - math.max(0, c) * 80, 0, 0),
			LeftHip = V(15 - s * 55, 0, 0),
			LeftKnee = V(-20 - math.max(0, -c) * 80, 0, 0),
		}
	elseif state == "land" then
		return {
			Root = V(-22, 0, 0),
			Neck = V(18, 0, 0),
			RightShoulder = V(25, 0, 45),
			LeftShoulder = V(40, 0, -30),
			RightHip = V(95, 0, 14),
			RightKnee = V(-115, 0, 0),
			LeftHip = V(-15, 0, -14),
			LeftKnee = V(-100, 0, 0),
		}
	end
	return {}
end

local JOINTS = {
	"Root",
	"Waist",
	"Neck",
	"RightShoulder",
	"RightElbow",
	"LeftShoulder",
	"LeftElbow",
	"RightHip",
	"RightKnee",
	"LeftHip",
	"LeftKnee",
}
local IS_JOINT: { [string]: boolean } = {}
for _, name in JOINTS do
	IS_JOINT[name] = true
end

-- what char:FindFirstChild(name, true) gives for each joint name, looked up again only after an instance with that
-- name joins or leaves the character (an outfit change swaps the body parts)
local jointChar: Model? = nil
local found: { [string]: Instance | false } = {}
local jointWatch: { RBXScriptConnection } = {}
local function jointOf(char: Model, name: string): Instance?
	if jointChar ~= char then
		jointChar = char
		table.clear(found)
		for _, c in jointWatch do
			c:Disconnect()
		end
		table.clear(jointWatch)
		local function changed(d: Instance)
			if IS_JOINT[d.Name] then
				table.clear(found)
			end
		end
		table.insert(jointWatch, char.DescendantAdded:Connect(changed))
		table.insert(jointWatch, char.DescendantRemoving:Connect(changed))
	end
	local hit = found[name]
	if hit == nil then
		hit = char:FindFirstChild(name, true) or false
		found[name] = hit
	end
	return hit or nil
end

local wallParams = RaycastParams.new()
wallParams.FilterType = Enum.RaycastFilterType.Exclude
local wallChar: Model? = nil
local WALL_SIDES = { 1, -1 }
local saidStamina: number? = nil

RunService.PreSimulation:Connect(function(dt: number)
	local char, root, hum = parts()
	if not (char and root and hum) or hum.Health <= 0 then
		return
	end
	local grounded = hum.FloorMaterial ~= Enum.Material.Air
	local velocity = root.AssemblyLinearVelocity
	local flat = velocity * Vector3.new(1, 0, 1)
	local moving = hum.MoveDirection.Magnitude > 0.1
	local combat = inCombatZone(root.Position)
	if stamina <= 1 then
		exhausted = true
	elseif stamina > 30 then
		exhausted = false
	end
	local sprinting = sprint:GetState() == true and moving and not exhausted
	-- a heavy swing holds you back
	hum.WalkSpeed = (if sprinting then 36 else 18)
		* ((char:GetAttribute("Burden") or 1) :: number)
		* (1 + ((player:GetAttribute("Swift") or 0) :: number))
		* (
			1
			+ Status.value(
				char:GetAttribute("S_speed") :: number?,
				char:GetAttribute("S_speed_until") :: number?,
				workspace:GetServerTimeNow()
			)
		)

	if grounded then
		if airTime > 0.3 and fallSpeed < -70 then
			land = 0.35
			ring(root.Position - Vector3.new(0, 2.8, 0), Vector3.yAxis, 10)
			flash()
		end
		airTime, usedDouble, wallSide, wallTime, fallSpeed = 0, false, 0, 0, 0
	else
		airTime += dt
		fallSpeed = math.min(velocity.Y, fallSpeed * 0.9)
	end

	-- wall run
	wallSide = 0
	if not grounded and not combat and stamina > 0 and airTime > 0.15 and moving and wallTime < 1.6 then
		if wallChar ~= char then
			wallChar = char
			wallParams.FilterDescendantsInstances = { char }
		end
		for _, side in WALL_SIDES do
			local hit = workspace:Raycast(root.Position, root.CFrame.RightVector * side * 3.2, wallParams)
			if hit and hit.Instance.CanCollide and math.abs(hit.Normal.Y) < 0.2 then
				wallSide = side
				wallTime += dt
				usedDouble = false
				root.AssemblyLinearVelocity = Vector3.new(flat.X, 2 - wallTime * 6, flat.Z)
				break
			end
		end
	end

	local gliding = not grounded
		and not combat
		and stamina > 0
		and wallSide == 0
		and usedDouble
		and flip <= 0
		and jump:GetState() == true
		and velocity.Y < 0
	if gliding then
		local look = (camera.CFrame.LookVector * Vector3.new(1, 0, 1))
		if look.Magnitude > 0.01 then
			local forward = flat:Lerp(look.Unit * 52, math.min(1, dt * 3))
			root.AssemblyLinearVelocity = Vector3.new(forward.X, math.max(velocity.Y, -12), forward.Z)
		end
	end

	if dashTime > 0 then
		dashTime -= dt
		root.AssemblyLinearVelocity = dashDir * 105 + Vector3.new(0, 1, 0)
		if dashTime <= 0 then
			root.AssemblyLinearVelocity = dashDir * 24
		end
	end

	local drain = (if sprinting and grounded then 9 else 0)
		+ (if gliding then 14 else 0)
		+ (if wallSide ~= 0 then 18 else 0)
	if drain > 0 then
		stamina = math.max(0, stamina - drain * effort() * dt)
		rest = 0.6
	else
		rest -= dt
		if rest <= 0 and grounded then
			stamina = math.min(100, stamina + 32 * dt)
		end
	end
	if stamina ~= saidStamina then
		saidStamina = stamina
		player:SetAttribute("Stamina", stamina)
	end

	flip = math.max(0, flip - dt)
	rollTime = math.max(0, rollTime - dt)
	land = math.max(0, land - dt)

	local state = if dashTime > 0
		then "dash"
		elseif wallSide ~= 0 then "wall"
		elseif gliding then "glide"
		elseif not grounded and airTime > 0.1 then (if velocity.Y > 0 then "rise" else "fall")
		elseif land > 0 then "land"
		elseif sprinting then "sprint"
		else "none"
	-- walking and running on the ground are drawn by Combat, see Locomotion
	if player:GetAttribute("Motion") ~= state then
		player:SetAttribute("Motion", state)
	end
	phase += dt * (if state == "wall" then 17 else 13)

	local fast = state == "dash" or state == "glide" or state == "wall" or state == "sprint" or flip > 0
	for _, t in trails do
		t.Enabled = fast
	end

	local goal = target(state)
	local blend = 1 - math.exp(-dt * 16)
	local step = math.min(dt, 1 / 30)

	local busy = char:GetAttribute("Attacking") == true
	weight += ((if state == "none" or state == "sprint" or busy then 0 else 1) - weight) * blend
	-- springs give each limb a little follow-through instead of snapping
	for _, name in JOINTS do
		local want = goal[name] or Vector3.zero
		local x = pose[name] or want
		local v = speeds[name] or Vector3.zero
		v += ((want - x) * 260 - v * 28) * step
		pose[name], speeds[name] = x + v * step, v
	end
	lift += ((if state == "land" then -1.1 else 0) - lift) * blend
	if busy then
		return
	end
	if weight < 0.01 then
		return
	end
	for _, name in JOINTS do
		local joint = jointOf(char, name)
		if joint and (joint:IsA("AnimationConstraint") or joint:IsA("Motor6D")) then
			local j = joint :: any
			local p = pose[name]
			local cf = CFrame.fromEulerAnglesYXZ(math.rad(p.X), math.rad(p.Y), math.rad(p.Z))
			if name == "Root" then
				local spin = if flip > 0 then -(1 - flip / 0.45) * math.pi * 2 else 0
				local roll = if rollTime > 0 then (1 - rollTime / 0.4) * math.pi * 2 else 0
				j.Transform = j.Transform:Lerp(CFrame.new(0, lift, 0) * cf, weight) * CFrame.Angles(spin, 0, roll)
			else
				j.Transform = j.Transform:Lerp(cf, weight)
			end
		end
	end
end)

-- field of view is held at 70 and only opens up with speed; the camera also drifts back a little
local smoothRush = 0
local saidRush: number? = nil
RunService.PreRender:Connect(function(dt: number)
	local _, root = parts()
	if not root then
		return
	end
	local speed = root.AssemblyLinearVelocity.Magnitude
	local wanted = math.clamp((speed - 24) / 70, 0, 1)
	smoothRush += (wanted - smoothRush) * math.min(1, dt * (if wanted > smoothRush then 4 else 2.2))
	local rush = smoothRush
	if rush ~= saidRush then
		saidRush = rush
		player:SetAttribute("Rush", rush)
	end
	-- FovKick is a jolt from combat, see ShoulderCamera.fov
	camera.FieldOfView = 70 + rush * 13 + ((player:GetAttribute("FovKick") or 0) :: number)
	if player:GetAttribute("Effects") ~= false and rush > 0.12 and math.random() < rush then
		local angle, radius = math.random() * math.pi * 2, math.random(70, 140) / 10
		local cf = camera.CFrame * CFrame.new(math.cos(angle) * radius, math.sin(angle) * radius, -22)
		local line = neon(Vector3.new(0.05, 0.05, 6), cf, 0.55)
		TweenService:Create(line, TweenInfo.new(0.18), { CFrame = cf * CFrame.new(0, 0, 18), Transparency = 1 }):Play()
		Debris:AddItem(line, 0.18)
	end
end)

player.CharacterAdded:Connect(rig)
if player.Character then
	task.spawn(rig, player.Character)
end
player.CharacterAppearanceLoaded:Connect(function(char)
	task.wait(1)
	rig(char)
end)
game:GetService("ReplicatedStorage"):WaitForChild("ChangeLook")
player:GetAttributeChangedSignal("Outfit"):Connect(function()
	task.wait(3)
	if player.Character then
		rig(player.Character)
	end
end)

-- ladders: walk into one to go up. Connected last so it wins over wall running and gliding
local CollectionService = game:GetService("CollectionService")
-- kept in step with the tag instead of calling GetTagged every frame; same order as GetTagged for ladders seen at start
local ladders: { Instance } = CollectionService:GetTagged("Ladder")
CollectionService:GetInstanceAddedSignal("Ladder"):Connect(function(ladder)
	if not table.find(ladders, ladder) then
		table.insert(ladders, ladder)
	end
end)
CollectionService:GetInstanceRemovedSignal("Ladder"):Connect(function(ladder)
	local i = table.find(ladders, ladder)
	if i then
		table.remove(ladders, i)
	end
end)
RunService.PreSimulation:Connect(function(dt: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (root and hum) or hum.MoveDirection.Magnitude < 0.1 then
		return
	end
	for _, tagged in ladders do
		local ladder = tagged :: BasePart
		local at = ladder.CFrame:PointToObjectSpace(root.Position)
		-- it lets go a little above the top, so you clear the deck edge
		local near = math.abs(at.X) < 2.2 and math.abs(at.Z) < 2.5 and math.abs(at.Y) < ladder.Size.Y / 2 + 3
		local side = if at.Z < 0 then -1 else 1
		local towards = hum.MoveDirection:Dot(ladder.CFrame.LookVector * side) > 0.3
		if near and towards then
			-- hold the body against the rungs, or walking carries it straight through
			local held = ladder.CFrame * CFrame.new(at.X, at.Y + 20 * dt, side * 1.3)
			root.CFrame = root.CFrame.Rotation + held.Position
			root.AssemblyLinearVelocity = Vector3.new(0, 20, 0)
			hum:ChangeState(Enum.HumanoidStateType.Climbing)
		end
	end
end)
