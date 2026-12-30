--!strict
-- lab only: places for the enemies the lab file has none for, on their own ground north of the baseplate. Every field
-- lies on another ground (grass, stone, moss, dark), so warnings can be judged on all of them.
-- Set on workspace while it runs:
--   LabCount_<kind>  how many of a kind live in its field, 0 for none (also slime and oni)
--   LabLoad          so many enemies of all kinds in one field, for the load test (30)
--   LabGoTo          a kind, "camp", "load" or "spawn": puts everybody at the edge of that field. camp is the road band
--                    at its fire: two cutters, the bowman and the captain (docs/combat/BANDITS.md)
--   LabKneel         a kind: puts the first player in front of the nearest one, which has lost its stance and most of its
--                    health, ready for a finisher (H)
--   LabHome          "wolf/howl": one of the kind (two slimes for play) does what it does at home (Data/HomeLife) in the
--                    middle of its field, with plain blocks for what belongs there. It goes on until the next one; "" or
--                    only a kind ends it and they live on
--   LabHomeDeaf      true: nobody disturbs it. Without that it notices you as in the game (set it before LabHome)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local MapLayout = require(Shared.Data.MapLayout)
local Mobs = require(Shared.Data.Mobs)

-- one that never turns sits before a wall: whoever is brought to it comes to its front
local function fixed(kind: any): boolean
	local row = (Mobs :: any)[kind]
	return row ~= nil and row.fight ~= nil and row.fight.fixed == true
end

local MoveGuard = require(ServerScriptService:WaitForChild("Server"):WaitForChild("Services"):WaitForChild("MoveGuard"))
local MobService = require(ServerScriptService.Server.Services.MobService)

type Spot = { x: number, z: number, r: number, count: number, ground: Enum.Material, colour: Color3 }
local M, rgb = Enum.Material, Color3.fromRGB
local SPOTS: { [string]: Spot } = {
	bristle_boar = { x = -225, z = -340, r = 55, count = 4, ground = M.Grass, colour = rgb(86, 125, 70) },
	-- the old kind, replaced: set LabCount_boar to compare
	boar = { x = -385, z = -340, r = 55, count = 0, ground = M.Grass, colour = rgb(86, 125, 70) },
	ridge_wolf = { x = -75, z = -340, r = 55, count = 3, ground = M.Slate, colour = rgb(118, 124, 112) },
	briar_lurker = { x = 75, z = -340, r = 55, count = 3, ground = M.Ground, colour = rgb(52, 70, 48) },
	-- the old wolf and spitter, replaced: set LabCount_wolf or LabCount_spitter to compare
	wolf = { x = 385, z = -340, r = 55, count = 0, ground = M.Slate, colour = rgb(118, 124, 112) },
	spitter = { x = -385, z = -470, r = 55, count = 0, ground = M.Ground, colour = rgb(52, 70, 48) },
	-- the old wendigo, replaced: set LabCount_wendigo to compare
	wendigo = { x = 385, z = -470, r = 55, count = 0, ground = M.Basalt, colour = rgb(40, 38, 42) },
	-- one at a time, on worn stone, out of sight of the others
	bandit = { x = 0, z = -430, r = 36, count = 1, ground = M.Slate, colour = rgb(158, 152, 140) },
	wendigo_new = { x = 225, z = -340, r = 55, count = 3, ground = M.Basalt, colour = rgb(40, 38, 42) },
	-- the band one man at a time
	road_cutter = { x = -245, z = -430, r = 30, count = 1, ground = M.Ground, colour = rgb(96, 84, 68) },
	road_bowman = { x = 245, z = -430, r = 30, count = 1, ground = M.Ground, colour = rgb(96, 84, 68) },
	band_captain = { x = 245, z = -620, r = 30, count = 1, ground = M.Ground, colour = rgb(96, 84, 68) },
}
-- all of them together, at home round a fire
local CAMP = Vector3.new(-180, 0, 180)
local BAND = { road_cutter = 2, road_bowman = 1, band_captain = 1 }
-- the bosses get arenas as big as on the map
for i, kind in { "bramble_witch", "thorn_golem" } do
	local new = `{kind}_new`
	SPOTS[if (Mobs :: any)[new] then new else kind] = {
		x = if i == 1 then -120 else 120,
		z = -520,
		r = MapLayout.areas[MapLayout.hunts[kind]].r,
		count = 1,
		ground = if i == 1 then M.Ground else M.Slate,
		colour = if i == 1 then rgb(60, 66, 46) else rgb(104, 98, 88),
	}
end
-- the new golem out in the light, the old field lies under the trees of the forest sample
if SPOTS.thorn_golem_new then
	SPOTS.thorn_golem_new.x, SPOTS.thorn_golem_new.z = 440, -200
end
if SPOTS.bramble_witch_new then
	SPOTS.bramble_witch_new.x, SPOTS.bramble_witch_new.z, SPOTS.bramble_witch_new.colour = 300, -200, rgb(92, 116, 66)
end
-- the new slimes and the new oni, once they exist
for kind, spot in
	{
		mire_slime = { x = -200, z = -720, r = 45, count = 3, ground = M.Ground, colour = rgb(58, 74, 60) },
		mire_slime_big = { x = -200, z = -720, r = 45, count = 1, ground = M.Ground, colour = rgb(58, 74, 60) },
		cloister_oni = { x = 200, z = -720, r = 45, count = 2, ground = M.Slate, colour = rgb(120, 114, 104) },
	} :: { [string]: Spot }
do
	if (Mobs :: any)[kind] then
		SPOTS[kind] = spot
	end
end
-- the bosses that are rows of Data/BossFights, each in a place of its own east of the plaza
local ROW_BOSSES = {
	antler_king = { 300, -60 },
	hesta = { 440, -60 },
	dust_heir = { 580, -60 },
	silk_matron = { 300, 80 },
	red_cradle = { 580, 80 },
	aurel = { 300, 220 },
	slagback = { 440, 220 },
}
for kind, at in ROW_BOSSES do
	if Mobs[kind] then
		SPOTS[kind] = { x = at[1], z = at[2], r = 60, count = 1, ground = M.Slate, colour = rgb(92, 90, 84) }
	end
end
-- the giant has a round floor to himself far east of everything: 72 studs, flat, ankle deep in water
local TOLL = Vector3.new(1500, 0, 80)
if Mobs.drowned_toll then
	SPOTS.drowned_toll = { x = TOLL.X, z = TOLL.Z, r = 72, count = 1, ground = M.Slate, colour = rgb(64, 72, 78) }
end
local LOAD = Vector3.new(0, 0, -720)
local LOAD_R = 60

local spots = workspace:WaitForChild("MobSpots")
local folder = Instance.new("Folder")
folder.Name = "LabSpots"

local function slab(name: string, at: Vector3, size: Vector3, ground: Enum.Material, colour: Color3)
	local part = Instance.new("Part")
	part.Name, part.Anchored, part.Locked = name, true, true
	part.Size, part.Position = size, at
	part.Material, part.Color = ground, colour
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.Parent = folder
end

-- a field of MobService: half its width is the radius, Count how many
local function mark(kind: string, at: Vector3, radius: number, count: number): Part
	local part = Instance.new("Part")
	part.Name, part.Anchored, part.Transparency = kind, true, 1
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.Size, part.Position = Vector3.new(radius * 2, 1, radius * 2), at + Vector3.new(0, 0.5, 0)
	part:SetAttribute("Count", count)
	return part
end

slab("Ground", Vector3.new(0, -1, -526), Vector3.new(620, 2, 540), M.Slate, rgb(112, 116, 108))
slab("BossGround", Vector3.new(440, -1, 80), Vector3.new(420, 2, 420), M.Slate, rgb(112, 116, 108))
slab("load", LOAD + Vector3.new(0, 0.1, 0), Vector3.new(LOAD_R * 2, 0.2, LOAD_R * 2), M.Slate, rgb(98, 100, 104))
local function disc(name: string, radius: number, top: number, thick: number): Part
	local part = Instance.new("Part")
	part.Name, part.Anchored, part.Locked, part.Shape = name, true, true, Enum.PartType.Cylinder
	part.Size = Vector3.new(thick, radius * 2, radius * 2)
	part.CFrame = CFrame.new(TOLL + Vector3.new(0, top - thick / 2, 0)) * CFrame.Angles(0, 0, math.rad(90))
	part.Parent = folder
	return part
end
local floor = disc("TollFloor", 88, 0.2, 3)
floor.Material, floor.Color = M.Slate, rgb(64, 72, 78)
local water = disc("TollWater", 88, 0.45, 0.2)
water.Material, water.Color, water.Transparency = M.Glass, rgb(36, 74, 92), 0.6
water.CanCollide, water.CanQuery, water.CanTouch, water.CastShadow = false, false, false, false
for kind, spot in SPOTS do
	if kind == "drowned_toll" then
		continue
	end
	slab(kind, Vector3.new(spot.x, 0.1, spot.z), Vector3.new(spot.r * 2, 0.2, spot.r * 2), spot.ground, spot.colour)
end
folder.Parent = workspace

local fields: { [string]: BasePart } = {}
for _, old in spots:GetChildren() do
	if old:IsA("BasePart") then
		fields[old.Name] = old
	end
end
for kind, spot in SPOTS do
	local part = mark(kind, Vector3.new(spot.x, 0, spot.z), spot.r, spot.count)
	fields[kind] = part
	part.Parent = spots
end

slab("Camp", CAMP + Vector3.new(0, 0.1, 0), Vector3.new(56, 0.2, 56), M.Ground, rgb(92, 80, 62))
for i = 1, 8 do
	local a = i / 8 * 2 * math.pi
	slab(
		"Hearth",
		CAMP + Vector3.new(math.cos(a) * 1.1, 0.4, math.sin(a) * 1.1),
		Vector3.one * 0.6,
		M.Slate,
		rgb(84, 80, 76)
	)
end
slab("Embers", CAMP + Vector3.new(0, 0.35, 0), Vector3.new(1.4, 0.3, 1.4), M.Basalt, rgb(58, 40, 32))
local embers = folder:FindFirstChild("Embers") :: Part
local flame = Instance.new("Fire")
flame.Size, flame.Heat, flame.Parent = 3, 5, embers
local glow = Instance.new("PointLight")
glow.Color, glow.Range, glow.Brightness, glow.Parent = rgb(232, 150, 80), 12, 0.8, embers
for kind, count in BAND do
	local part = mark(kind, CAMP, 28, count)
	part:SetAttribute("Home", true)
	part.Parent = spots
end

local kinds, crowd = {}, {}
for kind, mob in Mobs do
	if not mob.boss then
		table.insert(kinds, kind)
	end
end
table.sort(kinds)
for i, kind in kinds do
	crowd[i] = mark(kind, LOAD, LOAD_R, 0)
	crowd[i].Parent = spots
end

-- nobody waits five minutes for a boss here
for _, data in Mobs :: any do
	data.respawn = math.min(data.respawn, 3)
end

for kind, part in fields do
	local name = `LabCount_{kind}`
	local function set()
		local count = workspace:GetAttribute(name)
		if type(count) == "number" then
			part:SetAttribute("Count", count)
		end
	end
	set()
	workspace:GetAttributeChangedSignal(name):Connect(set)
end

local function load()
	local total = workspace:GetAttribute("LabLoad")
	if type(total) ~= "number" then
		return
	end
	total = math.clamp(math.floor(total), 0, 120)
	for i, part in crowd do
		part:SetAttribute("Count", total // #crowd + (if i <= total % #crowd then 1 else 0))
	end
end
load()
workspace:GetAttributeChangedSignal("LabLoad"):Connect(load)

workspace:GetAttributeChangedSignal("LabGoTo"):Connect(function()
	local name = workspace:GetAttribute("LabGoTo")
	if name == nil then
		return
	end
	local field = if type(name) == "string" then fields[name] else nil
	local to: Vector3?
	local look: Vector3? = nil
	if name == "camp" then
		to = CAMP + Vector3.new(0, 4, 44)
	elseif name == "spawn" then
		to = Vector3.new(0, 4, 40)
	elseif name == "load" then
		to = LOAD + Vector3.new(0, 4, LOAD_R + 6)
	elseif field then
		to = field.Position + Vector3.new(0, 3.5, field.Size.Z / 2 + 6)
	end
	-- a boss in its own place: inside its walls, a few steps from the ring it wakes in
	for _, mob in (workspace:FindFirstChild("Mobs") :: Instance):GetChildren() do
		local middle = mob:GetAttribute("BossMiddle")
		if mob:GetAttribute("Kind") == name and typeof(middle) == "Vector3" then
			local away = workspace:GetAttribute("LabGoAway") or 40
			to = middle + Vector3.new(0, 5, away)
			if fixed(name) then
				to = middle + (mob :: Model):GetPivot().LookVector * away + Vector3.new(0, 5, 0)
				look = middle + Vector3.new(0, 5, 0)
			end
		end
		-- one that lives in a wood and has no field of its own
		if not to and mob:GetAttribute("Kind") == name and mob:IsA("Model") then
			to = mob:GetPivot().Position + Vector3.new(0, 2, 14)
		end
	end
	if not to then
		return
	end
	for i, player in Players:GetPlayers() do
		local char = player.Character
		if char then
			local at = to + Vector3.new((i - 1) * 4, 0, 0)
			char:PivotTo(if look then CFrame.lookAt(at, look) else CFrame.new(at))
			MoveGuard.allow(player)
		end
	end
	-- the same name works again
	workspace:SetAttribute("LabGoTo", nil)
end)

workspace:GetAttributeChangedSignal("LabKneel"):Connect(function()
	local kind = workspace:GetAttribute("LabKneel")
	local player = Players:GetPlayers()[1]
	local char = player and player.Character
	if type(kind) ~= "string" or not char then
		return
	end
	local me = char:GetPivot().Position
	local best: Model?, bestAt = nil, Vector3.zero
	for _, foe in MobService.foes() do
		if
			foe.model:GetAttribute("Kind") == kind
			and (not best or (foe.at - me).Magnitude < (bestAt - me).Magnitude)
		then
			best, bestAt = foe.model, foe.at
		end
	end
	if best then
		local way = (me - bestAt) * Vector3.new(1, 0, 1)
		way = if way.Magnitude > 0.1 then way.Unit else Vector3.zAxis
		if fixed(kind) then
			way = best:GetPivot().LookVector
		end
		local at = Vector3.new(bestAt.X, 0, bestAt.Z) + way * (Mobs[kind].radius + 4)
		char:PivotTo(CFrame.lookAt(Vector3.new(at.X, 4, at.Z), Vector3.new(bestAt.X, 4, bestAt.Z)))
		MoveGuard.allow(player)
		MobService.labKneel(best, 10, 0.1)
	end
	workspace:SetAttribute("LabKneel", nil)
end)

-- the plain blocks for an act, seen from the feet of who does it: x to its right, z behind it
type Block = { at: Vector3, size: Vector3, turn: CFrame?, round: boolean?, clear: number? }
local FLAT = CFrame.Angles(0, 0, math.pi / 2)
local function block(at: Vector3, size: Vector3, turn: CFrame?, round: boolean?, clear: number?): Block
	return { at = at, size = size, turn = turn, round = round, clear = clear }
end
local V = Vector3.new
local STANDINS: { [string]: { Block } } = {
	["slime/bathe"] = { block(V(0, -0.4, 0), V(0.8, 8, 8), FLAT, true, 0.4) },
	["wolf/sleep"] = { block(V(0, -0.1, 0), V(0.2, 7, 7), FLAT, true) },
	["wolf/gnaw"] = { block(V(0, 0.15, -3), V(1.4, 0.3, 0.3)) },
	["boar/roll"] = { block(V(0, 0.02, 0), V(0.08, 11, 11), FLAT, true) },
	["boar/rub"] = { block(V(2.45, 6, 0), V(12, 2.3, 2.3), FLAT, true) },
	["boar/dig"] = { block(V(0, 0.05, -3.2), V(1.6, 0.14, 3)) },
	["spitter/plant"] = {
		block(V(-4, 2.5, 1.5), V(5, 2.4, 2.4), FLAT, true),
		block(V(4, 3.5, 2.5), V(7, 3, 3), FLAT, true),
	},
	["spitter/drink"] = { block(V(0, 0.4, -2.6), V(0.8, 1.5, 1.5), FLAT, true, 0.4) },
	["wendigo/stare"] = { block(V(0, 4, -6), V(2, 8, 1.4)) },
	["wendigo/hang"] = { block(V(0, 12.1, -2.4), V(10, 0.12, 0.12)) },
	["oni/sit"] = {
		block(V(0, 0.45, 2.53), V(0.9, 2.6, 2.6), FLAT, true),
		block(V(-3.6, 0.3, 0.2), V(0.6, 2, 2), FLAT, true),
	},
	["oni/drum"] = { block(V(0, 3.9, -8), V(2, 4, 4), CFrame.Angles(0, math.pi / 2, 0), true) },
	["oni/sharpen"] = {
		block(V(0, 1.4, -5.8), V(3, 2.8, 3)),
		block(V(0, 5.2, -5.8), V(0.3, 5, 0.9)),
	},
}
local props: Folder? = nil

local function home()
	local wanted = workspace:GetAttribute("LabHome")
	if props then
		props:Destroy()
		props = nil
	end
	if type(wanted) ~= "string" then
		return
	end
	local kind, act = string.match(wanted, "^([%a_]+)/(%a+)$")
	if not kind then
		-- all of them live on
		for one in if Mobs[wanted] then { [wanted] = true } else Mobs :: any do
			MobService.labHome(one, nil, false)
		end
		return
	end
	local all = Instance.new("Folder")
	all.Name = "LabHome"
	for _, foot in MobService.labHome(kind, act, workspace:GetAttribute("LabHomeDeaf") == true) do
		for _, spec in STANDINS[`{kind}/{act}`] or {} do
			local part = Instance.new("Part")
			part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
			part.Shape = if spec.round then Enum.PartType.Cylinder else Enum.PartType.Block
			part.Size, part.CFrame = spec.size, foot * CFrame.new(spec.at) * (spec.turn or CFrame.identity)
			part.Color, part.Material = rgb(158, 158, 152), M.SmoothPlastic
			part.Transparency = spec.clear or 0
			part.Parent = all
		end
	end
	all.Parent = workspace
	props = all
end
home()
workspace:GetAttributeChangedSignal("LabHome"):Connect(home)
