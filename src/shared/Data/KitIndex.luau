--!strict
-- every race's kit in one place. Race authors edit Data/Kits/<race>.luau, not this file
local Cindren = require("./Kits/cindren")
local Felyn = require("./Kits/felyn")
local Forgekin = require("./Kits/forgekin")
local Melodin = require("./Kits/melodin")
local Noxling = require("./Kits/noxling")
local Terran = require("./Kits/terran")
local Umbral = require("./Kits/umbral")
local Undra = require("./Kits/undra")
local Zephyrin = require("./Kits/zephyrin")
local DualBlades = require("./Kits/dual_blades")
local Spear = require("./Kits/spear")
local LightGreatsword = require("./Kits/light_greatsword")

export type Kit = {
	-- the kit only works with this weapon type in hand
	weapon: string,
	combo: { string },
	-- the two blows of a jump: one that hangs in the air and the fall after it
	air: { string },
	-- Q, E, R and C are skills, X is the ultimate
	slots: { [string]: string },
	-- how this race stands with the weapon, see Rules/Stance; the weapon's own way when left out.
	-- ready: keys of a Swings guard that differ. idle: the same in the short form of Data/Gaits. acts: { seconds, keys }
	stance: { ready: any?, idle: any?, breath: number?, acts: { { any } }? }?,
	-- the fields are those of Moves.Move
	moves: { [string]: any },
	-- of the kits in extra only: the one race that may use it, left out for all
	race: string?,
	-- a kit of Kits/borrow: whose clips stand in until its own are drawn
	stand: string?,
}

local KitIndex = {}

KitIndex.kits = {
	cindren = Cindren,
	felyn = Felyn,
	forgekin = Forgekin,
	melodin = Melodin,
	noxling = Noxling,
	terran = Terran,
	umbral = Umbral,
	undra = Undra,
	zephyrin = Zephyrin,
} :: { [string]: Kit }

-- the kits that are not a race's signature one, by the weapon type they go with. move.kit holds this name for them
KitIndex.extra = {
	dual_blades = DualBlades,
	spear = Spear,
	light_greatsword = LightGreatsword,
} :: { [string]: Kit }

-- a kit by its name, which is a race or a weapon type
function KitIndex.get(name: string?): Kit?
	return KitIndex.kits[name or ""] or KitIndex.extra[name or ""]
end

-- the name of the kit this race fights with when it holds this type of weapon
function KitIndex.name(race: string?, weaponType: string?): string?
	local own = KitIndex.kits[race or ""]
	if own and own.weapon == weaponType then
		return race
	end
	local other = KitIndex.extra[weaponType or ""]
	if other and (other.race == nil or other.race == race) then
		return weaponType
	end
	return nil
end

-- the kit that draws a weapon type, whoever holds it
function KitIndex.holder(weaponType: string?): (Kit?, string?)
	for race, kit in KitIndex.kits do
		if kit.weapon == weaponType then
			return kit, race
		end
	end
	return KitIndex.extra[weaponType or ""], weaponType
end

-- a race with the weapon of another one: it swings like its owner does, and the abilities stay those of the race
-- (owner, 2027-01-02)
local mixed: { [string]: Kit } = {}
function KitIndex.mixed(race: string?, weaponType: string?): Kit?
	local own, held = KitIndex.kits[race or ""], KitIndex.holder(weaponType)
	if not own or not held then
		return nil
	end
	local key = `{race}:{weaponType}`
	if not mixed[key] then
		local moves = {}
		for _, list in { held.combo, held.air } do
			for _, id in list do
				moves[id] = held.moves[id]
			end
		end
		for _, id in own.slots do
			moves[id] = own.moves[id]
		end
		mixed[key] = {
			weapon = held.weapon,
			combo = held.combo,
			air = held.air,
			slots = own.slots,
			stance = held.stance,
			moves = moves,
		}
	end
	return mixed[key]
end

-- what a thrown blow of this race looks like
local function boltOf(race: string): string?
	local kit = KitIndex.kits[race]
	for _, list in if kit then { kit.combo, kit.air } else {} do
		for _, id in list do
			if kit.moves[id].bolt then
				return kit.moves[id].bolt.look
			end
		end
	end
	return nil
end

-- a swing of a shared or borrowed weapon takes the element of whoever makes it, and rule.race says who that is. The rest come back
-- as they are
local tinted: { [any]: { [string]: any } } = {}
function KitIndex.tint(rule: any, race: string?, element: string?): any
	if not rule or not race then
		return rule
	end
	local borrowed = KitIndex.kits[rule.kit or ""] ~= nil and rule.kit ~= race and rule.mana == nil
	if not borrowed and not KitIndex.extra[rule.kit or ""] then
		return rule
	end
	local own = tinted[rule]
	if not own then
		own = {}
		tinted[rule] = own
	end
	if not own[race] then
		local one = table.clone(rule)
		one.element, one.race = element, race
		if borrowed then
			-- the effects of its owner are drawn in the owner's element, the trail is not
			one.timeline = {}
			for i, event in rule.timeline or {} do
				one.timeline[i] = table.clone(event)
				one.timeline[i].fx = nil
			end
			if rule.bolt then
				one.bolt = table.clone(rule.bolt)
				one.bolt.look = boltOf(race) or rule.bolt.look
			end
		end
		own[race] = one
	end
	return own[race]
end

function KitIndex.fill(moves: { [string]: any })
	for _, list in { KitIndex.kits, KitIndex.extra } do
		for name, kit in list do
			for id, move in kit.moves do
				assert(not moves[id], `{id} already exists`)
				move.kit = name
				moves[id] = move
			end
		end
	end
end

return KitIndex
