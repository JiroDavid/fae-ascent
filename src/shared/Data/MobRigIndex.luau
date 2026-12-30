--!strict
-- the body of every enemy, see docs/combat/ENEMIES.md
export type Part = {
	name: string,
	mesh: string?,
	size: { number },
	color: { number },
	turn: { number }?,
	material: string?,
	-- only the frame of a worn body, never seen
	unseen: boolean?,
	-- see-through by this much: gel
	clear: number?,
}
export type Joint = { name: string, part0: string, part1: string, c0: { number }, c1: { number } }
-- worn: what one sees hangs on the parts and comes from the server (Services/MobWear)
export type Rig = { parts: { Part }, joints: { Joint }, scale: number?, flinch: { string }?, worn: boolean? }

local MobKinds = require("./MobKinds")
local MobLooks = require("./MobLooks")

local rigs: { [string]: Rig } = {
	slime = require("./MobRigs/slime") :: any,
	oni = require("./MobRigs/oni") :: any,
	boar = require("./MobRigs/boar") :: any,
	wolf = require("./MobRigs/wolf") :: any,
	wendigo = require("./MobRigs/wendigo") :: any,
	spitter = require("./MobRigs/spitter") :: any,
	bramble_witch = require("./MobRigs/bramble_witch") :: any,
	bandit = require("./MobRigs/bandit") :: any,
	thorn_golem = require("./MobRigs/thorn_golem") :: any,
}

for _, kind in MobKinds do
	local ok, rig = pcall(function()
		return (require :: any)(`./MobRigs/{kind}`)
	end)
	if ok then
		rigs[kind] = rig
	end
end

for kind, art in MobLooks do
	rigs[kind] = rigs[art] or rigs[kind]
end

return rigs
