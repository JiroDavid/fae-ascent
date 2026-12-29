--!strict
-- lab only: places for the enemies the lab file has none for, on their own ground north of the baseplate. Every field
-- lies on another ground (grass, stone, moss, dark), so warnings can be judged on all of them.
-- Set on workspace while it runs:
--   LabCount_<kind>  how many of a kind live in its field, 0 for none (also slime and oni)
--   LabLoad          so many enemies of all kinds in one field, for the load test (30)
--   LabGoTo          a kind, "load" or "spawn": puts everybody at the edge of that field
--   LabKneel         a kind: puts the first player in front of the nearest one, which has lost its stance and most of its
--                    health, ready for a finisher (H)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local MapLayout = require(Shared.Data.MapLayout)
local Mobs = require(Shared.Data.Mobs)
local MoveGuard = require(ServerScriptService:WaitForChild("Server"):WaitForChild("Services"):WaitForChild("MoveGuard"))
local MobService = require(ServerScriptService.Server.Services.MobService)

type Spot = { x: number, z: number, r: number, count: number, ground: Enum.Material, colour: Color3 }
local M, rgb = Enum.Material, Color3.fromRGB
local SPOTS: { [string]: Spot } = {
	boar = { x = -225, z = -340, r = 55, count = 4, ground = M.Grass, colour = rgb(86, 125, 70) },
	wolf = { x = -75, z = -340, r = 55, count = 4, ground = M.Slate, colour = rgb(118, 124, 112) },
	spitter = { x = 75, z = -340, r = 55, count = 4, ground = M.Ground, colour = rgb(52, 70, 48) },
	wendigo = { x = 225, z = -340, r = 55, count = 3, ground = M.Basalt, colour = rgb(40, 38, 42) },
}
-- the bosses get arenas as big as on the map
for i, kind in { "bramble_witch", "thorn_golem" } do
	SPOTS[kind] = {
		x = if i == 1 then -120 else 120,
		z = -520,
		r = MapLayout.areas[MapLayout.hunts[kind]].r,
		count = 1,
		ground = if i == 1 then M.Ground else M.Slate,
		colour = if i == 1 then rgb(60, 66, 46) else rgb(104, 98, 88),
	}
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
slab("load", LOAD + Vector3.new(0, 0.1, 0), Vector3.new(LOAD_R * 2, 0.2, LOAD_R * 2), M.Slate, rgb(98, 100, 104))
for kind, spot in SPOTS do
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
	local field = if type(name) == "string" then fields[name] else nil
	local to: Vector3?
	if name == "spawn" then
		to = Vector3.new(0, 4, 40)
	elseif name == "load" then
		to = LOAD + Vector3.new(0, 4, LOAD_R + 6)
	elseif field then
		to = field.Position + Vector3.new(0, 3.5, field.Size.Z / 2 + 6)
	end
	if not to then
		return
	end
	for i, player in Players:GetPlayers() do
		local char = player.Character
		if char then
			char:PivotTo(CFrame.new(to + Vector3.new((i - 1) * 4, 0, 0)))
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
	local hum = best and best:FindFirstChildOfClass("Humanoid")
	if best and hum then
		local way = (me - bestAt) * Vector3.new(1, 0, 1)
		way = if way.Magnitude > 0.1 then way.Unit else Vector3.zAxis
		local at = Vector3.new(bestAt.X, 0, bestAt.Z) + way * (Mobs[kind].radius + 4)
		char:PivotTo(CFrame.lookAt(Vector3.new(at.X, 4, at.Z), Vector3.new(bestAt.X, 4, bestAt.Z)))
		MoveGuard.allow(player)
		hum.Health = math.min(hum.Health, hum.MaxHealth * 0.2)
		task.wait(0.3)
		for _ = 1, 30 do
			MobService.hit(best, player, 0, "heavy", Vector3.new(at.X, bestAt.Y, at.Z))
		end
	end
	workspace:SetAttribute("LabKneel", nil)
end)
