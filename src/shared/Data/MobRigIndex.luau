--!strict
-- the body of every enemy, see docs/combat/ENEMIES.md
export type Part = {
	name: string,
	mesh: string?,
	size: { number },
	color: { number },
	turn: { number }?,
	material: string?,
}
export type Joint = { name: string, part0: string, part1: string, c0: { number }, c1: { number } }
export type Rig = { parts: { Part }, joints: { Joint }, scale: number?, flinch: { string }? }

return {
	slime = require("./MobRigs/slime") :: any,
	oni = require("./MobRigs/oni") :: any,
	boar = require("./MobRigs/boar") :: any,
	wolf = require("./MobRigs/wolf") :: any,
	wendigo = require("./MobRigs/wendigo") :: any,
	spitter = require("./MobRigs/spitter") :: any,
	bramble_witch = require("./MobRigs/bramble_witch") :: any,
	thorn_golem = require("./MobRigs/thorn_golem") :: any,
} :: { [string]: Rig }
