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

export type Kit = {
	-- the kit only works with this weapon type in hand, the signature one of the race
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

function KitIndex.fill(moves: { [string]: any })
	for race, kit in KitIndex.kits do
		for id, move in kit.moves do
			assert(not moves[id], `{id} already exists`)
			move.kit = race
			moves[id] = move
		end
	end
end

return KitIndex
