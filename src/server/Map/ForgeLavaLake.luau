--!strict
-- The caldera lava lake under the great crucible. The first lake was a flat disc of molten skin lying on the plaza;
-- this sinks it into a real basin with an irregular outline, sloping basalt banks, a raised slag rim with glowing
-- cracks, a stone kerb on the plaza side, floating crust plates and steam. Run by ForgeVibeBuild.build() before
-- ForgeCrucible, or alone from Studio: require(ForgeLavaLake).build(workspace.ForgeVibe, lakeCentre, canalMouth)
local ServerStorage = game:GetService("ServerStorage")

local ForgeLavaLake = {}

local PLAZA = 255
local LEVEL = 249
local FLOOR = 243
local BASE_R = 46
local CELL = 4
ForgeLavaLake.LEVEL = LEVEL

local LAVA = Color3.fromRGB(206, 84, 34)
local LAVA_HOT = Color3.fromRGB(236, 100, 30)
local CRACK = Color3.fromRGB(196, 66, 28)
local CRUST = Color3.fromRGB(40, 32, 32)
local KERB = Color3.fromRGB(78, 70, 72)

local function radius(theta: number): number
	return BASE_R * (1 + 0.12 * math.sin(3 * theta + 1) + 0.07 * math.sin(5 * theta + 2.3) + 0.05 * math.sin(7 * theta + 0.4))
end

local function smooth(a: number, b: number, v: number): number
	local t = math.clamp((v - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)
end

local function angleGap(a: number, b: number): number
	return math.abs(math.atan2(math.sin(a - b), math.cos(a - b)))
end

local count = 0
local function part(parent: Instance, name: string, size: Vector3, cf: CFrame, colour: Color3, material: Enum.Material, solid: boolean?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = solid == true
	p.CanQuery = solid == true
	p.CanTouch = false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = size
	p.CFrame = cf
	p.Color = colour
	p.Material = material
	if material == Enum.Material.Neon then
		p.CastShadow = false
	end
	p.Parent = parent
	count += 1
	return p
end

-- a flat triangle at height y from two WedgeParts
local function triangle(parent: Instance, a: Vector3, b: Vector3, c: Vector3, colour: Color3, thick: number)
	local edges = { { a, b, c, b - a }, { b, c, a, c - b }, { c, a, b, a - c } }
	table.sort(edges, function(x, y)
		return x[4].Magnitude > y[4].Magnitude
	end)
	local p0, p1, apex = edges[1][1], edges[1][2], edges[1][3]
	local base = p1 - p0
	local along = base.Unit
	local t = (apex - p0):Dot(along)
	local foot = p0 + along * t
	local height = (apex - foot).Magnitude
	local up = (apex - foot).Unit
	local function wedge(from: Vector3, len: number, dir: Vector3)
		if len < 0.05 then
			return
		end
		local mid = from + dir * len / 2 + up * height / 2
		local w = Instance.new("WedgePart")
		w.Name = "LakeLava"
		w.Anchored, w.CanCollide, w.CanQuery, w.CanTouch, w.CastShadow = true, false, false, false, false
		w.TopSurface, w.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		w.Size = Vector3.new(thick, height, len)
		w.CFrame = CFrame.fromMatrix(mid, dir:Cross(up), up, -dir)
		w.Color, w.Material = colour, Enum.Material.Neon
		w.Parent = parent
		count += 1
	end
	wedge(foot, t, -along)
	wedge(foot, base.Magnitude - t, along)
end

function ForgeLavaLake.build(root: Instance, lake: Vector3, mouth: Vector3?): { [string]: any }
	count = 0
	local terrain = workspace.Terrain
	local centre = Vector3.new(lake.X, 0, lake.Z)
	local mouthAngle = if mouth then math.atan2(mouth.Z - lake.Z, mouth.X - lake.X) else nil
	local reach = BASE_R * 1.24 * 1.25 + 8
	local lo = Vector3.new(centre.X - reach, FLOOR - 12, centre.Z - reach)
	local hi = Vector3.new(centre.X + reach, PLAZA + 12, centre.Z + reach)
	local region = Region3.new(lo, hi):ExpandToGrid(CELL)
	local backup = ServerStorage:FindFirstChild("HomelandOld")
	if backup and not backup:FindFirstChild("ForgeLavaLakeTerrainV2") then
		local cells = Region3int16.new(
			Vector3int16.new(math.floor(region.CFrame.Position.X - region.Size.X / 2) // CELL, math.floor(region.CFrame.Position.Y - region.Size.Y / 2) // CELL, math.floor(region.CFrame.Position.Z - region.Size.Z / 2) // CELL),
			Vector3int16.new(math.floor(region.CFrame.Position.X + region.Size.X / 2) // CELL - 1, math.floor(region.CFrame.Position.Y + region.Size.Y / 2) // CELL - 1, math.floor(region.CFrame.Position.Z + region.Size.Z / 2) // CELL - 1)
		)
		local copy = terrain:CopyRegion(cells)
		copy.Name = "ForgeLavaLakeTerrainV2"
		copy:SetAttribute("Corner", Vector3.new(cells.Min.X, cells.Min.Y, cells.Min.Z))
		copy.Parent = backup
	end

	-- terrain: banks fall from the plaza to the basin floor, a low slag rim rings the lip except at the canal mouth
	local mats, occs = terrain:ReadVoxels(region, CELL)
	local size = mats.Size
	local x0 = region.CFrame.Position.X - region.Size.X / 2
	local y0 = region.CFrame.Position.Y - region.Size.Y / 2
	local z0 = region.CFrame.Position.Z - region.Size.Z / 2
	for ix = 1, size.X do
		for iz = 1, size.Z do
			local x = x0 + (ix - 0.5) * CELL
			local z = z0 + (iz - 0.5) * CELL
			local dx, dz = x - centre.X, z - centre.Z
			local theta = math.atan2(dz, dx)
			local d = math.sqrt(dx * dx + dz * dz) / radius(theta)
			local open = mouthAngle ~= nil and angleGap(theta, mouthAngle) < 0.3
			local top: number? = nil
			local mat = Enum.Material.Basalt
			if d < 1 then
				top = FLOOR + (PLAZA - FLOOR) * smooth(0.5, 1.0, d)
				if d > 0.82 then
					mat = Enum.Material.Basalt
				else
					mat = Enum.Material.CrackedLava
				end
			elseif d < 1.22 and not open then
				top = PLAZA + 2.6 * math.sin((d - 1) / 0.22 * math.pi) * (0.7 + 0.3 * math.sin(theta * 9))
			end
			if top then
				for iy = 1, size.Y do
					local low = y0 + (iy - 1) * CELL
					local fill = math.clamp((top - low) / CELL, 0, 1)
					if fill > 0.02 then
						if d >= 1 and low + CELL <= PLAZA then
							-- keep the plaza's own fill under the rim
							continue
						end
						mats[ix][iy][iz] = if low + CELL < top - 6 then Enum.Material.Basalt else mat
						occs[ix][iy][iz] = fill
					else
						mats[ix][iy][iz] = Enum.Material.Air
						occs[ix][iy][iz] = 0
					end
				end
			end
		end
	end
	terrain:WriteVoxels(region, CELL, mats, occs)

	local old = root:FindFirstChild("LavaLakeBasin")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Model")
	folder.Name = "LavaLakeBasin"
	folder.Parent = root
	-- the flat skin of the first lake is kept in the backups
	local lava = root:FindFirstChild("Lava")
	local first = lava and lava:FindFirstChild("LavaLake")
	local skin = first and first:FindFirstChild("MoltenSkin")
	if skin then
		if backup and not backup:FindFirstChild("ForgeLavaLakeSkinV1") then
			skin.Name = "ForgeLavaLakeSkinV1"
			skin.Parent = backup
		else
			skin:Destroy()
		end
	end

	-- molten surface: a fan of flat triangles reaching just into the banks
	local steps = 36
	local surface = LEVEL + 0.2
	local mid = Vector3.new(centre.X, surface, centre.Z)
	local function edge(k: number, f: number, y: number): Vector3
		local theta = k / steps * math.pi * 2
		local r = radius(theta) * f * (1 + 0.06 * math.sin(k * 2.7))
		return Vector3.new(centre.X + math.cos(theta) * r, y, centre.Z + math.sin(theta) * r)
	end
	-- hot core sits a hair above the cooler outer ring so the seam never z-fights
	for k = 0, steps - 1 do
		triangle(folder, mid + Vector3.new(0, 0.05, 0), edge(k, 0.5, surface + 0.05), edge(k + 1, 0.5, surface + 0.05), LAVA_HOT, 0.6)
		local a, b = edge(k, 0.45, surface), edge(k + 1, 0.45, surface)
		local c, d = edge(k, 0.86, surface), edge(k + 1, 0.86, surface)
		triangle(folder, a, c, d, LAVA, 0.6)
		triangle(folder, a, d, b, LAVA, 0.6)
	end
	if mouth and mouthAngle then
		local from = Vector3.new(centre.X, surface, centre.Z) + Vector3.new(math.cos(mouthAngle), 0, math.sin(mouthAngle)) * radius(mouthAngle) * 0.7
		local to = Vector3.new(mouth.X, surface, mouth.Z)
		part(folder, "LakeLava", Vector3.new(8, 0.6, (to - from).Magnitude), CFrame.lookAt((from + to) / 2, to), LAVA, Enum.Material.Neon)
	end

	-- cooled crust plates drifting on the surface
	local rng = Random.new(919)
	for _ = 1, 16 do
		local theta = rng:NextNumber(0, math.pi * 2)
		local r = radius(theta) * rng:NextNumber(0.25, 0.75)
		local at = Vector3.new(centre.X + math.cos(theta) * r, surface + 0.35, centre.Z + math.sin(theta) * r)
		if (Vector3.new(at.X, 0, at.Z) - Vector3.new(lake.X, 0, lake.Z + 10)).Magnitude > 12 then
			local s = rng:NextNumber(3, 9)
			part(folder, "Crust", Vector3.new(s, rng:NextNumber(0.6, 1.2), s * rng:NextNumber(0.4, 0.9)), CFrame.new(at) * CFrame.Angles(rng:NextNumber(-0.06, 0.06), rng:NextNumber(0, 6.28), rng:NextNumber(-0.06, 0.06)), CRUST, Enum.Material.Basalt)
		end
	end

	-- glowing cracks running out from the shore across the banks and rim
	local ground = RaycastParams.new()
	ground.FilterType = Enum.RaycastFilterType.Include
	ground.FilterDescendantsInstances = { terrain }
	local function onGround(p: Vector3): Vector3?
		local hit = workspace:Raycast(Vector3.new(p.X, PLAZA + 20, p.Z), Vector3.new(0, -40, 0), ground)
		return hit and hit.Position
	end
	for k = 0, 17 do
		local theta = (k + rng:NextNumber(-0.3, 0.3)) / 18 * math.pi * 2
		if mouthAngle and angleGap(theta, mouthAngle) < 0.35 then
			continue
		end
		local r = radius(theta)
		local prev = onGround(centre + Vector3.new(math.cos(theta), 0, math.sin(theta)) * r * 0.84)
		local bend = theta
		for seg = 1, 3 do
			bend += rng:NextNumber(-0.12, 0.12)
			local nextAt = onGround(centre + Vector3.new(math.cos(bend), 0, math.sin(bend)) * r * (0.84 + seg * 0.14))
			if prev and nextAt then
				local a, b = prev + Vector3.yAxis * 0.15, nextAt + Vector3.yAxis * 0.15
				part(folder, "LakeCrack", Vector3.new(1.4 - seg * 0.3, 0.3, (b - a).Magnitude + 0.6), CFrame.lookAt((a + b) / 2, b), CRACK, Enum.Material.Neon)
			end
			prev = nextAt
		end
	end

	-- stone kerb along the rim crest, open at the canal mouth
	local kerbSteps = 48
	local kerbH = 3.2
	for k = 0, kerbSteps - 1 do
		local t0, t1 = k / kerbSteps * math.pi * 2, (k + 1) / kerbSteps * math.pi * 2
		local tm = (t0 + t1) / 2
		if mouthAngle and angleGap(tm, mouthAngle) < 0.36 then
			continue
		end
		local a = centre + Vector3.new(math.cos(t0), 0, math.sin(t0)) * radius(t0) * 1.1
		local b = centre + Vector3.new(math.cos(t1), 0, math.sin(t1)) * radius(t1) * 1.1
		local ga, gb = onGround(a), onGround(b)
		local y = math.max(ga and ga.Y or PLAZA, gb and gb.Y or PLAZA) - 0.6
		local pa, pb = Vector3.new(a.X, y + kerbH / 2, a.Z), Vector3.new(b.X, y + kerbH / 2, b.Z)
		local kerb = part(folder, "LakeKerb", Vector3.new(2.6, kerbH, (pb - pa).Magnitude + 1.4), CFrame.lookAt((pa + pb) / 2, pb), KERB, Enum.Material.Slate, true)
		kerb.CanQuery = true
		if k % 4 == 0 then
			part(folder, "KerbCap", Vector3.new(3.4, 1, 3.4), CFrame.new(pa + Vector3.yAxis * (kerbH / 2 + 0.5)), KERB, Enum.Material.Slate, true)
		end
	end

	-- bubbles bursting, embers and a low steam over the whole surface
	local fx = part(folder, "LakeFx", Vector3.new(BASE_R * 1.3, 1, BASE_R * 1.3), CFrame.new(centre.X, surface + 1, centre.Z), LAVA, Enum.Material.SmoothPlastic)
	fx.Transparency = 1
	local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
	local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
	local bubbles = Instance.new("ParticleEmitter")
	bubbles.Name = "LakeBubbles"
	bubbles.Shape = Enum.ParticleEmitterShape.Box
	bubbles.Texture = SPARK
	bubbles.LightEmission = 1
	bubbles.Rate = 14
	bubbles.Lifetime = NumberRange.new(0.6, 1.1)
	bubbles.Speed = NumberRange.new(6, 12)
	bubbles.Acceleration = Vector3.new(0, -30, 0)
	bubbles.SpreadAngle = Vector2.new(30, 30)
	bubbles.Size = NumberSequence.new(1.6, 0.3)
	bubbles.Color = ColorSequence.new(LAVA_HOT, CRACK)
	bubbles.EmissionDirection = Enum.NormalId.Top
	bubbles:SetAttribute("CullReach", 500)
	bubbles.Parent = fx
	local embers = Instance.new("ParticleEmitter")
	embers.Name = "LakeEmbers"
	embers.Shape = Enum.ParticleEmitterShape.Box
	embers.Texture = SPARK
	embers.LightEmission = 1
	embers.Rate = 8
	embers.Lifetime = NumberRange.new(3, 6)
	embers.Speed = NumberRange.new(3, 7)
	embers.Acceleration = Vector3.new(0.8, 3, -0.4)
	embers.Size = NumberSequence.new(0.7, 0.1)
	embers.Color = ColorSequence.new(Color3.fromRGB(255, 150, 70), CRACK)
	embers.EmissionDirection = Enum.NormalId.Top
	embers:SetAttribute("CullReach", 500)
	embers.Parent = fx
	local steam = Instance.new("ParticleEmitter")
	steam.Name = "LakeSmoke"
	steam.Shape = Enum.ParticleEmitterShape.Box
	steam.Texture = SMOKE
	steam.LightEmission = 0.3
	steam.Rate = 3
	steam.Lifetime = NumberRange.new(5, 8)
	steam.Speed = NumberRange.new(2, 4)
	steam.Acceleration = Vector3.new(0.5, 2, -0.3)
	steam.RotSpeed = NumberRange.new(-15, 15)
	steam.Rotation = NumberRange.new(0, 360)
	steam.Size = NumberSequence.new(8, 26)
	steam.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 1) })
	steam.Color = ColorSequence.new(Color3.fromRGB(200, 112, 72), Color3.fromRGB(96, 86, 86))
	steam.EmissionDirection = Enum.NormalId.Top
	steam:SetAttribute("CullReach", 700)
	steam.Parent = fx
	return { parts = count, level = LEVEL }
end

return ForgeLavaLake
