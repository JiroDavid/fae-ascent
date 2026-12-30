--!strict
-- the road band's camps in the main map (Data/NewMobs): the markers MobService fills, a fire, and what stands round it
-- (Data/TollKit, meshes by art/toll_kit.py and the map's own). Without the toll kit the solid boxes show as plain timber
local ServerStorage = game:GetService("ServerStorage")
local Shared = game:GetService("ReplicatedStorage").Shared
local Map = require(Shared.Data.MapLayout)
local Mobs = require(Shared.Data.Mobs)
local NewMobs = require(Shared.Data.NewMobs)
local TollKit = require(Shared.Data.TollKit)
local SpawnCheck = require(Shared.Rules.SpawnCheck)
local Crowns = require(Shared.Rules.Crowns)
local Kit = require(script.Parent.Kit)

local TIMBER, DARK, STONE = Color3.fromRGB(104, 74, 52), Color3.fromRGB(70, 50, 38), Color3.fromRGB(104, 102, 100)
local LAMP = Color3.fromRGB(240, 172, 100)
-- how close to the road's middle a camp with a toll bar may be pushed, and how far off its bar may still be its own
local NEAR, FAR = 30, 70
-- how far the toll bar may slide along its road to stand clear of a bridge, nearest first
local SLIDE = { 0, 6, -6, 12, -12, 18, -18, 24, -24 }
-- where a small lantern stands on a piece that has one, in the piece's frame: the camp's own light, each with a source
local LANTERNS: { [string]: Vector3 } = {
	TTable = Vector3.new(2.4, 3.2, 0.9),
	TLookout = Vector3.new(-1.8, 9.45, 1.8),
	TTent = Vector3.new(0, 0.45, -3.4),
	TRack = Vector3.new(-2, 0.45, -1.2),
	TGoods = Vector3.new(-4.8, 0.45, -0.9),
}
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

-- the nearest point of any road, and the level direction square off the road toward (x, z)
local function road(x: number, z: number): (Vector3, Vector3, number)
	local at = Vector3.new(x, 0, z)
	local point, away, gap = at, Vector3.zAxis, math.huge
	for _, line in Map.roads do
		for i = 1, #line - 1 do
			local from = Vector3.new(line[i][1], 0, line[i][2])
			local run = Vector3.new(line[i + 1][1], 0, line[i + 1][2]) - from
			local t = math.clamp((at - from):Dot(run) / math.max(run:Dot(run), 1e-6), 0, 1)
			local p = from + run * t
			if (at - p).Magnitude < gap then
				local square = run:Cross(Vector3.yAxis).Unit
				point, gap = p, (at - p).Magnitude
				away = if square:Dot(at - p) < 0 then -square else square
			end
		end
	end
	return point, away, gap
end

local function isBridge(d: Instance): boolean
	if d.Name == "Plank" or d.Name == "Deck" then
		return true
	end
	local node: Instance? = d
	while node and node ~= workspace do
		if string.find(node.Name, "Bridge") or node.Name == "ElderwoodDockRoute" then
			return true
		end
		node = node.Parent
	end
	return false
end

-- is any old plankwork under or just over this patch of ground
local function crosses(at: Vector3, frame: CFrame, wide: number, deep: number): boolean
	local box = CFrame.new(at + Vector3.new(0, 14, 0)) * frame.Rotation
	for _, d in workspace:GetPartBoundsInBox(box, Vector3.new(wide, 40, deep)) do
		if isBridge(d) then
			return true
		end
	end
	return false
end

local function find(world: SpawnCheck.World, camp: NewMobs.Camp): (number?, number, number)
	local barred = #(TollKit.camps :: any)[camp.id].road > 0
	-- first a place clear of every bridge, then any flat one
	for _, clear in { true, false } do
		for _, out in NUDGE do
			for i = 0, if out == 0 then 0 else 7 do
				local a = i * math.pi / 4
				local x, z = camp.x + math.cos(a) * out, camp.z + math.sin(a) * out
				if barred and select(3, road(x, z)) < NEAR then
					continue
				end
				local y = room(world, x, z)
				if y and not (clear and crosses(Vector3.new(x, y, z), CFrame.identity, FIELD, FIELD)) then
					return y, x, z
				end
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

local function logs(parent: Instance, frame: CFrame)
	for _, at in { Vector3.new(0, 1.1, -1.1), Vector3.new(0, 1.1, 1.1), Vector3.new(0, 3, 0) } do
		drum(parent, frame * CFrame.new(at), 10, 2.3, DARK)
	end
	for _, side in { -5.2, 5.2 } do
		part(parent, frame * CFrame.new(side, 2, 1.6), Vector3.new(0.8, 5, 0.8), TIMBER, Enum.Material.Wood)
	end
end

local function lamp(parent: Instance, frame: CFrame)
	local hang = part(parent, frame * CFrame.new(0, 4.2, -1.15), Vector3.one * 0.3, LAMP, Enum.Material.Neon)
	hang.Name, hang.Transparency = "LampLight", 1
	hang.CanCollide, hang.CanQuery, hang.CanTouch, hang.CastShadow = false, false, false, false
	local glow = Instance.new("PointLight")
	glow.Color, glow.Range, glow.Brightness, glow.Parent = LAMP, 13, 0.85, hang
	glow:AddTag("NightLight")
	glow:SetAttribute("Plain", true)
end

local function lantern(parent: Instance, at: CFrame)
	local iron = Color3.fromRGB(58, 54, 52)
	for _, dy in { -0.28, 0.28 } do
		local cap = part(parent, at * CFrame.new(0, dy, 0), Vector3.new(0.55, 0.14, 0.55), iron, Enum.Material.Metal)
		cap.CanCollide, cap.CanQuery, cap.CastShadow = false, false, false
	end
	local pane = part(parent, at, Vector3.new(0.34, 0.42, 0.34), LAMP, Enum.Material.Neon)
	pane.Name = "Lantern"
	pane.CanCollide, pane.CanQuery, pane.CanTouch, pane.CastShadow = false, false, false, false
	pane:SetAttribute("NightColor", LAMP)
	local glow = Instance.new("PointLight")
	glow.Color, glow.Range, glow.Brightness, glow.Parent = LAMP, 9, 0.7, pane
	glow:AddTag("NightLight")
	glow:SetAttribute("Plain", true)
	pane:AddTag("NightLight")
end

-- a piece of the toll kit: its mesh where it has been uploaded, and in every case what it blocks
local function toll(parent: Instance, frame: CFrame, name: string)
	local data = (TollKit.pieces :: any)[name]
	local store = ServerStorage:FindFirstChild("TollKit")
	local template = store and store:FindFirstChild(name)
	if template then
		local mesh = template:Clone() :: MeshPart
		mesh.Anchored, mesh.CanCollide, mesh.CanQuery, mesh.CanTouch = true, false, false, false
		mesh.CFrame = frame * CFrame.new(data.at)
		mesh.Parent = parent
	end
	for _, box in data.solid do
		local block = part(parent, frame * CFrame.new(box[1]), box[2], TIMBER, Enum.Material.Wood)
		block.Name = "Collider"
		block.Transparency = if template then 1 else 0
	end
	local spot = LANTERNS[name]
	-- not on a piece that has been laid on its side
	if spot and frame.UpVector.Y > 0.9 then
		lantern(parent, frame * CFrame.new(spot))
	end
	if name ~= "TLamp" then
		return
	end
	lamp(parent, frame)
	local glow = store and store:FindFirstChild("TLampGlow")
	if glow then
		local pane = glow:Clone() :: MeshPart
		pane.Anchored, pane.CanCollide, pane.CanQuery, pane.CanTouch = true, false, false, false
		pane.CastShadow = false
		pane.CFrame = frame * CFrame.new((TollKit.pieces :: any).TLampGlow.at)
		pane:SetAttribute("NightColor", LAMP)
		pane:AddTag("NightLight")
		pane.Parent = parent
	end
end

local function place(parent: Instance, frame: CFrame, name: string)
	if (TollKit.pieces :: any)[name] then
		toll(parent, frame, name)
	elseif name == "Logs" then
		logs(parent, frame)
	else
		-- the boat a size down: at its own it fills the camp
		local scale = if name == "Rowboat" then Vector3.one * 0.8 else Vector3.one
		Kit.place(name, frame, parent, scale)
		if name == "Rock" then
			local block = part(parent, frame * CFrame.new(0, 2, 0), Vector3.new(6, 4, 4.5), STONE, Enum.Material.Slate)
			block.Name = "Collider"
			block.Transparency = if Kit.has(name) then 1 else 0
		else
			Kit.collide(name, frame, parent, scale)
		end
	end
end

-- a row of Data/TollKit (piece, x, z, yaw, lift, tip) in a frame, set down on the ground there
local function down(world: SpawnCheck.World, base: CFrame, row: { any }): CFrame
	local spot = base * CFrame.new(row[2], 0, row[3])
	local under = world.ground(spot.Position.X, spot.Position.Z) or base.Position.Y
	return CFrame.new(spot.Position.X, under + row[5], spot.Position.Z)
		* base.Rotation
		* CFrame.Angles(-row[6], 0, 0)
		* CFrame.Angles(0, row[4], 0)
end

local function furnish(world: SpawnCheck.World, model: Instance, id: string, at: Vector3)
	local set = (TollKit.camps :: any)[id]
	local point, away, gap = road(at.X, at.Z)
	-- -z of the camp's frame looks at the road
	local facing = CFrame.lookAt(at, at - away)
	for _, row in set.set do
		place(model, down(world, facing, row), row[1])
	end
	if #set.road > 0 then
		if gap > FAR then
			warn(`BandCamps: {id} is {math.floor(gap)} from the road, it has no toll bar`)
		else
			local under = world.ground(point.X, point.Z) or at.Y
			local bar = CFrame.new(point.X, under, point.Z) * facing.Rotation
			for _, slide in SLIDE do
				local tried = bar + bar.RightVector * slide
				local clear = true
				for _, row in set.road do
					local spot = tried * CFrame.new(row[2], 0, row[3])
					if crosses(spot.Position, spot, 9, 9) then
						clear = false
						break
					end
				end
				if clear then
					bar = tried
					if slide ~= 0 then
						print(`BandCamps: {id}'s bar stands {slide} studs along the road, off a bridge`)
					end
					break
				end
			end
			for _, row in set.road do
				place(model, down(world, bar, row), row[1])
			end
		end
	end
	for i, cover in NewMobs.cover do
		local x, z = at.X + math.cos(cover.angle) * cover.out, at.Z + math.sin(cover.angle) * cover.out
		local under = world.ground(x, z) or at.Y
		-- turned so that its long side faces the fire
		local frame = CFrame.lookAt(Vector3.new(x, under, z), Vector3.new(at.X, under, at.Z))
		for _, row in (TollKit.covers :: any)[set.cover[i]] do
			local spot = frame * CFrame.new(row[2], row[5], row[3])
			place(model, spot * CFrame.Angles(-row[6], 0, 0) * CFrame.Angles(0, row[4], 0), row[1])
		end
	end
end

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
	-- above the ring of stones, which would keep all of it in the hearth
	local over = Instance.new("Attachment")
	over.Position, over.Parent = Vector3.new(0, 1.9, 0), embers
	glow.Color, glow.Range, glow.Brightness, glow.Parent = Color3.fromRGB(240, 150, 76), 22, 2, over
	-- the fire is the one light of a camp that casts shadows
	glow.Shadows = true
	-- LightShadows would shrink the camp's ranges and hand the shadows about
	glow:SetAttribute("Plain", true)
end

-- marks go into MobSpots, the rest into workspace.BandCamps. drawn: has this kind a body in this place
function BandCamps.build(spots: Instance, world: SpawnCheck.World, drawn: (string) -> boolean)
	local folder = Instance.new("Folder")
	folder.Name = "BandCamps"
	folder:AddTag(Crowns.TAG)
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
		local at = Vector3.new(camp.x, camp.y, camp.z)
		fire(model, at)
		furnish(world, model, camp.id, at)
		model.Parent = folder
	end
	folder.Parent = workspace
end

return BandCamps
