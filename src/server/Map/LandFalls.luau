--!strict
-- Waterfalls for the homelands that follow the real terrain: the fall line is walked down the slope, the ribbon is
-- split wherever the face bulges so it never cuts into rock, the rock under it is painted wet, and it lands in a
-- carved plunge pool. Run from Studio: require(LandFalls).build("Moon") (or "Elder", "Forge", or nil for all).
local LandFalls = {}

local FALL_TEXTURE = "rbxassetid://137011369076839"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
-- Pro Sound Effects waterfall loops from the Creator Store (free, Roblox licensed)
local HEAVY = "rbxassetid://9120551672"
local STEADY = "rbxassetid://9120552550"

local terrain = workspace.Terrain
local STEP = 4

LandFalls.SLOT = { moonWet = 48, moonPebble = 49, moonSand = 50, elderWet = 51 }

type Look = {
	deep: Color3,
	light: Color3,
	foam: Color3,
	emission: number,
	wet: number,
	bed: number,
	glow: Color3?,
	lava: boolean?,
}

local LOOK: { [string]: Look } = {
	Moon = {
		deep = Color3.fromRGB(92, 170, 214),
		light = Color3.fromRGB(176, 224, 246),
		foam = Color3.fromRGB(226, 242, 255),
		emission = 0.2,
		wet = 48,
		bed = 49,
		glow = Color3.fromRGB(96, 226, 236),
	},
	Elder = {
		deep = Color3.fromRGB(96, 192, 210),
		light = Color3.fromRGB(190, 236, 238),
		foam = Color3.fromRGB(240, 250, 246),
		emission = 0.08,
		wet = 51,
		bed = 35,
	},
	Forge = {
		deep = Color3.fromRGB(255, 92, 20),
		light = Color3.fromRGB(255, 178, 64),
		foam = Color3.fromRGB(255, 226, 150),
		emission = 1,
		wet = 13,
		bed = 15,
		lava = true,
	},
}

export type Site = {
	name: string,
	home: string,
	x: number,
	z: number,
	dir: Vector2,
	width: number,
	pool: number,
	maxLen: number?,
	source: number?,
}

-- crest x/z, compass direction down the face, ribbon width at the lip, plunge pool radius
LandFalls.SITES = {
	{ name = "MoonVeil", home = "Moon", x = 3500, z = 4250, dir = Vector2.new(-1, 0), width = 26, pool = 18 },
	{
		name = "MoonShelf",
		home = "Moon",
		x = 3545,
		z = 4100,
		dir = Vector2.new(-1, 0),
		width = 16,
		pool = 14,
		maxLen = 190,
	},
	{ name = "MoonTwin", home = "Moon", x = 3495, z = 4550, dir = Vector2.new(-1, 0), width = 18, pool = 16 },
	{
		name = "ElderGlen",
		home = "Elder",
		x = -6120,
		z = 38,
		dir = Vector2.new(-1, 0),
		width = 12,
		pool = 12,
		source = 9,
	},
	{
		name = "ElderRill",
		home = "Elder",
		x = -5944,
		z = 230,
		dir = Vector2.new(0, 1),
		width = 10,
		pool = 11,
		source = 8,
	},
	{
		name = "ElderSeaA",
		home = "Elder",
		x = -5864,
		z = -1190,
		dir = Vector2.new(0, -1),
		width = 14,
		pool = 0,
		source = 10,
	},
	{
		name = "ElderSeaB",
		home = "Elder",
		x = -5224,
		z = -1260,
		dir = Vector2.new(0, -1),
		width = 12,
		pool = 0,
		source = 9,
	},
	{
		name = "ElderSeaC",
		home = "Elder",
		x = -6232,
		z = -1100,
		dir = Vector2.new(0, -1),
		width = 10,
		pool = 0,
		source = 8,
	},
} :: { Site }

local function rayParams(water: boolean): RaycastParams
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Include
	rp.FilterDescendantsInstances = { terrain }
	rp.IgnoreWater = not water
	return rp
end
local SOLID = rayParams(false)
local WET = rayParams(true)
local rockParams = OverlapParams.new()
rockParams.FilterType = Enum.RaycastFilterType.Exclude
rockParams.FilterDescendantsInstances = { terrain }

local function waterAt(x: number, z: number): number?
	local hit = workspace:Raycast(Vector3.new(x, 1500, z), Vector3.new(0, -1700, 0), WET)
	if hit and hit.Material == Enum.Material.Water then
		return hit.Position.Y
	end
	return nil
end

local function surface(x: number, z: number): (number, Vector3)
	local hit = workspace:Raycast(Vector3.new(x, 1500, z), Vector3.new(0, -1700, 0), SOLID)
	if hit then
		return hit.Position.Y, hit.Normal
	end
	return -100, Vector3.yAxis
end

local function slots()
	terrain:SetMaterialSlot(LandFalls.SLOT.moonWet, Enum.Material.Slate, "", Color3.fromRGB(58, 64, 84))
	terrain:SetMaterialSlot(
		LandFalls.SLOT.moonPebble,
		Enum.Material.Cobblestone,
		"FA_cobble",
		Color3.fromRGB(96, 100, 118)
	)
	terrain:SetMaterialSlot(LandFalls.SLOT.moonSand, Enum.Material.Sand, "", Color3.fromRGB(132, 128, 140))
	terrain:SetMaterialSlot(LandFalls.SLOT.elderWet, Enum.Material.Slate, "", Color3.fromRGB(66, 76, 58))
end
LandFalls.slots = slots

type Point = { at: Vector3, normal: Vector3 }

-- walk downhill from the crest, letting the line swing up to 25 degrees into gullies, until the ground levels out
local function walk(site: Site): ({ Point }, boolean)
	local pts: { Point } = {}
	local x, z = site.x, site.z
	local dir = site.dir.Unit
	local y, n = surface(x, z)
	table.insert(pts, { at = Vector3.new(x, y, z), normal = n })
	local travelled, flat = 0, 0
	local maxLen = site.maxLen or 400
	while travelled < maxLen do
		local best, by, bn, bd = nil :: Vector2?, math.huge, Vector3.yAxis, dir
		for _, a in { -0.44, -0.22, 0, 0.22, 0.44 } do
			local c, s = math.cos(a), math.sin(a)
			local d = Vector2.new(dir.X * c - dir.Y * s, dir.X * s + dir.Y * c)
			local nx, nz = x + d.X * 6, z + d.Y * 6
			local ny, nn = surface(nx, nz)
			-- prefer straight on when it is nearly as low, so the line does not zigzag
			local score = ny + math.abs(a) * 3
			if score < by then
				best, by, bn, bd = Vector2.new(nx, nz), score, nn, d
			end
		end
		assert(best, "no step found")
		local ny = surface(best.X, best.Y)
		local drop = y - ny
		x, z, y = best.X, best.Y, ny
		dir = (dir * 3 + bd).Unit
		travelled += 6
		local sea = waterAt(x, z)
		if sea and sea > y then
			-- water leaving a sea cliff arcs out from the face before it lands
			local out = math.min((pts[1].at.Y - sea) * 0.12, 22)
			table.insert(pts, { at = Vector3.new(x + dir.X * out, sea, z + dir.Y * out), normal = Vector3.yAxis })
			return pts, true
		end
		table.insert(pts, { at = Vector3.new(x, y, z), normal = bn })
		if drop < 1.2 then
			flat += 1
			if flat >= 5 and pts[1].at.Y - y > 25 then
				break
			end
		else
			flat = 0
		end
	end
	-- trim the flat run-out so the foot is where the slope ends
	while #pts > 2 and pts[#pts - 1].at.Y - pts[#pts].at.Y < 1.2 do
		table.remove(pts)
	end
	return pts, false
end

-- greedy split: a stage keeps growing while no surface point between its ends rises above the chord
local function stages(pts: { Point }, lift: number): { { number } }
	local out = {}
	local i = 1
	while i < #pts do
		local j = i + 1
		while j < #pts do
			local a, b = pts[i].at, pts[j + 1].at
			local ok = true
			for k = i + 1, j do
				local p = pts[k].at
				local t = (p - a):Dot(b - a) / (b - a):Dot(b - a)
				local onChord = a:Lerp(b, t)
				if p.Y > onChord.Y + lift * 0.8 then
					ok = false
					break
				end
			end
			if not ok or a.Y - b.Y > 70 then
				break
			end
			j += 1
		end
		table.insert(out, { i, j })
		i = j
	end
	return out
end

local function holder(parent: Instance, name: string, at: Vector3, size: Vector3?): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Transparency = 1
	part.Size = size or Vector3.one
	part.CFrame = CFrame.new(at)
	part.Parent = parent
	return part
end

local function attach(part: BasePart, at: Vector3): Attachment
	local a = Instance.new("Attachment")
	a.Parent = part
	a.WorldPosition = at
	return a
end

local function fade(head: number, body: number, tail: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, head),
		NumberSequenceKeypoint.new(0.1, body),
		NumberSequenceKeypoint.new(0.9, body),
		NumberSequenceKeypoint.new(1, tail),
	})
end

local function ribbon(
	part: BasePart,
	a: Vector3,
	b: Vector3,
	w0: number,
	w1: number,
	color: Color3,
	alpha: number,
	speed: number,
	length: number,
	z: number,
	look: Look,
	head: boolean,
	tail: boolean
)
	local beam = Instance.new("Beam")
	beam.Attachment0 = attach(part, a)
	beam.Attachment1 = attach(part, b)
	beam.Segments = 10
	beam.FaceCamera = true
	beam.Texture = FALL_TEXTURE
	beam.TextureMode = Enum.TextureMode.Static
	beam.TextureLength = length
	beam.TextureSpeed = speed
	beam.Width0, beam.Width1 = w0, w1
	beam.Color = ColorSequence.new(color)
	-- only the lip and the foot fade, so stages butt together without a visible band
	beam.Transparency =
		fade(if head then math.min(alpha + 0.25, 1) else alpha, alpha, if tail then math.min(alpha + 0.2, 1) else alpha)
	-- water takes the scene's light (dark at night) so a fall reads as water, not a glowing sheet
	beam.LightInfluence = if look.lava then 0 else 0.8
	beam.LightEmission = look.emission
	beam.Brightness = if look.lava then 3 else 1.15
	beam.ZOffset = z
	beam.Parent = part
end

local function emitter(
	parent: Instance,
	texture: string,
	rate: number,
	life: NumberRange,
	size: NumberSequence,
	alpha: number,
	color: Color3
): ParticleEmitter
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
	e.Color = ColorSequence.new(color)
	e.LightInfluence = 0.6
	e:SetAttribute("CullReach", 420)
	e.Parent = parent
	return e
end

-- the ribbon floats a little off the rock along the face normal, widening and thinning as it falls
local function dress(parent: Instance, site: Site, pts: { Point }, look: Look): Vector3
	local lift = 2.5
	local part = holder(parent, site.name, pts[1].at)
	local top, foot = pts[1].at.Y, pts[#pts].at.Y
	local rng = Random.new(#site.name * 977 + site.x)
	-- outward is the local downhill heading; every point starts a little off the rock and is pushed further out
	-- until no part of the ribbon's width runs inside terrain
	local outward: { Vector3 } = {}
	local push: { number } = {}
	for k = 1, #pts do
		local a, b = pts[math.max(k - 1, 1)].at, pts[math.min(k + 1, #pts)].at
		local h = Vector3.new(b.X - a.X, 0, b.Z - a.Z)
		outward[k] = if h.Magnitude > 0.1 then h.Unit else Vector3.new(site.dir.X, 0, site.dir.Y).Unit
		push[k] = lift
	end
	local function off(k: number): Vector3
		return pts[k].at + Vector3.new(0, 1, 0) + outward[k] * push[k]
	end
	local function width(k: number): number
		local t = (top - pts[k].at.Y) / math.max(top - foot, 1)
		return site.width * (1 + t * 0.7)
	end
	local list = stages(pts, lift)
	local function solid(p: Vector3): boolean
		local c = Vector3.new(math.floor(p.X / STEP), math.floor(p.Y / STEP), math.floor(p.Z / STEP)) * STEP
		local _, occ = terrain:ReadVoxels(Region3.new(c, c + Vector3.one * STEP), STEP)
		if occ[1][1][1] > 0.5 then
			return true
		end
		-- cliff rock pieces count as rock too, so the ribbon passes in front of them, never behind
		for _, rock in workspace:GetPartBoundsInBox(CFrame.new(p), Vector3.new(2, 2, 2), rockParams) do
			if rock.CanCollide and string.find(rock.Name, "Rock") then
				return true
			end
		end
		return false
	end
	for _ = 1, 3 do
		for _, s in list do
			local i, j = s[1], s[2]
			for _ = 1, 12 do
				local a, b = off(i), off(j)
				local across = (b - a):Cross(Vector3.yAxis)
				across = if across.Magnitude > 0.01 then across.Unit else Vector3.new(-outward[i].Z, 0, outward[i].X)
				local hit = false
				for t = 0.1, 0.9, 0.2 do
					local c = a:Lerp(b, t)
					local w = site.width * 0.45
					if solid(c) or solid(c + across * w) or solid(c - across * w) then
						hit = true
						break
					end
				end
				if not hit then
					break
				end
				push[i] += 2
				push[j] += 2
			end
		end
	end
	for _, s in list do
		local i, j = s[1], s[2]
		local a, b = off(i), off(j)
		local head, tail = i == 1, j == #pts
		local across = Vector3.new(-site.dir.Unit.Y, 0, site.dir.Unit.X)
		local wa, wb = width(i), width(j)
		local len = (a - b).Magnitude
		ribbon(part, a, b, wa, wb, look.deep, 0.18, 0.55, 30, 0, look, head, tail)
		ribbon(part, a, b, wa * 0.72, wb * 0.78, look.light, 0.12, 0.95, 19, 0.4, look, head, tail)
		for strand = 1, 5 do
			local side = (strand - 3) * 0.2 + rng:NextNumber(-0.06, 0.06)
			local thin = site.width * rng:NextNumber(0.1, 0.18)
			ribbon(
				part,
				a + across * wa * side,
				b + across * wb * side * 1.1,
				thin,
				thin * 2,
				look.foam,
				0.08,
				rng:NextNumber(1.2, 1.7),
				rng:NextNumber(9, 15),
				0.8 + strand * 0.1,
				look,
				true,
				true
			)
		end
		-- spray where the water strikes a ledge between stages
		if j < #pts and len > 20 then
			local burst = holder(parent, "LedgeSpray", b, Vector3.new(wb, 1, 2))
			local spray = emitter(
				burst,
				SMOKE,
				4,
				NumberRange.new(1.2, 2),
				NumberSequence.new(wb * 0.3, wb * 0.8),
				0.65,
				look.foam
			)
			spray.Speed = NumberRange.new(2, 5)
			spray.SpreadAngle = Vector2.new(60, 60)
			spray.Acceleration = Vector3.new(0, -4, 0)
		end
	end
	-- lip: a rolling white crest where the water leaves the top
	local lip = off(1)
	local dir3 = (off(math.min(3, #pts)) - lip)
	local across = dir3:Cross(Vector3.yAxis)
	across = if across.Magnitude > 0.01 then across.Unit else Vector3.xAxis
	local roll = Instance.new("Beam")
	roll.Attachment0 = attach(part, lip - across * site.width * 0.5)
	roll.Attachment1 = attach(part, lip + across * site.width * 0.5)
	roll.Texture = SMOKE
	roll.TextureLength = 5
	roll.TextureSpeed = 0.3
	roll.Width0, roll.Width1 = 2.4, 2.4
	roll.Color = ColorSequence.new(look.foam)
	roll.Transparency = fade(0.85, 0.3, 0.85)
	roll.FaceCamera = true
	roll.LightEmission = look.emission
	roll.LightInfluence = if look.lava then 0 else 0.8
	roll.ZOffset = 1.3
	roll.Parent = part
	return off(#pts)
end

local function splash(parent: Instance, at: Vector3, width: number, look: Look)
	local base = holder(parent, "Splash", at, Vector3.new(width, 0.4, width * 0.4))
	-- roar of the water: one looping player wired to a 3D emitter at the plunge (listener is the camera)
	local sound = Instance.new("AudioPlayer")
	sound.Asset = if width > 30 then HEAVY else STEADY
	sound.Looping = true
	sound.AutoPlay = true
	sound.Volume = if width > 30 then 0.9 else 0.7
	sound.Parent = base
	local ear = Instance.new("AudioEmitter")
	ear:SetDistanceAttenuation({ [0] = 1, [40] = 0.7, [140] = 0.25, [320] = 0 })
	ear.Parent = base
	local wire = Instance.new("Wire")
	wire.SourceInstance = sound
	wire.TargetInstance = ear
	wire.Parent = base
	local drops = emitter(base, SMOKE, 16, NumberRange.new(0.5, 1.1), NumberSequence.new(0.8, 2.4), 0.25, look.foam)
	drops.Speed = NumberRange.new(8, 16)
	drops.SpreadAngle = Vector2.new(40, 40)
	drops.Acceleration = Vector3.new(0, -34, 0)
	drops.LightEmission = look.emission
	local foam = emitter(
		base,
		SMOKE,
		5,
		NumberRange.new(2.5, 3.5),
		NumberSequence.new(width * 0.3, width * 0.7),
		0.45,
		look.foam
	)
	foam.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	foam.Speed = NumberRange.new(0.05, 0.1)
	foam.Rotation = NumberRange.new(0, 360)
	local mist =
		emitter(base, SMOKE, 4, NumberRange.new(4, 6), NumberSequence.new(width * 0.6, width * 1.6), 0.78, look.foam)
	mist.Speed = NumberRange.new(2, 5)
	mist.SpreadAngle = Vector2.new(70, 70)
	mist.RotSpeed = NumberRange.new(-10, 10)
	mist.Rotation = NumberRange.new(0, 360)
	mist.Acceleration = Vector3.new(0, 1.5, 0)
	if look.glow then
		local sparks = emitter(base, SPARKLE, 3, NumberRange.new(2, 3.5), NumberSequence.new(0.3, 0.6), 0.2, look.glow)
		sparks.Speed = NumberRange.new(0.5, 2)
		sparks.SpreadAngle = Vector2.new(80, 80)
		sparks.LightEmission = 1
		local light = Instance.new("PointLight")
		light.Color = look.glow
		light.Range = math.min(width * 1.6, 28)
		light.Brightness = 0.9
		light.Shadows = false
		light.Parent = base
	end
end

local function region(lo: Vector3, hi: Vector3): Region3
	local a = Vector3.new(math.floor(lo.X / STEP), math.floor(lo.Y / STEP), math.floor(lo.Z / STEP)) * STEP
	local b = Vector3.new(math.ceil(hi.X / STEP), math.ceil(hi.Y / STEP), math.ceil(hi.Z / STEP)) * STEP
	return Region3.new(a, b)
end

-- squared distance from p to the polyline, horizontal and vertical weighted alike
local function nearLine(pts: { Point }, p: Vector3): number
	local best = math.huge
	for k = 1, #pts - 1 do
		local a, b = pts[k].at, pts[k + 1].at
		local ab = b - a
		local t = math.clamp((p - a):Dot(ab) / math.max(ab:Dot(ab), 1e-3), 0, 1)
		local d = (a + ab * t - p).Magnitude
		if d < best then
			best = d
		end
	end
	return best
end

-- paint the wet streak: every solid voxel close to the fall line takes the wet rock slot
local function paintWet(pts: { Point }, site: Site, look: Look)
	local lo, hi = pts[1].at, pts[1].at
	for _, p in pts do
		lo, hi = lo:Min(p.at), hi:Max(p.at)
	end
	local pad = site.width * 1.2 + 6
	local r = region(lo - Vector3.new(pad, 10, pad), hi + Vector3.new(pad, 4, pad))
	local ch = terrain:ReadVoxelChannels(r, STEP, { "SolidOccupancy", "SolidMaterialIndex" }) :: any
	local occ, mat = ch.SolidOccupancy, ch.SolidMaterialIndex
	local corner = r.CFrame.Position - r.Size / 2
	local sx, sy, sz = #occ, #occ[1], #occ[1][1]
	local top, foot = pts[1].at.Y, pts[#pts].at.Y
	for x = 1, sx do
		for z = 1, sz do
			for y = 1, sy do
				if occ[x][y][z] > 0 then
					local p = corner + Vector3.new(x - 0.5, y - 0.5, z - 0.5) * STEP
					local d = nearLine(pts, p)
					local t = (top - p.Y) / math.max(top - foot, 1)
					local reach = site.width * (0.45 + t * 0.45) + 3 + math.noise(p.X / 9, p.Y / 9, p.Z / 9) * 3
					if d < reach then
						mat[x][y][z] = look.wet
					end
				end
			end
		end
	end
	terrain:WriteVoxelChannels(r, STEP, { SolidMaterialIndex = mat })
end

-- plunge pool: a shallow bowl dug at the foot, filled to just under its lowest rim so no water wall shows
local function pool(foot: Vector3, radius: number, look: Look): number
	local rimLow = math.huge
	for a = 0, 23 do
		local ang = a / 24 * math.pi * 2
		local y = surface(foot.X + math.cos(ang) * (radius + 3), foot.Z + math.sin(ang) * (radius + 3))
		rimLow = math.min(rimLow, y)
	end
	local level = math.min(rimLow - 0.8, foot.Y + 1)
	local depth = 5
	local cf = CFrame.new(foot.X, level - depth / 2, foot.Z)
	terrain:FillCylinder(cf + Vector3.new(0, depth / 2 + 6, 0), 12, radius, Enum.Material.Air)
	terrain:FillCylinder(
		cf + Vector3.new(0, -depth / 2 - 2, 0),
		4,
		radius + 2,
		if look.lava then Enum.Material.CrackedLava else Enum.Material.Slate
	)
	local fill = if look.lava then Enum.Material.CrackedLava else Enum.Material.Water
	terrain:FillCylinder(cf, depth, radius, fill)
	-- a second lobe and loose boulders on the rim so the pool is not a perfect disc
	local rng = Random.new(math.floor(foot.X * 7 + foot.Z))
	local lobeAng = rng:NextNumber(0, math.pi * 2)
	local lobe = Vector3.new(math.cos(lobeAng), 0, math.sin(lobeAng)) * radius * 0.45
	terrain:FillCylinder(cf + lobe + Vector3.new(0, depth / 2 + 6, 0), 12, radius * 0.7, Enum.Material.Air)
	terrain:FillCylinder(cf + lobe, depth, radius * 0.7, fill)
	for _ = 1, 7 do
		local a = rng:NextNumber(0, math.pi * 2)
		local rr = radius + rng:NextNumber(-0.5, 2.5)
		terrain:FillBall(
			Vector3.new(foot.X + math.cos(a) * rr, level + rng:NextNumber(-0.5, 1), foot.Z + math.sin(a) * rr),
			rng:NextNumber(2.5, 4.5),
			Enum.Material.Slate
		)
	end
	-- bed and banks in the homeland's pebble slot
	local r = region(
		Vector3.new(foot.X - radius - 10, level - depth - 6, foot.Z - radius - 10),
		Vector3.new(foot.X + radius + 10, level + 10, foot.Z + radius + 10)
	)
	local ch = terrain:ReadVoxelChannels(r, STEP, { "SolidOccupancy", "SolidMaterialIndex" }) :: any
	local occ, mat = ch.SolidOccupancy, ch.SolidMaterialIndex
	local corner = r.CFrame.Position - r.Size / 2
	for x = 1, #occ do
		for z = 1, #occ[1][1] do
			for y = 1, #occ[1] do
				if occ[x][y][z] > 0 then
					local p = corner + Vector3.new(x - 0.5, y - 0.5, z - 0.5) * STEP
					local d = Vector2.new(p.X - foot.X, p.Z - foot.Z).Magnitude
					-- pebble bed inside the bowl, a narrow wet rim above the waterline, nothing wider
					local edge = radius + 2 + math.noise(p.X / 7, p.Z / 7) * 2
					-- the rim boulders are filled as plain slate; they take the homeland's wet rock instead
					local boulder = mat[x][y][z] == 3 and d < radius + 9
					local rim = p.Y > level + 1 and p.Y < level + 8 and d < edge + 1.5
					if p.Y <= level + 1 and d < edge and not boulder then
						mat[x][y][z] = look.bed
					elseif boulder or rim then
						mat[x][y][z] = look.wet
					end
				end
			end
		end
	end
	terrain:WriteVoxelChannels(r, STEP, { SolidMaterialIndex = mat })
	return level
end

-- loose dressing standing where the pool goes is moved aside, never deleted; buildings, streets and posts stop the pool
local BLOCKERS = {
	"Houses",
	"Walls",
	"Stairs",
	"Bridges",
	"Piers",
	"Landmarks",
	"Stalls",
	"Training",
	"TrainerPosts",
	"Canals",
	"Doors",
	"Lamps",
	"Lanterns",
	"Torii",
	"Kyoto",
	"Waterside",
	"Buildings",
}
local function clearPool(foot: Vector3, radius: number, aside: Folder): (boolean, number)
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { terrain, workspace:FindFirstChild("LandFalls") or terrain }
	local parts = workspace:GetPartBoundsInBox(CFrame.new(foot), Vector3.new(radius * 2, 14, radius * 2), op)
	local moved, models = 0, {}
	for _, p in parts do
		local name = p:GetFullName()
		for _, b in BLOCKERS do
			if string.find(name, "%." .. b .. "%.") or string.find(name, "QuestPost") or string.find(name, "NPC") then
				return false, 0
			end
		end
	end
	for _, p in parts do
		local m: Instance = p
		while m.Parent and m.Parent:IsA("Model") do
			m = m.Parent
		end
		if not models[m] then
			models[m] = true
			m:SetAttribute("LandFrom", m:GetFullName())
			m.Parent = aside
			moved += 1
		end
	end
	return true, moved
end

-- trees, vines and shrubs rooted in the ribbon's path would stand in the water, so they are moved aside too
local PLANT = {
	"Pine",
	"Tree",
	"Oak",
	"Willow",
	"Vine",
	"Bush",
	"Shrub",
	"Fern",
	"Reed",
	"Grass",
	"Flower",
	"Moss",
	"Ivy",
	"Leaf",
	"Leaves",
	"Crown",
	"Maple",
	"Birch",
	"Cedar",
	"Bamboo",
	"Sakura",
	"Vines",
	"Hang",
}
local function isPlant(m: Instance): boolean
	for _, w in PLANT do
		if string.find(m.Name, w) then
			return true
		end
	end
	return false
end
local ROOTS = { Moon = { "MoonVibe", "MoonHarbour" }, Elder = { "ElderVibe", "ElderHarbour" }, Forge = { "ForgeVibe" } }
local DRESSING = { "Greenery", "Trees", "Meadow", "Mountain", "Flora", "Rocks", "Tree" }
local function clearCorridor(pts: { Point }, site: Site, aside: Folder): number
	local moved = 0
	local reach = site.width * 0.75 + 4
	for _, rootName in ROOTS[site.home] do
		local root = workspace:FindFirstChild(rootName)
		for _, folderName in DRESSING do
			local f = root and root:FindFirstChild(folderName)
			if f then
				for _, m in f:GetChildren() do
					local pos = if m:IsA("Model")
						then m:GetPivot().Position
						elseif m:IsA("BasePart") then m.Position
						else nil
					local rocky = (folderName == "Rocks" or folderName == "Flora" or folderName == "Meadow")
						and m.Name:find("Rock") ~= nil
					if pos and (isPlant(m) or rocky) then
						for k = 1, #pts do
							local p = pts[k].at
							if
								Vector2.new(pos.X - p.X, pos.Z - p.Z).Magnitude < reach
								and math.abs(pos.Y - p.Y) < 40
							then
								m:SetAttribute("LandFrom", m:GetFullName())
								m.Parent = aside
								moved += 1
								break
							end
						end
					end
				end
			end
		end
	end
	return moved
end

local function folderOf(parent: Instance, name: string): Folder
	local f = parent:FindFirstChild(name)
	if not f then
		f = Instance.new("Folder")
		f.Name = name
		f.Parent = parent
	end
	return f :: Folder
end

local function encode(pts: { Point }): string
	local out = table.create(#pts)
	for i, p in pts do
		out[i] =
			string.format("%.2f,%.2f,%.2f,%.3f,%.3f,%.3f", p.at.X, p.at.Y, p.at.Z, p.normal.X, p.normal.Y, p.normal.Z)
	end
	return table.concat(out, ";")
end

local function decode(text: string): { Point }
	local pts = {}
	for chunk in string.gmatch(text, "[^;]+") do
		local v = string.split(chunk, ",")
		table.insert(pts, {
			at = Vector3.new(tonumber(v[1]) :: number, tonumber(v[2]) :: number, tonumber(v[3]) :: number),
			normal = Vector3.new(tonumber(v[4]) :: number, tonumber(v[5]) :: number, tonumber(v[6]) :: number),
		})
	end
	return pts
end

-- plants whose crowns hang into the ribbon are moved aside after the ribbon exists
local function clearCanopy(f: Instance, aside: Folder): number
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { terrain, f }
	local moved = 0
	for _, b in f:GetDescendants() do
		if b:IsA("Beam") and b.Width0 > 6 and b.Attachment0 and b.Attachment1 then
			local a0, a1 = b.Attachment0.WorldPosition, b.Attachment1.WorldPosition
			for t = 0, 1, 0.1 do
				for _, part in
					workspace:GetPartBoundsInBox(
						CFrame.new(a0:Lerp(a1, t)),
						Vector3.new(b.Width0 * 0.6, 3, b.Width0 * 0.6),
						op
					)
				do
					local m: Instance = part
					while m.Parent and m.Parent:IsA("Model") do
						m = m.Parent
					end
					if
						m ~= workspace
						and m.Parent ~= aside
						and isPlant(m)
						and not string.find(m:GetFullName(), "LandFalls")
					then
						m:SetAttribute("LandFrom", m:GetFullName())
						m.Parent = aside
						moved += 1
					end
				end
			end
		end
	end
	return moved
end

function LandFalls.build(home: string?, only: string?, visualOnly: boolean?): { string }
	slots()
	local root = folderOf(workspace, "LandFalls")
	local old = folderOf(game:GetService("ServerStorage"), "HomelandOld")
	local aside = folderOf(old, "LandFallsDisplacedV1")
	local report = {}
	for _, site in LandFalls.SITES do
		if (home == nil or site.home == home) and (only == nil or site.name == only) then
			local look = LOOK[site.home]
			local holderFolder = folderOf(root, site.home)
			local prev = holderFolder:FindFirstChild(site.name)
			local stored = prev and prev:GetAttribute("Walk")
			local storedLevel = prev and prev:GetAttribute("Level")
			local storedPool = prev and prev:GetAttribute("Pool")
			if prev then
				prev:Destroy()
			end
			local f = Instance.new("Folder")
			f.Name = site.name
			local pts, ok, level, moved
			if visualOnly and typeof(stored) == "string" and typeof(storedLevel) == "number" then
				-- ribbon and spray only, from the walk recorded when the terrain was shaped
				pts, ok, level = decode(stored), storedPool == true, storedLevel
				moved = clearCorridor(pts, site, aside)
			else
				local intoWater
				pts, intoWater = walk(site)
				local foot = pts[#pts].at
				ok, moved = false, 0
				if not intoWater then
					ok, moved = clearPool(foot, site.pool + 2, aside)
				end
				moved += clearCorridor(pts, site, aside)
				paintWet(pts, site, look)
				if site.source then
					local back = Vector3.new(-site.dir.Unit.X, 0, -site.dir.Unit.Y) * site.source * 0.9
					pool(pts[1].at + back, site.source, look)
				end
				level = foot.Y
				if ok then
					level = pool(foot, site.pool, look)
				end
			end
			local foot = pts[#pts].at
			local footAt = dress(f, site, pts, look)
			splash(f, Vector3.new(footAt.X, level + 0.3, footAt.Z), site.width * 1.6, look)
			f:SetAttribute("Walk", encode(pts))
			f:SetAttribute("Level", level)
			f:SetAttribute("Pool", ok)
			f.Parent = holderFolder
			moved += clearCanopy(f, aside)
			table.insert(
				report,
				string.format(
					"%s: %d pts, drop %.0f, foot (%.0f, %.0f, %.0f), pool %s, moved %d",
					site.name,
					#pts,
					pts[1].at.Y - foot.Y,
					foot.X,
					foot.Y,
					foot.Z,
					if ok then "yes" else "blocked",
					moved
				)
			)
			task.wait()
		end
	end
	return report
end

-- record the walk on folders built before walks were stored, so build(..., true) can redress them without
-- touching the terrain again; the pool level comes from the existing splash
function LandFalls.record(): { string }
	local out = {}
	for _, site in LandFalls.SITES do
		local holderFolder = workspace:FindFirstChild("LandFalls") and workspace.LandFalls:FindFirstChild(site.home)
		local f = holderFolder and holderFolder:FindFirstChild(site.name)
		if f and not f:GetAttribute("Walk") then
			local pts, intoWater = walk(site)
			local splashPart = f:FindFirstChild("Splash") :: BasePart?
			f:SetAttribute("Walk", encode(pts))
			f:SetAttribute("Level", if splashPart then splashPart.Position.Y - 0.3 else pts[#pts].at.Y)
			f:SetAttribute("Pool", not intoWater and site.pool > 0)
			table.insert(out, site.name)
		end
	end
	return out
end

-- the walk alone, for checking a site before anything is changed
function LandFalls.preview(name: string): { Vector3 }
	for _, site in LandFalls.SITES do
		if site.name == name then
			local out = {}
			local pts = walk(site)
			for _, p in pts do
				table.insert(out, p.at)
			end
			return out
		end
	end
	return {}
end

return LandFalls
