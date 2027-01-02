-- the weapon types of 2026-12-31: what they borrow, the shared kits and the way old saves go over to them
local fs = require("@lune/fs")
local Items = require("../src/shared/Data/Items")
local KitIndex = require("../src/shared/Data/KitIndex")
local ClipIndex = require("../src/shared/Data/ClipIndex")
local Moves = require("../src/shared/Data/Moves")
local Races = require("../src/shared/Data/Races")
local Recipes = require("../src/shared/Data/Recipes")
local WeaponStandIns = require("../src/shared/Data/WeaponStandIns")
local WeaponTypes = require("../src/shared/Data/WeaponTypes")
local Loadout = require("../src/shared/Rules/Loadout")
local Progression = require("../src/shared/Rules/Progression")
local Race = require("../src/shared/Rules/Race")

local function born(race)
	local p = Progression.newProfile()
	Race.choose(p, race, false)
	return p
end

return {
	["daggers, staff and lute are no weapons any more"] = function()
		for _, kind in { "daggers", "staff", "lute" } do
			assert(not WeaponTypes[kind], kind)
			for id, item in Items do
				assert(item.weaponType ~= kind, id)
			end
		end
	end,
	["the shared weapons and the light greatsword swing alike for everybody, with the abilities of the race"] = function()
		for race in Races do
			for _, kind in { "dual_blades", "spear", "light_greatsword" } do
				local p = born(race)
				local id = "training_" .. kind
				local kit = Loadout.kit(race, id)
				assert(
					kit.combo == KitIndex.extra[kind].combo and kit.slots == KitIndex.kits[race].slots,
					`{race} {kind}`
				)
				assert(not Loadout.canUse(race, id, p.skills, KitIndex.extra[kind].slots.Q), `{race} {kind}`)
				assert(Loadout.combo(race, id)[1] == kind .. "_m1_1", kind)
				assert(Loadout.canUse(race, id, p.skills, kit.slots.Q, 1), race)
				assert(not Loadout.canUse(race, id, p.skills, kind .. "1", 1), race)
			end
		end
	end,
	["a shared kit has whole moves of its own, the clips of its donor and the element of the hand"] = function()
		for name, kit in KitIndex.extra do
			local count = 0
			for id, move in kit.moves do
				count += 1
				assert(Moves[id] == move and move.kit == name and string.sub(id, 1, #name + 1) == name .. "_", id)
				assert(not move.element and not move.heal and not move.shield and not move.linger, id)
				for i, event in move.timeline do
					local path = `src/client/KitFx/{name}.luau`
					assert(
						not event.fx
							or (fs.isFile(path) and string.find(fs.readFile(path), `{name}.{event.fx}`, 1, true)),
						`{id} event {i}: no effect {event.fx}`
					)
				end
				assert(ClipIndex.get(name, move.clip) == ClipIndex.get(kit.stand, move.clip), id)
				local tinted = KitIndex.tint(move, "undra", "water")
				assert(tinted.element == "water" and tinted.race == "undra" and move.element == nil, id)
				assert(KitIndex.tint(move, "undra", "water") == tinted, id)
			end
			assert(count == #kit.combo + 7, name)
		end
		assert(KitIndex.tint(Moves.cindren_q, "undra", "water") == Moves.cindren_q)
	end,
	["every borrowed weapon has its plain swings"] = function()
		for new, old in WeaponStandIns.moves do
			assert(WeaponTypes[new], new)
			assert(Moves[old .. "1"].drawn or Moves[new .. "1"].duration == Moves[old .. "1"].duration, new)
			assert(Moves[new .. "_charge"] and Moves[new .. "_air2"], new)
			assert(
				(Moves[new .. "1"].bolt == nil) == (WeaponStandIns.noBolt[new] or Moves[old .. "1"].bolt == nil),
				new
			)
		end
	end,
	["the smith cuts the wooden weapons no race is handed"] = function()
		for _, id in { "training_dual_blades", "training_spear", "training_light_greatsword" } do
			assert(Recipes["make_" .. id] and Recipes["make_" .. id].makes == id, id)
		end
	end,
	["an owner of a retired weapon gets the new one with its upgrades, and nothing is lost"] = function()
		for _, version in { 4, 8 } do
			local p = born("umbral")
			p.version = version
			p.weapon = { id = "iron_daggers", upgrade = 3 }
			p.weapons = { fae_staff = 2, warden_lute = 4, warden_daggers = 1, training_daggers = 5, starter_sword = 1 }
			Progression.migrate(p)
			assert(p.version == Progression.newProfile().version)
			assert(p.weapon.id == "iron_katana" and p.weapon.upgrade == 3, p.weapon.id)
			local bag = p.weapons
			assert(bag.fae_umbrella == 2 and bag.warden_fan == 4 and bag.warden_katana == 1, "lost")
			-- the plain blade became his steel katana, and there was a better one
			assert(bag.training_katana == 5 and not bag.starter_sword, "lost")
			local count = 0
			for id in bag do
				assert(Items[id], id)
				count += 1
			end
			assert(count == 4)
			-- and running it again changes nothing
			Progression.migrate(p)
			assert(p.weapons.fae_umbrella == 2 and p.weapon.id == "iron_katana")
		end
	end,
	["a blade becomes the weapon of the race, a weapon of another race leaves the hand"] = function()
		local p = born("cindren")
		p.version, p.weapon, p.weapons = 9, { id = "iron_blade", upgrade = 4 }, { starter_sword = 2, iron_greatsword = 1 }
		Progression.migrate(p)
		assert(p.weapon.id == "iron_greatsword" and p.weapon.upgrade == 4)
		assert(p.weapons.training_greatsword == 2 and not p.weapons.iron_greatsword)
		p = born("cindren")
		p.version, p.weapon, p.weapons = 9, { id = "iron_spear", upgrade = 3 }, { training_greatsword = 1 }
		Progression.migrate(p)
		assert(p.weapon.id == "training_greatsword" and p.weapon.upgrade == 1 and p.weapons.iron_spear == 3)
		p = born("umbral")
		p.version, p.weapon = 9, { id = "fae_dual_blades", upgrade = 2 }
		Progression.migrate(p)
		assert(p.weapon.id == "fae_dual_blades" and p.weapon.upgrade == 2)
	end,
}
