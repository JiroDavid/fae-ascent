--!strict
-- Studio-only: a timber landing with lanterns where each boat route arrives.
local Islands = require(script.Parent.IslandsBuild).Islands
local IslandsDockKit = require(script.Parent.IslandsDockKit)

local IslandsDocks = {}

local GLOW = {
	Elderwood = Color3.fromRGB(70, 255, 206),
	Forge = Color3.fromRGB(255, 130, 36),
	Moonmere = Color3.fromRGB(150, 120, 255),
}

local function part(parent: Instance, size: Vector3, cf: CFrame, material: Enum.Material, colour: Color3): Part
	local p = Instance.new("Part")
	p.Size, p.CFrame, p.Material, p.Color = size, cf, material, colour
	p.Anchored, p.CanTouch = true, false
	p.Parent = parent
	return p
end

local function build(name: string)
	local isle = Islands[name]
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	params.IgnoreWater = true
	local dir = Vector3.new(math.cos(isle.dock) * isle.rx, 0, math.sin(isle.dock) * isle.rz)
	local shore = 1
	for t = 1.4, 0.5, -0.004 do
		local hit = workspace:Raycast(Vector3.new(isle.x + dir.X * t, 500, isle.z + dir.Z * t), Vector3.new(0, -600, 0), params)
		if hit and hit.Position.Y > 4 then
			shore = t
			break
		end
	end
	local out = dir.Unit
	local start = Vector3.new(isle.x + dir.X * shore, 5, isle.z + dir.Z * shore)
	local base = CFrame.lookAt(start, start + out)
	local old = workspace:FindFirstChild(name .. "Dock")
	if old then
		old:Destroy()
	end
	local dock = Instance.new("Model")
	dock.Name, dock.LevelOfDetail = name .. "Dock", Enum.ModelLevelOfDetail.SLIM
	dock.Parent = workspace
	local rng = Random.new(isle.seed)
	local function wood(size: Vector3, x: number, y: number, z: number, yaw: number?)
		local tone = rng:NextInteger(-10, 10)
		return part(dock, size, base * CFrame.new(x, y, -z) * CFrame.Angles(0, yaw or 0, 0), Enum.Material.WoodPlanks, Color3.fromRGB(122 + tone, 90 + tone, 60 + tone))
	end
	local function lantern(x: number, z: number, lit: boolean)
		wood(Vector3.new(1.2, 10, 1.2), x, 5, z)
		local lamp = part(dock, Vector3.new(1.8, 2.4, 1.8), base * CFrame.new(x, 11, -z), Enum.Material.Neon, GLOW[name])
		if lit then
			local l = Instance.new("PointLight")
			l.Color, l.Range, l.Brightness, l.Shadows = GLOW[name], 30, 1.5, false
			l.Parent = lamp
		end
	end
	local function deck(width: number, from: number, to: number)
		for z = from, to, 3 do
			wood(Vector3.new(width + rng:NextNumber(-0.6, 0.6), 1, 2.8), rng:NextNumber(-0.3, 0.3), 0, z, rng:NextNumber(-0.012, 0.012))
		end
		for z = from, to, 18 do
			for _, x in { -width / 2, width / 2 } do
				wood(Vector3.new(2, 24, 2), x, -10, z)
			end
		end
	end
	deck(18, -30, 150)
	deck(64, 151, 184)
	for z = 6, 150, 36 do
		lantern(-10, z, z % 72 == 6)
		lantern(10, z, z % 72 == 42)
	end
	for _, x in { -30, -16, 16, 30 } do
		lantern(x, 182, true)
	end
	-- the box landing above is only the placement; the kit pier replaces it (the first box dock is kept in HomelandOld)
	if (IslandsDockKit.SITES :: any)[name] then
		IslandsDockKit.upgrade(name)
	end
end

-- Moonmere lands at MoonHarbour; its old box dock was retired by QA (HomelandOld.QA_Removed_Moonmere)
function IslandsDocks.all()
	for name in Islands do
		if name ~= "Moonmere" then
			build(name)
		end
	end
end

return IslandsDocks
