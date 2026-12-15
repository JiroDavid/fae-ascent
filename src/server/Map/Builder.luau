--!strict
-- run once in Edit mode to (re)create Floor 1 from MapLayout; the result is saved with the place
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")

local Land = require(ReplicatedStorage.Shared.Data.Land)
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local Kit = require(script.Parent.Kit)

local terrain = workspace.Terrain
local world: Folder

local STONE = Color3.fromRGB(186, 180, 168)
local DARKSTONE = Color3.fromRGB(122, 118, 112)
local MOSS = Color3.fromRGB(106, 132, 84)
local WOOD = Color3.fromRGB(122, 86, 58)
local BEAM = Color3.fromRGB(82, 56, 40)
local GLOW = Color3.fromRGB(255, 206, 128)
local IRON = Color3.fromRGB(52, 50, 56)

local ROOFS = {
	Color3.fromRGB(158, 66, 58),
	Color3.fromRGB(64, 92, 142),
	Color3.fromRGB(78, 118, 92),
	Color3.fromRGB(178, 108, 56),
	Color3.fromRGB(92, 72, 112),
}
local PLASTER = {
	Color3.fromRGB(238, 228, 204),
	Color3.fromRGB(224, 200, 168),
	Color3.fromRGB(214, 222, 224),
	Color3.fromRGB(236, 212, 190),
}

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

local function decor(props: { [string]: any }, parent: Instance?): BasePart
	props.CanCollide, props.CanTouch, props.CanQuery, props.CastShadow = false, false, false, false
	return part(props, parent)
end

local function box(at: CFrame, size: Vector3, colour: Color3, material: Enum.Material, parent: Instance): BasePart
	return part({ CFrame = at, Size = size, Color = colour, Material = material }, parent)
end

local function trim(at: CFrame, size: Vector3, colour: Color3, material: Enum.Material, parent: Instance): BasePart
	return decor({ CFrame = at, Size = size, Color = colour, Material = material }, parent)
end

local function cylinder(
	at: Vector3,
	height: number,
	width: number,
	colour: Color3,
	material: Enum.Material,
	parent: Instance
): BasePart
	return part({
		Shape = Enum.PartType.Cylinder,
		Size = Vector3.new(height, width, width),
		CFrame = CFrame.new(at + Vector3.new(0, height / 2, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = colour,
		Material = material,
	}, parent)
end

local function ball(at: Vector3, width: number, colour: Color3, material: Enum.Material, parent: Instance): BasePart
	return decor({
		Shape = Enum.PartType.Ball,
		Size = Vector3.one * width,
		CFrame = CFrame.new(at),
		Color = colour,
		Material = material,
	}, parent)
end

local function lightOn(p: BasePart, range: number, brightness: number)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = GLOW, range, brightness
	light.Parent = p
	light:AddTag("NightLight")
end

local function group(name: string, always: boolean?): Model
	local m = Instance.new("Model")
	m.Name = name
	-- landmarks stay loaded so they can be seen from across the floor
	if always then
		m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	end
	m.Parent = world
	return m
end

local function ground(x: number, z: number): number
	return Map.height(x, z)
end

local function at(x: number, z: number, turn: number?): CFrame
	return CFrame.new(x, ground(x, z), z) * CFrame.Angles(0, turn or 0, 0)
end

-- terrain ---------------------------------------------------------------------

local function paintTerrain()
	terrain:Clear()
	local colours = {
		Grass = Color3.fromRGB(98, 146, 64),
		LeafyGrass = Color3.fromRGB(74, 116, 54),
		Ground = Color3.fromRGB(140, 112, 80),
		Cobblestone = Color3.fromRGB(138, 130, 118),
		Limestone = Color3.fromRGB(176, 164, 142),
		Pavement = Color3.fromRGB(168, 162, 148),
		Rock = Color3.fromRGB(116, 112, 108),
		Slate = Color3.fromRGB(104, 100, 104),
		Mud = Color3.fromRGB(104, 76, 52),
		Sand = Color3.fromRGB(206, 188, 140),
	}
	for name, colour in colours do
		terrain:SetMaterialColor((Enum.Material :: any)[name], colour)
	end
	terrain.WaterColor = Color3.fromRGB(62, 140, 176)
	terrain.WaterTransparency, terrain.WaterReflectance = 0.45, 0.7
	terrain.WaterWaveSize, terrain.WaterWaveSpeed = 0.12, 9
	-- only a shell under the surface is filled: solid ground to the floor was too much for Team Create to sync
	local CHUNK, VOXEL, FLOOR = 64, 4, -48
	local cells = Map.SIZE * 2 / VOXEL
	local heights = table.create((CHUNK + 2) ^ 2, 0)
	local done = 0
	for ox = 0, cells - 1, CHUNK do
		for oz = 0, cells - 1, CHUNK do
			local nx, nz = math.min(CHUNK, cells - ox), math.min(CHUNK, cells - oz)
			local x0, z0 = -Map.SIZE + ox * VOXEL, -Map.SIZE + oz * VOXEL
			local low, high = math.huge, -math.huge
			-- one column of margin so slopes can be read at the chunk's edge
			for i = 0, nx + 1 do
				for k = 0, nz + 1 do
					-- smooth terrain draws its surface 2 studs above the filled voxels
					local h = Map.height(x0 + (i - 0.5) * VOXEL, z0 + (k - 0.5) * VOXEL) - 2
					heights[i * (CHUNK + 2) + k + 1] = h
					low, high = math.min(low, h), math.max(high, h)
				end
			end
			local bottom = math.max(FLOOR, math.floor((low - 20) / VOXEL) * VOXEL)
			local top = math.ceil((math.max(high, Map.GROUND) + 8) / VOXEL) * VOXEL
			local layers = (top - bottom) / VOXEL
			local materials, occupancy = table.create(nx), table.create(nx)
			for i = 1, nx do
				materials[i], occupancy[i] = table.create(layers), table.create(layers)
				for j = 1, layers do
					materials[i][j], occupancy[i][j] = table.create(nz, Enum.Material.Air), table.create(nz, 0)
				end
				for k = 1, nz do
					local x, z = x0 + (i - 0.5) * VOXEL, z0 + (k - 0.5) * VOXEL
					local at_ = i * (CHUNK + 2) + k + 1
					local height = heights[at_]
					local slope = math.max(
						math.abs(heights[at_ + 1] - heights[at_ - 1]),
						math.abs(heights[at_ + CHUNK + 2] - heights[at_ - CHUNK - 2])
					)
					local name = Map.material(x, z)
					local water = name == "Water"
					-- anything too steep to stand on is bare rock
					local surface = (Enum.Material :: any)[if slope > 9 then "Rock" elseif water then "Sand" else name]
					local deep = math.max(8, slope + 4)
					for j = 1, layers do
						local under = bottom + (j - 1) * VOXEL
						local fill = math.clamp((height - under) / VOXEL, 0, 1)
						if fill > 0 then
							materials[i][j][k] = if height - under > deep then Enum.Material.Rock else surface
							occupancy[i][j][k] = fill
						elseif water and under < Map.GROUND - 3 then
							materials[i][j][k] = Enum.Material.Water
							occupancy[i][j][k] = 1
						end
					end
				end
			end
			local region = Region3.new(Vector3.new(x0, bottom, z0), Vector3.new(x0 + nx * VOXEL, top, z0 + nz * VOXEL))
			terrain:WriteVoxels(region, VOXEL, materials, occupancy)
			done += 1
			workspace:SetAttribute("BuildProgress", done / math.ceil(cells / CHUNK) ^ 2)
			task.wait()
		end
	end
end

-- sky and light ---------------------------------------------------------------

local function effect(class: string, props: { [string]: any }, parent: Instance)
	local found = parent:FindFirstChildOfClass(class) or Instance.new(class)
	for key, value in props do
		(found :: any)[key] = value
	end
	found.Parent = parent
end

local function sky()
	effect(
		"Sky",
		{ StarCount = 5000, MoonAngularSize = 17, SunAngularSize = 11, CelestialBodiesShown = true },
		Lighting
	)
	effect("Atmosphere", {
		Density = 0.3,
		Offset = 0.2,
		Haze = 2.2,
		Glare = 0,
		Color = Color3.fromRGB(72, 86, 140),
		Decay = Color3.fromRGB(34, 38, 84),
	}, Lighting)
	effect("Clouds", { Cover = 0.46, Density = 0.22, Color = Color3.fromRGB(150, 164, 214) }, terrain)
	effect("BloomEffect", { Intensity = 0.8, Size = 34, Threshold = 1 }, Lighting)
	effect("SunRaysEffect", { Intensity = 0.04, Spread = 0.6 }, Lighting)
	effect(
		"ColorCorrectionEffect",
		{ Saturation = 0.12, Contrast = 0.1, Brightness = 0.03, TintColor = Color3.fromRGB(226, 232, 255) },
		Lighting
	)
	-- a full moon standing over the tower, bright enough to play by
	Lighting.ClockTime, Lighting.GeographicLatitude = 20.6, -35
	Lighting.Brightness, Lighting.ExposureCompensation = 2.2, 0.3
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(84, 90, 140), Color3.fromRGB(112, 126, 190)
	Lighting.ColorShift_Top = Color3.fromRGB(150, 175, 255)
	Lighting.GlobalShadows, Lighting.ShadowSoftness = true, 0.2
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0.7, 1
	-- not every permission level may change the renderer
	pcall(function()
		(Lighting :: any).Technology = Enum.Technology.Future
	end)
	pcall(function()
		(Lighting :: any).LightingStyle = Enum.LightingStyle.Realistic
	end)
end

-- street furniture ------------------------------------------------------------

local function barrel(x: number, z: number, parent: Instance)
	if Kit.has("Barrel") then
		Kit.place("Barrel", at(x, z), parent)
		Kit.collide("Barrel", at(x, z), parent)
		return
	end
	local y = ground(x, z)
	cylinder(Vector3.new(x, y, z), 3, 2.4, WOOD, Enum.Material.WoodPlanks, parent)
	for _, h in { 0.7, 2.3 } do
		trim(
			CFrame.new(x, y + h, z) * CFrame.Angles(0, 0, math.rad(90)),
			Vector3.new(0.3, 2.55, 2.55),
			IRON,
			Enum.Material.Metal,
			parent
		).Shape =
			Enum.PartType.Cylinder
	end
end

local function crate(x: number, z: number, turn: number, parent: Instance)
	if Kit.has("Crate") then
		Kit.solid(Kit.place("Crate", at(x, z, turn), parent).Body, Enum.CollisionFidelity.Box)
		return
	end
	local y = ground(x, z)
	box(
		CFrame.new(x, y + 1.2, z) * CFrame.Angles(0, turn, 0),
		Vector3.one * 2.4,
		WOOD,
		Enum.Material.WoodPlanks,
		parent
	)
	trim(
		CFrame.new(x, y + 1.2, z) * CFrame.Angles(0, turn, 0),
		Vector3.new(2.5, 0.3, 2.5),
		BEAM,
		Enum.Material.Wood,
		parent
	)
end

local function lamp(x: number, z: number, parent: Instance)
	if Kit.has("Lamp") then
		local made = Kit.place("Lamp", at(x, z), parent)
		Kit.collide("Lamp", at(x, z), parent)
		lightOn(made.Glow, 24, 1.3)
		return
	end
	local y = ground(x, z)
	cylinder(Vector3.new(x, y, z), 0.6, 1.8, DARKSTONE, Enum.Material.Slate, parent)
	box(CFrame.new(x, y + 4.6, z), Vector3.new(0.5, 9, 0.5), IRON, Enum.Material.Metal, parent)
	local bulb = trim(CFrame.new(x, y + 9.6, z), Vector3.new(1.2, 1.5, 1.2), GLOW, Enum.Material.Neon, parent)
	trim(CFrame.new(x, y + 10.55, z), Vector3.new(1.9, 0.4, 1.9), IRON, Enum.Material.Metal, parent)
	lightOn(bulb, 24, 1.3)
end

local function bench(x: number, z: number, turn: number, parent: Instance)
	if Kit.has("Bench") then
		Kit.place("Bench", at(x, z, turn), parent)
		Kit.collide("Bench", at(x, z, turn), parent)
		return
	end
	local base = at(x, z, turn)
	box(base * CFrame.new(0, 1.5, 0), Vector3.new(6, 0.4, 1.8), WOOD, Enum.Material.WoodPlanks, parent)
	trim(base * CFrame.new(0, 2.8, 0.85), Vector3.new(6, 1.6, 0.3), WOOD, Enum.Material.WoodPlanks, parent)
	for _, side in { -2.5, 2.5 } do
		trim(base * CFrame.new(side, 0.7, 0), Vector3.new(0.4, 1.4, 1.6), IRON, Enum.Material.Metal, parent)
	end
end

local function stall(x: number, z: number, turn: number, colour: Color3, parent: Instance)
	if Kit.has("Stall") then
		Kit.place("Stall", at(x, z, turn), parent)
		Kit.collide("Stall", at(x, z, turn), parent)
		return
	end
	local base = at(x, z, turn)
	box(base * CFrame.new(0, 1.6, 0), Vector3.new(9, 3.2, 4), WOOD, Enum.Material.WoodPlanks, parent)
	for _, sx in { -4.2, 4.2 } do
		for _, sz in { -1.7, 1.7 } do
			trim(base * CFrame.new(sx, 4.4, sz), Vector3.new(0.4, 8.8, 0.4), BEAM, Enum.Material.Wood, parent)
		end
	end
	for i = 0, 5 do
		trim(
			base * CFrame.new(-4 + i * 1.6, 8.9, -0.3) * CFrame.Angles(math.rad(-14), 0, 0),
			Vector3.new(1.6, 0.25, 6.4),
			if i % 2 == 0 then colour else Color3.fromRGB(246, 240, 224),
			Enum.Material.Fabric,
			parent
		)
	end
	local goods = {
		Color3.fromRGB(230, 90, 60),
		Color3.fromRGB(250, 190, 60),
		Color3.fromRGB(120, 170, 70),
		Color3.fromRGB(150, 90, 170),
	}
	for i = 0, 7 do
		ball(
			(base * CFrame.new(-3.4 + i * 0.95, 3.6, (i % 3) * 0.6 - 0.6)).Position,
			0.9,
			goods[i % 4 + 1],
			Enum.Material.SmoothPlastic,
			parent
		)
	end
end

local function banner(x: number, z: number, height: number, colour: Color3, parent: Instance)
	local y = ground(x, z)
	box(CFrame.new(x, y + height / 2, z), Vector3.new(0.5, height, 0.5), IRON, Enum.Material.Metal, parent)
	trim(CFrame.new(x + 1.6, y + height - 3.4, z), Vector3.new(3, 6, 0.2), colour, Enum.Material.Fabric, parent)
	ball(Vector3.new(x, y + height + 0.4, z), 1, GLOW, Enum.Material.Metal, parent)
end

local function leafTree(x: number, z: number, scale: number, turn: number, kind: string, parent: Instance)
	local y = ground(x, z)
	local base = CFrame.new(x, y, z) * CFrame.Angles(0, turn, 0)
	local trunk = 9 * scale
	local stem = cylinder(Vector3.new(x, y - 0.5, z), trunk, 1.8 * scale, WOOD, Enum.Material.Wood, parent)
	local asset = if kind == "pine" then "Pine" elseif kind == "blossom" then "Blossom" else "TreeA"
	if Kit.has(asset) then
		stem.Transparency, stem.CastShadow = 1, false
		Kit.place(asset, base, parent, Vector3.one * scale)
		return
	end
	if kind == "pine" then
		for i = 0, 3 do
			local wide = (11 - i * 2.4) * scale
			local tier = cylinder(
				Vector3.new(x, y + trunk * 0.45 + i * 3 * scale, z),
				3 * scale,
				wide,
				Color3.fromRGB(44, 86 + i * 9, 58),
				Enum.Material.Grass,
				parent
			)
			tier.CanCollide = false
		end
		return
	end
	local leaf = if kind == "blossom" then Color3.fromRGB(246, 178, 206) else Color3.fromRGB(76, 134, 58)
	local clumps = {
		{ Vector3.new(0, trunk + 2.4 * scale, 0), 8 },
		{ Vector3.new(3 * scale, trunk, 1.2 * scale), 6 },
		{ Vector3.new(-2.8 * scale, trunk + 0.6 * scale, -1.6 * scale), 6.2 },
		{ Vector3.new(0.4 * scale, trunk + 0.2 * scale, -3 * scale), 5 },
		{ Vector3.new(-0.8 * scale, trunk + 5 * scale, 0.8 * scale), 4.6 },
	}
	for i, clump in clumps do
		ball(
			(base * CFrame.new(clump[1])).Position,
			clump[2] * scale,
			leaf:Lerp(Color3.fromRGB(220, 240, 150), (i - 1) * 0.06),
			Enum.Material.Grass,
			parent
		)
	end
end

-- houses ----------------------------------------------------------------------

-- gable roof with its ridge running along the width
local function gable(base: CFrame, width: number, depth: number, rise: number, colour: Color3, parent: Instance)
	for _, side in { -1, 1 } do
		part({
			Class = "WedgePart",
			Size = Vector3.new(width + 2.4, rise, depth / 2 + 1.2),
			CFrame = base
				* CFrame.new(0, rise / 2, side * (depth / 4 + 0.6))
				* CFrame.Angles(0, if side == 1 then math.pi else 0, 0),
			Color = colour,
			Material = Enum.Material.Slate,
		}, parent)
	end
	trim(base * CFrame.new(0, rise, 0), Vector3.new(width + 2.8, 0.7, 1), BEAM, Enum.Material.Wood, parent)
end

local function window(base: CFrame, x: number, y: number, z: number, lit: boolean, parent: Instance)
	trim(base * CFrame.new(x, y, z), Vector3.new(3, 3.6, 0.3), BEAM, Enum.Material.Wood, parent)
	local pane = trim(
		base * CFrame.new(x, y, z - 0.12),
		Vector3.new(2.4, 3, 0.2),
		if lit then GLOW else Color3.fromRGB(122, 168, 206),
		if lit then Enum.Material.Neon else Enum.Material.Glass,
		parent
	)
	if lit then
		pane.Transparency = 0.15
		pane:AddTag("NightLight")
	end
	trim(base * CFrame.new(x, y, z - 0.26), Vector3.new(0.22, 3, 0.1), BEAM, Enum.Material.Wood, parent)
	trim(base * CFrame.new(x, y, z - 0.26), Vector3.new(2.4, 0.22, 0.1), BEAM, Enum.Material.Wood, parent)
end

local function house(b: Map.Building, parent: Instance)
	local sideways = math.abs(math.sin(b.turn)) > 0.5
	local wide, deep = (if sideways then b.hz else b.hx) * 2, (if sideways then b.hx else b.hz) * 2
	local base = at(b.x, b.z, b.turn)
	local asset = if b.storeys == 1 then "HouseB" elseif b.storeys == 2 then "HouseA" else "HouseC"
	if Kit.has(asset) then
		-- the kit house is 18.5 by 17 studs with its trim; stretch it onto this plot
		local sx, sz = wide / 18.5, deep / 17
		local made = Kit.place(asset, base, parent, Vector3.new(sx, (sx + sz) / 2, sz))
		Kit.solid(made.Roof, Enum.CollisionFidelity.Hull)
		Kit.collide(asset, base, parent, Vector3.new(sx, (sx + sz) / 2, sz))
		return
	end
	local roof, plaster = ROOFS[b.style % #ROOFS + 1], PLASTER[b.style // 7 % #PLASTER + 1]
	local stone = b.style % 4 == 0
	local wall = if stone then STONE else plaster
	local material = if stone then Enum.Material.Brick else Enum.Material.Plaster
	local tall = 9.5
	box(
		base * CFrame.new(0, 0.6, 0),
		Vector3.new(wide + 0.6, 1.2, deep + 0.6),
		DARKSTONE,
		Enum.Material.Cobblestone,
		parent
	)
	for s = 0, b.storeys - 1 do
		local y = 1.2 + s * tall
		-- upper floors jut out over the street
		local w, d = wide + (if s > 0 then 0.8 else 0), deep + (if s > 0 then 1 else 0)
		local front = -d / 2 - 0.12
		box(base * CFrame.new(0, y + tall / 2, 0), Vector3.new(w, tall, d), wall, material, parent)
		trim(
			base * CFrame.new(0, y + tall - 0.3, 0),
			Vector3.new(w + 0.4, 0.6, d + 0.4),
			BEAM,
			Enum.Material.Wood,
			parent
		)
		for _, side in { -1, 1 } do
			trim(
				base * CFrame.new(side * (w / 2 - 0.2), y + tall / 2, front + 0.1),
				Vector3.new(0.6, tall, 0.3),
				BEAM,
				Enum.Material.Wood,
				parent
			)
		end
		local lit = (b.style + s) % 3 ~= 0
		if s == 0 then
			window(base, w / 4 + 0.6, y + 4.6, front, lit, parent)
		else
			window(base, -w / 4, y + 4.6, front, lit, parent)
			window(base, w / 4, y + 4.6, front, not lit, parent)
		end
	end
	trim(
		base * CFrame.new(-wide / 5, 4.7, -deep / 2 - 0.15),
		Vector3.new(4.4, 7.4, 0.4),
		BEAM,
		Enum.Material.Wood,
		parent
	)
	trim(
		base * CFrame.new(-wide / 5, 4.4, -deep / 2 - 0.35),
		Vector3.new(3.4, 6.6, 0.3),
		WOOD,
		Enum.Material.WoodPlanks,
		parent
	)
	trim(
		base * CFrame.new(-wide / 5, 1.3, -deep / 2 - 1.2),
		Vector3.new(5, 0.6, 2.2),
		DARKSTONE,
		Enum.Material.Slate,
		parent
	)
	local top = 1.2 + b.storeys * tall
	gable(base * CFrame.new(0, top, 0), wide + 0.8, deep + 1, math.min(9, deep * 0.45), roof, parent)
	trim(base * CFrame.new(wide / 4, top + 5.5, deep / 6), Vector3.new(2, 7, 2), DARKSTONE, Enum.Material.Brick, parent)
	if b.style % 3 == 1 then
		trim(
			base * CFrame.new(-wide / 5, 9.3, -deep / 2 - 1.5) * CFrame.Angles(math.rad(-22), 0, 0),
			Vector3.new(6, 0.3, 3.2),
			roof,
			Enum.Material.Fabric,
			parent
		)
	elseif b.style % 3 == 2 then
		trim(
			base * CFrame.new(wide / 4 + 0.6, 3.2, -deep / 2 - 0.7),
			Vector3.new(3.4, 0.8, 1),
			WOOD,
			Enum.Material.Wood,
			parent
		)
		for i = -1, 1 do
			ball(
				(base * CFrame.new(wide / 4 + 0.6 + i, 3.9, -deep / 2 - 0.7)).Position,
				1.1,
				ROOFS[(b.style + i + 1) % #ROOFS + 1],
				Enum.Material.Grass,
				parent
			)
		end
	end
end

-- enterable halls -------------------------------------------------------------

local function table_(base: CFrame, parent: Instance)
	box(base * CFrame.new(0, 2.6, 0), Vector3.new(5, 0.4, 3.4), WOOD, Enum.Material.WoodPlanks, parent)
	trim(base * CFrame.new(0, 1.3, 0), Vector3.new(0.6, 2.4, 0.6), BEAM, Enum.Material.Wood, parent)
	for _, side in { -2.6, 2.6 } do
		box(base * CFrame.new(0, 1.5, side), Vector3.new(3.6, 0.4, 1.2), BEAM, Enum.Material.Wood, parent)
		trim(base * CFrame.new(0, 0.7, side), Vector3.new(0.4, 1.3, 0.4), BEAM, Enum.Material.Wood, parent)
	end
	trim(
		base * CFrame.new(1, 3.1, 0.5),
		Vector3.new(0.6, 0.7, 0.6),
		Color3.fromRGB(196, 140, 80),
		Enum.Material.Wood,
		parent
	)
	trim(
		base * CFrame.new(-1.2, 2.95, -0.4),
		Vector3.new(1.4, 0.3, 1.4),
		Color3.fromRGB(236, 230, 214),
		Enum.Material.SmoothPlastic,
		parent
	)
end

local function shelf(base: CFrame, parent: Instance)
	box(base * CFrame.new(0, 4, 0), Vector3.new(7, 8, 1.4), BEAM, Enum.Material.Wood, parent)
	for row = 0, 2 do
		for i = 0, 6 do
			trim(
				base * CFrame.new(-3 + i, 2 + row * 2.4, -0.55),
				Vector3.new(0.7, 1.2 + (i + row) % 3 * 0.25, 0.7),
				ROOFS[(i + row) % #ROOFS + 1],
				Enum.Material.SmoothPlastic,
				parent
			)
		end
	end
end

local function chandelier(base: CFrame, parent: Instance)
	trim(base, Vector3.new(0.2, 4, 0.2), IRON, Enum.Material.Metal, parent)
	local ring = trim(
		base * CFrame.new(0, -2.2, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Vector3.new(0.4, 5, 5),
		IRON,
		Enum.Material.Metal,
		parent
	)
	ring.Shape = Enum.PartType.Cylinder
	local flame = ball((base * CFrame.new(0, -1.8, 0)).Position, 1.2, GLOW, Enum.Material.Neon, parent)
	lightOn(flame, 30, 1.2)
end

-- the kit hall: a shell stretched onto the plot, then furniture by trade
local function kitHall(h: Map.Hall, index: number, parent: Instance)
	-- local -Z is the door side
	local base = at(h.x, h.z, if h.door == -1 then 0 else math.pi)
	local wide, deep = h.hx * 2, h.hz * 2
	local scale = Vector3.new(wide / 48, 1, deep / 40)
	local roofs = { "HallRoof", "HallRoofR", "HallRoofG" }
	for _, name in { "HallFront", "HallSides", "HallBack", "HallFloor", roofs[index % 3 + 1] } do
		Kit.place(name, base, parent, scale)
		Kit.collide(name, base, parent, scale)
	end

	-- x and z from the hall's centre, facing the door unless turned
	local function put(name: string, x: number, y: number, z: number, turn: number?)
		local origin = base * CFrame.new(x, y, z) * CFrame.Angles(0, turn or 0, 0)
		local made = Kit.place(name, origin, parent)
		Kit.collide(name, origin, parent)
		return made
	end
	local function fire(name: string, x: number, z: number)
		lightOn(put(name, x, 1.1, z).Glow, 22, 1.4)
	end
	local floor, back = 1.1, deep / 2 - 3.2

	for _, side in { -1, 1 } do
		local spot = (base * CFrame.new(side * 9, 0, -deep / 2 - 3)).Position
		banner(spot.X, spot.Z, 14, ROOFS[index % #ROOFS + 1], parent)
		put("Plant", side * (wide / 2 - 4), floor, -deep / 2 + 4)
	end
	local board = trim(
		base * CFrame.new(0, 15.6, -deep / 2 - 0.9),
		Vector3.new(13, 2.6, 0.4),
		BEAM,
		Enum.Material.WoodPlanks,
		parent
	)
	local gui = Instance.new("SurfaceGui")
	gui.Face, gui.SizingMode, gui.PixelsPerStud = Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.PixelsPerStud, 40
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency, label.Size = 1, UDim2.fromScale(1, 1)
	label.Text, label.TextScaled, label.Font = h.name, true, Enum.Font.Antique
	label.TextColor3 = Color3.fromRGB(255, 236, 180)
	label.Parent = gui
	gui.Parent = board
	put("Rug", 0, floor, -1)
	lightOn(put("Chandelier", 0, 19.6, 0).Glow, 40, 1.1)

	if h.id == "guild" then
		put("Counter", 0, floor, back - 5)
		put("Notice", 0, floor, back + 1.2)
		for _, x in { -18, 18 } do
			put("Table", x, floor, -4)
			put("Table", x, floor, 10)
		end
	elseif h.id == "smithy" then
		fire("Forge", -12, back)
		put("Anvil", -9, floor, 0)
		put("Rack", 11, floor + 1, back + 1.6)
		for _, x in { 14, 17 } do
			local spot = (base * CFrame.new(x, 0, back - 6)).Position
			barrel(spot.X, spot.Z, parent)
		end
	elseif h.id == "tavern" or h.id == "inn" or h.id == "bakery" then
		put("Counter", wide / 4, floor, back - 5)
		put("Goods", wide / 4, floor, back + 0.6)
		fire("Hearth", -wide / 4, back)
		if h.id == "inn" then
			for i = -1, 1 do
				put("Bed", -wide / 2 + 5, floor, i * 7 - 1, math.pi / 2)
			end
		else
			put("Table", -wide / 3.2, floor, -deep / 6)
			put("Table", -wide / 3.2, floor, deep / 8)
		end
		put("Table", wide / 3.2, floor, -deep / 6)
		if h.id == "bakery" then
			put("Bread", wide / 4, floor + 4.1, back - 5)
		end
	elseif h.id == "library" then
		for _, x in { -14, -5, 5, 14 } do
			put("Shelf", x, floor, back + 0.6)
		end
		for _, side in { -1, 1 } do
			put("Shelf", side * (wide / 2 - 2.8), floor, 0, side * math.pi / 2)
		end
		put("Table", -8, floor, 0)
		put("Table", 8, floor, 0)
	else
		put("Counter", 0, floor, back - 5)
		put("Goods", -8, floor, back + 0.6)
		put("Goods", 8, floor, back + 0.6)
		for i, x in { -wide / 3, wide / 3 } do
			local a, b = (base * CFrame.new(x, 0, -6)).Position, (base * CFrame.new(x, 0, 2)).Position
			crate(a.X, a.Z, i, parent)
			barrel(b.X, b.Z, parent)
		end
	end
end

local function hall(h: Map.Hall, index: number, parent: Instance)
	if Kit.has("HallFront") then
		kitHall(h, index, parent)
		return
	end
	-- local -Z is the door side
	local base = at(h.x, h.z, if h.door == -1 then 0 else math.pi)
	local wide, deep, tall = h.hx * 2, h.hz * 2, 17
	local roof = ROOFS[index % #ROOFS + 1]
	local plaster = PLASTER[index % #PLASTER + 1]
	local door = 11
	box(base * CFrame.new(0, 0.5, 0), Vector3.new(wide, 1.2, deep), WOOD, Enum.Material.WoodPlanks, parent)
	box(
		base * CFrame.new(0, tall / 2, deep / 2 - 0.7),
		Vector3.new(wide, tall, 1.4),
		plaster,
		Enum.Material.Plaster,
		parent
	)
	for _, side in { -1, 1 } do
		box(
			base * CFrame.new(side * (wide / 2 - 0.7), tall / 2, 0),
			Vector3.new(1.4, tall, deep - 2.8),
			plaster,
			Enum.Material.Plaster,
			parent
		)
		local piece = (wide - door) / 2
		box(
			base * CFrame.new(side * (door / 2 + piece / 2), tall / 2, -deep / 2 + 0.7),
			Vector3.new(piece, tall, 1.4),
			plaster,
			Enum.Material.Plaster,
			parent
		)
		window(base, side * (door / 2 + piece / 2), 7, -deep / 2 - 0.1, true, parent)
		for _, z in { -deep / 2, deep / 2 } do
			box(
				base * CFrame.new(side * (wide / 2 - 0.5), tall / 2, z * 0.97),
				Vector3.new(1.8, tall, 1.8),
				BEAM,
				Enum.Material.Wood,
				parent
			)
		end
		window(
			base * CFrame.new(side * (wide / 2 + 0.1), 0, 0) * CFrame.Angles(0, -side * math.pi / 2, 0),
			0,
			7,
			0,
			true,
			parent
		)
		banner(
			(base * CFrame.new(side * (door / 2 + 2), 0, -deep / 2 - 3)).Position.X,
			(base * CFrame.new(side * (door / 2 + 2), 0, -deep / 2 - 3)).Position.Z,
			14,
			roof,
			parent
		)
		lightOn(
			trim(
				base * CFrame.new(side * (door / 2 + 0.8), 9, -deep / 2 - 0.6),
				Vector3.new(0.8, 1.2, 0.8),
				GLOW,
				Enum.Material.Neon,
				parent
			),
			14,
			0.8
		)
	end
	-- timber framing, stone footing and upper windows so the big walls are not blank
	for _, side in { -1, 1 } do
		local piece = (wide - door) / 2
		local mid = door / 2 + piece / 2
		trim(
			base * CFrame.new(side * mid, 1.6, -deep / 2 - 0.15),
			Vector3.new(piece, 3.2, 0.3),
			DARKSTONE,
			Enum.Material.Cobblestone,
			parent
		)
		trim(
			base * CFrame.new(side * (wide / 2 + 0.1), 1.6, 0),
			Vector3.new(0.3, 3.2, deep),
			DARKSTONE,
			Enum.Material.Cobblestone,
			parent
		)
		trim(
			base * CFrame.new(side * mid, 11, -deep / 2 - 0.2),
			Vector3.new(piece, 0.7, 0.3),
			BEAM,
			Enum.Material.Wood,
			parent
		)
		trim(
			base * CFrame.new(side * (wide / 2 + 0.15), 11, 0),
			Vector3.new(0.3, 0.7, deep),
			BEAM,
			Enum.Material.Wood,
			parent
		)
		window(base, side * mid, 14, -deep / 2 - 0.1, true, parent)
		for _, z in { -deep / 4, deep / 4 } do
			local face = base * CFrame.new(side * (wide / 2 + 0.1), 0, z) * CFrame.Angles(0, -side * math.pi / 2, 0)
			window(face, 0, 14, 0, z < 0, parent)
			trim(face * CFrame.new(5, 7, 0), Vector3.new(0.6, 14, 0.3), BEAM, Enum.Material.Wood, parent)
		end
	end
	box(base * CFrame.new(0, tall - 2, -deep / 2 + 0.7), Vector3.new(door, 4, 1.4), BEAM, Enum.Material.Wood, parent)
	trim(
		base * CFrame.new(0, 0.3, -deep / 2 - 2),
		Vector3.new(door + 4, 0.6, 4),
		DARKSTONE,
		Enum.Material.Slate,
		parent
	)
	box(base * CFrame.new(0, tall + 0.4, 0), Vector3.new(wide + 0.6, 0.8, deep + 0.6), BEAM, Enum.Material.Wood, parent)
	gable(base * CFrame.new(0, tall + 0.8, 0), wide, deep, math.min(15, deep * 0.4), roof, parent)

	local board = trim(
		base * CFrame.new(0, tall - 2, -deep / 2 - 0.3),
		Vector3.new(door + 6, 3, 0.4),
		BEAM,
		Enum.Material.Wood,
		parent
	)
	local gui = Instance.new("SurfaceGui")
	gui.Face, gui.SizingMode, gui.PixelsPerStud = Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.PixelsPerStud, 40
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency, label.Size = 1, UDim2.fromScale(1, 1)
	label.Text, label.TextScaled, label.Font = h.name, true, Enum.Font.Antique
	label.TextColor3 = Color3.fromRGB(255, 236, 180)
	label.Parent = gui
	gui.Parent = board

	trim(base * CFrame.new(0, 1.15, 2), Vector3.new(door, 0.1, deep - 10), roof, Enum.Material.Fabric, parent)
	chandelier(base * CFrame.new(0, tall - 1, 0), parent)
	local back = deep / 2 - 2.6
	for _, side in { -1, 1 } do
		for _, z in { -deep / 4, deep / 4 } do
			box(
				base * CFrame.new(side * (wide / 2 - 2), tall / 2, z),
				Vector3.new(1.2, tall, 1.2),
				BEAM,
				Enum.Material.Wood,
				parent
			)
			trim(
				base * CFrame.new(side * (wide / 2 - 1.55), 10, z + 4),
				Vector3.new(0.2, 7, 4),
				roof,
				Enum.Material.Fabric,
				parent
			)
		end
		local corner = (base * CFrame.new(side * (wide / 2 - 4), 0, -deep / 2 + 4)).Position
		barrel(corner.X, corner.Z, parent)
		local inner = (base * CFrame.new(side * (wide / 2 - 4), 0, back - 1)).Position
		crate(inner.X, inner.Z, side, parent)
		trim(
			base * CFrame.new(side * 9, 1.4, -deep / 2 + 3),
			Vector3.new(2, 1.6, 2),
			ROOFS[4],
			Enum.Material.Brick,
			parent
		)
		ball(
			(base * CFrame.new(side * 9, 3, -deep / 2 + 3)).Position,
			2.6,
			Color3.fromRGB(76, 134, 58),
			Enum.Material.Grass,
			parent
		)
	end
	for _, z in { -deep / 4, deep / 4 } do
		trim(base * CFrame.new(0, tall - 0.3, z), Vector3.new(wide - 2.8, 1, 1.4), BEAM, Enum.Material.Wood, parent)
	end
	if h.id == "guild" then
		box(base * CFrame.new(0, 2, back - 5), Vector3.new(14, 4, 2.4), BEAM, Enum.Material.WoodPlanks, parent)
		trim(base * CFrame.new(0, 9, back + 0.9), Vector3.new(16, 9, 0.4), WOOD, Enum.Material.Wood, parent)
		for i = 0, 8 do
			trim(
				base * CFrame.new(-6 + i % 5 * 3, 7.5 + i // 5 * 3.2, back + 0.6),
				Vector3.new(2.2, 2.6, 0.2),
				Color3.fromRGB(240, 228, 196),
				Enum.Material.SmoothPlastic,
				parent
			)
		end
		for _, x in { -18, 18 } do
			table_(base * CFrame.new(x, 0, -4), parent)
			table_(base * CFrame.new(x, 0, 10), parent)
		end
	elseif h.id == "smithy" then
		box(base * CFrame.new(-12, 3, back - 2), Vector3.new(8, 6, 6), DARKSTONE, Enum.Material.Brick, parent)
		lightOn(
			trim(
				base * CFrame.new(-12, 2.6, back - 5.1),
				Vector3.new(4, 2.6, 0.3),
				Color3.fromRGB(255, 120, 40),
				Enum.Material.Neon,
				parent
			),
			20,
			1.5
		)
		box(base * CFrame.new(-12, 11, back - 1), Vector3.new(4, 10, 3), DARKSTONE, Enum.Material.Brick, parent)
		box(base * CFrame.new(-9, 1.4, 0), Vector3.new(1.8, 1.8, 1.8), WOOD, Enum.Material.Wood, parent)
		box(base * CFrame.new(-9, 2.8, 0), Vector3.new(4, 1, 1.6), IRON, Enum.Material.Metal, parent)
		for i = 0, 5 do
			trim(
				base * CFrame.new(6 + i * 2.2, 8, back + 0.6),
				Vector3.new(0.5, 6, 0.2),
				Color3.fromRGB(206, 214, 224),
				Enum.Material.Metal,
				parent
			)
			trim(
				base * CFrame.new(6 + i * 2.2, 5.2, back + 0.5),
				Vector3.new(1.4, 0.4, 0.3),
				BEAM,
				Enum.Material.Wood,
				parent
			)
		end
		for _, x in { 14, 17 } do
			barrel(
				(base * CFrame.new(x, 0, back - 6)).Position.X,
				(base * CFrame.new(x, 0, back - 6)).Position.Z,
				parent
			)
		end
	elseif h.id == "tavern" or h.id == "inn" or h.id == "bakery" then
		box(
			base * CFrame.new(wide / 4, 2, back - 5),
			Vector3.new(wide / 2 - 6, 4, 2.4),
			WOOD,
			Enum.Material.WoodPlanks,
			parent
		)
		shelf(base * CFrame.new(wide / 4, 0, back), parent)
		box(base * CFrame.new(-wide / 4, 3, back), Vector3.new(8, 6, 2.6), DARKSTONE, Enum.Material.Brick, parent)
		lightOn(
			trim(
				base * CFrame.new(-wide / 4, 2, back - 1.4),
				Vector3.new(4, 2.4, 0.3),
				Color3.fromRGB(255, 130, 50),
				Enum.Material.Neon,
				parent
			),
			18,
			1.2
		)
		for _, x in { -wide / 3.2, wide / 3.2 } do
			table_(base * CFrame.new(x, 0, -deep / 6), parent)
		end
		table_(base * CFrame.new(-wide / 3.2, 0, deep / 8), parent)
		if h.id == "bakery" then
			for i = 0, 6 do
				ball(
					(base * CFrame.new(wide / 4 - 6 + i * 2, 4.5, back - 5)).Position,
					1.3,
					Color3.fromRGB(214, 156, 84),
					Enum.Material.Sand,
					parent
				)
			end
		end
	elseif h.id == "library" then
		for _, x in { -14, -6, 6, 14 } do
			shelf(base * CFrame.new(x, 0, back), parent)
		end
		for _, side in { -1, 1 } do
			shelf(base * CFrame.new(side * (wide / 2 - 2.4), 0, 0) * CFrame.Angles(0, side * math.pi / 2, 0), parent)
		end
		table_(base * CFrame.new(-7, 0, 0), parent)
		table_(base * CFrame.new(7, 0, 0), parent)
	else
		box(base * CFrame.new(0, 2, back - 5), Vector3.new(12, 4, 2.4), WOOD, Enum.Material.WoodPlanks, parent)
		shelf(base * CFrame.new(-8, 0, back), parent)
		shelf(base * CFrame.new(8, 0, back), parent)
		for i, x in { -wide / 3, wide / 3 } do
			crate((base * CFrame.new(x, 0, -6)).Position.X, (base * CFrame.new(x, 0, -6)).Position.Z, i, parent)
			barrel((base * CFrame.new(x, 0, 2)).Position.X, (base * CFrame.new(x, 0, 2)).Position.Z, parent)
		end
	end
end

-- city ------------------------------------------------------------------------

local function walls()
	local w = group("Walls", true)
	local function piece(a: Vector3, b: Vector3)
		local length = (b - a).Magnitude
		local middle = (a + b) / 2
		local y = ground(middle.X, middle.Z)
		-- no wall across the harbour mouth or the canal
		if y < Map.GROUND + 1 then
			return
		end
		local frame = CFrame.lookAt(Vector3.new(middle.X, y, middle.Z), Vector3.new(b.X, y, b.Z))
		local scale = Vector3.new(length / 24, 1, 1)
		if Kit.has("Wall") then
			local turned = frame * CFrame.Angles(0, math.pi / 2, 0)
			Kit.place("Wall", turned, w, scale)
			Kit.collide("Wall", turned, w, scale)
			-- footing, so a step in the ground never shows daylight
			box(frame * CFrame.new(0, -10, 0), Vector3.new(7, 20, length), DARKSTONE, Enum.Material.Brick, w)
			return
		end
		box(frame * CFrame.new(0, 6, 0), Vector3.new(7, 40, length), STONE, Enum.Material.Brick, w)
	end
	local function tower(x: number, z: number)
		local y = ground(x, z)
		if y < Map.GROUND + 1 then
			return
		end
		if Kit.has("WallTower") then
			local origin = CFrame.new(x, y, z)
			Kit.place("WallTower", origin, w)
			Kit.collide("WallTower", origin, w)
			box(CFrame.new(x, y - 10, z), Vector3.new(18, 20, 18), DARKSTONE, Enum.Material.Brick, w)
			return
		end
		cylinder(Vector3.new(x, y - 1, z), 40, 20, STONE, Enum.Material.Brick, w)
	end
	-- the north gate, where the country road leaves
	local gx, gz = -260, 1622
	local corners = Map.town
	for i, a in corners do
		local b = corners[i % #corners + 1]
		local from, to = Vector3.new(a[1], 0, a[2]), Vector3.new(b[1], 0, b[2])
		local count = math.max(1, math.round((to - from).Magnitude / 24))
		for k = 1, count do
			local p0, p1 = from:Lerp(to, (k - 1) / count), from:Lerp(to, k / count)
			local middle = (p0 + p1) / 2
			if (middle - Vector3.new(gx, 0, gz)).Magnitude > 26 then
				piece(p0, p1)
			end
		end
		tower(a[1], a[2])
		local far = (to - from).Magnitude
		for d = 220, far - 160, 220 do
			local p = from:Lerp(to, d / far)
			if (p - Vector3.new(gx, 0, gz)).Magnitude > 60 then
				tower(p.X, p.Z)
			end
		end
		task.wait()
	end
	for _, side in { -1, 1 } do
		tower(gx + side * 30, gz + side * 4)
		banner(gx + side * 14, gz - 14, 18, ROOFS[1], w)
	end
	if Kit.has("Gate") then
		local frame = CFrame.new(gx, ground(gx, gz), gz)
		Kit.place("Gate", frame, w)
		Kit.collide("Gate", frame, w)
	end
end

local WATER = "rbxassetid://115081210428144"

-- a stream of water arcing from one point to another
local function pour(from: Vector3, to: Vector3, rise: number, wide: number, spread: number, parent: Instance): Beam
	local flat = Vector3.new(to.X - from.X, 0, to.Z - from.Z)
	local out = if flat.Magnitude > 0.01 then flat.Unit else Vector3.xAxis
	local first = (out + Vector3.yAxis * rise).Unit
	local anchor = trim(CFrame.new(from), Vector3.one * 0.2, STONE, Enum.Material.SmoothPlastic, parent)
	anchor.Transparency = 1
	local ends = {
		CFrame.fromMatrix(from, first, first:Cross(out:Cross(Vector3.yAxis)).Unit),
		CFrame.fromMatrix(to, -Vector3.yAxis, out),
	}
	local points = {}
	for i, world_ in ends do
		local point = Instance.new("Attachment")
		point.CFrame = anchor.CFrame:ToObjectSpace(world_)
		point.Parent = anchor
		points[i] = point
	end
	local reach = (to - from).Magnitude
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = points[1], points[2]
	beam.CurveSize0, beam.CurveSize1 = reach * 0.25, reach * 0.4
	beam.Width0, beam.Width1 = wide, spread
	beam.Texture, beam.TextureMode = WATER, Enum.TextureMode.Wrap
	beam.TextureLength, beam.TextureSpeed = reach * 0.6, 1.1
	beam.Color = ColorSequence.new(Color3.fromRGB(196, 232, 255))
	beam.Transparency = NumberSequence.new(0.12, 0.3)
	beam.LightEmission, beam.LightInfluence = 0.25, 0.6
	beam.FaceCamera, beam.Segments = true, 20
	beam.Parent = anchor
	return beam
end

local function fountain(x: number, y: number, z: number, parent: Instance)
	local origin = CFrame.new(x, y, z)
	local made = Kit.place("Fountain", origin, parent)
	Kit.collide("Fountain", origin, parent)
	Kit.place("FountainWater", origin, parent).Body.Transparency = 0.2
	local function on(a: number, r: number, h: number): Vector3
		return Vector3.new(x + math.cos(a) * r, y + h, z + math.sin(a) * r)
	end
	for i = 0, 13 do
		local a = i / 14 * math.pi * 2
		pour(on(a, 7.3, 9), on(a, 10.6, 1.8), 0.5, 1.6, 2.4, parent)
		if i % 2 == 0 then
			local splash = Instance.new("ParticleEmitter")
			splash.Color = ColorSequence.new(Color3.fromRGB(220, 244, 255))
			splash.Size, splash.Transparency = NumberSequence.new(0.35, 0.1), NumberSequence.new(0.3, 1)
			splash.Lifetime, splash.Rate, splash.Speed = NumberRange.new(0.4, 0.6), 14, NumberRange.new(3, 5)
			splash.Acceleration, splash.SpreadAngle = Vector3.new(0, -18, 0), Vector2.new(50, 50)
			local spot = trim(CFrame.new(on(a, 10.6, 1.8)), Vector3.one * 0.2, STONE, Enum.Material.Marble, parent)
			spot.Transparency = 1
			splash.Parent = spot
		end
	end
	for i = 0, 7 do
		local a = i / 8 * math.pi * 2 + 0.2
		pour(on(a, 3.9, 14.4), on(a, 5.6, 8.7), 0.5, 1, 1.5, parent)
	end
	for i = 0, 5 do
		local a = i / 6 * math.pi * 2
		pour(on(a, 0.4, 18.6), on(a, 2.8, 14.1), 2.6, 0.5, 0.9, parent)
	end
	lightOn(made.Body, 34, 0.8)
	local glow = made.Body:FindFirstChildOfClass("PointLight") :: PointLight
	glow.Color = Color3.fromRGB(130, 200, 255)
end

local function plaza()
	local p = group("Plaza")
	local x, z = Map.PLAZA.x, Map.PLAZA.z
	local y = ground(x, z)
	cylinder(Vector3.new(x, y - 0.6, z), 1.4, 46, STONE, Enum.Material.Marble, p)
	fountain(x, y + 0.8, z, p)
	for i = 0, 7 do
		local a = i / 8 * math.pi * 2 + math.pi / 8
		local px, pz = x + math.cos(a) * 33, z + math.sin(a) * 33
		if Map.roadDistance(px, pz) > 6 then
			if i % 2 == 0 then
				bench(px, pz, -a + math.pi / 2, p)
			else
				stall(px, pz, -a - math.pi / 2, ROOFS[i % #ROOFS + 1], p)
			end
		end
		lamp(x + math.cos(a) * 40, z + math.sin(a) * 40, p)
	end
end

local function city()
	local houses = group("Houses")
	for i, b in Map.buildings() do
		house(b, houses)
		if i % 25 == 0 then
			task.wait()
		end
	end
	local halls = group("Halls")
	for i, h in Map.halls do
		hall(h, i, halls)
		task.wait()
	end
	walls()
	plaza()

	local props = group("CityProps")
	local c = Map.CITY
	local function openAt(x: number, z: number, room: number): boolean
		if not Map.inCity(x, z) or Map.material(x, z) == "Water" or ground(x, z) < Map.GROUND + 1 then
			return false
		end
		if Map.roadDistance(x, z) < 8 or (x - Map.PLAZA.x) ^ 2 + (z - Map.PLAZA.z) ^ 2 < 66 ^ 2 then
			return false
		end
		for _, b in Map.buildings() do
			if math.abs(x - b.x) < b.hx + room and math.abs(z - b.z) < b.hz + room then
				return false
			end
		end
		for _, h in Map.halls do
			if math.abs(x - h.x) < h.hx + room + 2 and math.abs(z - h.z) < h.hz + room + 2 then
				return false
			end
		end
		return true
	end
	-- lamps down every street
	for r, road in Map.roads do
		if Map.widths[r] >= 13 then
			for i = 1, #road - 1 do
				local a, b = Vector2.new(road[i][1], road[i][2]), Vector2.new(road[i + 1][1], road[i + 1][2])
				local length = (b - a).Magnitude
				if length > 20 and Map.inCity(a.X, a.Y) and Map.inCity(b.X, b.Y) then
					local unit = (b - a).Unit
					local side = Vector2.new(-unit.Y, unit.X) * (Map.widths[r] / 2 + 1.2)
					for d = 20, length - 16, 42 do
						local p = a + unit * d + side
						lamp(p.X, p.Y, props)
					end
				end
			end
		end
		task.wait()
	end
	-- whatever space is left gets trees, crates, barrels and benches
	local n = 0
	for x = c.x0 + 12, c.x1 - 12, 26 do
		for z = c.z0 + 12, c.z1 - 12, 26 do
			local px, pz = x + math.noise(x / 7, z / 7, 1.5) * 5, z + math.noise(x / 7, z / 7, 9.5) * 5
			if openAt(px, pz, 2) then
				n += 1
				if n % 7 == 0 then
					leafTree(px, pz, 0.7, n, if n % 21 == 0 then "blossom" else "tree", props)
				elseif n % 5 == 0 then
					barrel(px, pz, props)
				elseif n % 5 == 1 then
					crate(px, pz, n, props)
				elseif n % 17 == 0 then
					bench(px, pz, n, props)
				elseif Kit.has("Bush") then
					Kit.place("Bush", at(px, pz, n), props, Vector3.one * 0.6)
				else
					ball(
						Vector3.new(px, ground(px, pz) + 0.6, pz),
						2.4,
						Color3.fromRGB(72, 126, 56),
						Enum.Material.Grass,
						props
					)
				end
			end
		end
		task.wait()
	end
	for _, z in { 290, 380, 470, 600, 690 } do
		banner(-13, z, 16, ROOFS[2], props)
		banner(12, z, 16, ROOFS[2], props)
	end
	for i, x in { -72, -54, -36, 36, 54, 72 } do
		stall(x, 510 - 1, 0, ROOFS[i % #ROOFS + 1], props)
	end
	for i, z in { 636, 658, 680 } do
		stall(-17, z, -math.pi / 2, ROOFS[(i + 1) % #ROOFS + 1], props)
		stall(17, z, math.pi / 2, ROOFS[(i + 3) % #ROOFS + 1], props)
	end
	-- training yard and the spawn square
	local yard = group("TrainingYard")
	trim(
		at(52, 738) * CFrame.new(0, 0.1, 0),
		Vector3.new(52, 0.3, 30),
		Color3.fromRGB(190, 164, 120),
		Enum.Material.Sand,
		yard
	)
	for _, x in { 27, 77 } do
		for _, z in { 724, 752 } do
			banner(x, z, 9, ROOFS[1], yard)
		end
	end
	for _, side in { -1, 1 } do
		lamp(side * 14, 762, yard)
		leafTree(side * 22, 772, 1.1, side, "blossom", yard)
		bench(side * 16, 748, side * math.pi / 2, yard)
	end
	cylinder(
		Vector3.new(Map.spawn[1], ground(Map.spawn[1], Map.spawn[2]) - 0.8, Map.spawn[2]),
		1.1,
		18,
		STONE,
		Enum.Material.Marble,
		yard
	)
end

-- countryside -----------------------------------------------------------------

-- a piece from the ruin set, sunk a little so it sits in uneven ground
local function ruin(name: string, x: number, z: number, turn: number, parent: Instance, scale: number?)
	local origin = CFrame.new(x, ground(x, z) - 0.4, z) * CFrame.Angles(0, turn, 0)
	local made = Kit.place(name, origin, parent, Vector3.one * (scale or 1))
	Kit.collide(name, origin, parent, Vector3.one * (scale or 1))
	if made.Glow then
		lightOn(made.Glow, 16, 1);
		(made.Glow:FindFirstChildOfClass("PointLight") :: PointLight).Color = made.Glow.Color
	end
end

local function pillar(x: number, z: number, height: number, parent: Instance, broken: boolean?)
	if Kit.has("RuinColumn") then
		local turn = math.noise(x / 9, z / 9, 2) * 6
		ruin(if broken then "RuinColumn" else "RuinPillar", x, z, turn, parent, height / 18)
		return
	end
	local y = ground(x, z)
	local h = if broken then height * (0.35 + math.abs(math.noise(x / 7, z / 7))) else height
	box(CFrame.new(x, y + 0.5, z), Vector3.new(5, 1.5, 5), STONE, Enum.Material.Limestone, parent)
	cylinder(Vector3.new(x, y, z), h, 3, STONE, Enum.Material.Limestone, parent)
	if broken then
		trim(
			CFrame.new(x, y + h, z) * CFrame.Angles(0.2, 0, 0.15),
			Vector3.new(3.4, 0.6, 3.4),
			MOSS,
			Enum.Material.Grass,
			parent
		)
	else
		box(CFrame.new(x, y + h + 0.5, z), Vector3.new(4.5, 1.5, 4.5), STONE, Enum.Material.Limestone, parent)
	end
end

local function arch(a: Vector3, b: Vector3, height: number, parent: Instance)
	if Kit.has("RuinArch") then
		local mid, span = (a + b) / 2, b - a
		ruin("RuinArch", mid.X, mid.Z, math.atan2(-span.Z, span.X), parent, span.Magnitude / 18)
		return
	end
	local y = math.max(ground(a.X, a.Z), ground(b.X, b.Z))
	local left, right = Vector3.new(a.X, y + height, a.Z), Vector3.new(b.X, y + height, b.Z)
	local apex = (left + right) / 2 + Vector3.new(0, (right - left).Magnitude * 0.45, 0)
	pillar(a.X, a.Z, height, parent)
	pillar(b.X, b.Z, height, parent)
	for _, from in { left, right } do
		local mid = (from + apex) / 2 + Vector3.new(0, 1.2, 0)
		for _, span in { { from, mid }, { mid, apex } } do
			box(
				CFrame.lookAt((span[1] + span[2]) / 2, span[2]),
				Vector3.new(2.6, 2, (span[2] - span[1]).Magnitude + 1),
				STONE,
				Enum.Material.Limestone,
				parent
			)
		end
	end
end

local function sign(x: number, z: number, text: string, parent: Instance)
	local y = ground(x, z)
	box(CFrame.new(x, y + 3, z), Vector3.new(0.8, 6, 0.8), WOOD, Enum.Material.Wood, parent)
	local board = box(CFrame.new(x, y + 6, z), Vector3.new(10, 2.8, 0.5), WOOD, Enum.Material.WoodPlanks, parent)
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

local function bridges()
	local b = group("Bridges", true)
	local function span(a: Vector3, c: Vector3, width: number)
		local length = (c - a).Magnitude
		local frame = CFrame.lookAt((a + c) / 2, c)
		box(frame * CFrame.new(0, -0.6, 0), Vector3.new(width, 1.2, length + 3), STONE, Enum.Material.Cobblestone, b)
		for _, side in { -1, 1 } do
			local edge = frame * CFrame.new(side * (width / 2 - 0.6), 0, 0)
			box(edge * CFrame.new(0, 1.4, 0), Vector3.new(1.2, 2.8, length), STONE, Enum.Material.Brick, b)
			for d = -length / 2, length / 2, 40 do
				box(edge * CFrame.new(0, 1.8, d), Vector3.new(2.2, 4.4, 2.2), DARKSTONE, Enum.Material.Brick, b)
			end
		end
		for d = -length / 2 + 40, length / 2 - 30, 70 do
			local p = (frame * CFrame.new(0, 0, d)).Position
			local bed = ground(p.X, p.Z)
			if p.Y - bed > 8 then
				box(
					CFrame.lookAlong(
						Vector3.new(p.X, (p.Y + bed) / 2 - 3, p.Z),
						frame.LookVector * Vector3.new(1, 0, 1)
					),
					Vector3.new(width - 3, p.Y - bed + 4, 5),
					DARKSTONE,
					Enum.Material.Brick,
					b
				)
			end
		end
	end
	for r, road in Map.roads do
		for i = 1, #road - 1 do
			local from, to = Vector2.new(road[i][1], road[i][2]), Vector2.new(road[i + 1][1], road[i + 1][2])
			local length = (to - from).Magnitude
			local last, open = from, false
			for d = 0, length + 4, 4 do
				local p = from + (to - from) * math.min(1, d / math.max(length, 1))
				if Land.chasm(p.X, p.Y) then
					open = true
				else
					if open then
						local unit = (p - last).Unit
						local a, c = last - unit * 6, p + unit * 6
						span(
							Vector3.new(a.X, ground(a.X, a.Y) + 0.3, a.Y),
							Vector3.new(c.X, ground(c.X, c.Y) + 0.3, c.Y),
							Map.widths[r] + 2
						)
						open = false
					end
					last = p
				end
			end
		end
	end
end

local function cottage(x: number, z: number, turn: number, style: number, parent: Instance)
	house({ x = x, z = z, hx = 12.5, hz = 11.5, turn = turn, storeys = 1, style = style }, parent)
end

local function windmill(x: number, z: number, parent: Instance)
	local y = ground(x, z)
	for i = 0, 4 do
		cylinder(
			Vector3.new(x, y + i * 8, z),
			8,
			20 - i * 2,
			if i % 2 == 0 then STONE else PLASTER[1],
			Enum.Material.Brick,
			parent
		)
	end
	for i = 0, 2 do
		cylinder(Vector3.new(x, y + 40 + i * 3, z), 3, 14 - i * 4, ROOFS[1], Enum.Material.Slate, parent)
	end
	local hub = CFrame.new(x, y + 36, z + 9)
	ball(hub.Position, 3, BEAM, Enum.Material.Wood, parent)
	for i = 0, 3 do
		local blade = hub * CFrame.Angles(0, 0, i * math.pi / 2 + 0.4)
		trim(blade * CFrame.new(0, 12, 0.6), Vector3.new(0.7, 24, 0.7), BEAM, Enum.Material.Wood, parent)
		trim(blade * CFrame.new(2.4, 14, 0.6), Vector3.new(4.4, 18, 0.2), PLASTER[1], Enum.Material.Fabric, parent)
	end
end

local function camp(x: number, z: number, parent: Instance)
	for i = 0, 2 do
		local a = i * 2.1
		local px, pz = x + math.cos(a) * 11, z + math.sin(a) * 11
		gable(at(px, pz, -a + math.pi / 2), 7, 8, 5.5, ROOFS[i % #ROOFS + 1], parent)
	end
	local y = ground(x, z)
	for i = 0, 5 do
		trim(
			CFrame.new(x + math.cos(i) * 2, y + 0.4, z + math.sin(i) * 2),
			Vector3.one * 1.1,
			DARKSTONE,
			Enum.Material.Slate,
			parent
		)
	end
	local fire = ball(Vector3.new(x, y + 1.2, z), 1.8, Color3.fromRGB(255, 130, 40), Enum.Material.Neon, parent)
	lightOn(fire, 24, 1.6)
	local flames = Instance.new("Fire")
	flames.Size, flames.Heat = 4, 8
	flames.Parent = fire
	crate(x + 7, z + 2, 0.4, parent)
	barrel(x - 6, z - 4, parent)
end

local function watchtower(x: number, z: number, parent: Instance)
	local y = ground(x, z)
	if Kit.has("Watch") then
		local made = Kit.place("Watch", at(x, z), parent)
		Kit.collide("Watch", at(x, z), parent)
		lightOn(made.Glow, 30, 1.2)
		return
	end
	for _, dx in { -5, 5 } do
		for _, dz in { -5, 5 } do
			box(CFrame.new(x + dx, y + 14, z + dz), Vector3.new(1.4, 28, 1.4), WOOD, Enum.Material.Wood, parent)
		end
	end
	box(CFrame.new(x, y + 28, z), Vector3.new(15, 1, 15), WOOD, Enum.Material.WoodPlanks, parent)
	for _, side in { -7, 7 } do
		trim(CFrame.new(x + side, y + 30.5, z), Vector3.new(0.6, 3, 14), WOOD, Enum.Material.WoodPlanks, parent)
		trim(CFrame.new(x, y + 30.5, z + side), Vector3.new(14, 3, 0.6), WOOD, Enum.Material.WoodPlanks, parent)
	end
	gable(CFrame.new(x, y + 35, z), 13, 14, 7, ROOFS[4], parent)
end

local function countryside()
	local land = group("Landmarks")
	for _, s in
		{
			{ -244, 1570, "City of Aster" },
			{ -244, 1520, "<- Orchard" },
			{ -136, 1262, "Slime Meadow ->" },
			{ 216, 812, "<- Boar Woods" },
			{ 216, 776, "Cathedral ->" },
			{ -134, -912, "<- Wolf Ridge" },
			{ 316, -1512, "Cloister ->" },
			{ 24, -2060, "Tower Gate" },
		}
	do
		sign(s[1] :: number, s[2] :: number, s[3] :: string, land)
	end
	-- lamps and fences along the country roads
	for r, road in Map.roads do
		if Map.widths[r] >= 8 then
			for i = 1, #road - 1 do
				local a, b = Vector2.new(road[i][1], road[i][2]), Vector2.new(road[i + 1][1], road[i + 1][2])
				if Map.inCity(a.X, a.Y) or Map.inCity(b.X, b.Y) then
					continue
				end
				local unit, length = (b - a).Unit, (b - a).Magnitude
				local side = Vector2.new(-unit.Y, unit.X) * (Map.widths[r] / 2 + 3)
				for d = 12, length - 8, 11 do
					local p = a + unit * d + side * (if i % 2 == 0 then 1 else -1)
					if Land.chasm(p.X, p.Y) or ground(p.X, p.Y) < Map.GROUND + 0.5 then
						continue
					end
					if d % 66 < 11 then
						lamp(p.X, p.Y, land)
					else
						local frame = CFrame.lookAt(
							Vector3.new(p.X, ground(p.X, p.Y), p.Y),
							Vector3.new(p.X + unit.X, ground(p.X, p.Y), p.Y + unit.Y)
						)
						box(frame * CFrame.new(0, 1.6, 0), Vector3.new(0.7, 3.2, 0.7), WOOD, Enum.Material.Wood, land)
						trim(frame * CFrame.new(0, 2.4, 0), Vector3.new(0.35, 0.5, 11), WOOD, Enum.Material.Wood, land)
					end
				end
			end
		end
		task.wait()
	end
	bridges()

	local farm = group("Farm")
	local orchard = Map.areas.orchard
	for gx = -36, 36, 12 do
		for gz = -34, 34, 7 do
			local x, z = orchard.x + gx, orchard.z + gz
			if Map.roadDistance(x, z) > 9 then
				local y = ground(x, z)
				trim(
					CFrame.new(x, y + 1.6, z),
					Vector3.new(0.5, 1.2, 0.5),
					Color3.fromRGB(90, 160, 60),
					Enum.Material.Grass,
					farm
				)
				ball(Vector3.new(x, y + 0.8, z), 1.1, Color3.fromRGB(255, 140, 40), Enum.Material.SmoothPlastic, farm)
			end
		end
	end
	windmill(orchard.x - 72, orchard.z + 40, farm)
	windmill(-1050, 1500, farm)
	windmill(620, 1520, farm)
	for i, spot in { { -660, 1420 }, { -780, 1380 }, { -640, 1250 } } do
		cottage(spot[1], spot[2], i * 1.3, i * 11, farm)
	end
	for i = 0, 14 do
		local x, z = -860 + (i % 5) * 9, 1440 + i // 5 * 9
		cylinder(Vector3.new(x, ground(x, z), z), 3.4, 5, Color3.fromRGB(220, 188, 96), Enum.Material.Sand, farm)
	end
	-- hamlets and camps out on the roads
	local hamlets = group("Hamlets")
	for i, spot in
		{
			{ -186, 1270, -1.6 },
			{ -110, 1190, 1.6 },
			{ 240, 830, -1.6 },
			{ -1330, 1530, 0.4 },
			{ -340, 730, -0.6 },
			{ 560, 420, 2.4 },
			{ 620, 1250, -2.2 },
			{ -2000, 1440, 0.9 },
		}
	do
		cottage(spot[1], spot[2], spot[3], i * 13 + 3, hamlets)
		barrel(spot[1] + 12, spot[2] + 8, hamlets)
		lamp(spot[1] - 12, spot[2] - 8, hamlets)
	end
	for _, spot in { { 320, 900 }, { -600, 820 }, { 700, -150 }, { -900, -1000 }, { 1300, -1650 }, { -1500, 1300 } } do
		camp(spot[1], spot[2], land)
		task.wait()
	end
	for _, spot in { { -320, 1500 }, { 60, -2150 }, { 260, -760 }, { -2100, 700 }, { 1100, 600 }, { 900, 1500 } } do
		watchtower(spot[1], spot[2], land)
	end
	-- old ruins and standing stones scattered between the sights
	for n, spot in
		{
			{ -500, 250 },
			{ 900, -200 },
			{ -1600, -900 },
			{ 1500, -1400 },
			{ 500, -1800 },
			{ -700, -1900 },
			{ 1100, 900 },
			{ -1900, 500 },
		}
	do
		local x, z = spot[1], spot[2]
		for i = -1, 1 do
			local a = n + i * 0.8
			ruin("Rune", x + math.sin(a) * 13, z + math.cos(a) * 13, a, land, 1 + (i + n) % 3 * 0.25)
		end
		pillar(x - 14, z + 8, 16, land, true)
		pillar(x + 15, z + 5, 18, land, n % 2 == 0)
		ruin("RuinFallen", x + 6, z - 12, n * 1.7, land)
		ruin("Rubble", x - 8, z - 9, n, land, 1.4)
		ruin("Rubble", x + 2, z + 4, n * 2.6, land)
		arch(Vector3.new(x - 9, 0, z + 22), Vector3.new(x + 9, 0, z + 22), 12, land)
	end

	local dock = group("Dock")
	for x = -2230, -2110, 4 do
		box(CFrame.new(x, Map.GROUND + 0.5, 1330), Vector3.new(3.8, 0.8, 10), WOOD, Enum.Material.WoodPlanks, dock)
		if x % 12 < 4 then
			for _, side in { -5, 5 } do
				box(CFrame.new(x, Map.GROUND - 3, 1330 + side), Vector3.new(1, 10, 1), WOOD, Enum.Material.Wood, dock)
			end
		end
	end
	-- boats in the harbour and the bay
	for i, spot in { { 250, 2900 }, { 520, 2760 }, { 620, 3150 }, { 80, 3350 }, { -2350, 1280 } } do
		local frame = CFrame.new(spot[1], Map.GROUND - 0.4, spot[2]) * CFrame.Angles(0, i * 1.7, 0)
		box(frame, Vector3.new(9, 1.6, 26), WOOD, Enum.Material.WoodPlanks, dock)
		for _, side in { -4.5, 4.5 } do
			trim(frame * CFrame.new(side, 1.6, 0), Vector3.new(0.9, 2.4, 26), BEAM, Enum.Material.Wood, dock)
		end
		trim(frame * CFrame.new(0, 16, 0), Vector3.new(1, 30, 1), BEAM, Enum.Material.Wood, dock)
		trim(frame * CFrame.new(0, 19, 5), Vector3.new(0.3, 18, 10), PLASTER[1], Enum.Material.Fabric, dock)
	end

	local quarry, q = group("Quarry"), Map.areas.quarry
	for i = 0, 22 do
		local a = i / 23 * math.pi * 2
		local x, z = q.x + math.cos(a) * (q.r - 6), q.z + math.sin(a) * (q.r - 6)
		if Map.roadDistance(x, z) > 16 then
			local tall = 9 + (i * 7) % 11
			box(
				CFrame.new(x, ground(x, z) + tall / 2 - 1, z) * CFrame.Angles(0, -a + math.pi / 2, 0),
				Vector3.new(16, tall, 12),
				Color3.fromRGB(122, 112, 104),
				Enum.Material.Rock,
				quarry
			)
		end
	end
	watchtower(q.x, q.z - 40, quarry)
	for i = 0, 7 do
		crate(q.x - 30 + i * 4, q.z + 40, i, quarry)
	end

	local meadow, m = group("Meadow"), Map.areas.meadow
	for i = 0, 46 do
		local a = i / 47 * math.pi * 2
		local x, z = m.x + math.cos(a) * m.r, m.z + math.sin(a) * m.r
		if Map.roadDistance(x, z) > 9 and ground(x, z) > Map.GROUND - 0.5 then
			local y = ground(x, z)
			box(CFrame.new(x, y + 2, z), Vector3.new(0.8, 4, 0.8), WOOD, Enum.Material.Wood, meadow)
			trim(
				CFrame.new(x, y + 2.8, z) * CFrame.Angles(0, -a, 0),
				Vector3.new(0.4, 0.6, 10),
				WOOD,
				Enum.Material.Wood,
				meadow
			)
		end
	end

	-- a roofless nave: arches and broken window walls, nothing left hanging
	local church, c = group("Cathedral", true), Map.areas.cathedral
	for i = -3, 2 do
		for _, side in { -1, 1 } do
			local x, z = c.x + side * 34, c.z + i * 22 + 11
			ruin(if (i + side) % 2 == 0 then "RuinArch" else "RuinWall", x, z, side * math.pi / 2, church)
			if i % 2 == 0 then
				ruin("Rubble", x - side * 6, z + 5, i + side, church, 1.3)
			end
		end
		task.wait()
	end
	ruin("RuinArch", c.x, c.z - 66, 0, church, 1.4)
	ruin("RuinWall", c.x - 26, c.z - 66, 0, church, 1.1)
	ruin("RuinWall", c.x + 26, c.z - 66, math.pi, church, 1.1)
	ruin("RuinFallen", c.x - 12, c.z + 20, 0.5, church)
	ruin("RuinFallen", c.x + 16, c.z - 34, 2.2, church)

	local cloister, k = group("Cloister"), Map.areas.cloister
	for i = -3, 3 do
		for _, side in { -1, 1 } do
			pillar(k.x + i * 20, k.z + side * 62, 18, cloister, (i + side) % 3 == 0)
			if i % 2 ~= 0 then
				pillar(k.x + side * 62, k.z + i * 20, 18, cloister, true)
			end
		end
	end

	local ridge, w = group("Ridge"), Map.areas.ridge
	for i = 0, 10 do
		local a = i / 11 * math.pi * 2
		local x, z = w.x + math.cos(a) * 66, w.z + math.sin(a) * 66
		if Map.roadDistance(x, z) > 9 then
			ruin("Rune", x, z, math.pi / 2 - a, ridge, 1.3 + i % 3 * 0.3)
		end
	end
end

-- too big to bake: each piece of the tower wears a Roblox material, which stays sharp at any size
local function giant(
	name: string,
	origin: CFrame,
	parent: Instance,
	colour: Color3,
	material: Enum.Material,
	scale: number?
): MeshPart
	local p = Kit.place(name, origin, parent, Vector3.one * (scale or 1)).Body
	for _, child in p:GetChildren() do
		if child:IsA("SurfaceAppearance") then
			child:Destroy()
		end
	end
	p.TextureID, p.Color, p.Material, p.CastShadow = "", colour, material, false
	return p
end

local BARK = Color3.fromRGB(86, 70, 62)
local DEADSTONE = Color3.fromRGB(112, 106, 118)
local MOSSGREEN = Color3.fromRGB(78, 108, 56)
local EERIE = Color3.fromRGB(176, 124, 255)

local function theTower()
	local t = group("Tower", true)
	local arena, a = group("TowerGate", true), Map.areas.arena
	for i = 0, 19 do
		local angle = i / 20 * math.pi * 2
		local x, z = a.x + math.cos(angle) * 80, a.z + math.sin(angle) * 80
		if Map.roadDistance(x, z) > 14 and z > a.z - 55 then
			pillar(x, z, 30, arena, i % 3 == 0)
		end
	end
	for _, z in { a.z + 40, a.z } do
		banner(-14, z, 24, ROOFS[2], arena)
		banner(12, z, 24, ROOFS[2], arena)
	end

	local x, z = Map.tower[1], Map.tower[2]
	local foot = CFrame.new(x, Map.TOWER_Y, z) * CFrame.Angles(0, math.pi, 0)
	local function lift(height: number, turn: number?): CFrame
		return foot * CFrame.new(0, height, 0) * CFrame.Angles(0, turn or 0, 0)
	end
	local rock, slate = Enum.Material.Rock, Enum.Material.Slate

	giant("Spire", foot, t, BARK, rock).CastShadow = true
	giant("SpireMoss", foot, t, MOSSGREEN, Enum.Material.Grass)
	giant("SpireGlow", foot, t, EERIE, Enum.Material.Neon)
	giant("Boughs", foot, t, BARK, rock)
	giant("BoughMoss", foot, t, MOSSGREEN, Enum.Material.Grass)
	giant("Crown", foot, t, BARK, rock)
	giant("Canopy", foot, t, Color3.fromRGB(44, 68, 56), Enum.Material.Grass)
	-- the trunk runs up past the clouds and thins into the sky
	for i = 0, 4 do
		local shaft = giant("Shaft", lift(630 + i * 610, i * 0.7), t, BARK, rock, 1 - i * 0.04)
		shaft.Transparency = math.max(0, i - 2) * 0.3
	end
	for i, level in { { 700, 1, 0.4 }, { 1420, 0.86, 2.3 }, { 2180, 0.72, 4.4 } } do
		local height, scale, turn = level[1], level[2], level[3]
		local origin = lift(height, turn)
		giant("Isle", origin, t, Color3.fromRGB(98, 88, 86), rock, scale)
		giant("IsleTop", origin, t, MOSSGREEN, Enum.Material.Grass, scale)
		giant("IsleRuin", origin, t, DEADSTONE, slate, scale)
		-- water spilling off the broken floors
		for k = 0, 2 do
			local angle = i * 2.1 + k * math.pi * 2 / 3
			local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
			local lip = Vector3.new(x, Map.TOWER_Y + height - 8, z) + out * 350 * scale
			local fall = pour(lip, lip + out * 60 - Vector3.new(0, 420, 0), 0, 24 * scale, 60 * scale, t)
			fall.TextureSpeed, fall.TextureLength, fall.FaceCamera = 0.3, 150, true
		end
		giant("Ring", lift(height + 370, i * 1.9), t, DEADSTONE, rock, scale)
	end

	-- the great gate: a whole floor could walk through it
	local gate = foot * CFrame.new(0, 0, -290)
	giant("Portal", gate, arena, DEADSTONE, slate).CastShadow = true
	giant("PortalTrim", gate, arena, Color3.fromRGB(112, 92, 68), Enum.Material.CorrodedMetal)
	giant("PortalDoor", gate, arena, Color3.fromRGB(46, 38, 56), Enum.Material.CorrodedMetal)
	giant("PortalGlow", gate, arena, EERIE, Enum.Material.Neon)
	giant("PortalRoots", gate, arena, BARK, rock).CastShadow = true
	giant("PortalMoss", gate, arena, MOSSGREEN, Enum.Material.Grass)
	for _, name in { "Skull", "SkullTeeth", "SkullHorn", "SkullSpikes" } do
		Kit.place(name, gate, arena)
	end
	local eyes = giant("SkullGlow", gate, arena, Color3.fromRGB(106, 40, 214), Enum.Material.Neon)
	lightOn(eyes, 40, 1);
	(eyes:FindFirstChildOfClass("PointLight") :: PointLight).Color = EERIE
	Kit.collide("Portal", gate, arena)
	local seal = trim(gate * CFrame.new(0, 190, -6), Vector3.one, DEADSTONE, Enum.Material.Slate, arena)
	seal.Transparency = 1
	lightOn(seal, 60, 3);
	(seal:FindFirstChildOfClass("PointLight") :: PointLight).Color = EERIE

	-- the trunk and its buttress roots are solid
	local function block(size: Vector3, cf: CFrame, round: boolean?)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.Transparency, p.CastShadow, p.CanTouch = "Collider", true, 1, false, false
		if round then
			p.Shape, p.Size = Enum.PartType.Cylinder, Vector3.new(size.Y, size.X, size.Z)
			p.CFrame = cf * CFrame.Angles(0, 0, math.pi / 2)
		else
			p.Size, p.CFrame = size, cf
		end
		p.Parent = t
	end
	block(Vector3.new(496, 500, 496), CFrame.new(x, 230, z), true)
	for _, degrees in { -12, 28, 58, 92, 125, 156, 192 } do
		local turned = CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(degrees), 0)
		block(Vector3.new(140, 90, 70), turned * CFrame.new(310, 40, 0))
	end
end

-- banks of fog round the rim, so the world fades out and never shows an edge
local function fogBanks()
	local m = group("Fog", true)
	for ring, layer in { { 3560, 70, 420, 0.35 }, { 3800, 150, 700, 0.15 }, { 4050, 260, 1100, 0 } } do
		local out, height, tall, clear = layer[1], layer[2], layer[3], layer[4]
		for side = 0, 3 do
			local turn = CFrame.Angles(0, side * math.pi / 2, 0)
			for along = -out, out - 1, 420 do
				local anchor = trim(
					CFrame.new(turn:PointToWorldSpace(Vector3.new(along + ring * 130 + 210, height, -out))),
					Vector3.one,
					STONE,
					Enum.Material.SmoothPlastic,
					m
				)
				anchor.Transparency = 1
				local points = {}
				for k, offset in { -520, 520 } do
					local point = Instance.new("Attachment")
					point.WorldCFrame = CFrame.fromMatrix(
						anchor.Position + turn:VectorToWorldSpace(Vector3.new(offset, 0, 0)),
						turn.RightVector,
						Vector3.yAxis
					)
					point.Parent = anchor
					points[k] = point
				end
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = points[1], points[2]
				beam.Texture, beam.TextureMode =
					"rbxasset://textures/particles/smoke_main.dds", Enum.TextureMode.Stretch
				beam.TextureLength, beam.TextureSpeed = 1, 0
				beam.Width0, beam.Width1 = tall, tall
				beam.FaceCamera = false
				beam.Color = ColorSequence.new(Color3.fromRGB(176, 192, 226))
				beam.Transparency = NumberSequence.new(clear)
				beam.LightInfluence, beam.LightEmission = 0.85, 0.1
				beam.Parent = anchor
			end
		end
	end
end

local function wilds()
	local trees, small = group("Trees"), group("Plants")
	local petals = {
		Color3.fromRGB(255, 214, 90),
		Color3.fromRGB(236, 130, 190),
		Color3.fromRGB(150, 170, 255),
		Color3.new(1, 1, 1),
	}
	for n, prop in Map.scatter() do
		local s, y = prop.scale, ground(prop.x, prop.z)
		if prop.kind == "tree" or prop.kind == "pine" or prop.kind == "blossom" then
			leafTree(prop.x, prop.z, s, prop.turn, prop.kind, trees)
		elseif prop.kind == "rock" and Kit.has("Rock") then
			local made = Kit.place("Rock", at(prop.x, prop.z, prop.turn), small, Vector3.one * s * 0.85)
			Kit.solid(made.Body, Enum.CollisionFidelity.Hull)
		elseif prop.kind == "bush" and Kit.has("Bush") then
			Kit.place("Bush", at(prop.x, prop.z, prop.turn), small, Vector3.one * s)
		elseif prop.kind == "rock" then
			box(
				CFrame.new(prop.x, y + s, prop.z) * CFrame.Angles(prop.turn * 0.1, prop.turn, 0.2),
				Vector3.new(5, 3.5, 4) * s,
				Color3.fromRGB(128, 126, 120),
				Enum.Material.Slate,
				small
			)
		elseif prop.kind == "bush" then
			ball(Vector3.new(prop.x, y + 0.8, prop.z), 3.6 * s, Color3.fromRGB(70, 122, 58), Enum.Material.Grass, small)
			ball(
				Vector3.new(prop.x + 1.6 * s, y + 0.5, prop.z + s),
				2.4 * s,
				Color3.fromRGB(88, 140, 62),
				Enum.Material.Grass,
				small
			)
		else
			for i = 0, 4 do
				local angle = prop.turn + i * 2.4
				local px, pz = prop.x + math.cos(angle) * i, prop.z + math.sin(angle) * i
				ball(
					Vector3.new(px, ground(px, pz) + 1.4, pz),
					0.7,
					petals[n % #petals + 1],
					Enum.Material.SmoothPlastic,
					small
				)
			end
		end
		if n % 80 == 0 then
			task.wait()
		end
	end
end

local Builder = {}

-- relight without repainting the whole floor
Builder.light = sky

function Builder.build(): number
	local old = workspace:FindFirstChild("World")
	if old then
		old:Destroy()
	end
	world = Instance.new("Folder")
	world.Name = "World"
	world.Parent = workspace
	sky()
	paintTerrain()
	city()
	countryside()
	theTower()
	fogBanks()
	wilds()
	local spawn = workspace:FindFirstChildWhichIsA("SpawnLocation", true)
	if spawn then
		spawn.CFrame = CFrame.lookAt(
			Vector3.new(Map.spawn[1], ground(Map.spawn[1], Map.spawn[2]) + 0.25, Map.spawn[2]),
			Vector3.new(Map.spawn[1], ground(Map.spawn[1], Map.spawn[2]) + 0.25, Map.spawn[2] - 10)
		)
	end
	return #world:GetDescendants()
end

return Builder
