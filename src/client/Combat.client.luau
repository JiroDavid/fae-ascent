--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Moves = require(Shared.Data.Poses) :: any
local Net = require(Shared.Net)
local strike = Net.event("UseMove")
local hitFx = Net.event("HitFx")

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local ENERGY = Color3.fromRGB(150, 70, 255)
local PALE = Color3.fromRGB(230, 215, 255)
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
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
	"RightWrist",
}

local shake = 0
local Audio = Instance.new("AudioDeviceOutput")
Audio.Parent = camera
local function sound(id: number, volume: number, speed: number?, looped: boolean?)
	if not looped and player:GetAttribute("Sfx") == false then
		return
	end
	local p = Instance.new("AudioPlayer")
	p.Asset = "rbxassetid://" .. id
	p.Volume = volume
	p.PlaybackSpeed = speed or 1
	p.Looping = looped == true
	local wire = Instance.new("Wire")
	wire.SourceInstance = p
	wire.TargetInstance = Audio
	wire.Parent = p
	p.Parent = script
	p:Play()
	if looped then
		player:GetAttributeChangedSignal("Music"):Connect(function()
			p.Volume = if player:GetAttribute("Music") == false then 0 else volume
		end)
	end
	if not looped then
		Debris:AddItem(p, 6)
	end
end
sound(1840401478, 0.25, 1, true)
task.spawn(function()
	while true do
		task.wait(math.random(30, 90) / 10)
		sound(9113859538, 0.12, math.random(9, 13) / 10)
	end
end)
local current: any = nil
local elapsed = 0
local freeze = 0
local idle = 0
local ready: { [string]: number } = {}
local combo, lastSwing = 0, 0

local function neon(size: Vector3, cf: CFrame, color: Color3, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	if shape then
		p.Shape = shape
	end
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = Enum.Material.Neon
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Parent = workspace
	return p
end

local function fade(p: BasePart, time: number, goal: { [string]: any })
	goal.Transparency = 1
	TweenService:Create(p, TweenInfo.new(time, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), goal):Play()
	Debris:AddItem(p, time)
end

local function sparks(position: Vector3, color: Color3, count: number, speed: number)
	local anchor = neon(Vector3.one * 0.2, CFrame.new(position), color)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = SPARK
	e.Color = ColorSequence.new(PALE, color)
	e.LightEmission = 1
	e.Size = NumberSequence.new(1.2, 0)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.Lifetime = NumberRange.new(0.25, 0.6)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Drag = 4
	e.Rate = 0
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, 1)
end

-- crescent made of short neon segments; tilt rolls the slash plane
local function arc(
	cf: CFrame,
	radius: number,
	tilt: number,
	color: Color3,
	thickness: number,
	travel: Vector3?,
	time: number
)
	local base = cf * CFrame.Angles(0, 0, math.rad(tilt))
	local n = 18
	for i = 0, n do
		local a = math.rad(-95 + 190 * i / n)
		local w = math.sin(math.pi * (i + 0.5) / (n + 1))
		local at = base * CFrame.Angles(0, -a, 0) * CFrame.new(0, 0, -radius)
		local outer = neon(Vector3.new(radius * 0.22, 0.12, thickness * w), at, color)
		local inner = neon(
			Vector3.new(radius * 0.22, 0.14, thickness * w * 0.35),
			at * CFrame.new(0, 0, -thickness * w * 0.4),
			PALE
		)
		outer.Transparency = 0.25
		for _, p in { outer, inner } do
			local goal = {
				CFrame = (p.CFrame + (travel or Vector3.zero)) * CFrame.new(0, 0, -1.5),
				Size = p.Size * Vector3.new(1.25, 1, 0.1),
			}
			fade(p, time, goal)
		end
	end
end

local function ring(position: Vector3, size: number, color: Color3, time: number)
	local n = 32
	for i = 1, n do
		local dir = CFrame.new(position) * CFrame.Angles(0, math.rad(360 * i / n), 0)
		local p = neon(Vector3.new(0.6, 0.3, 1.5), dir * CFrame.new(0, 0, -2), color)
		fade(p, time, { CFrame = dir * CFrame.new(0, 0, -size), Size = Vector3.new(size * 0.2, 0.1, 0.3) })
	end
end

local function afterImage(char: Model)
	for _, p in char:GetChildren() do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" then
			local ghost = neon(p.Size, p.CFrame, ENERGY)
			ghost.Transparency = 0.6
			fade(ghost, 0.4, { Size = p.Size * 0.5 })
		end
	end
end

local function impact(move: any, root: BasePart)
	local cf = root.CFrame
	if move.fx == "nova" then
		sound(8454586330, 0.8, 0.9)
		sound(128314503038887, 0.7, 0.7)
	elseif move.fx == "slam" then
		sound(128314503038887, 0.6, 0.8)
	end
	if move.fx == "arc" then
		arc(cf * CFrame.new(0, 0.4, 0), 6, move.tilt, ENERGY, 1.8, nil, 0.3)
		shake = 0.25
	elseif move.fx == "slam" then
		arc(cf * CFrame.new(0, 0.5, -1), 6.5, move.tilt, ENERGY, 2.4, nil, 0.4)
		local at = (cf * CFrame.new(0, -2.7, -6)).Position
		ring(at, 9, ENERGY, 0.45)
		sparks(at, ENERGY, 40, 30)
		shake = 0.7
	elseif move.fx == "wave" then
		arc(cf * CFrame.new(0, 0.3, -2), 5, move.tilt, ENERGY, 3, cf.LookVector * 36, 0.6)
		arc(cf * CFrame.new(0, 0.3, 0), 4, move.tilt, PALE, 1, cf.LookVector * 30, 0.5)
		sparks((cf * CFrame.new(0, 0, -3)).Position, ENERGY, 30, 22)
		shake = 0.55
	elseif move.fx == "dash" then
		local mid = cf * CFrame.new(0, 0, 12)
		for i = 1, 7 do
			local off = CFrame.new(math.random(-30, 30) / 14, math.random(-20, 30) / 14, 0)
				* CFrame.Angles(0, 0, math.rad(math.random(-60, 60)))
			local line = neon(Vector3.new(0.14, 0.14, 26), mid * off, if i % 2 == 0 then PALE else ENERGY)
			fade(line, 0.35, { Size = Vector3.new(0.02, 0.02, 30) })
		end
		arc(cf, 6, 8, ENERGY, 2, nil, 0.35)
		shake = 0.5
	elseif move.fx == "nova" then
		local at = cf.Position - Vector3.new(0, 2.7, 0)
		local orb = neon(Vector3.one * 3, CFrame.new(at), PALE, Enum.PartType.Ball)
		fade(orb, 0.55, { Size = Vector3.one * 26 })
		local pillar = neon(
			Vector3.new(60, 7, 7),
			CFrame.new(at + Vector3.new(0, 30, 0)) * CFrame.Angles(0, 0, math.rad(90)),
			ENERGY,
			Enum.PartType.Cylinder
		)
		pillar.Transparency = 0.2
		fade(pillar, 0.6, { Size = Vector3.new(80, 0.2, 0.2) })
		ring(at, 19, ENERGY, 0.6)
		task.delay(0.08, ring, at, 14, PALE, 0.5)
		sparks(at, ENERGY, 120, 55)
		for i = 1, 14 do
			local dir = CFrame.new(at) * CFrame.Angles(0, math.rad(i * 360 / 14), 0)
			local rock = neon(
				Vector3.one * math.random(6, 16) / 10,
				dir * CFrame.new(0, 0, -math.random(5, 9)),
				Color3.fromRGB(70, 60, 85)
			)
			rock.Material = Enum.Material.Slate
			fade(rock, 0.9, { CFrame = rock.CFrame * CFrame.new(0, math.random(4, 9), -4) * CFrame.Angles(3, 2, 1) })
		end
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Brightness = 0.25
		cc.TintColor = PALE
		cc.Parent = game:GetService("Lighting")
		TweenService:Create(cc, TweenInfo.new(0.35), { Brightness = 0, TintColor = Color3.new(1, 1, 1) }):Play()
		Debris:AddItem(cc, 0.4)
		shake = 1.6
	end
end

local function setTrail(on: boolean)
	local char = player.Character
	local blade = char and char:FindFirstChild("Blade")
	local trail = blade and blade:FindFirstChild("BladeTrail") :: Trail?
	if trail then
		trail.Enabled = on
	end
end

local function play(name: string)
	if player:GetAttribute("UIOpen") or not player:GetAttribute("Armed") then
		return
	end
	local move = Moves[name]
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (char and root and hum) or hum.Health <= 0 then
		return
	end
	if current and elapsed < current.move.duration * 0.6 then
		return
	end
	if os.clock() < (ready[name] or 0) then
		return
	end
	local rule = require(Shared.Data.Moves)[string.lower(string.sub(name, 1, 1)) .. string.sub(name, 2)]
	if (player:GetAttribute("Mana") or 100) < (rule.mana or 0) then
		return
	end
	ready[name] = os.clock() + move.cooldown
	current = { move = move, hit = false }
	char:SetAttribute("Attacking", true)
	elapsed = 0
	strike:FireServer(string.lower(string.sub(name, 1, 1)) .. string.sub(name, 2))
	sound(
		7118966167,
		0.6,
		if name == "Slash2" then 1.15 elseif move.fx == "nova" then 0.65 elseif name == "Slash3" then 0.85 else 1
	)
	if move.leap then
		local look = root.CFrame.LookVector
		root.AssemblyLinearVelocity = Vector3.new(look.X * 18, move.leap, look.Z * 18)
		ring(root.Position - Vector3.new(0, 2.7, 0), 8, PALE, 0.35)
	end
end

local function attack()
	if os.clock() - lastSwing > 1.1 then
		combo = 0
	end
	if current and elapsed < current.move.duration * 0.6 then
		return
	end
	combo = combo % 3 + 1
	lastSwing = os.clock()
	play("Slash" .. combo)
end

local context = Instance.new("InputContext")
context.Parent = script
local function bind(name: string, keys: { Enum.KeyCode }, callback: () -> ())
	local action = Instance.new("InputAction")
	action.Name = name
	for _, key in keys do
		local binding = Instance.new("InputBinding")
		binding.KeyCode = key
		binding.Parent = action
	end
	action.Parent = context
	action.Pressed:Connect(callback)
end
bind("Attack", { Enum.KeyCode.MouseLeftButton, Enum.KeyCode.J, Enum.KeyCode.ButtonR2 }, attack)
bind("Crescent", { Enum.KeyCode.Q, Enum.KeyCode.ButtonX }, function()
	play("Crescent")
end)
bind("VoidStep", { Enum.KeyCode.E, Enum.KeyCode.ButtonY }, function()
	play("VoidStep")
end)
bind("Starfall", { Enum.KeyCode.R, Enum.KeyCode.ButtonB }, function()
	play("Starfall")
end)

local function sample(move: any, t: number, joint: string): CFrame
	local keys = move.keys
	local a, b = keys[1], keys[#keys]
	for i = 1, #keys - 1 do
		if t >= keys[i].t and t <= keys[i + 1].t then
			a, b = keys[i], keys[i + 1]
			break
		end
	end
	local alpha = math.clamp((t - a.t) / math.max(b.t - a.t, 1e-3), 0, 1)
	-- strikes accelerate hard then settle, everything else eases both ways
	if b.t > a.t and b.t <= move.hit + 0.03 and b.t >= move.hit - 0.05 then
		alpha = 1 - (1 - alpha) ^ 4
	else
		alpha = alpha * alpha * (3 - 2 * alpha)
	end
	local function cf(pose: any): CFrame
		local r = pose[joint]
		if not r then
			return CFrame.identity
		end
		return CFrame.fromEulerAnglesYXZ(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))
	end
	return cf(a.pose):Lerp(cf(b.pose), alpha)
end

local function rootMotion(move: any, t: number): CFrame
	local keys = move.root
	local a, b = keys[1], keys[#keys]
	for i = 1, #keys - 1 do
		if t >= keys[i][1] and t <= keys[i + 1][1] then
			a, b = keys[i], keys[i + 1]
			break
		end
	end
	local x = math.clamp((t - a[1]) / math.max(b[1] - a[1], 1e-3), 0, 1)
	x = x * x * (3 - 2 * x)
	local function mix(i: number): number
		return a[i] + (b[i] - a[i]) * x
	end
	return CFrame.new(0, mix(4), 0) * CFrame.Angles(0, math.rad(mix(2)), 0) * CFrame.Angles(math.rad(mix(3)), 0, 0)
end

-- after the Animator writes Transform each frame, blend our pose over it
RunService.PreSimulation:Connect(function(dt: number)
	local char = player.Character
	if not char then
		return
	end
	if not current then
		-- battle stance with breathing while standing still
		local hum = char:FindFirstChildOfClass("Humanoid")
		local still = hum ~= nil
			and hum.WalkSpeed < 30
			and hum.MoveDirection.Magnitude < 0.05
			and hum.FloorMaterial ~= Enum.Material.Air
		idle = math.clamp(idle + (if still then dt * 3 else -dt * 8), 0, 1)
		if idle > 0 then
			local breathe = math.sin(os.clock() * 2.2) * 2
			for _, name in JOINTS do
				local joint = char:FindFirstChild(name, true)
				local r = Moves.guard[name]
				if joint and r and (joint:IsA("AnimationConstraint") or joint:IsA("Motor6D")) then
					local j = joint :: any
					local goal = CFrame.fromEulerAnglesYXZ(math.rad(r[1] + breathe), math.rad(r[2]), math.rad(r[3]))
					j.Transform = j.Transform:Lerp(goal, idle * 0.85)
				end
			end
		end
		return
	end
	idle = 0
	local move = current.move
	local root = char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	if freeze > 0 then
		freeze -= dt
	else
		elapsed += dt
	end
	setTrail(elapsed > move.hit - 0.1 and elapsed < move.hit + 0.08)
	if not current.hit and elapsed >= move.hit then
		current.hit = true
		if move.dash then
			afterImage(char)
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			params.FilterDescendantsInstances =
				{ char, workspace:FindFirstChild("Dummies") :: any, workspace:FindFirstChild("Mobs") :: any }
			local result = workspace:Raycast(root.Position, root.CFrame.LookVector * move.dash, params)
			local distance = if result and result.Instance.CanCollide
				then math.max(result.Distance - 2, 0)
				else move.dash
			root.CFrame += root.CFrame.LookVector * distance
		end
		impact(move, root)
	end
	local w = math.min(1, elapsed / 0.07, math.max(0, move.duration - elapsed) / 0.14)
	for _, name in JOINTS do
		local joint = char:FindFirstChild(name, true)
		if joint and (joint:IsA("AnimationConstraint") or joint:IsA("Motor6D")) then
			local j = joint :: any
			local goal = sample(move, elapsed, name)
			if name == "Root" then
				goal = rootMotion(move, elapsed)
				-- full turns must not be blended or they unwind the long way
				j.Transform = goal
			else
				if name == "RightWrist" then
					goal =
						CFrame.Angles(math.rad(math.sin(math.clamp((elapsed - move.hit) * 12, -1.5, 1.5)) * 35), 0, 0)
				end
				j.Transform = j.Transform:Lerp(goal, w)
			end
		end
	end
	if elapsed >= move.duration then
		current = nil
		char:SetAttribute("Attacking", false)
		setTrail(false)
	end
end)

-- over-the-shoulder lock camera, on by default
local UserInputService = game:GetService("UserInputService")
local SHOULDER = Vector3.new(2.2, 0.9, 0)
local locked = true
local offset = Vector3.zero

-- five fixed zoom stops: closest is right over the shoulder, default is the old distance, furthest is slightly out
local ZOOM_STEPS = { 4.5, 6.5, 8.5, 11, 13.5 }
local zoomIndex = 4
local zoomDist = ZOOM_STEPS[zoomIndex]
local clearFraction = 1

local function applyZoom(distance: number)
	player.CameraMinZoomDistance = 0.5
	player.CameraMaxZoomDistance = distance
	player.CameraMinZoomDistance = distance
end

local function applyLock()
	applyZoom(zoomDist)
	if not locked then
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	end
end
applyLock()
bind("CameraLock", { Enum.KeyCode.V, Enum.KeyCode.ButtonR3 }, function()
	locked = not locked
	applyLock()
end)

UserInputService.InputChanged:Connect(function(input: InputObject, processed: boolean)
	if processed or input.UserInputType ~= Enum.UserInputType.MouseWheel then
		return
	end
	local nextIndex = math.clamp(zoomIndex - math.sign(input.Position.Z), 1, #ZOOM_STEPS)
	zoomIndex = nextIndex
end)

local camParams = RaycastParams.new()
camParams.FilterType = Enum.RaycastFilterType.Exclude
camParams.RespectCanCollide = false

-- distance from the head to the first solid thing on the way to the camera, so walls pull the camera in
local function clearDistance(origin: Vector3, target: Vector3, char: Model): number
	local direction = target - origin
	local total = direction.Magnitude
	if total < 0.01 then
		return total
	end
	local ignore: { Instance } = { char }
	local npcs = workspace:FindFirstChild("Npcs")
	if npcs then
		table.insert(ignore, npcs)
	end
	for _ = 1, 6 do
		camParams.FilterDescendantsInstances = ignore
		local hit = workspace:Raycast(origin, direction, camParams)
		if not hit then
			return total
		end
		local part = hit.Instance
		if part:IsA("Terrain") or (part.CanCollide and part.Transparency < 0.9) then
			return hit.Distance
		end
		table.insert(ignore, part)
	end
	return total
end

RunService:BindToRenderStep("KairoCamera", Enum.RenderPriority.Camera.Value + 1, function(dt: number)
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (hum and root) then
		return
	end
	shake = math.max(0, shake - dt * 3.5)
	-- ease toward the chosen zoom stop; the engine's default replicates in late, so hold the limit
	local stopDist = ZOOM_STEPS[zoomIndex]
	zoomDist += (stopDist - zoomDist) * math.min(1, dt * 10)
	if math.abs(stopDist - zoomDist) < 0.02 then
		zoomDist = stopDist
	end
	if player.CameraMaxZoomDistance ~= zoomDist then
		applyZoom(zoomDist)
	end
	offset = offset:Lerp(if locked then SHOULDER else Vector3.zero, math.min(1, dt * 12))
	local jolt = if player:GetAttribute("Shake") == false then 0 else shake
	local drift = ((player:GetAttribute("Rush") or 0) :: number) * 3.2
	camera.CFrame *= CFrame.new(
		offset + Vector3.new(math.random() - 0.5, math.random() - 0.5, drift * 0) * jolt + Vector3.new(0, 0, drift)
	)
	-- the shoulder offset is applied after the engine's own wall check, so check again from the head
	local head = root.Position + Vector3.new(0, 1.6, 0)
	local wanted = camera.CFrame.Position
	local full = (wanted - head).Magnitude
	if full > 0.5 then
		local free = math.max(clearDistance(head, wanted, char :: Model) - 0.45, 1.2)
		local fraction = math.min(1, free / full)
		if fraction < clearFraction then
			clearFraction = fraction
		else
			clearFraction += (fraction - clearFraction) * math.min(1, dt * 6)
		end
		if clearFraction < 0.999 then
			camera.CFrame = camera.CFrame - wanted + (head + (wanted - head) * clearFraction)
		end
	end
	local alive = hum.Health > 0
	local ui = player:GetAttribute("UIOpen") == true
	hum.AutoRotate = not locked or ui
	if ui then
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	elseif locked and alive then
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
		local look = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
		if look.Magnitude > 0.01 then
			root.CFrame = CFrame.lookAt(root.Position, root.Position + look)
		end
	end
end)

-- pops in large, settles, then drifts up and fades; other players' hits stay small
local function damageNumber(position: Vector3, damage: number, mine: boolean)
	local jitter = Vector3.new(math.random(-20, 20) / 10, 2 + math.random(0, 10) / 10, math.random(-10, 10) / 10)
	local anchor = neon(Vector3.one * 0.2, CFrame.new(position + jitter), PALE)
	anchor.Transparency = 1
	local heavy = damage >= 30
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromOffset(200, 90)
	gui.AlwaysOnTop = true
	gui.LightInfluence = 0
	gui.Parent = anchor
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.Bangers
	label.TextSize = (if heavy then 54 else 38) * (if mine then 1 else 0.6)
	label.TextColor3 = if heavy then Color3.fromRGB(255, 176, 60) else Color3.new(1, 1, 1)
	label.Text = tostring(damage)
	label.Parent = gui
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 2.5
	stroke.Color = if heavy then Color3.fromRGB(120, 24, 20) else Color3.fromRGB(20, 22, 36)
	stroke.Parent = label
	local pop = Instance.new("UIScale")
	pop.Scale = 2
	pop.Parent = label
	TweenService:Create(pop, TweenInfo.new(0.18, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	TweenService
		:Create(
			anchor,
			TweenInfo.new(0.9, Enum.EasingStyle.Quad),
			{ Position = anchor.Position + Vector3.new(0, 3.5, 0) }
		)
		:Play()
	local vanish = TweenInfo.new(0.35, Enum.EasingStyle.Linear, Enum.EasingDirection.In, 0, false, 0.55)
	TweenService:Create(label, vanish, { TextTransparency = 1 }):Play()
	TweenService:Create(stroke, vanish, { Transparency = 1 }):Play()
	Debris:AddItem(anchor, 0.95)
end

hitFx.OnClientEvent:Connect(function(position: Vector3, damage: number, attacker: number)
	if attacker == player.UserId then
		freeze = 0.07
		shake = math.max(shake, 0.3)
	end
	sound(128314503038887, 0.5, math.random(95, 115) / 100)
	sparks(position, PALE, 22, 28)
	damageNumber(position, damage, attacker == player.UserId)
end)

local hud = Instance.new("ScreenGui")
hud.ResetOnSpawn = false

local function label(parent: Instance, text: string, size: UDim2, position: UDim2, textSize: number): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.Size = size
	l.Position = position
	l.Font = Enum.Font.GothamBold
	l.TextSize = textSize
	l.TextColor3 = Color3.fromRGB(46, 48, 54)
	l.TextStrokeTransparency = 1
	l.Text = text
	l.ZIndex = 3
	l.Parent = parent
	return l
end

local row = Instance.new("Frame")
row.AnchorPoint = Vector2.new(0.5, 1)
row.Position = UDim2.new(0.5, 0, 1, -90)
row.Size = UDim2.fromOffset(372, 80)
row.BackgroundTransparency = 1
row.Parent = hud
local layout = Instance.new("UIListLayout")
layout.FillDirection = Enum.FillDirection.Horizontal
layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
layout.Padding = UDim.new(0, 10)
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = row

local slots = {}
for i, info in
	{
		{ "CLICK", "Combo", { "Slash1", "Slash2", "Slash3" } },
		{ "Q", "Crescent", { "Crescent" } },
		{ "E", "Void Step", { "VoidStep" } },
		{ "R", "Starfall", { "Starfall" } },
	} :: { any }
do
	local box = Instance.new("Frame")
	box.LayoutOrder = i
	box.Size = UDim2.fromOffset(80, 80)
	box.BackgroundColor3 = Color3.fromRGB(244, 244, 240)
	box.BackgroundTransparency = 0.1
	box.BorderSizePixel = 0
	box.ClipsDescendants = true
	box.Parent = row
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(1, 0)
	round.Parent = box
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 2.5
	stroke.Color = Color3.new(1, 1, 1)
	stroke.Parent = box
	local shade = Instance.new("Frame")
	shade.AnchorPoint = Vector2.new(0, 1)
	shade.Position = UDim2.fromScale(0, 1)
	shade.Size = UDim2.fromScale(1, 0)
	shade.BackgroundColor3 = Color3.fromRGB(12, 8, 22)
	shade.BackgroundTransparency = 0.2
	shade.BorderSizePixel = 0
	shade.ZIndex = 2
	shade.Parent = box
	local shadeRound = Instance.new("UICorner")
	shadeRound.CornerRadius = UDim.new(0, 20)
	shadeRound.Parent = shade
	label(box, info[1], UDim2.new(1, 0, 0, 24), UDim2.fromOffset(0, 12), if i == 1 then 15 else 24)
	label(box, info[2], UDim2.new(1, 0, 0, 16), UDim2.new(0, 0, 1, -30), 11)
	local timer = label(box, "", UDim2.new(1, 0, 0, 24), UDim2.fromOffset(0, 30), 20)
	timer.TextColor3 = Color3.new(1, 1, 1)
	timer.TextStrokeTransparency = 0.1
	-- tapping the box fires the same input action as the key
	local tap = Instance.new("TextButton")
	tap.Text, tap.BackgroundTransparency, tap.ZIndex = "", 1, 3
	tap.Size = UDim2.fromScale(1, 1)
	tap.Parent = box
	local action = context:FindFirstChild(if i == 1 then "Attack" else info[3][1])
	if action then
		local binding = Instance.new("InputBinding")
		binding.UIButton = tap
		binding.Parent = action
	end
	table.insert(slots, { names = info[3], shade = shade, timer = timer, stroke = stroke })
end
local camHint = label(hud, "V: lock crosshair", UDim2.fromOffset(200, 18), UDim2.new(0.5, -100, 1, -186), 13)
camHint.TextColor3 = Color3.new(1, 1, 1)
camHint.TextStrokeTransparency = 0.3
camHint.Text = "T talk   Shift sprint   F dash   I menu   M map   V camera"
camHint.Size = UDim2.fromOffset(520, 18)
camHint.Position = UDim2.new(0.5, -260, 1, -192)
camHint.Visible = game:GetService("UserInputService").PreferredInput ~= Enum.PreferredInput.Touch
hud.Parent = player:WaitForChild("PlayerGui")

RunService.PreRender:Connect(function()
	local now = os.clock()
	for _, slot in slots do
		local remaining, total = 0, 1
		for _, name in slot.names do
			local left = (ready[name] or 0) - now
			if left > remaining then
				remaining, total = left, Moves[name].cooldown
			end
		end
		slot.shade.Size = UDim2.fromScale(1, math.clamp(remaining / total, 0, 1))
		slot.timer.Text = if remaining > 0.75 then string.format("%.1f", remaining) else ""
		slot.stroke.Color = if remaining > 0 then Color3.fromRGB(60, 50, 80) else PALE
	end
end)
