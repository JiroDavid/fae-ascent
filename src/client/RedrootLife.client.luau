--!strict
-- the infected ground lives: the Heart swells and lights up (parts tagged "RedrootBeat"), sacs shudder and gape when
-- somebody comes near ("RedrootSac", with the attributes Hinge, Axis, Opens or Tears), drips fall from them and spores
-- drift over "InfectedZone" boxes. All of it is this client's own, only near the camera, and off at Graphics Low
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Life = require(ReplicatedStorage:WaitForChild("Shared").Rules.RedrootLife)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"

type Rest = { cframe: CFrame, size: Vector3, clear: number }
type Sac = { rest: Rest, seed: number, angle: number, open: boolean }

local beats: { [BasePart]: Rest } = {}
local sacs: { [BasePart]: Sac } = {}
local made: { Instance } = {}
local dripping: { [BasePart]: ParticleEmitter } = {}
local glow: PointLight? = nil
local spores: ParticleEmitter? = nil
local sporeHolder: BasePart? = nil
local running = false
local pivots: { [BasePart]: Vector3 } = {}

local function rest(part: BasePart): Rest
	return { cframe = part.CFrame, size = part.Size, clear = part.Transparency }
end

local function put(part: BasePart, at: Rest)
	part.CFrame, part.Size, part.Transparency = at.cframe, at.size, at.clear
end

-- the parts of one chamber (its flesh and its vessels) swell about one point, or they would come apart
local function measure()
	table.clear(pivots)
	local low: { [Instance]: { [string]: Vector3 } } = {}
	local high: { [Instance]: { [string]: Vector3 } } = {}
	local function chamber(part: BasePart): (Instance, string)
		return part.Parent or part, string.match(part.Name, "beat%d+") or part.Name
	end
	for part, at in beats do
		local model, key = chamber(part)
		local a, b = at.cframe.Position - at.size / 2, at.cframe.Position + at.size / 2
		low[model] = low[model] or {}
		high[model] = high[model] or {}
		low[model][key] = if low[model][key] then low[model][key]:Min(a) else a
		high[model][key] = if high[model][key] then high[model][key]:Max(b) else b
	end
	for part in beats do
		local model, key = chamber(part)
		pivots[part] = (low[model][key] + high[model][key]) / 2
	end
end

local function watch(tag: string, add: (BasePart) -> (), drop: (BasePart) -> ())
	CollectionService:GetInstanceAddedSignal(tag):Connect(function(it)
		if it:IsA("BasePart") then
			add(it)
		end
	end)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(it)
		if it:IsA("BasePart") then
			drop(it)
		end
	end)
	for _, it in CollectionService:GetTagged(tag) do
		if it:IsA("BasePart") then
			add(it)
		end
	end
end

watch("RedrootBeat", function(part)
	beats[part] = rest(part)
	measure()
end, function(part)
	beats[part] = nil
	measure()
end)

local seed = 0
watch("RedrootSac", function(part)
	seed += 1
	sacs[part] = { rest = rest(part), seed = seed, angle = 0, open = false }
end, function(part)
	sacs[part] = nil
end)

local function emitter(parent: Instance, name: string): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = name
	e.Rate = 0
	e.Parent = parent
	return e
end

local function drip(part: BasePart): ParticleEmitter
	local at = Instance.new("Attachment")
	at.Position = Vector3.new(0, -part.Size.Y / 2, 0)
	at.Parent = part
	local e = emitter(at, "Drip")
	e.Texture = SMOKE
	e.Color = ColorSequence.new(Color3.fromRGB(104, 70, 30))
	e.LightInfluence = 1
	e.Size = NumberSequence.new(0.22, 0.12)
	e.Squash = NumberSequence.new(1.4)
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Transparency = NumberSequence.new(0.1, 0.5)
	e.Lifetime = NumberRange.new(0.7, 1.1)
	e.Speed = NumberRange.new(0.1, 0.5)
	e.EmissionDirection = Enum.NormalId.Bottom
	e.Acceleration = Vector3.new(0, -22, 0)
	e.Rate = 0.8
	table.insert(made, at)
	return e
end

local function makeSpores(): ParticleEmitter
	local holder = Instance.new("Part")
	holder.Name = "RedrootSpores"
	holder.Anchored = true
	holder.CanCollide, holder.CanQuery, holder.CanTouch = false, false, false
	holder.Transparency = 1
	holder.Size = Vector3.new(50, 10, 50)
	holder.Parent = workspace
	local e = emitter(holder, "Spores")
	e.Texture = SPARK
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Color = ColorSequence.new(Color3.fromRGB(214, 150, 104))
	e.LightEmission = 0.6
	e.Size = NumberSequence.new(0.14)
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.3, 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(5, 8)
	e.Speed = NumberRange.new(0.2, 0.7)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Acceleration = Vector3.new(0.05, 0.12, 0)
	table.insert(made, holder)
	sporeHolder = holder
	return e
end

local function stop()
	if not running then
		return
	end
	running = false
	for part, at in beats do
		put(part, at)
	end
	for part, sac in sacs do
		put(part, sac.rest)
		sac.angle, sac.open = 0, false
	end
	for _, it in made do
		it:Destroy()
	end
	table.clear(made)
	table.clear(dripping)
	glow, spores, sporeHolder = nil, nil, nil
end

local function infected(at: Vector3): boolean
	for _, zone in CollectionService:GetTagged("InfectedZone") do
		if zone:IsA("BasePart") then
			local p = zone.CFrame:PointToObjectSpace(at)
			local half = zone.Size / 2
			if math.abs(p.X) <= half.X + 10 and math.abs(p.Z) <= half.Z + 10 and math.abs(p.Y) <= half.Y + 20 then
				return true
			end
		end
	end
	return false
end

local function near(eye: Vector3): boolean
	for _, at in beats do
		if (at.cframe.Position - eye).Magnitude < Life.REACH then
			return true
		end
	end
	for _, sac in sacs do
		if (sac.rest.cframe.Position - eye).Magnitude < Life.REACH then
			return true
		end
	end
	return false
end

-- distance from a point to the nearest character
local function nearest(at: Vector3): number
	local best = math.huge
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") then
			best = math.min(best, (root.Position - at).Magnitude)
		end
	end
	return best
end

-- twice a second: which sacs drip and whether spores drift here
local function choose(eye: Vector3)
	local level = GraphicsMode.level
	local list: { { part: BasePart, far: number } } = {}
	for part, sac in sacs do
		local far = (sac.rest.cframe.Position - eye).Magnitude
		-- only what hangs or sits clear of the ground has anything to drip from
		if far < 60 and not part:GetAttribute("Tears") and sac.rest.cframe.Position.Y - sac.rest.size.Y / 2 > 1 then
			table.insert(list, { part = part, far = far })
		end
	end
	table.sort(list, function(a, b)
		return a.far < b.far
	end)
	local keep: { [BasePart]: boolean } = {}
	for i = 1, math.min(#list, Life.DRIPS[level] or 0) do
		local part = list[i].part
		keep[part] = true
		if not dripping[part] then
			dripping[part] = drip(part)
		end
	end
	for part, e in dripping do
		if not keep[part] then
			e.Rate = 0
		else
			e.Rate = 0.8
		end
	end
	local here = infected(eye)
	if here and not spores then
		spores = makeSpores()
	end
	if spores then
		spores.Rate = if here then Life.SPORES[level] or 0 else 0
		if sporeHolder then
			sporeHolder.CFrame = CFrame.new(eye)
		end
	end
end

local function heartLight(): PointLight?
	if glow and glow.Parent then
		return glow
	end
	local best: BasePart? = nil
	for part in beats do
		if string.find(part.Name, "beat1") then
			best = part
			break
		end
	end
	if not best then
		return nil
	end
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 72, 52)
	light.Range = 26
	light.Shadows = false
	light.Parent = best
	table.insert(made, light)
	glow = light
	return light
end

local clock, since = 0, 1

RunService.Heartbeat:Connect(function(dt: number)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	clock += dt
	since += dt
	if since >= 0.5 then
		since = 0
		if Life.enabled(GraphicsMode.level) and near(eye) then
			running = true
			choose(eye)
		else
			stop()
		end
	end
	if not running then
		return
	end

	local swell = Life.swell(clock)
	for part, at in beats do
		local pivot = pivots[part]
		if pivot and (at.cframe.Position - eye).Magnitude < Life.REACH then
			part.Size = at.size * swell
			part.CFrame = at.cframe + (at.cframe.Position - pivot) * (swell - 1)
		end
	end
	local light = heartLight()
	if light then
		light.Brightness = 0.5 + 1.3 * Life.beat(clock)
	end

	for part, sac in sacs do
		local at = sac.rest.cframe
		if (at.Position - eye).Magnitude >= Life.REACH then
			continue
		end
		local hinge = part:GetAttribute("Hinge")
		local axis = part:GetAttribute("Axis")
		local degrees = part:GetAttribute("Opens")
		local pivot = if typeof(hinge) == "Vector3" then hinge else at.Position
		local far = nearest(pivot)
		local shudder = if far < Life.TWITCH_AT then Life.twitch(clock, sac.seed) else 0
		sac.open = Life.wantsOpen(far, sac.open)
		if part:GetAttribute("Tears") then
			-- the web over the mouth lets go as the flaps come apart
			sac.angle = Life.step(sac.angle, sac.open, 44, dt)
			part.Transparency = if sac.angle > 44 * Life.TEAR_AT then 1 else sac.rest.clear
		elseif typeof(hinge) == "Vector3" and typeof(axis) == "Vector3" and type(degrees) == "number" then
			sac.angle = Life.step(sac.angle, sac.open, degrees, dt)
			part.CFrame = CFrame.new(pivot)
				* CFrame.fromAxisAngle(axis.Unit, math.rad(sac.angle + shudder))
				* CFrame.new(-pivot)
				* at
		else
			-- a closed sac only quivers: something turns over inside it
			part.Size = sac.rest.size * (1 + math.abs(shudder) * 0.015)
		end
	end
end)
