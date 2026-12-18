--!strict
-- water and waterfalls for the dockside look sample; apply after the pieces are under root
local FALL_TEXTURE = "rbxassetid://137011369076839"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"

local CELL = 8
local FLOOR = -16
-- must match the FallLedge placement in art/parts/water.py
local TIER_MIN, TIER_AT, TIER_OUT = 30, 0.45, 3

local VibeWater = {}

type Shore = { x: number, z: number, r: number }

local function holder(parent: Instance, name: string, at: Vector3, size: Vector3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Transparency = 1
	part.Size = size
	part.CFrame = CFrame.new(at)
	part.Parent = parent
	return part
end

local function attach(part: Part, cf: CFrame): Attachment
	local a = Instance.new("Attachment")
	a.Parent = part
	a.WorldCFrame = cf
	return a
end

local function fade(head: number, body: number, tail: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, head),
		NumberSequenceKeypoint.new(0.12, body),
		NumberSequenceKeypoint.new(0.85, body),
		NumberSequenceKeypoint.new(1, tail),
	})
end

-- positive TextureSpeed scrolls from Attachment0 (top) to Attachment1
local function sheet(part: Part, top: Vector3, foot: Vector3, w0: number, w1: number, color: Color3, alpha: number, speed: number, length: number, z: number)
	local out = Vector3.new(0, 0, -1)
	local down = Vector3.new(0, -1, 0)
	local beam = Instance.new("Beam")
	beam.Attachment0 = attach(part, CFrame.fromMatrix(top, out, Vector3.yAxis))
	beam.Attachment1 = attach(part, CFrame.fromMatrix(foot, down, out))
	beam.CurveSize0 = math.max((top.Z - foot.Z) * 1.1, 2)
	beam.CurveSize1 = (top.Y - foot.Y) * 0.55
	beam.Segments = 12
	beam.FaceCamera = true
	beam.Texture = FALL_TEXTURE
	beam.TextureMode = Enum.TextureMode.Static
	beam.TextureLength = length
	beam.TextureSpeed = speed
	beam.Width0, beam.Width1 = w0, w1
	beam.Color = ColorSequence.new(color)
	beam.Transparency = fade(math.min(alpha + 0.2, 1), alpha, math.min(alpha + 0.35, 1))
	beam.LightInfluence = 0.55
	beam.LightEmission = 0.2
	beam.Brightness = 1.35
	beam.ZOffset = z
	beam.Parent = part
end

local function emitter(parent: Instance, texture: string, rate: number, life: NumberRange, size: NumberSequence, alpha: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = texture
	e.Rate = rate
	e.Lifetime = life
	e.Size = size
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, alpha),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Color = ColorSequence.new(Color3.fromRGB(232, 248, 252))
	e.LightInfluence = 0.7
	e.Parent = parent
	return e
end

local function splash(parent: Instance, at: Vector3, width: number, scale: number)
	local base = holder(parent, "Splash", at, Vector3.new(width, 0.4, 2 * scale))

	local drops = emitter(base, SMOKE, 14, NumberRange.new(0.5, 1), NumberSequence.new(0.5 * scale, 1.4 * scale), 0.25)
	drops.Speed = NumberRange.new(6 * scale, 13 * scale)
	drops.SpreadAngle = Vector2.new(35, 35)
	drops.Acceleration = Vector3.new(0, -34, 0)
	drops.LightEmission = 0.3

	local foam = emitter(base, SMOKE, 4, NumberRange.new(2, 3), NumberSequence.new(width * 0.25, width * 0.6), 0.45)
	foam.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	foam.Speed = NumberRange.new(0.05, 0.1)
	foam.Rotation = NumberRange.new(0, 360)

	local mist = emitter(base, SMOKE, 3, NumberRange.new(3, 4.5), NumberSequence.new(width * 0.5, width * 1.3), 0.8)
	mist.Speed = NumberRange.new(1, 4)
	mist.SpreadAngle = Vector2.new(65, 65)
	mist.RotSpeed = NumberRange.new(-12, 12)
	mist.Rotation = NumberRange.new(0, 360)
end

local function stage(part: Part, top: Vector3, foot: Vector3, width: number, scale: number, seed: number)
	local r = Random.new(seed)
	sheet(part, top, foot, width * 0.92, width * 1.3, Color3.fromRGB(96, 196, 218), 0.15, 0.45, 26 * scale, 0)
	sheet(part, top + Vector3.new(0, 0, -0.3), foot + Vector3.new(0, 0, -0.8), width * 0.68, width * 1.0, Color3.fromRGB(186, 232, 244), 0.1, 0.8, 17 * scale, 0.4)
	for i = 1, 3 do
		local x = width * ((i - 2) * 0.3 + r:NextNumber(-0.08, 0.08))
		local thin = width * r:NextNumber(0.1, 0.2)
		sheet(part, top + Vector3.new(x, 0.1, -0.5), foot + Vector3.new(x * 1.25, 0, -1.4), thin, thin * 2.2, Color3.new(1, 1, 1), 0.05,
			r:NextNumber(1.1, 1.6), r:NextNumber(8, 14) * scale, 0.8 + i * 0.1)
	end
	local roll = Instance.new("Beam")
	roll.Attachment0 = attach(part, CFrame.new(top + Vector3.new(-width * 0.48, 0, -0.6)))
	roll.Attachment1 = attach(part, CFrame.new(top + Vector3.new(width * 0.48, 0, -0.6)))
	roll.Texture = SMOKE
	roll.TextureMode = Enum.TextureMode.Static
	roll.TextureLength = 4 * scale
	roll.TextureSpeed = 0.3
	roll.Width0, roll.Width1 = 1.6 * scale, 1.6 * scale
	roll.Color = ColorSequence.new(Color3.new(1, 1, 1))
	roll.Transparency = fade(0.8, 0.2, 0.8)
	roll.FaceCamera = true
	roll.LightInfluence = 0.6
	roll.ZOffset = 1.2
	roll.Parent = part
end

local function waterfalls(parent: Instance, origin: Vector3, s: number, falls: { { number } })
	for i, fall in falls do
		local x, height, z, width = fall[1] * s, fall[2] * s, fall[3] * s, fall[4] * s
		local part = holder(parent, "Fall" .. i, origin + Vector3.new(x, height / 2, z), Vector3.one)
		local top = origin + Vector3.new(x, height + 0.1 * s, z + 2 * s)
		local foot = origin + Vector3.new(x, -0.5, z - 3.5 * s)
		if fall[2] >= TIER_MIN then
			local y = height * TIER_AT
			local ledge = origin + Vector3.new(x, y, z - (TIER_OUT - 0.5) * s)
			stage(part, top, ledge, width, s, i * 10)
			stage(part, ledge + Vector3.new(0, 0, -s), foot + Vector3.new(0, 0, -1.5 * s), width * 1.15, s, i * 10 + 1)
			local burst = holder(parent, "LedgeSpray", ledge + Vector3.new(0, s, -s), Vector3.new(width, 1, 2))
			local spray = emitter(burst, SMOKE, 5, NumberRange.new(1, 1.8), NumberSequence.new(width * 0.25, width * 0.7), 0.6)
			spray.Speed = NumberRange.new(2, 5)
			spray.SpreadAngle = Vector2.new(55, 55)
			spray.Acceleration = Vector3.new(0, -6, 0)
		else
			stage(part, top, foot, width, s, i * 10)
		end
		splash(parent, Vector3.new(foot.X, origin.Y + 0.3, foot.Z), width * 1.1, s)
	end
end

local function shores(root: Instance, waterline: number): { Shore }
	local found: { Shore } = {}
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") and (d.Name == "Rock" or d.Name == "Stone") then
			local half = d.Size.Y / 2
			if d.Position.Y - half < waterline and d.Position.Y + half > waterline - 2 then
				table.insert(found, { x = d.Position.X, z = d.Position.Z, r = math.min(d.Size.X, d.Size.Z) / 2 })
			end
		end
	end
	return found
end

local function clearance(list: { Shore }, x: number, z: number): number
	local best = math.huge
	for _, shore in list do
		local dx, dz = x - shore.x, z - shore.z
		best = math.min(best, math.sqrt(dx * dx + dz * dz) - shore.r)
	end
	return best
end

local function lakebed(origin: Vector3, s: number, list: { Shore })
	local terrain = workspace.Terrain
	local centre = origin + Vector3.new(0, 0, 180 * s)
	terrain:FillBlock(CFrame.new(centre + Vector3.new(0, FLOOR - 4, 0)), Vector3.new(1000, 8, 1200), Enum.Material.Sand)
	terrain:FillBlock(CFrame.new(centre + Vector3.new(0, FLOOR / 2, 0)), Vector3.new(1000, -FLOOR, 1200), Enum.Material.Water)

	for x = -96 * s, 80 * s, CELL do
		for z = -70 * s, 170 * s, CELL do
			local wx, wz = origin.X + x, origin.Z + z
			local away = math.clamp(clearance(list, wx, wz) / 24, 0, 1)
			local ripple = math.noise(x / 19, z / 23, 0.5)
			local patch = math.noise(x / 11, z / 13, 7.3)
			local depth = math.clamp(2.5 + away * 10 + ripple * 5 + patch * 1.5, 1.5, -FLOOR - 1)
			local material = if depth < 5
				then (if patch > 0.2 then Enum.Material.Cobblestone else Enum.Material.Sand)
				elseif depth < 8.5 then (if patch > 0.05 then Enum.Material.Limestone else Enum.Material.Sand)
				elseif depth < 11.5 then Enum.Material.Slate
				else Enum.Material.Basalt
			local thick = -FLOOR - depth
			terrain:FillBlock(CFrame.new(wx, origin.Y + FLOOR + thick / 2, wz), Vector3.new(CELL, thick, CELL), material)
		end
	end
end

-- terrain water does not mirror point lights, so low lanterns get a painted streak
local function reflections(parent: Instance, root: Instance, origin: Vector3, s: number, list: { Shore })
	local lamps: { Vector3 } = {}
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") and d.Name == "Lamp" then
			local p = d.Position
			if p.Y - origin.Y < 16 * s and clearance(list, p.X, p.Z - 4) > 0 then
				table.insert(lamps, p)
			end
		end
	end
	table.sort(lamps, function(a: Vector3, b: Vector3)
		return a.Y < b.Y
	end)
	for i = 1, math.min(#lamps, 28) do
		local p = lamps[i]
		local height = math.max(p.Y - origin.Y, 2)
		local near = Vector3.new(p.X, origin.Y + 0.15, p.Z - 1)
		local far = near + Vector3.new(0, 0, -math.clamp(height * 0.7, 4, 12))
		local part = holder(parent, "Glint", near, Vector3.one)
		local beam = Instance.new("Beam")
		beam.Attachment0 = attach(part, CFrame.new(near))
		beam.Attachment1 = attach(part, CFrame.new(far))
		beam.Texture = FALL_TEXTURE
		beam.TextureMode = Enum.TextureMode.Static
		beam.TextureLength = 5
		beam.TextureSpeed = 0.15
		beam.Width0, beam.Width1 = 1.8, 0.7
		beam.Color = ColorSequence.new(Color3.fromRGB(255, 168, 70))
		beam.Transparency = fade(0.55, 0.45, 1)
		beam.LightEmission = 1
		beam.LightInfluence = 0
		beam.Brightness = 2
		beam.FaceCamera = true
		beam.Parent = part
	end
end

local function sparkles(parent: Instance, origin: Vector3, s: number)
	for _, spot in { { -2, -26 }, { -8, -4 }, { -2, 14 }, { 0, 36 }, { -4, 74 }, { 4, 110 } } do
		local part = holder(parent, "Sparkle", origin + Vector3.new(spot[1] * s, 0.3, spot[2] * s), Vector3.new(20 * s, 0.1, 20 * s))
		local e = emitter(part, SPARKLE, 7, NumberRange.new(0.5, 1.2), NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.5, 0.7),
			NumberSequenceKeypoint.new(1, 0),
		}), 0.15)
		e.Speed = NumberRange.new(0)
		e.Color = ColorSequence.new(Color3.fromRGB(196, 255, 248))
		e.LightEmission = 1
		e.LightInfluence = 0.2
	end
end

function VibeWater.apply(root: Instance, origin: Vector3, scale: number, falls: { { number } }, onLake: boolean?)
	local old = root:FindFirstChild("Water")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Water"

	local list = shores(root, origin.Y)
	if not onLake then
		lakebed(origin, scale, list)
	end
	waterfalls(folder, origin, scale, falls)
	reflections(folder, root, origin, scale, list)
	sparkles(folder, origin, scale)
	folder.Parent = root
end

return VibeWater
