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
}
export type Joint = { name: string, part0: string, part1: string, c0: { number }, c1: { number } }
-- worn: what one sees hangs on the parts and comes from the server (Services/MobWear)
export type Rig = { parts: { Part }, joints: { Joint }, scale: number?, flinch: { string }?, worn: boolean? }

return {
	slime = require("./MobRigs/slime") :: any,
	oni = require("./MobRigs/oni") :: any,
	boar = require("./MobRigs/boar") :: any,
	wolf = require("./MobRigs/wolf") :: any,
	wendigo = require("./MobRigs/wendigo") :: any,
	spitter = require("./MobRigs/spitter") :: any,
	bramble_witch = require("./MobRigs/bramble_witch") :: any,
	bandit = require("./MobRigs/bandit") :: any,
	thorn_golem = require("./MobRigs/thorn_golem") :: any,
} :: { [string]: Rig }
