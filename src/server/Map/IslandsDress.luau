--!strict
-- Studio-only: rocks, sea stacks, crystals, glow plants, basalt and lava on the three islands.
local ServerStorage = game:GetService("ServerStorage")

local Islands = require(script.Parent.IslandsBuild).Islands

local IslandsDress = {}

-- Blender centres from art/out/islekit.json, only needed where two meshes make one asset
local CENTRES = {
	Shroom1_Stem = Vector3.new(0, 8, 0),
	Shroom1_Glow = Vector3.new(0, 13, 0),
}

local M = Enum.Material
local rng = Random.new(91)

local function ground(x: number, z: number): (number?, Enum.Material?, Vector3?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	params.IgnoreWater = false
	local hit = workspace:Raycast(Vector3.new(x, 900, z), Vector3.new(0, -960, 0), params)
	if not hit then
		return nil, nil, nil
	end
	return hit.Position.Y, hit.Material, hit.Normal
end

local function kit(name: string): MeshPart
	return (ServerStorage:FindFirstChild("IsleKit") :: Instance):FindFirstChild(name) :: MeshPart
end

local function mesh(name: string, cf: CFrame, scale: number, material: Enum.Material, colour: Color3, parent: Instance): MeshPart
	local part = kit(name):Clone()
	part.Size *= scale
	part.CFrame = cf
	part.Material = material
	part.Color = colour
	part.TextureID = ""
	part.Anchored = true
	part.CanTouch = false
	local glow = material == M.Neon
	part.CanCollide = not glow
	part.CastShadow = not glow and scale > 0.5
	part.Parent = parent
	return part
end

-- sits the mesh on a ground point, sunk by a fraction of its height
local function stand(name: string, at: Vector3, yaw: number, scale: number, sink: number, material: Enum.Material, colour: Color3, parent: Instance, tilt: number?): MeshPart
	local h = kit(name).Size.Y * scale
	local lean = tilt or 0
	local cf = CFrame.new(at) * CFrame.Angles(rng:NextNumber(-lean, lean), yaw, rng:NextNumber(-lean, lean)) * CFrame.new(0, h * (0.5 - sink), 0)
	return mesh(name, cf, scale, material, colour, parent)
end

local function light(part: BasePart, colour: Color3, range: number, brightness: number)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = colour, range, brightness, false
	l.Parent = part
end

local function folderFor(island: string): Folder
	local top = workspace:FindFirstChild(island .. "Dressing")
	if top then
		top:Destroy()
	end
	local f = Instance.new("Folder")
	f.Name = island .. "Dressing"
	f.Parent = workspace
	return f
end

local function model(name: string, parent: Instance): Model
	local m = Instance.new("Model")
	m.Name = name
	m.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM
	m.Parent = parent
	return m
end

-- walks the coast: rock cliffs where the shore is steep, sea stacks offshore
local function coastline(name: string, material: Enum.Material, colour: Color3, folder: Instance, stacks: number)
	local isle = Islands[name]
	local rocks = model("Coast", folder)
	local count = 0
	for i = 0, 179 do
		local a = i / 180 * math.pi * 2
		if math.abs(math.atan2(math.sin(a - isle.dock), math.cos(a - isle.dock))) < 0.42 then
			continue
		end
		local dir = Vector3.new(math.cos(a) * isle.rx, 0, math.sin(a) * isle.rz)
		local shore: number? = nil
		for t = 1.4, 0.6, -0.008 do
			local h = ground(isle.x + dir.X * t, isle.z + dir.Z * t)
			if h and h > 3 then
				shore = t
				break
			end
		end
		if not shore then
			continue
		end
		local x, z = isle.x + dir.X * shore, isle.z + dir.Z * shore
		local behind = ground(x - dir.Unit.X * 60, z - dir.Unit.Z * 60)
		local face = CFrame.lookAt(Vector3.zero, dir.Unit).Rotation
		local yaw = select(2, face:ToOrientation())
		if behind and behind > 30 then
			local cliff = if rng:NextNumber() < 0.5 then "Cliff1" else "Cliff2"
			local scale = math.clamp(behind / 52, 0.6, 1.7) * rng:NextNumber(0.8, 1.15)
			stand(cliff, Vector3.new(x - dir.Unit.X * 12, -10, z - dir.Unit.Z * 12), yaw + rng:NextNumber(-0.25, 0.25), scale, 0.05, material, colour, rocks, 0.06)
			count += 1
		end
		for _ = 1, 2 do
			local side = Vector3.new(-dir.Unit.Z, 0, dir.Unit.X) * rng:NextNumber(-28, 28)
			local out = dir.Unit * rng:NextNumber(-6, 24)
			local p = Vector3.new(x, -3, z) + side + out
			stand("Boulder" .. rng:NextInteger(1, 3), p, rng:NextNumber(0, 6.3), rng:NextNumber(0.5, 2.1), 0.3, material, colour, rocks, 0.4)
		end
		if i % 12 == 0 then
			task.wait()
		end
	end
	local made = 0
	while made < stacks do
		local a = rng:NextNumber(0, math.pi * 2)
		if math.abs(math.atan2(math.sin(a - isle.dock), math.cos(a - isle.dock))) < 0.7 then
			continue
		end
		local t = rng:NextNumber(1.2, 1.36)
		local at = Vector3.new(isle.x + math.cos(a) * isle.rx * t, -16, isle.z + math.sin(a) * isle.rz * t)
		for k = 1, rng:NextInteger(1, 3) do
			local p = at + Vector3.new(rng:NextNumber(-45, 45) * (k - 1), 0, rng:NextNumber(-45, 45) * (k - 1))
			stand("Stack" .. rng:NextInteger(1, 3), p, rng:NextNumber(0, 6.3), rng:NextNumber(0.6, 1.5) / k ^ 0.3, 0.1, material, colour, rocks, 0.05)
		end
		made += 1
	end
	return count
end

-- clusters of one glowing or solid asset scattered round a local point
local function scatter(name: string, lx: number, lz: number, radius: number, n: number, place: (Vector3, number, number) -> ())
	local isle = Islands[name]
	local done, tries = 0, 0
	while done < n and tries < n * 6 do
		tries += 1
		local a, d = rng:NextNumber(0, math.pi * 2), math.sqrt(rng:NextNumber()) * radius
		local x, z = isle.x + lx + math.cos(a) * d, isle.z + lz + math.sin(a) * d
		local h, material = ground(x, z)
		if h and h > 4 and material ~= M.Water then
			done += 1
			place(Vector3.new(x, h, z), done, d / radius)
		end
		if tries % 40 == 0 then
			task.wait()
		end
	end
end

local function shroom(kind: number, at: Vector3, scale: number, colour: Color3, parent: Instance, lit: boolean)
	local m = model("Mushrooms", parent)
	local yaw = rng:NextNumber(0, 6.3)
	local base = CFrame.new(at) * CFrame.Angles(0, yaw, 0)
	local stem, cap = kit(`Shroom{kind}_Stem`), kit(`Shroom{kind}_Glow`)
	local heights = ({ { 8, 13 }, { 16, 28 }, { 3.2, 5.6 } })[kind]
	mesh(stem.Name, base * CFrame.new(0, heights[1] * scale - 1, 0), scale, M.SmoothPlastic, Color3.fromRGB(214, 226, 210), m)
	local top = mesh(cap.Name, base * CFrame.new(0, heights[2] * scale - 1, 0), scale, M.Neon, colour, m)
	if lit then
		light(top, colour, 34, 1.4)
	end
end

local function crystal(at: Vector3, scale: number, colour: Color3, parent: Instance, lit: boolean)
	local part = stand("Crystal" .. rng:NextInteger(1, 3) .. "_Glow", at, rng:NextNumber(0, 6.3), scale, 0.12, M.Neon, colour, parent, 0.2)
	part.Transparency = 0.08
	if lit then
		light(part, colour, 46, 1.8)
	end
end

local function neon(name: string, cf: CFrame, size: Vector3, colour: Color3, parent: Instance): Part
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame, p.Color = name, size, cf, colour
	p.Material, p.Anchored, p.CanCollide, p.CanTouch, p.CastShadow = M.Neon, true, false, false, false
	p.Parent = parent
	return p
end

-- the uploaded braided trees, recoloured; no leaf colour leaves a bare trunk
local function tree(asset: string, at: Vector3, scale: number, bark: Color3, leaf: Color3?, parent: Instance)
	local data = require(script.Parent.FloraData) :: { [string]: Vector3 }
	local m = model("Tree", parent)
	local base = CFrame.new(at - Vector3.new(0, 1.5, 0)) * CFrame.Angles(0, rng:NextNumber(0, 6.3), 0)
	for _, source in (ServerStorage:FindFirstChild("FaeKit") :: Instance):GetDescendants() do
		local isBark = source.Name == asset .. "_Bark"
		if source:IsA("MeshPart") and data[source.Name] and string.match(source.Name, "^(.-)_") == asset and (isBark or leaf) then
			local part = source:Clone()
			part.Size = source.Size * scale
			part.CFrame = base * CFrame.new(data[source.Name] * scale) * source.CFrame.Rotation
			part.TextureID = ""
			local surface = part:FindFirstChildOfClass("SurfaceAppearance")
			if surface then
				surface:Destroy()
			end
			part.Material = if isBark then M.Wood else M.SmoothPlastic
			part.Color = if isBark then bark else leaf :: Color3
			part.Anchored, part.CanCollide, part.CanTouch = true, isBark, false
			part.Parent = m
		end
	end
end

function IslandsDress.elderwood(): string
	local folder = folderFor("Elderwood")
	local stone = Color3.fromRGB(104, 108, 98)
	local cliffs = coastline("Elderwood", M.Slate, stone, folder, 9)
	local glows = { Color3.fromRGB(70, 255, 206), Color3.fromRGB(255, 122, 222), Color3.fromRGB(255, 214, 110) }
	local plants = model("Plants", folder)
	for _, spot in { { -150, -120, 300, 46 }, { 420, -180, 190, 16 }, { -620, -480, 170, 40 }, { -600, 150, 320, 50 }, { -100, 520, 260, 18 }, { 250, 330, 200, 20 } } do
		scatter("Elderwood", spot[1], spot[2], spot[3], spot[4], function(at, i)
			local kind = if i % 9 == 0 then 2 elseif i % 3 == 0 then 1 else 3
			shroom(kind, at, rng:NextNumber(0.5, 1.3), glows[1 + (i % 7) % 3], plants, i % 6 == 0)
		end)
	end
	local rocks = model("Rocks", folder)
	scatter("Elderwood", 0, 0, 900, 150, function(at)
		stand("Boulder" .. rng:NextInteger(1, 3), at, rng:NextNumber(0, 6.3), rng:NextNumber(0.3, 1.2), 0.35, M.Slate, stone, rocks, 0.3)
	end)
	return `Elderwood cliffs={cliffs}`
end

function IslandsDress.forge(): string
	local isle = Islands.Forge
	local folder = folderFor("Forge")
	local basalt = Color3.fromRGB(92, 70, 68)
	local cliffs = coastline("Forge", M.Basalt, basalt, folder, 14)
	local rocks = model("Basalt", folder)
	for _, spot in { { -600, -50, 250, 26 }, { 550, 50, 260, 30 }, { -250, 420, 330, 22 }, { -350, -600, 200, 24 }, { 100, -250, 620, 60 } } do
		scatter("Forge", spot[1], spot[2], spot[3], spot[4], function(at, i)
			if i % 3 == 0 then
				stand("Boulder" .. rng:NextInteger(1, 3), at, rng:NextNumber(0, 6.3), rng:NextNumber(0.6, 2.4), 0.3, M.Basalt, basalt, rocks, 0.5)
			else
				stand("Basalt" .. rng:NextInteger(1, 2), at, rng:NextNumber(0, 6.3), rng:NextNumber(0.35, 1.1), 0.12, M.Basalt, basalt, rocks)
			end
		end)
	end
	local ore = model("Crystals", folder)
	scatter("Forge", -350, -600, 190, 34, function(at, i)
		crystal(at, rng:NextNumber(0.5, 1.6), Color3.fromRGB(150, 60, 255), ore, i % 4 == 0)
	end)

	local lava = model("Lava", folder)
	local hot, gold = Color3.fromRGB(255, 92, 18), Color3.fromRGB(255, 176, 46)
	local cx, cz = isle.x + 100, isle.z - 250
	local floor = ground(cx, cz) or 340
	local pool = neon("LavaPool", CFrame.new(cx, floor + 16, cz) * CFrame.Angles(0, 0, math.pi / 2), Vector3.new(6, 150, 150), hot, lava)
	pool.Shape = Enum.PartType.Cylinder
	light(pool, gold, 60, 4)
	local smoke = Instance.new("ParticleEmitter")
	smoke.Texture = "rbxasset://textures/particles/smoke_main.dds"
	smoke.Color = ColorSequence.new(Color3.fromRGB(90, 60, 56), Color3.fromRGB(40, 36, 40))
	smoke.Size = NumberSequence.new(50, 190)
	smoke.Transparency = NumberSequence.new(0.45, 1)
	smoke.Lifetime = NumberRange.new(14, 20)
	smoke.Speed = NumberRange.new(22, 34)
	smoke.SpreadAngle = Vector2.new(12, 12)
	smoke.Rate = 3
	smoke.EmissionDirection = Enum.NormalId.Right
	smoke.LightInfluence = 0.6
	smoke.Parent = pool
	-- falls: follow the slope downhill from the rim in strips laid on the ground
	for _, angle in { 0.35, 1.1, 1.7, 2.5, 3.5, 4.3, 5.2 } do
		local last: Vector3? = nil
		local a = angle
		for d = 84, 640, 8 do
			a += rng:NextNumber(-0.05, 0.05)
			local x, z = cx + math.cos(a) * d, cz + math.sin(a) * d
			local h = ground(x, z)
			if h then
				local point = Vector3.new(x, h + 3, z)
				if last then
					local width = 12 + d / 26
					local strip = neon("Flow", CFrame.lookAt((last + point) / 2, point), Vector3.new(width, 9, (point - last).Magnitude + 7), if d % 48 < 8 then gold else hot, lava)
					if d % 56 < 8 then
						light(strip, hot, 60, 3)
					end
				end
				last = point
			end
		end
		task.wait()
	end
	-- magma rivers along the carved channels
	for _, flow in {
		{ { 100, -250 }, { 330, -120 }, { 550, 60 }, { 620, 330 }, { 900, 480 }, { 1120, 580 } },
		{ { 100, -250 }, { -80, -470 }, { -40, -760 }, { -190, -1100 } },
		{ { 100, -250 }, { -220, -190 }, { -420, -330 }, { -820, -300 }, { -1100, -390 } },
	} do
		local last: Vector3? = nil
		for i = 2, #flow - 1 do
			local from = Vector3.new(flow[i][1], 0, flow[i][2])
			local to = Vector3.new(flow[i + 1][1], 0, flow[i + 1][2])
			for k = 0, math.ceil((to - from).Magnitude / 16) do
				local q = from:Lerp(to, math.min(k * 16 / (to - from).Magnitude, 1))
				local x, z = isle.x + q.X, isle.z + q.Z
				local h = ground(x, z)
				if h and h > 6 then
					local point = Vector3.new(x, h + 2.2, z)
					if last and (point - last).Magnitude < 60 then
						local strip = neon("River", CFrame.lookAt((last + point) / 2, point), Vector3.new(18 + i * 3, 3, (point - last).Magnitude + 8), if k % 3 == 0 then gold else hot, lava)
						if k % 5 == 0 then
							light(strip, hot, 55, 2.4)
						end
					end
					last = point
				else
					last = nil
				end
			end
		end
		task.wait()
	end
	local dead = model("CharredTrees", folder)
	for _, spot in { { -600, -50, 300, 30 }, { -300, 250, 500, 26 }, { 500, 350, 400, 24 } } do
		scatter("Forge", spot[1], spot[2], spot[3], spot[4], function(at)
			tree("Elder" .. rng:NextInteger(3, 6), at, rng:NextNumber(0.05, 0.16), Color3.fromRGB(34, 24, 24), nil, dead)
		end)
	end
	return `Forge cliffs={cliffs}`
end

function IslandsDress.moonmere(): string
	local isle = Islands.Moonmere
	local folder = folderFor("Moonmere")
	local slate = Color3.fromRGB(78, 76, 112)
	local cliffs = coastline("Moonmere", M.Slate, slate, folder, 11)
	local violet, cyan, silver = Color3.fromRGB(150, 60, 255), Color3.fromRGB(64, 214, 255), Color3.fromRGB(198, 220, 255)
	local ore = model("Crystals", folder)
	for _, spot in { { 450, -430, 210, 60 }, { 0, 0, 470, 46 }, { 520, 260, 260, 18 }, { -300, 600, 200, 16 } } do
		scatter("Moonmere", spot[1], spot[2], spot[3], spot[4], function(at, i)
			crystal(at, rng:NextNumber(0.35, 1.8), if i % 4 == 0 then cyan else violet, ore, i % 5 == 0)
		end)
	end
	local plants = model("Plants", folder)
	for _, spot in { { -620, 250, 260, 70 }, { -480, -380, 210, 22 }, { 100, 500, 280, 30 } } do
		scatter("Moonmere", spot[1], spot[2], spot[3], spot[4], function(at, i)
			shroom(if i % 11 == 0 then 2 elseif i % 4 == 0 then 1 else 3, at, rng:NextNumber(0.5, 1.4), if i % 3 == 0 then violet else cyan, plants, i % 7 == 0)
		end)
	end
	local woods = model("MoonTrees", folder)
	local leaves = { Color3.fromRGB(92, 112, 196), Color3.fromRGB(126, 96, 196), Color3.fromRGB(150, 190, 236) }
	for _, spot in { { 0, 650, 420, 40 }, { -650, -100, 300, 24 }, { 700, -100, 300, 24 }, { 100, -720, 300, 20 }, { -480, -380, 280, 12 } } do
		scatter("Moonmere", spot[1], spot[2], spot[3], spot[4], function(at, i)
			tree("Elder" .. rng:NextInteger(1, 6), at, rng:NextNumber(0.1, 0.32), Color3.fromRGB(52, 46, 72), leaves[1 + i % 3], woods)
		end)
	end
	local ring = model("MoonRing", folder)
	for i = 1, 14 do
		local a = i / 14 * math.pi * 2
		local x, z = isle.x + math.cos(a) * 345, isle.z + math.sin(a) * 345
		local h = ground(x, z) or 30
		stand("Stack3", Vector3.new(x, h, z), a, if i % 2 == 0 then 0.55 else 0.4, 0.12, M.Limestone, Color3.fromRGB(186, 192, 224), ring, 0.08)
		crystal(Vector3.new(x + math.cos(a) * 16, h, z + math.sin(a) * 16), 0.7, silver, ring, i % 2 == 0)
	end
	-- the floating crescent over the lake, built from short neon beams
	local centre = Vector3.new(isle.x, 190, isle.z)
	local last: Vector3? = nil
	for i = 0, 40 do
		local a = math.rad(-125 + i * 6.25)
		local point = centre + Vector3.new(math.cos(a) * 70, math.sin(a) * 70, 0)
		if last then
			local thick = 2 + math.sin(i / 40 * math.pi) * 15
			local beam = neon("Crescent", CFrame.lookAt((last + point) / 2, point), Vector3.new(thick * 0.5, thick, (point - last).Magnitude + 2), silver, ring)
			if i % 10 == 0 then
				light(beam, silver, 60, 2.5)
			end
		end
		last = point
	end
	return `Moonmere cliffs={cliffs}`
end

return IslandsDress
