--!strict
-- run once in Edit mode to (re)create Floor 1 from MapLayout; the result is saved with the place
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Map = require(ReplicatedStorage.Shared.Data.MapLayout)

local terrain = workspace.Terrain
local world: Folder

local STONE = Color3.fromRGB(176, 172, 160)
local MOSS = Color3.fromRGB(106, 132, 84)
local WOOD = Color3.fromRGB(122, 86, 58)

local function part(props: { [string]: any }, parent: Instance?): BasePart
	local p = Instance.new(props.Class or "Part") :: any
	p.Anchored = true
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for key, value in props do
		if key ~= "Class" then
			p[key] = value
		end
	end
	p.Parent = parent or world
	return p
end

local function group(name: string): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = world
	return m
end

local function decor(props: { [string]: any }, parent: Instance?): BasePart
	props.CanCollide, props.CanTouch, props.CanQuery, props.CastShadow = false, false, false, false
	return part(props, parent)
end

local function ground(x: number, z: number): number
	return Map.height(x, z)
end

local function paintTerrain()
	terrain:Clear()
	local colours = {
		Grass = Color3.fromRGB(96, 142, 66),
		LeafyGrass = Color3.fromRGB(74, 116, 54),
		Ground = Color3.fromRGB(128, 102, 72),
		Cobblestone = Color3.fromRGB(142, 136, 124),
		Pavement = Color3.fromRGB(150, 148, 136),
		Rock = Color3.fromRGB(116, 112, 108),
		Slate = Color3.fromRGB(104, 100, 104),
		Mud = Color3.fromRGB(104, 76, 52),
		Sand = Color3.fromRGB(206, 188, 140),
	}
	for name, colour in colours do
		terrain:SetMaterialColor((Enum.Material :: any)[name], colour)
	end
	local CHUNK, VOXEL, LOW, HIGH = 64, 4, -16, 176
	local layers = (HIGH - LOW) / VOXEL
	for cx = -Map.SIZE, Map.SIZE - 1, CHUNK * VOXEL do
		for cz = -Map.SIZE, Map.SIZE - 1, CHUNK * VOXEL do
			local nx = math.min(CHUNK, (Map.SIZE - cx) / VOXEL)
			local nz = math.min(CHUNK, (Map.SIZE - cz) / VOXEL)
			local materials, occupancy = {}, {}
			for i = 1, nx do
				materials[i], occupancy[i] = {}, {}
				for j = 1, layers do
					materials[i][j], occupancy[i][j] = table.create(nz, Enum.Material.Air), table.create(nz, 0)
				end
				for k = 1, nz do
					local x, z = cx + (i - 0.5) * VOXEL, cz + (k - 0.5) * VOXEL
					local height = Map.height(x, z)
					local name = Map.material(x, z)
					local water = name == "Water"
					local surface = (Enum.Material :: any)[if water then "Sand" else name]
					for j = 1, layers do
						local bottom = LOW + (j - 1) * VOXEL
						local fill = math.clamp((height - bottom) / VOXEL, 0, 1)
						if fill > 0 then
							materials[i][j][k] = if height - bottom > 8 then Enum.Material.Rock else surface
							occupancy[i][j][k] = fill
						elseif water and bottom < Map.GROUND - 1 then
							materials[i][j][k] = Enum.Material.Water
							occupancy[i][j][k] = 1
						end
					end
				end
			end
			local region = Region3.new(Vector3.new(cx, LOW, cz), Vector3.new(cx + nx * VOXEL, HIGH, cz + nz * VOXEL))
			terrain:WriteVoxels(region, VOXEL, materials, occupancy)
			task.wait()
		end
	end
end

local function tree(prop: Map.Prop, parent: Instance)
	local s, y = prop.scale, ground(prop.x, prop.z)
	local at = CFrame.new(prop.x, y, prop.z) * CFrame.Angles(0, prop.turn, 0)
	local upright = CFrame.Angles(0, 0, math.rad(90))
	local trunk = 9 * s
	part({
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(trunk, 2 * s, 2 * s),
		CFrame = at * CFrame.new(0, trunk / 2 - 0.5, 0) * upright,
		Color = WOOD,
		Material = Enum.Material.Wood,
	}, parent)
	if prop.kind == "pine" then
		for i = 0, 3 do
			local wide = (11 - i * 2.4) * s
			part({
				Shape = Enum.PartType.Cylinder,
				Size = Vector3.new(3.2 * s, wide, wide),
				CFrame = at * CFrame.new(0, trunk * 0.55 + i * 3 * s, 0) * upright,
				Color = Color3.fromRGB(46, 88 + i * 8, 56),
				Material = Enum.Material.Grass,
				CanCollide = false,
			}, parent)
		end
		return
	end
	local leaf = if prop.kind == "blossom" then Color3.fromRGB(246, 178, 206) else Color3.fromRGB(82, 138, 62)
	for i, offset in
		{
			Vector3.new(0, trunk + 2 * s, 0),
			Vector3.new(2.8 * s, trunk, 1.2 * s),
			Vector3.new(-2.4 * s, trunk + 0.5 * s, -1.6 * s),
		}
	do
		part({
			Shape = Enum.PartType.Ball,
			Size = Vector3.one * (if i == 1 then 9 else 6.5) * s,
			CFrame = at * CFrame.new(offset),
			Color = leaf:Lerp(Color3.new(1, 1, 1), (i - 1) * 0.07),
			Material = Enum.Material.Grass,
			CanCollide = false,
		}, parent)
	end
end

local function scatter()
	local trees, small = group("Trees"), group("Plants")
	for n, prop in Map.scatter() do
		local s, y = prop.scale, ground(prop.x, prop.z)
		if prop.kind == "tree" or prop.kind == "pine" or prop.kind == "blossom" then
			tree(prop, trees)
		elseif prop.kind == "rock" then
			part({
				Size = Vector3.new(5, 3.5, 4) * s,
				CFrame = CFrame.new(prop.x, y + s, prop.z) * CFrame.Angles(prop.turn * 0.1, prop.turn, 0.2),
				Color = Color3.fromRGB(128, 126, 120),
				Material = Enum.Material.Slate,
			}, small)
		elseif prop.kind == "bush" then
			decor({
				Shape = Enum.PartType.Ball,
				Size = Vector3.one * 3.5 * s,
				CFrame = CFrame.new(prop.x, y + 0.8, prop.z),
				Color = Color3.fromRGB(70, 122, 58),
				Material = Enum.Material.Grass,
			}, small)
		else
			local petals = {
				Color3.fromRGB(255, 214, 90),
				Color3.fromRGB(236, 130, 190),
				Color3.fromRGB(150, 170, 255),
				Color3.new(1, 1, 1),
			}
			for i = 0, 4 do
				local angle = prop.turn + i * 2.4
				decor({
					Shape = Enum.PartType.Ball,
					Size = Vector3.one * 0.7,
					Color = petals[n % #petals + 1],
					Material = Enum.Material.SmoothPlastic,
					CFrame = CFrame.new(
						prop.x + math.cos(angle) * i,
						ground(prop.x, prop.z) + 1.4,
						prop.z + math.sin(angle) * i
					),
				}, small)
			end
		end
		if n % 60 == 0 then
			task.wait()
		end
	end
end

local function pillar(x: number, z: number, height: number, parent: Instance, broken: boolean?)
	local y = ground(x, z)
	local h = if broken then height * (0.35 + math.abs(math.noise(x / 7, z / 7))) else height
	part({
		Size = Vector3.new(5, 1.5, 5),
		CFrame = CFrame.new(x, y + 0.5, z),
		Color = STONE,
		Material = Enum.Material.Limestone,
	}, parent)
	part({
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(h, 3, 3),
		CFrame = CFrame.new(x, y + h / 2, z) * CFrame.Angles(0, 0, math.rad(90)),
		Color = STONE,
		Material = Enum.Material.Limestone,
	}, parent)
	if not broken then
		part({
			Size = Vector3.new(4.5, 1.5, 4.5),
			CFrame = CFrame.new(x, y + h + 0.5, z),
			Color = STONE,
			Material = Enum.Material.Limestone,
		}, parent)
	else
		decor({
			Size = Vector3.new(3.4, 0.6, 3.4),
			CFrame = CFrame.new(x, y + h, z) * CFrame.Angles(0.2, 0, 0.15),
			Color = MOSS,
			Material = Enum.Material.Grass,
		}, parent)
	end
end

-- pointed stone arch spanning from one pillar to the other
local function arch(a: Vector3, b: Vector3, height: number, parent: Instance)
	local y = math.max(ground(a.X, a.Z), ground(b.X, b.Z))
	local left = Vector3.new(a.X, y + height, a.Z)
	local right = Vector3.new(b.X, y + height, b.Z)
	local apex = (left + right) / 2 + Vector3.new(0, (right - left).Magnitude * 0.45, 0)
	pillar(a.X, a.Z, height, parent)
	pillar(b.X, b.Z, height, parent)
	for _, from in { left, right } do
		local mid = (from + apex) / 2 + Vector3.new(0, 1.2, 0)
		for _, span in { { from, mid }, { mid, apex } } do
			local p, q = span[1], span[2]
			part({
				Size = Vector3.new(2.6, 2, (q - p).Magnitude + 1),
				CFrame = CFrame.lookAt((p + q) / 2, q),
				Color = STONE,
				Material = Enum.Material.Limestone,
			}, parent)
		end
	end
end

local function vine(x: number, y: number, z: number, parent: Instance)
	for i = 0, 5 do
		decor({
			Shape = Enum.PartType.Ball,
			Size = Vector3.one * (1.8 - i * 0.15),
			CFrame = CFrame.new(x + math.sin(i) * 0.5, y - i * 1.3, z),
			Color = MOSS,
			Material = Enum.Material.Grass,
		}, parent)
	end
end

local function cottage(x: number, z: number, turn: number, roof: Color3, parent: Instance)
	local at = CFrame.new(x, ground(x, z), z) * CFrame.Angles(0, turn, 0)
	part({
		Size = Vector3.new(18, 11, 14),
		CFrame = at * CFrame.new(0, 5.5, 0),
		Color = Color3.fromRGB(232, 220, 196),
		Material = Enum.Material.Plaster,
	}, parent)
	part({
		Size = Vector3.new(18.6, 1.2, 14.6),
		CFrame = at * CFrame.new(0, 0.6, 0),
		Color = STONE,
		Material = Enum.Material.Cobblestone,
	}, parent)
	for _, side in { -1, 1 } do
		part({
			Class = "WedgePart",
			Size = Vector3.new(20, 7, 9),
			CFrame = at * CFrame.new(0, 14.5, side * 4.5) * CFrame.Angles(0, if side == 1 then math.pi else 0, 0),
			Color = roof,
			Material = Enum.Material.Slate,
		}, parent)
		decor({
			Size = Vector3.new(3.4, 3.4, 0.3),
			CFrame = at * CFrame.new(side * 5, 6.5, -7.1),
			Color = Color3.fromRGB(255, 214, 140),
			Material = Enum.Material.Neon,
			Transparency = 0.2,
		}, parent)
	end
	part({
		Size = Vector3.new(4, 7, 0.6),
		CFrame = at * CFrame.new(0, 3.5, -7.1),
		Color = WOOD,
		Material = Enum.Material.WoodPlanks,
	}, parent)
end

local function lamp(x: number, z: number, parent: Instance)
	local y = ground(x, z)
	part({
		Size = Vector3.new(0.7, 8, 0.7),
		CFrame = CFrame.new(x, y + 4, z),
		Color = Color3.fromRGB(54, 46, 40),
		Material = Enum.Material.Metal,
	}, parent)
	local bulb = decor({
		Size = Vector3.new(1.4, 1.6, 1.4),
		CFrame = CFrame.new(x, y + 8.6, z),
		Color = Color3.fromRGB(255, 208, 128),
		Material = Enum.Material.Neon,
	}, parent)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = bulb.Color, 18, 0.8
	light.Parent = bulb
end

local function sign(x: number, z: number, text: string, parent: Instance)
	local y = ground(x, z)
	part({
		Size = Vector3.new(0.8, 6, 0.8),
		CFrame = CFrame.new(x, y + 3, z),
		Color = WOOD,
		Material = Enum.Material.Wood,
	}, parent)
	local board = part({
		Size = Vector3.new(9, 2.6, 0.5),
		CFrame = CFrame.new(x, y + 6, z),
		Color = WOOD,
		Material = Enum.Material.WoodPlanks,
	}, parent)
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
		local gui = Instance.new("SurfaceGui")
		gui.Face, gui.SizingMode, gui.PixelsPerStud = face, Enum.SurfaceGuiSizingMode.PixelsPerStud, 40
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency, label.Size = 1, UDim2.fromScale(1, 1)
		label.Text, label.TextScaled, label.Font = text, true, Enum.Font.Antique
		label.TextColor3 = Color3.fromRGB(255, 244, 214)
		label.Parent = gui
		gui.Parent = board
	end
end

local function town()
	local t = group("Town")
	local roofs = { Color3.fromRGB(150, 70, 66), Color3.fromRGB(72, 96, 140), Color3.fromRGB(86, 122, 88) }
	for i, spot in Map.cottages do
		cottage(spot[1], spot[2], math.atan2(spot[1], spot[2]), roofs[i % 3 + 1], t)
		task.wait()
	end
	-- ruined boundary ring with arched gates where the roads leave
	for i = 0, 47 do
		local a, b = i / 48 * math.pi * 2, (i + 1) / 48 * math.pi * 2
		local r = Map.TOWN - 4
		local p, q = Vector3.new(math.cos(a) * r, 0, math.sin(a) * r), Vector3.new(math.cos(b) * r, 0, math.sin(b) * r)
		if Map.roadDistance(p.X, p.Z) < 11 or Map.roadDistance((p.X + q.X) / 2, (p.Z + q.Z) / 2) < 9 then
			continue
		end
		if i % 4 == 0 and Map.roadDistance(q.X, q.Z) >= 11 then
			arch(p, q, 14, t)
			vine((p.X + q.X) / 2, ground(p.X, p.Z) + 18, (p.Z + q.Z) / 2, t)
		else
			pillar(p.X, p.Z, 14, t, true)
		end
	end
	for _, gate in { { 0, 126 }, { 0, -126 } } do
		arch(Vector3.new(gate[1] - 12, 0, gate[2]), Vector3.new(gate[1] + 12, 0, gate[2]), 18, t)
		vine(gate[1] - 9, ground(gate[1], gate[2]) + 20, gate[2], t)
	end
	for _, spot in
		{ { -10, 60 }, { 10, 60 }, { -10, 100 }, { 10, 100 }, { -60, 10 }, { 60, 8 }, { -10, -100 }, { 10, -100 } }
	do
		lamp(spot[1], spot[2], t)
	end
	-- forge beside the smith and a cook pot beside the cook
	local bx, bz = Map.npcs.blacksmith[1] - 7, Map.npcs.blacksmith[2] - 2
	part({
		Size = Vector3.new(5, 4, 4),
		CFrame = CFrame.new(bx, ground(bx, bz) + 2, bz),
		Color = Color3.fromRGB(92, 82, 78),
		Material = Enum.Material.Brick,
	}, t)
	decor({
		Size = Vector3.new(2.4, 1.6, 0.3),
		CFrame = CFrame.new(bx, ground(bx, bz) + 1.8, bz + 2.1),
		Color = Color3.fromRGB(255, 120, 40),
		Material = Enum.Material.Neon,
	}, t)
	part({
		Size = Vector3.new(3, 1.4, 1.4),
		CFrame = CFrame.new(bx + 3.5, ground(bx, bz) + 1.4, bz + 3),
		Color = Color3.fromRGB(58, 58, 64),
		Material = Enum.Material.Metal,
	}, t)
	local cx, cz = Map.npcs.cook[1] + 6, Map.npcs.cook[2]
	part({
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * 3.5,
		CFrame = CFrame.new(cx, ground(cx, cz) + 1.6, cz),
		Color = Color3.fromRGB(46, 44, 48),
		Material = Enum.Material.Metal,
	}, t)
	decor({
		Size = Vector3.new(2.6, 0.5, 2.6),
		CFrame = CFrame.new(cx, ground(cx, cz) + 0.3, cz),
		Color = Color3.fromRGB(255, 130, 40),
		Material = Enum.Material.Neon,
	}, t)
	-- market stalls along the south street
	for i, side in { -1, 1, -1, 1 } do
		local x, z = side * 19, 56 + math.floor((i - 1) / 2) * 26
		local y = ground(x, z)
		part({
			Size = Vector3.new(4, 3, 9),
			CFrame = CFrame.new(x, y + 1.5, z),
			Color = WOOD,
			Material = Enum.Material.WoodPlanks,
		}, t)
		for _, dz in { -4, 4 } do
			part({
				Size = Vector3.new(0.5, 8, 0.5),
				CFrame = CFrame.new(x + side * 2, y + 4, z + dz),
				Color = WOOD,
				Material = Enum.Material.Wood,
			}, t)
		end
		decor({
			Size = Vector3.new(6, 0.4, 10),
			CFrame = CFrame.new(x, y + 8, z) * CFrame.Angles(0, 0, side * 0.2),
			Color = roofs[i % 3 + 1],
			Material = Enum.Material.Fabric,
		}, t)
	end
end

local function landmarks()
	local signs = group("Signs")
	sign(10, 140, "Slime Meadow ->", signs)
	sign(-10, 140, "<- Boar Woods", signs)
	sign(-52, 14, "<- Old Quarry", signs)
	sign(56, 14, "Mirror Lake ->", signs)
	sign(11, -142, "Cathedral", signs)
	sign(14, -250, "Cloister ->", signs)
	sign(-14, -250, "<- Wolf Ridge", signs)
	sign(14, -600, "Tower Gate", signs)
	for i = 1, #Map.roads do
		local road = Map.roads[i]
		for s = 1, #road - 1 do
			local a, b = Vector2.new(road[s][1], road[s][2]), Vector2.new(road[s + 1][1], road[s + 1][2])
			local length, side = (b - a).Magnitude, Vector2.new(-(b - a).Unit.Y, (b - a).Unit.X)
			for d = 40, length - 10, 70 do
				local p = a + (b - a).Unit * d + side * 10
				if p.Magnitude > Map.TOWN then
					lamp(p.X, p.Y, signs)
				end
			end
		end
	end

	local meadow, orchard = group("Meadow"), Map.areas.orchard
	for i = 0, 40 do
		local a = i / 41 * math.pi * 2
		local m = Map.areas.meadow
		local x, z = m.x + math.cos(a) * m.r, m.z + math.sin(a) * m.r
		if Map.roadDistance(x, z) > 10 then
			local y = ground(x, z)
			part({
				Size = Vector3.new(0.8, 4, 0.8),
				CFrame = CFrame.new(x, y + 2, z),
				Color = WOOD,
				Material = Enum.Material.Wood,
			}, meadow)
			part({
				Size = Vector3.new(0.4, 0.6, 9),
				CFrame = CFrame.new(x, y + 2.8, z) * CFrame.Angles(0, -a, 0),
				Color = WOOD,
				Material = Enum.Material.Wood,
			}, meadow)
		end
	end
	local farm = group("Farm")
	for gx = -54, 54, 12 do
		for gz = -36, 36, 7 do
			local x, z = orchard.x + gx, orchard.z + gz
			if math.abs(gx) > 8 then
				local y = ground(x, z)
				decor({
					Size = Vector3.new(0.5, 1.2, 0.5),
					CFrame = CFrame.new(x, y + 1.6, z),
					Color = Color3.fromRGB(90, 160, 60),
					Material = Enum.Material.Grass,
				}, farm)
				decor({
					Shape = Enum.PartType.Ball,
					Size = Vector3.one * 1.1,
					CFrame = CFrame.new(x, y + 0.8, z),
					Color = Color3.fromRGB(255, 140, 40),
				}, farm)
			end
		end
	end
	cottage(62, 352, math.pi * 0.2, Color3.fromRGB(150, 70, 66), farm)
	task.wait()

	local lake, dock = Map.areas.lake, group("Dock")
	for x = lake.x - lake.r - 6, lake.x - lake.r + 38, 4 do
		part({
			Size = Vector3.new(3.8, 0.8, 10),
			CFrame = CFrame.new(x, Map.GROUND + 0.6, lake.z),
			Color = WOOD,
			Material = Enum.Material.WoodPlanks,
		}, dock)
		if x % 12 < 4 then
			for _, side in { -5, 5 } do
				part({
					Size = Vector3.new(1, 10, 1),
					CFrame = CFrame.new(x, Map.GROUND - 3, lake.z + side),
					Color = WOOD,
					Material = Enum.Material.Wood,
				}, dock)
			end
		end
	end

	local quarry, q = group("Quarry"), Map.areas.quarry
	for i = 0, 22 do
		local a = i / 23 * math.pi * 2
		local x, z = q.x + math.cos(a) * (q.r - 6), q.z + math.sin(a) * (q.r - 6)
		if Map.roadDistance(x, z) > 16 then
			local tall = 9 + (i * 7) % 11
			part({
				Size = Vector3.new(16, tall, 12),
				CFrame = CFrame.new(x, ground(x, z) + tall / 2 - 1, z) * CFrame.Angles(0, -a + math.pi / 2, 0),
				Color = Color3.fromRGB(122, 112, 104),
				Material = Enum.Material.Rock,
			}, quarry)
		end
	end
	for _, dx in { -10, 10 } do
		for _, dz in { -30, -40 } do
			part({
				Size = Vector3.new(1.2, 16, 1.2),
				CFrame = CFrame.new(q.x + dx, ground(q.x, q.z) + 8, q.z + dz),
				Color = WOOD,
				Material = Enum.Material.Wood,
			}, quarry)
		end
	end
	part({
		Size = Vector3.new(24, 1, 14),
		CFrame = CFrame.new(q.x, ground(q.x, q.z) + 16, q.z - 35),
		Color = WOOD,
		Material = Enum.Material.WoodPlanks,
	}, quarry)

	local church, c = group("Cathedral"), Map.areas.cathedral
	for i = -3, 3 do
		for _, side in { -1, 1 } do
			local x, z = c.x + side * 34, c.z + i * 22
			if i < 3 then
				arch(Vector3.new(x, 0, z), Vector3.new(x, 0, z + 22), 24, church)
			end
			if i % 2 == 0 then
				decor({
					Size = Vector3.new(0.4, 14, 10),
					CFrame = CFrame.new(x, ground(x, z) + 15, z + 11),
					Material = Enum.Material.Glass,
					Transparency = 0.45,
					Color = if i % 4 == 0 then Color3.fromRGB(120, 190, 255) else Color3.fromRGB(255, 190, 120),
				}, church)
				vine(x - side * 2, ground(x, z) + 26, z + 4, church)
			end
		end
		task.wait()
	end
	arch(Vector3.new(c.x - 34, 0, c.z - 66), Vector3.new(c.x + 34, 0, c.z - 66), 30, church)

	local cloister, k = group("Cloister"), Map.areas.cloister
	for i = -3, 3 do
		for _, side in { -1, 1 } do
			pillar(k.x + i * 20, k.z + side * 60, 16, cloister, (i + side) % 3 == 0)
			if i % 2 ~= 0 then
				pillar(k.x + side * 60, k.z + i * 20, 16, cloister, true)
			end
		end
	end

	local ridge, w = group("Ridge"), Map.areas.ridge
	for i = 0, 8 do
		local a = i / 9 * math.pi * 2
		local x, z = w.x + math.cos(a) * 60, w.z + math.sin(a) * 60
		part({
			Size = Vector3.new(5, 14 + i % 3 * 4, 4),
			CFrame = CFrame.new(x, ground(x, z) + 5, z) * CFrame.Angles(0.1, -a, 0.12),
			Color = Color3.fromRGB(108, 104, 110),
			Material = Enum.Material.Slate,
		}, ridge)
	end

	local arena, g = group("TowerGate"), Map.areas.arena
	for i = 0, 15 do
		local a = i / 16 * math.pi * 2
		local x, z = g.x + math.cos(a) * 80, g.z + math.sin(a) * 80
		if Map.roadDistance(x, z) > 14 then
			pillar(x, z, 26, arena)
		end
	end
	-- the tower itself, tall enough to see from town
	local tz = g.z - 130
	local base = ground(g.x, tz)
	for i, size in { 90, 72, 56, 42, 30 } do
		part({
			Shape = Enum.PartType.Cylinder,
			Size = Vector3.new(80, size, size),
			CFrame = CFrame.new(g.x, base + 40 + (i - 1) * 78, tz) * CFrame.Angles(0, 0, math.rad(90)),
			Color = STONE,
			Material = Enum.Material.Limestone,
		}, arena)
		decor({
			Shape = Enum.PartType.Cylinder,
			Size = Vector3.new(3, size + 3, size + 3),
			CFrame = CFrame.new(g.x, base + 78 * i, tz) * CFrame.Angles(0, 0, math.rad(90)),
			Color = Color3.fromRGB(140, 210, 255),
			Material = Enum.Material.Neon,
			Transparency = 0.35,
		}, arena)
	end
	arch(Vector3.new(g.x - 18, 0, tz + 48), Vector3.new(g.x + 18, 0, tz + 48), 30, arena)
	decor({
		Size = Vector3.new(34, 36, 2),
		CFrame = CFrame.new(g.x, base + 18, tz + 46),
		Color = Color3.fromRGB(40, 24, 70),
		Material = Enum.Material.ForceField,
	}, arena)
end

local Builder = {}

function Builder.build(): number
	local old = workspace:FindFirstChild("World")
	if old then
		old:Destroy()
	end
	world = Instance.new("Folder")
	world.Name = "World"
	world.Parent = workspace
	local air = game:GetService("Lighting"):FindFirstChildOfClass("Atmosphere")
	if air then
		-- thin enough to see the tower from town on a map this size
		air.Density, air.Haze, air.Glare = 0.24, 1, 0
	end
	paintTerrain()
	town()
	landmarks()
	scatter()
	return #world:GetDescendants()
end

return Builder
