local WeaponMeshes = require("../src/shared/Data/WeaponMeshes")
local Combat = require("../src/shared/Rules/Combat")
local Crafting = require("../src/shared/Rules/Crafting")
local Inventory = require("../src/shared/Rules/Inventory")
local Items = require("../src/shared/Data/Items")
local Loadout = require("../src/shared/Rules/Loadout")
local Moves = require("../src/shared/Data/Moves")
local Orbs = require("../src/shared/Rules/Orbs")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Quests = require("../src/shared/Data/Quests")
local Race = require("../src/shared/Rules/Race")
local Races = require("../src/shared/Data/Races")
local Weapon = require("../src/shared/Rules/Weapon")
local Swings = require("../src/shared/Data/Swings")
local WeaponTypes = require("../src/shared/Data/WeaponTypes")
local WeaponStandIns = require("../src/shared/Data/WeaponStandIns")

local function weaponOf(kind)
	for id, item in Items do
		if item.weaponType == kind then
			return id
		end
	end
	error(kind)
end

local function cindren()
	local p = Progression.newProfile()
	Race.choose(p, "cindren", false)
	return p
end

return {
	["every weapon has a type, and every race has its own wooden one"] = function()
		for id, item in Items do
			assert(item.kind and item.description ~= "", id)
			assert((item.kind == "weapon") == (item.weaponType ~= nil), id)
			assert(item.kind ~= "weapon" or WeaponTypes[item.weaponType], id)
		end
		for id, race in Races do
			local kind = Weapon.typeOf(race.training)
			assert(kind and kind.race == id, id)
		end
	end,
	["every weapon type has its own combo, animated up to each hit and back to its guard"] = function()
		for id in WeaponTypes do
			local weapon = weaponOf(id)
			local combo = Weapon.combo(weapon)
			assert(#combo >= (if id == "blade" then 4 else 6) and combo[1] == id .. 1 and Swings.guards[id], id)
			assert(Weapon.finishes(weapon, combo[#combo]) and not Weapon.finishes(weapon, combo[1]), id)
			local every = table.move(Weapon.air(weapon), 1, 2, #combo + 1, table.clone(combo))
			table.insert(every, Weapon.charge(weapon))
			for _, moveId in every do
				local move, swing = Moves[moveId], Swings.moves[moveId]
				-- two types borrow the old swings of the blade, and none of those is seen any more
				if move.drawn or WeaponStandIns.moves[id] == "blade" then
					continue
				end
				assert(swing and swing.duration == move.duration and swing.hit == move.hit, moveId)
				local last = 0
				for i, key in swing.keys do
					assert(i == 1 or key.t > last, `{moveId} {i}`)
					assert(#key.body == 6 and #key.chest == 3, moveId)
					last = key.t
				end
				assert(last == move.duration, moveId)
				for _, moment in Combat.hitTimes(moveId) do
					assert(moment < Combat.open(moveId), moveId)
				end
				assert(Combat.open(moveId) < move.duration, moveId)
			end
		end
	end,
	["a charge has two stages, and waiting for the second one pays"] = function()
		for id, kind in WeaponTypes do
			local charge, hold = Weapon.charge(weaponOf(id)), Swings.charges[id]
			local move = Moves[charge]
			local first, full = move.charge[1], move.charge[2]
			assert(hold and hold.duration == full and hold.keys[2].t < hold.keys[3].t, id)
			assert(Combat.chargeStage(charge, first - 0.01) == 0 and Combat.chargeStage(charge, first) == 1, id)
			assert(Combat.chargeStage(charge, full) == 2 and Combat.chargeStage(charge, 99) == 2, id)
			local one, two = Combat.chargeGain(charge, 1), Combat.chargeGain(charge, 2)
			local open = Combat.open(charge)
			assert(one == 1 and two / (full + open) > one / (first + open), id)
			assert(move.multiplier > Moves[id .. 1].multiplier * 1.5, id)
			assert((move.bolt ~= nil) == (kind.group == "magic") and not Combat.isSkill(charge), id)
		end
		assert(Combat.chargeStage("blade1", 99) == 0 and Combat.chargeGain("blade1", 2) == 1)
	end,
	["a combo plays every swing once and never leaves a long pause"] = function()
		for id in WeaponTypes do
			local combo, seen = Weapon.combo(weaponOf(id)), {}
			local function rest(moveId)
				local times = Combat.strikes(moveId)
				return Combat.open(moveId) - times[#times]
			end
			for _, moveId in combo do
				assert(Moves[moveId] and not seen[moveId], moveId)
				seen[moveId] = true
				assert(Moves[moveId].drawn or rest(moveId) <= rest(combo[1]) * 1.25 + 0.04, moveId)
			end
			assert(id == "blade" or not Moves[id .. #combo + 1], id)
		end
	end,
	["a swing that hits twice shares its damage"] = function()
		assert(#Combat.hitTimes("claws3") == 2)
		assert(Combat.damage("claws3", 50, 50) == 90 and Combat.damage("claws4", 50, 50) == 150)
	end,
	["a greatsword swing winds up for at least half a second"] = function()
		for _, id in Weapon.combo("training_greatsword") do
			assert(Moves[id].hit >= 0.7, id)
		end
	end,
	["a greatsword is slower than a blade, which is slower than twin blades, and hits harder to match"] = function()
		local great = Weapon.feel("training_greatsword")
		local blade = Weapon.feel("starter_sword")
		local daggers = Weapon.feel("training_dual_blades")
		assert(great.pace < blade.pace * 0.65 and great.hit > blade.hit * 1.6)
		-- the paces are those of the anim-kit
		assert(daggers.pace > blade.pace * 1.15 and daggers.hit < blade.hit)
		local hammer = Weapon.feel("training_hammer")
		assert(hammer.pace < blade.pace * 0.65 and hammer.hit > blade.hit * 1.6)
	end,
	["no weapon deals far more damage over time than another"] = function()
		for id, item in Items do
			if item.kind == "weapon" then
				local feel = Weapon.feel(id)
				local rate = feel.hit * feel.pace
				assert(rate > 2.8 and rate < 3.4, `{id} {rate}`)
			end
		end
	end,
	["a heavy weapon locks you in for longer"] = function()
		local light, heavy = {}, {}
		Combat.begin(light, "dual_blades1", 100)
		Combat.begin(heavy, "greatsword1", 100)
		assert(Combat.begin(light, "dual_blades2", 100.25))
		assert(not Combat.begin(heavy, "greatsword2", 101.1) and Combat.begin(heavy, "greatsword2", 101.2))
	end,
	["arriving early is forgiven but never adds up"] = function()
		local used, now, landed = {}, 0, 0
		local combo = Loadout.combo("umbral", "training_dual_blades")
		while now < 10 do
			if Combat.begin(used, combo[landed % #combo + 1], now, 0, 0.1) then
				landed += 1
			end
			now += 0.01
		end
		local fair = 10 * Weapon.feel("training_dual_blades").pace
		assert(landed <= fair + 2, `{landed} swings, {fair} is fair`)
	end,
	["every weapon type has a wooden model with its own mesh names"] = function()
		local seen = {}
		for id in WeaponTypes do
			-- borrowed or built of parts, see Data/WeaponStandIns and Data/Looks
			if WeaponStandIns.meshes[id] or id == "umbrella" or id == "fan" or id == "spear" then
				continue
			end
			local entries = WeaponMeshes[id]
			assert(entries and #entries > 0, id)
			for _, entry in entries do
				assert(not seen[entry.mesh], entry.mesh)
				seen[entry.mesh] = true
				assert(entry.size[1] > 0 and entry.size[2] > 0 and entry.size[3] > 0, entry.mesh)
			end
		end
	end,
	["races stay in their own weapon group and borrow weapons at a cost"] = function()
		assert(Weapon.canUse("cindren", "training_dual_blades") and not Weapon.canUse("cindren", "training_umbrella"))
		assert(Weapon.canUse("undra", "training_scythe") and not Weapon.canUse("undra", "starter_sword"))
		assert(Weapon.mastery("cindren", "training_greatsword") == 1)
		assert(Weapon.mastery("cindren", "training_katana") == 0.75)
		assert(Weapon.mastery("cindren", "training_dual_blades") == 1 and Weapon.mastery("undra", "training_spear") == 1)
		assert(Weapon.canUse("undra", "training_spear") and Weapon.canUse("cindren", "training_dual_blades"))
		assert(Weapon.mastery("cindren", "starter_sword") == 1 and Weapon.mastery("", "training_katana") == 1)
	end,
	["the fan belongs to the melodin alone"] = function()
		for _, id in { "training_fan", "iron_fan", "fae_fan" } do
			assert(Weapon.canUse("melodin", id), id)
			for _, race in { "undra", "noxling", "cindren" } do
				assert(not Weapon.canUse(race, id), race)
			end
		end
	end,
	["swapping weapons keeps both and their upgrades"] = function()
		local p = cindren()
		Inventory.add(p, "slime_gel", 3)
		p.coins = 10
		assert(Crafting.craft(p, "sword_upgrade_1"))
		assert(Weapon.give(p, "training_hammer") and not Weapon.give(p, "training_hammer"))
		assert(Weapon.equip(p, "training_hammer") and p.weapon.upgrade == 0)
		assert(p.weapons.training_greatsword == 1 and not p.weapons.training_hammer)
		assert(Weapon.equip(p, "training_greatsword") and p.weapon.upgrade == 1)
	end,
	["only owned, usable weapons can be equipped"] = function()
		local p = cindren()
		assert(not Weapon.equip(p, "training_hammer") and not Weapon.equip(p, "carrot"))
		assert(not Weapon.give(p, "carrot") and not Weapon.give(p, "nonsense"))
		Weapon.give(p, "training_umbrella")
		local ok, why = Weapon.equip(p, "training_umbrella")
		assert(not ok and why == "wrong group" and p.weapon.id == "training_greatsword")
	end,
	["changing to a race that cannot hold the weapon puts it in the bag"] = function()
		local p = cindren()
		Weapon.give(p, "training_hammer")
		assert(Race.choose(p, "undra", true))
		assert(p.weapon.id == "training_umbrella" and p.weapons.training_hammer == 0)
	end,
	["magic weapons throw something, every other weapon has to get close"] = function()
		for id, kind in WeaponTypes do
			for _, moveId in Weapon.combo(weaponOf(id)) do
				local bolt = Moves[moveId].bolt
				assert((bolt ~= nil) == (kind.group == "magic"), moveId)
				assert(not bolt or bolt.reach > 40, moveId)
			end
			assert(Moves[Weapon.air(weaponOf(id))[2]].dive, id)
		end
	end,
	["a bolt flies to the first enemy ahead"] = function()
		local bolt = Moves.staff1.bolt
		local function at(x, y, z)
			return { X = x, Y = y, Z = z }
		end
		assert(Combat.aim(bolt, { at(0, 0, -40), at(2, 1, -20), at(0, 0, 10) }) == 2)
		assert(Combat.aim(bolt, { at(0, 0, 10), at(20, 0, -10), at(0, 0, -80) }) == nil)
		assert(Combat.aim(bolt, { at(0, 0, -55) }) == nil and Combat.aim(bolt, { at(0, 0, -55) }, 0.15) == 1)
	end,
	["story items are handed over and used up"] = function()
		for id, quest in Quests do
			for _, item in { quest.reward or false, quest.takes or false } do
				assert(not item or Items[item].kind == "quest", id)
			end
		end
		local p = cindren()
		Quest.accept(p, "first_blade")
		p.quests.active.first_blade = 3
		assert(Quest.turnIn(p, "first_blade", "guide") and Inventory.count(p, "pip_letter") == 1)
		p.weapon.upgrade = 1
		Quest.accept(p, "sharper_edge")
		assert(Quest.turnIn(p, "sharper_edge", "blacksmith") and Inventory.count(p, "pip_letter") == 0)
	end,
	["orbs are taken once, in time and nearby"] = function()
		assert(Orbs.new("nonsense", 0) == nil)
		local drop = Orbs.new("slime", 100)
		assert(drop.health == 2 and drop.mana == 2)
		assert(not Orbs.take(drop, "health", 100, 500) and not Orbs.take(drop, "health", 200, 5))
		assert(not Orbs.take(drop, "health", 100, 0 / 0) and not Orbs.take(drop, "xp", 100, 5))
		assert(Orbs.take(drop, "health", 100, 5) and Orbs.take(drop, "health", 100, 5))
		assert(not Orbs.take(drop, "health", 100, 5) and Orbs.take(drop, "mana", 100, 5))
	end,
}
