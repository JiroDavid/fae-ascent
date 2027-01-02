local fs = require("@lune/fs")
local ClipIndex = require("../src/shared/Data/ClipIndex")
local KitIndex = require("../src/shared/Data/KitIndex")
local Races = require("../src/shared/Data/Races")
local Moves = require("../src/shared/Data/Moves")
local Swings = require("../src/shared/Data/Swings")
local Clip = require("../src/shared/Rules/Clip")
local Combat = require("../src/shared/Rules/Combat")
local Loadout = require("../src/shared/Rules/Loadout")
local Progression = require("../src/shared/Rules/Progression")
local Race = require("../src/shared/Rules/Race")
local Stamina = require("../src/shared/Rules/Stamina")
local WeaponTypes = require("../src/shared/Data/WeaponTypes")

local AirAttack = require("../src/shared/Rules/AirAttack")
local Stance = require("../src/shared/Rules/Stance")

-- every player is six blocks, so what he sees are the clips of Data/Clips6*
local Clips6 = {}
for _, file in fs.readDir("src/shared/Data") do
	local part = string.match(file, "^(Clips6%a*)%.luau$")
	for name, clip in if part then (require :: any)(`../src/shared/Data/{part}`) else {} do
		Clips6[name] = clip
	end
end
local function seen(kit, name)
	local own = AirAttack.clip(Clips6, kit, name)
	return if own then Clips6[own] else ClipIndex.get(kit, name)
end

local FRAME = 1 / 60 + 1e-3
local REACTS = { light = true, heavy = true, launch = true, slam = true }
local VERBS = {}
for _, name in
	{ "at", "offset", "fx", "sound", "pitch", "volume", "trail", "shake", "fov", "punch", "stop", "always", "push" }
do
	VERBS[name] = true
end
for _, name in { "dash", "over", "through", "ghost", "leap", "hang", "drop" } do
	VERBS[name] = true
end

local function each(run)
	for race, kit in KitIndex.kits do
		for id, move in kit.moves do
			run(id, move, race, kit)
		end
	end
end

local function born(race)
	local p = Progression.newProfile()
	Race.choose(p, race, false)
	return p
end

return {
	["every race has a combo, four skills and an ultimate for its own weapon"] = function()
		for race in Races do
			local kit = KitIndex.kits[race]
			assert(kit and WeaponTypes[kit.weapon].race == race, race)
			assert(#kit.combo >= 3, race)
			local seen, count = {}, 0
			for _, id in kit.combo do
				assert(kit.moves[id] and not Moves[id].mana and not seen[id], id)
				seen[id] = true
			end
			assert(#kit.air == 2 and Moves[kit.air[2]].dive, race)
			for _, id in kit.air do
				assert(kit.moves[id] and Moves[id].air and not Moves[id].mana and not seen[id], id)
				seen[id] = true
			end
			for _, slot in Loadout.SLOTS do
				local id = kit.slots[slot]
				assert(id and kit.moves[id] and not seen[id], `{race} {slot}`)
				seen[id] = true
				assert((Moves[id].ultimate == true) == (slot == "X"), id)
			end
			for id in kit.moves do
				count += 1
				assert(seen[id] and string.sub(id, 1, #race + 1) == race .. "_", id)
				assert(Moves[id].kit == race, id)
			end
			assert(count == #kit.combo + 7, race)
			assert(Moves[kit.combo[#kit.combo]].finisher, `{race} has no finisher`)
		end
	end,
	["skills cost cooldown, mana and stamina, and ultimates cost the most"] = function()
		each(function(id, move, _, kit)
			assert(move.cooldown > 0 and move.name, id)
			if table.find(kit.combo, id) or table.find(kit.air, id) then
				return
			end
			assert(move.mana > 0 and move.stamina > 0 and move.about, id)
			if move.ultimate then
				assert(move.cooldown >= 45 and move.mana >= 50 and move.stamina >= 30, id)
			else
				assert(move.cooldown < 45 and move.mana <= 50 and move.stamina <= 40, id)
			end
		end)
	end,
	["every blow lands before the cancel point, and that before the end"] = function()
		each(function(id, move)
			local strikes = Combat.strikes(id)
			for i = 2, #strikes do
				assert(strikes[i] > strikes[i - 1], id)
			end
			assert(strikes[#strikes] < Combat.cancel(id), `{id} can be cancelled before it lands`)
			assert(Combat.cancel(id) <= Combat.open(id) and Combat.open(id) < move.duration, id)
			assert(not move.react or REACTS[move.react], id)
		end)
	end,
	["animation and damage agree within one frame"] = function()
		each(function(id, move, race)
			-- the anim-kit draws those, see kitswing.spec
			if move.drawn then
				return
			end
			local clip = seen(race, move.clip)
			if not clip then
				-- until it is drawn the old swings stand in
				assert(move.parts and #move.parts > 0, `{id} has neither a clip nor parts`)
				for _, part in move.parts do
					assert(Swings.moves[part.swing], `{id} {part.swing}`)
				end
				return
			end
			assert(math.abs(clip.length - move.duration) <= FRAME, `{id}: clip {clip.length} s, move {move.duration} s`)
			local strikes = Combat.strikes(id)
			for i, moment in strikes do
				local mark = clip.marks["hit" .. i]
				assert(mark, `{id}: the clip has no hit{i}`)
				assert(math.abs(mark - moment) <= FRAME, `{id}: hit{i} is {mark} s in the clip, {moment} s in the kit`)
			end
			assert(not clip.marks["hit" .. #strikes + 1], `{id}: the clip hits more often than the kit`)
		end)
	end,
	["the clips of the shared weapons agree with their damage and know every moment"] = function()
		for name, kit in KitIndex.extra do
			for id, move in kit.moves do
				if move.drawn then
					continue
				end
				local clip = seen(name, move.clip)
				assert(clip, id)
				assert(
					math.abs(clip.length - move.duration) <= FRAME,
					`{id}: clip {clip.length} s, move {move.duration} s`
				)
				local hits = Combat.hitTimes(id)
				for i, event in move.timeline do
					assert(
						Clip.moment(event.at, hits, clip.marks, move),
						`{id} event {i}: nothing is called {event.at}`
					)
				end
			end
		end
	end,
	["every timeline event happens, does something known and finds its effect"] = function()
		each(function(id, move, race)
			local clip = seen(race, move.clip)
			local source = fs.readFile(`src/client/KitFx/{race}.luau`)
			assert(move.timeline and #move.timeline > 0, id)
			for i, event in move.timeline do
				for name in event do
					assert(VERBS[name], `{id} event {i}: unknown {name}`)
				end
				assert(
					type(event.trail) ~= "string" or event.trail == "left" or event.trail == "right",
					`{id} event {i}`
				)
				local moment = Clip.moment(event.at, Combat.hitTimes(id), clip and clip.marks, move)
				assert(moment, `{id} event {i}: nothing is called {event.at}`)
				-- a whoosh that is due before the click sounds at once
				moment = if move.drawn then math.max(0, moment + (event.offset or 0)) else moment + (event.offset or 0)
				assert(moment >= 0 and moment <= math.max(move.duration, Combat.hitTimes(id)[#Combat.hitTimes(id)]), id)
				assert(
					not event.fx or string.find(source, `function {race}.{event.fx}(`, 1, true),
					`{id}: KitFx/{race}.luau has no function {race}.{event.fx}`
				)
			end
		end)
	end,
	["what a move grants comes with one of its own blows"] = function()
		each(function(id, move)
			local on = move.grantsOn
			assert(not on or (on % 1 == 0 and on >= 1 and on <= #Combat.strikes(id)), id)
			local pulls = move.pullOn
			assert(not pulls or (move.pull and pulls % 1 == 0 and pulls >= 1 and pulls <= #Combat.strikes(id)), id)
		end)
		-- the hill and the moon have to be down before the ground suffers
		assert(Moves.terran_x.grantsOn == 2 and Moves.noxling_x.grantsOn == 3 and Moves.cindren_x.grantsOn == 2)
	end,
	["a kit only answers to its own race and weapon"] = function()
		for race, kit in KitIndex.kits do
			local p = born(race)
			assert(Loadout.kit(race, p.weapon.id) == kit, race)
			for id in kit.moves do
				assert(Loadout.canUse(race, p.weapon.id, p.skills, id), id)
				assert(not Loadout.canUse("nobody", p.weapon.id, p.skills, id), id)
			end
			-- the plain combo and the charged swing of the weapon are replaced
			assert(not Loadout.canUse(race, p.weapon.id, p.skills, kit.weapon .. "1"), race)
			assert(not Loadout.canUse(race, p.weapon.id, p.skills, kit.weapon .. "_charge"), race)
			assert(not Loadout.canUse(race, p.weapon.id, p.skills, kit.weapon .. "_air1"), race)
		end
		local p = born("cindren")
		assert(not Loadout.canUse("cindren", "training_katana", p.skills, "katana1"))
		assert(not Loadout.canUse("cindren", "training_katana", p.skills, "katana_charge"))
		assert(not Loadout.canUse("cindren", "training_katana", p.skills, "umbral_q"))
	end,
	["a weapon swings the same in every hand, the abilities are those of the race"] = function()
		for race, own in KitIndex.kits do
			local p = born(race)
			for kind, holder in KitIndex.kits do
				local id = Races[kind].training
				local kit = Loadout.kit(race, id)
				assert(kit.combo == holder.combo and kit.air == holder.air, `{race} {id}`)
				assert(Stance.guard(holder.weapon) ~= nil and Stance.style(holder.weapon) ~= nil, id)
				for _, slot in Loadout.SLOTS do
					assert(kit.slots[slot] == own.slots[slot], `{race} {id} {slot}`)
					assert(Loadout.canUse(race, id, p.skills, own.slots[slot]), `{race} {id} {slot}`)
				end
				for _, list in { kit.combo, kit.air } do
					for _, move in list do
						assert(Loadout.canUse(race, id, p.skills, move), `{race} {id} {move}`)
						local rule = KitIndex.tint(Moves[move], race, "test")
						assert(rule.clip == Moves[move].clip and rule.multiplier == Moves[move].multiplier, move)
						assert((rule == Moves[move]) == (race == kind), move)
						for _, event in if race == kind then {} else rule.timeline do
							assert(not event.fx, move)
						end
					end
				end
			end
		end
	end,
	["the skills of a kit open one after the other, the swings are there from the start"] = function()
		for race, kit in KitIndex.kits do
			local p = born(race)
			for _, slot in Loadout.SLOTS do
				local id, level = kit.slots[slot], Loadout.UNLOCK[slot]
				if level > 1 then
					assert(not Loadout.canUse(race, p.weapon.id, p.skills, id, level - 1), id)
					assert(Loadout.moveOn(race, p.weapon.id, p.skills, slot, level - 1) == nil, id)
				end
				assert(Loadout.canUse(race, p.weapon.id, p.skills, id, level), id)
				assert(Loadout.moveOn(race, p.weapon.id, p.skills, slot, level) == id, id)
			end
			assert(Loadout.canUse(race, p.weapon.id, p.skills, kit.combo[1], 1), race)
		end
		assert(Loadout.UNLOCK.Q == 1 and Loadout.UNLOCK.X == 10)
		assert(#Loadout.opened(1, 1) == 0 and table.concat(Loadout.opened(1, 4)) == "ER")
	end,
	["nobody can send only finishers"] = function()
		local combo = { "a", "b", "c", "d" }
		assert(Loadout.follows(combo, nil, "a") and not Loadout.follows(combo, nil, "d"))
		assert(Loadout.follows(combo, 1, "b") and Loadout.follows(combo, 1, "c") and not Loadout.follows(combo, 1, "d"))
		assert(not Loadout.follows(combo, 4, "d") and Loadout.follows(combo, 4, "a"))
		assert(Loadout.follows(combo, nil, "some_skill"))
	end,
	["ultimates cool down like everything else"] = function()
		local used = {}
		assert(Combat.begin(used, "cindren_x", 100))
		assert(not Combat.begin(used, "cindren_x", 130) and Combat.begin(used, "cindren_x", 160.1))
	end,
	["a skill may cut a swing short at its cancel point, the next swing may not"] = function()
		local move = Moves.cindren_m1_1
		assert(Combat.cancel("cindren_m1_1") < Combat.open("cindren_m1_1"))
		local early = 100 + move.cancel + 0.01
		local used = {}
		Combat.begin(used, "cindren_m1_1", 100)
		assert(not Combat.begin(used, "cindren_q", 100 + move.hit) and not Combat.begin(used, "cindren_m1_2", early))
		assert(Combat.begin(used, "cindren_q", early))
	end,
	["the server refuses moves without the stamina for them, and a small debt is kept"] = function()
		local ledger = Stamina.new()
		assert(Stamina.value(ledger, 0) == 100 and Stamina.can(ledger, 100, 0))
		Stamina.spend(ledger, 90, 10)
		assert(Stamina.can(ledger, 13, 10) and not Stamina.can(ledger, 15, 10))
		Stamina.spend(ledger, 13, 10)
		assert(not Stamina.can(ledger, 5, 10.6) and Stamina.can(ledger, 0, 10))
		assert(math.abs(Stamina.value(ledger, 11.8) - 21) < 1e-6 and Stamina.value(ledger, 99) == 100)
	end,
	["there is no ultimate meter left"] = function()
		for _, path in
			{
				"src/server/Services/CombatService.luau",
				"src/client/Combat.client.luau",
				"src/client/SkillTree.client.luau",
				"src/shared/Rules/Status.luau",
				"src/shared/Rules/Balance.luau",
			}
		do
			local source = fs.readFile(path)
			for _, gone in { '"Ultimate"', "ULT_", "Status.charge", "Status.ready" } do
				assert(not string.find(source, gone, 1, true), `{path} still has {gone}`)
			end
		end
	end,
}
