--!strict
-- the main map's enemies: one marker in workspace.MobSpots for every point of Data/Spawns that Rules/SpawnCheck finds
-- good, which MobService then fills. Without markers it would spread them over the field blindly, into trees and cliffs.
-- workspace attribute StandIns = true also lets kinds in whose meshes are missing, as plain balls
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage.Shared
local Map = require(Shared.Data.MapLayout)
local MobRigIndex = require(Shared.Data.MobRigIndex)
local Mobs = require(Shared.Data.Mobs)
local Features = require(Shared.Features)
local NewMobs = require(Shared.Data.NewMobs)
local Spawns = require(Shared.Data.Spawns)
local SpawnCheck = require(Shared.Rules.SpawnCheck)
local CloisterSite = require(Shared.Data.CloisterSite)
local SpawnProbe = require(script.Parent.SpawnProbe)

local SpawnMarks = {}

-- has this kind a body of its own yet
local function drawn(kind: string): boolean
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local folder = meshes and meshes:FindFirstChild("Mobs")
	local rig = MobRigIndex[kind]
	local any = false
	for _, part in if rig then rig.parts else {} do
		if part.mesh then
			any = true
			if not (folder and folder:FindFirstChild(part.mesh)) then
				return false
			end
		end
	end
	return any
end

-- Map/InfectedForest marks its own fields, by the same rule
SpawnMarks.drawn = drawn

export type Verdict = { kind: string, x: number, z: number, y: number?, problem: string? }

-- Data/Spawns, or with Features.NewMobs the new kinds on the old points, as far as they have bodies
local function points(): { [string]: { { number } } }
	if not Features.NewMobs then
		return Spawns
	end
	local out = NewMobs.spawns(Spawns)
	-- the cloister has its own places (Map/CloisterHome)
	if workspace:FindFirstChild("CloisterHome") then
		out.cloister_oni, out.wendigo_new = CloisterSite.spawns.oni, CloisterSite.spawns.wendigo
	end
	-- without its body the bigger one gives its points back, before the smaller one is looked at
	for big, row in NewMobs.larger do
		if workspace:GetAttribute("StandIns") ~= true and not drawn(big) then
			warn(`SpawnMarks: {big} has no body yet, {row.of} takes its points`)
			local all = table.clone(out[row.of])
			table.move(out[big], 1, #out[big], #all + 1, all)
			out[row.of], out[big] = all, nil
		end
	end
	for new, old in NewMobs.replaces do
		if workspace:GetAttribute("StandIns") ~= true and not drawn(new) then
			warn(`SpawnMarks: {new} has no body yet, {old} stays`)
			out[old], out[new] = out[new], nil
		end
	end
	return out
end

-- every point and what is wrong with it. It changes nothing, so it can be run in Edit
function SpawnMarks.check(): { Verdict }
	local world = SpawnProbe.world()
	local out: { Verdict } = {}
	for kind, list in points() do
		local data = Mobs[kind]
		local area = Map.areas[Map.hunts[kind]]
		for _, point in list do
			local problem, y = SpawnCheck.judge(world, point[1], point[3], data, area)
			table.insert(out, { kind = kind, x = point[1], z = point[3], y = y, problem = problem })
		end
	end
	return out
end

-- studs east of a slime's point, so that the two are not met at once
local MEADOW_SIDE = 14

function SpawnMarks.build()
	if workspace:FindFirstChild("MobSpots") then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "MobSpots"
	local all = workspace:GetAttribute("StandIns") == true
	local left: { [string]: boolean } = {}
	for _, spot in SpawnMarks.check() do
		if not all and not drawn(spot.kind) then
			left[spot.kind] = true
			continue
		elseif spot.problem or not spot.y then
			warn(`SpawnMarks: no {spot.kind} at {spot.x}, {spot.z}: {spot.problem}`)
			continue
		end
		local mark = Instance.new("Part")
		mark.Name = spot.kind
		-- half the width is the field. One enemy each, so a field of no size; a boss needs its arena
		local wide = if Mobs[spot.kind].boss then Map.areas[Map.hunts[spot.kind]].r * 2 else 0.05
		mark.Size = Vector3.new(wide, 0.05, wide)
		mark.Position = Vector3.new(spot.x, spot.y, spot.z)
		mark.Anchored, mark.Transparency = true, 1
		mark.CanCollide, mark.CanQuery, mark.CanTouch, mark.CastShadow = false, false, false, false
		mark:SetAttribute("Count", 1)
		mark.Parent = folder
	end
	-- the two of the second job (Data/Quests road_trouble), by the slime meadow
	-- without their meshes they are blocks, which is still better than a job nobody can do
	if Features.OpeningMode then
		local world = SpawnProbe.world()
		local placed = 0
		for _, point in Spawns.slime do
			local x, z = point[1] + MEADOW_SIDE, point[3]
			local problem, y = SpawnCheck.judge(world, x, z, Mobs.road_cutter, Map.areas.meadow)
			if not problem and y then
				local mark = Instance.new("Part")
				mark.Name, mark.Size, mark.Position = "road_cutter", Vector3.new(0.05, 0.05, 0.05), Vector3.new(x, y, z)
				mark.Anchored, mark.Transparency = true, 1
				mark.CanCollide, mark.CanQuery, mark.CanTouch, mark.CastShadow = false, false, false, false
				mark:SetAttribute("Count", 1)
				mark.Parent = folder
				placed += 1
				if placed == 2 then
					break
				end
			end
		end
		if placed < 2 then
			warn(`SpawnMarks: only {placed} road cutters found room by the slime meadow`)
		end
	end
	if Features.NewMobs then
		require(script.Parent.BandCamps).build(folder, SpawnProbe.world(), function(kind)
			return all or drawn(kind)
		end)
	end
	folder.Parent = workspace
	for kind in left do
		warn(`SpawnMarks: {kind} waits for its meshes (Data/CombatMeshes)`)
	end
end

return SpawnMarks
