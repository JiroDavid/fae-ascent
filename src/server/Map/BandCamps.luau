--!strict
-- the road band's camps in the main map (Data/NewMobs): the markers MobService fills, a fire, and cover from arrows
local Shared = game:GetService("ReplicatedStorage").Shared
local Mobs = require(Shared.Data.Mobs)
local NewMobs = require(Shared.Data.NewMobs)
local SpawnCheck = require(Shared.Rules.SpawnCheck)

local TIMBER, DARK, STONE = Color3.fromRGB(104, 74, 52), Color3.fromRGB(70, 50, 38), Color3.fromRGB(104, 102, 100)
-- half the width of a camp's field
local FIELD = 28
-- how far a camp may move off its point to find its flat ground
local NUDGE = { 0, 8, 16, 24 }

local BandCamps = {}

-- is there a whole camp's room round this point
local function room(world: SpawnCheck.World, x: number, z: number): number?
	local problem, y = SpawnCheck.judge(world, x, z, Mobs.road_cutter, NewMobs.area)
	if problem or not y then
		return nil
	end
	for _, out in { NewMobs.ROOM / 2, NewMobs.ROOM } do
		for i = 0, 7 do
			local a = i * math.pi / 4
			local px, pz = x + math.cos(a) * out, z + math.sin(a) * out
			local under, _, floor = world.ground(px, pz)
			if not under or not floor or math.abs(under - y) > NewMobs.RISE or world.water(px, pz) then
				return nil
			end
		end
	end
	return y
end

local function find(world: SpawnCheck.World, camp: NewMobs.Camp): (number?, number, number)
	for _, out in NUDGE do
		for i = 0, if out == 0 then 0 else 7 do
			local a = i * math.pi / 4
			local x, z = camp.x + math.cos(a) * out, camp.z + math.sin(a) * out
			local y = room(world, x, z)
			if y then
				return y, x, z
			end
		end
	end
	return nil, camp.x, camp.z
end

local function part(parent: Instance, frame: CFrame, size: Vector3, colour: Color3, material: Enum.Material): Part
	local made = Instance.new("Part")
	made.Anchored, made.Size, made.CFrame = true, size, frame
	made.Color, made.Material = colour, material
	made.TopSurface, made.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	made.Parent = parent
	return made
end

local function drum(parent: Instance, frame: CFrame, long: number, wide: number, colour: Color3): Part
	local made = part(parent, frame, Vector3.new(long, wide, wide), colour, Enum.Material.Wood)
	made.Shape = Enum.PartType.Cylinder
	return made
end

-- frame: on the ground, facing the fire
local BUILD: { [string]: (Instance, CFrame) -> () } = {
	crates = function(parent, frame)
		local wood = Enum.Material.WoodPlanks
		part(parent, frame * CFrame.new(-2, 2, 0), Vector3.new(4, 4, 4), TIMBER, wood)
		part(parent, frame * CFrame.new(2.2, 1.7, 0.4) * CFrame.Angles(0, 0.3, 0), Vector3.one * 3.4, TIMBER, wood)
		part(parent, frame * CFrame.new(-1.6, 5.4, 0.1) * CFrame.Angles(0, -0.4, 0), Vector3.one * 2.8, TIMBER, wood)
	end,
	logs = function(parent, frame)
		for _, at in { Vector3.new(0, 1.1, -1.1), Vector3.new(0, 1.1, 1.1), Vector3.new(0, 3, 0) } do
			drum(parent, frame * CFrame.new(at), 10, 2.3, DARK)
		end
		for _, side in { -5.2, 5.2 } do
			part(parent, frame * CFrame.new(side, 2, 1.6), Vector3.new(0.8, 5, 0.8), TIMBER, Enum.Material.Wood)
		end
	end,
	rock = function(parent, frame)
		local rock = Enum.Material.Slate
		part(parent, frame * CFrame.new(0, 2.2, 0) * CFrame.Angles(0.12, 0.5, 0.1), Vector3.new(6, 6, 4), STONE, rock)
		part(parent, frame * CFrame.new(3.6, 1, 0.8) * CFrame.Angles(-0.2, 1.1, 0), Vector3.new(3, 3, 3), STONE, rock)
		part(
			parent,
			frame * CFrame.new(-3.4, 0.7, -0.6) * CFrame.Angles(0, 0.2, 0.25),
			Vector3.new(2.6, 2, 3),
			STONE,
			rock
		)
	end,
	cart = function(parent, frame)
		local wood = Enum.Material.WoodPlanks
		part(parent, frame * CFrame.new(0, 2.3, 0), Vector3.new(8, 0.6, 4.4), TIMBER, wood)
		for _, side in { -2.3, 2.3 } do
			part(parent, frame * CFrame.new(0, 3.8, side), Vector3.new(8, 2.4, 0.4), TIMBER, wood)
			drum(parent, frame * CFrame.new(-2, 1.7, side * 1.15) * CFrame.Angles(0, math.pi / 2, 0), 0.6, 3.4, DARK)
		end
		part(parent, frame * CFrame.new(3.4, 1, 0), Vector3.new(0.5, 2, 0.5), DARK, Enum.Material.Wood)
	end,
}

local function fire(parent: Instance, at: Vector3)
	for i = 1, 8 do
		local a = i / 8 * 2 * math.pi
		local stone = Vector3.new(math.cos(a) * 1.3, 0.25, math.sin(a) * 1.3)
		part(parent, CFrame.new(at + stone), Vector3.one * 0.7, STONE, Enum.Material.Slate).CanCollide = false
	end
	local embers = part(
		parent,
		CFrame.new(at + Vector3.new(0, 0.2, 0)),
		Vector3.new(1.6, 0.4, 1.6),
		Color3.fromRGB(58, 40, 32),
		Enum.Material.Basalt
	)
	embers.CanCollide = false
	local flame = Instance.new("Fire")
	flame.Size, flame.Heat, flame.Parent = 3, 5, embers
	local glow = Instance.new("PointLight")
	glow.Color, glow.Range, glow.Brightness, glow.Parent = Color3.fromRGB(232, 150, 80), 12, 0.7, embers
end

-- marks go into MobSpots, the rest into workspace.BandCamps. drawn: has this kind a body in this place
function BandCamps.build(spots: Instance, world: SpawnCheck.World, drawn: (string) -> boolean)
	local folder = Instance.new("Folder")
	folder.Name = "BandCamps"
	local props = {}
	for _, camp in NewMobs.camps do
		local y, x, z = find(world, camp)
		if not y then
			warn(`BandCamps: no flat ground for {camp.id} at {camp.x}, {camp.z}`)
			continue
		end
		local men = 0
		for kind, count in camp.men do
			if not drawn(kind) then
				warn(`BandCamps: {kind} has no body in ReplicatedStorage.Meshes.Mobs, {camp.id} is without it`)
				continue
			end
			men += count
			local mark = Instance.new("Part")
			mark.Name = kind
			mark.Size, mark.Position = Vector3.new(FIELD * 2, 0.05, FIELD * 2), Vector3.new(x, y, z)
			mark.Anchored, mark.Transparency = true, 1
			mark.CanCollide, mark.CanQuery, mark.CanTouch, mark.CastShadow = false, false, false, false
			mark:SetAttribute("Count", count)
			mark:SetAttribute("Home", true)
			mark.Parent = spots
		end
		if men > 0 then
			table.insert(props, { id = camp.id, x = x, y = y, z = z })
		end
	end
	-- after every camp has been judged: a prop must not count against its neighbour's ground
	for _, camp in props do
		local model = Instance.new("Model")
		model.Name = camp.id
		fire(model, Vector3.new(camp.x, camp.y, camp.z))
		for _, cover in NewMobs.cover do
			local x, z = camp.x + math.cos(cover.angle) * cover.out, camp.z + math.sin(cover.angle) * cover.out
			local under = world.ground(x, z) or camp.y
			-- turned so that its long side faces the fire
			local frame = CFrame.lookAt(Vector3.new(x, under, z), Vector3.new(camp.x, under, camp.z))
			BUILD[cover.what](model, frame)
		end
		model.Parent = folder
	end
	folder.Parent = workspace
end

return BandCamps
