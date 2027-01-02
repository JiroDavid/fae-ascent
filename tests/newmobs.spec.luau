local fs = require("@lune/fs")
local Features = require("../src/shared/Features")
local Bounties = require("../src/shared/Data/Bounties")
local HomeLife = require("../src/shared/Data/HomeLife")
local Loot = require("../src/shared/Data/Loot")
local Map = require("../src/shared/Data/MapLayout")
local Mobs = require("../src/shared/Data/Mobs")
local BossFx = require("../src/shared/Data/BossFx")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local MobEyes = require("../src/shared/Data/MobEyes")
local MobLooks = require("../src/shared/Data/MobLooks")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local NewMobs = require("../src/shared/Data/NewMobs")
local Quests = require("../src/shared/Data/Quests") :: any
local Relics = require("../src/shared/Data/Relics")
local SoundMap = require("../src/shared/Data/SoundMap")
local Spawns = require("../src/shared/Data/Spawns")
local Balance = require("../src/shared/Rules/Balance")
local Book = require("../src/shared/Rules/Book")
local BossFight = require("../src/shared/Rules/BossFight")
local Progression = require("../src/shared/Rules/Progression")
local Band = require("../src/shared/Rules/Band")
local Quest = require("../src/shared/Rules/Quest")
local Route = require("../src/shared/Rules/Route")

local function storage(flags)
	return {
		FindFirstChild = function(_, name)
			local value = flags[name]
			if value == nil then
				return nil
			end
			return {
				Value = value,
				IsA = function()
					return true
				end,
			}
		end,
	}
end

-- the main map's tables with the switch on
local function on()
	local areas, hunts = table.clone(Map.areas), table.clone(Map.hunts)
	NewMobs.apply(areas, hunts)
	return areas, hunts
end

local function far(ax, az, bx, bz)
	return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2)
end

local function roadGap(x, z)
	local best = math.huge
	for _, road in Map.roads do
		for i = 1, #road - 1 do
			local ax, az = road[i][1], road[i][2]
			local dx, dz = road[i + 1][1] - ax, road[i + 1][2] - az
			local t = math.clamp(((x - ax) * dx + (z - az) * dz) / math.max(dx * dx + dz * dz, 1e-6), 0, 1)
			best = math.min(best, far(x, z, ax + dx * t, az + dz * t))
		end
	end
	return best
end

return {
	["the switch is off in the main place and on in the lab"] = function()
		assert(Features.read(storage({ CombatMode = true }) :: any).NewMobs == false)
		assert(Features.read(storage({ NewMobs = true }) :: any).NewMobs == true)
		assert(Features.read(storage({ LabMode = true }) :: any).NewMobs == true)
		local project = fs.readFile("default.project.json")
		assert(
			string.find(project, '"NewMobs": { "$className": "BoolValue", "$properties": { "Value": false } }', 1, true)
		)
	end,
	["off, the main map is as it was"] = function()
		for id, field in NewMobs.fields do
			assert(Map.areas[id] == nil)
			for kind in field.points do
				assert(not Map.hunts[kind] and not Spawns[kind], kind)
			end
		end
		assert(Map.areas.toll == nil and Map.hunts.boar == "woods" and Map.hunts.bristle_boar == nil)
		for kind in NewMobs.counts do
			assert(not Map.hunts[kind] and not Spawns[kind], kind)
		end
		assert(Bounties.weekly_wilds.targets.bandit == nil)
	end,
	["on, the new boar has the old one's field and points and the band its road"] = function()
		local areas, hunts = on()
		assert(areas.toll and hunts.bristle_boar == "woods" and hunts.boar == "woods" and hunts.bandit == "toll")
		assert(hunts.road_cutter == "toll" and hunts.road_bowman == "toll" and hunts.band_captain == "toll")
		local points = NewMobs.spawns(Spawns)
		assert(points.thorn_golem_new == Spawns.thorn_golem and points.thorn_golem == nil)
		assert(points.bristle_boar == Spawns.boar and points.boar == nil and Spawns.boar ~= nil)
		assert(points.cloister_oni == Spawns.oni and points.oni == nil)
		assert(points.slime == nil and #points.mire_slime + #points.mire_slime_big == #Spawns.slime)
		assert(#points.mire_slime_big == #Spawns.slime // 3 and hunts.mire_slime_big == hunts.slime)
		local red = {}
		for _, field in NewMobs.red do
			for _, kind in field.kinds do
				assert(Mobs[kind], kind)
				red[kind] = true
			end
		end
		for kind in hunts do
			local old = red[kind]
				or kind == "bramble_witch"
				or kind == "boar"
				or kind == "bandit"
				or kind == "thorn_golem"
				or kind == "slime"
				or kind == "oni"
				or kind == "wolf"
				or kind == "wendigo"
				or kind == "spitter"
			assert(old or NewMobs.counts[kind] == "bandit" or points[kind], `{kind} lives nowhere`)
		end
		-- harder further from the start: past Boar Woods, short of the Cloister
		local function out(area)
			return far(area.x, area.z, Map.spawn[1], Map.spawn[2])
		end
		assert(out(areas.toll) > out(areas.woods) and out(areas.toll) < out(areas.cloister))
	end,
	["two small camps and one with the Captain, each man with a home"] = function()
		local captains = 0
		for _, camp in NewMobs.camps do
			local men = 0
			for kind, count in camp.men do
				assert(Mobs[kind] and HomeLife.homes[kind] and NewMobs.counts[kind] == "bandit", kind)
				men += count
			end
			captains += camp.men.band_captain or 0
			assert(camp.men.band_captain or men == 2, camp.id)
		end
		assert(captains == 1 and #NewMobs.camps == 3)
	end,
	["a camp is on open level land off the road, away from towns and the other fields"] = function()
		local areas = on()
		for i, camp in NewMobs.camps do
			assert(roadGap(camp.x, camp.z) > NewMobs.ROOM + 14, `{camp.id} is on the road`)
			assert(far(camp.x, camp.z, areas.toll.x, areas.toll.z) + 28 < areas.toll.r, camp.id)
			local middle = Map.height(camp.x, camp.z)
			for dx = -NewMobs.ROOM, NewMobs.ROOM, 4 do
				for dz = -NewMobs.ROOM, NewMobs.ROOM, 4 do
					if dx * dx + dz * dz <= NewMobs.ROOM ^ 2 then
						local x, z = camp.x + dx, camp.z + dz
						local ground = Map.kind(x, z)
						assert(ground == "grass" or ground == "rock", `{camp.id}: {ground} at {x}, {z}`)
						assert(math.abs(Map.height(x, z) - middle) <= NewMobs.RISE, `{camp.id}: not flat at {x}, {z}`)
					end
				end
			end
			for j = 1, i - 1 do
				local other = NewMobs.camps[j]
				assert(far(camp.x, camp.z, other.x, other.z) > 90, `{camp.id} and {other.id}`)
			end
		end
		for id, area in areas do
			if id ~= "toll" then
				assert(far(area.x, area.z, areas.toll.x, areas.toll.z) > area.r + areas.toll.r, id)
			end
		end
		for _, at in Map.npcs do
			assert(far(at[1], at[2], areas.toll.x, areas.toll.z) > areas.toll.r + 20)
		end
	end,
	["the field's levels are the ones the band is balanced for"] = function()
		local low, high = string.match(NewMobs.area.levels, "(%d+)-(%d+)")
		for kind, field in { road_cutter = 0, road_bowman = 0, band_captain = 0 } do
			local target = Balance.TARGETS[kind]
			assert(target.level >= tonumber(low) and target.level <= tonumber(high), kind)
			assert(Loot[kind].shares, kind)
		end
		assert(Balance.TARGETS.bristle_boar.level == Balance.TARGETS.boar.level)
	end,
	["a copy has the body, the clips, the sounds and the effects of its kind, and a page of its own"] = function()
		for kind, old in NewMobs.like do
			assert(MobRigIndex[kind] and MobRigIndex[kind] == MobRigIndex[old], `{kind} has no body`)
			assert(MobClipIndex.raw[kind] and MobClipIndex.raw[kind] == MobClipIndex.raw[old], `{kind} has no clips`)
			-- the meshes go by this name (client/MobBody)
			assert(MobLooks[kind] == (MobLooks[old] or old), kind)
			assert(SoundMap.SAME_VOICE[kind] == SoundMap.SAME_VOICE[old], `{kind} has another voice`)
			assert(BossFx.ORDINARY[kind] == BossFx.ORDINARY[old] and MobEyes[kind] == MobEyes[old], kind)
			assert(Mobs[kind].attacks == Mobs[old].attacks and Mobs[kind].name ~= Mobs[old].name, kind)
			assert(Band.is(kind) == Band.is(old), kind)
			assert(NewMobs.counts[kind] == nil and NewMobs.replaces[kind] == nil, `{kind} counts as another`)
		end
		local p = Progression.newProfile()
		Book.kill(p :: any, "slag_oni", {}, function()
			return 0
		end, true)
		assert(p.book.felled.slag_oni == 1 and p.book.felled.oni == nil and p.book.felled.cloister_oni == nil)
		assert(
			not Quest.counts({ kind = "kill", targets = { oni = true } } :: any, { kind = "kill", target = "slag_oni" })
		)
	end,
	["the fields of Forge and Moonmere are filled, for their levels, and pay more than the cloister"] = function()
		local areas, hunts = on()
		local points, seen = NewMobs.spawns(Spawns), 0
		for id, field in NewMobs.fields do
			local area = areas[id]
			local low, high = string.match(area.levels, "(%d+)-(%d+)")
			local all = {}
			for kind, list in field.points do
				seen += 1
				assert(NewMobs.like[kind] and hunts[kind] == id and points[kind] == list and Spawns[kind] == nil, kind)
				assert(#list >= 7 and #list <= 9, `{kind}: {#list}`)
				local target, mob, old = Balance.TARGETS[kind], Mobs[kind], Mobs[NewMobs.like[kind]]
				assert(target.level >= tonumber(low) and target.level <= tonumber(high), kind)
				assert(mob.xp >= 95 and mob.xp <= 130 and mob.coins >= 18 and mob.coins <= 26, kind)
				assert(mob.xp > old.xp and mob.coins > old.coins and mob.health > old.health, kind)
				local dust = false
				for _, drop in Loot[kind].drops do
					dust = dust or drop.item == "fae_dust"
				end
				assert(dust and Loot[kind].shares and #Loot[kind].drops >= #Loot[NewMobs.like[kind]].drops, kind)
				for _, p in list do
					local where = `{kind} at {p[1]}, {p[3]}`
					assert(far(p[1], p[3], area.x, area.z) + mob.radius < area.r, `{where} is outside`)
					local ground = Map.kind(p[1], p[3])
					assert(ground ~= "sea" and ground ~= "water" and ground ~= "roof", `{where} is on {ground}`)
					assert(
						math.abs(Map.height(p[1], p[3]) - p[2]) < 8,
						`{where}: the map says {Map.height(p[1], p[3])}`
					)
					for _, other in all do
						local need = mob.radius + Mobs[other.kind].radius + (if other.kind == kind then 2 else 12)
						assert(far(p[1], p[3], other.p[1], other.p[3]) > need, `{where} is too near to {other.kind}`)
					end
					table.insert(all, { kind = kind, p = p })
				end
			end
		end
		assert(seen == 4, seen)
		local wolves = points.moon_wolf
		for i = 1, #wolves, 3 do
			for a = i, i + 2 do
				for b = i, a - 1 do
					assert(far(wolves[a][1], wolves[a][3], wolves[b][1], wolves[b][3]) < 16, `pack {i}`)
				end
			end
		end
	end,
	["a way leads on from the quarry and from the lake"] = function()
		for id, from in { slag = Map.areas.quarry, shore = Map.areas.lake } do
			local to = NewMobs.fields[id].area
			local way = Route.find(from.x, from.z, to.x, to.z)
			local last = way[#way]
			assert(#way > 3 and far(last.x or last[1], last.z or last[2], to.x, to.z) < 2, id)
		end
	end,
	["the new kinds count for bandit and boar quests"] = function()
		local tusks = Quests.tusks_on_the_path
		assert(Quest.counts(tusks, { kind = "kill", target = "bristle_boar" }))
		assert(not Quest.counts(tusks, { kind = "kill", target = "redroot_boar" }))
		assert(not Quest.counts(tusks, { kind = "kill", target = "road_cutter" }))
		assert(Quest.counts(Bounties.daily_boars, { kind = "kill", target = "bristle_boar" }))
		local bandits = { kind = "kill", targets = { bandit = true } }
		for _, kind in { "road_cutter", "road_bowman", "band_captain" } do
			assert(Quest.counts(bandits :: any, { kind = "kill", target = kind }), kind)
		end
	end,
	["a defeat fills both pages of the Tally and may leave the older relic"] = function()
		local p = Progression.newProfile()
		local function never()
			return 1
		end
		local find, new = Book.kill(p :: any, "road_bowman", {}, never, true)
		assert(new and find and find.relic == "bandit" and Relics.bandit)
		assert(p.book.felled.road_bowman == 1 and p.book.felled.bandit == 1)
		find = Book.kill(p :: any, "bristle_boar", {}, never, true)
		assert(find and find.relic == "boar" and p.book.felled.boar == 1)
	end,
	["the cleave takes half of a held guard, a perfect one stops it"] = function()
		assert(Mobs.band_captain.attacks.cleave.guard == "half")
		local outcome, through = BossFight.guarded("Pb", "blocked", 0.2, 1, 0.2)
		assert(outcome == "blocked" and math.abs(through - 0.6) < 1e-9)
		assert(BossFight.guarded("Pb", "perfect", 0.2, 0.1, 0.2) == "perfect")
		local service = fs.readFile("src/server/Services/MobService.luau")
		assert(string.find(service, 'attack.guard == "half" then "Pb"', 1, true))
	end,
}
