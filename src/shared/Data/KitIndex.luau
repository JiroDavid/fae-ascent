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

-- a move of a shared kit takes the element of whoever makes it, and rule.race says who that is. The rest come back
-- as they are
local tinted: { [any]: { [string]: any } } = {}
function KitIndex.tint(rule: any, race: string?, element: string?): any
	if not rule or not race or not KitIndex.extra[rule.kit or ""] then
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
