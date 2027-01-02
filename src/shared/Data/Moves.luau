--!strict
local Attacks = require("./Attacks")
local ComboTimings = require("./ComboTimings")
local KitIndex = require("./KitIndex")
local KitTimings = require("./KitTimings")
local WeaponStandIns = require("./WeaponStandIns")

-- line offsets are in studs from the attacker: front is how far ahead it reaches, back how far behind
export type Shape =
	{ kind: "arc" }
	| { kind: "sphere", ahead: number? }
	| { kind: "line", halfWidth: number, front: number, back: number }

-- burn multiplier is the total over the whole duration, on the same scale as Move.multiplier
export type Burn = { multiplier: number, duration: number }

-- a projectile: it flies to the first enemy in its way, splash is the size of the burst
export type Bolt = { reach: number, speed: number, splash: number, look: string }

-- a buff on players or a curse on enemies, see src/shared/Rules/Status.luau
export type Effect = { stat: string, amount: number, time: number }

-- what stays after the swing: a field that ticks every few seconds where it landed, or summons that hunt
export type Linger = {
	kind: string,
	time: number,
	every: number,
	radius: number,
	-- the part of the move's damage the ticks deal, the rest goes to the swing itself
	share: number?,
	-- studs the field rolls forward on every tick
	drift: number?,
	pull: number?,
	stun: number?,
	-- a share of health for every ally inside, on every tick
	heal: number?,
	buffs: { Effect }?,
	curses: { Effect }?,
	summons: number?,
}

-- duration and hit are seconds into the animation
export type Move = {
	multiplier: number,
	cooldown: number,
	range: number,
	duration: number,
	hit: number,
	-- when the next swing may start, 60% of the duration when left out
	open: number?,
	-- later hits of the same swing, the multiplier is shared between all of them
	again: { number }?,
	shape: Shape,
	mana: number?,
	element: string?,
	burn: Burn?,
	bolt: Bolt?,
	-- seconds of holding for the first and the second stage of a charged attack
	charge: { number }?,
	-- when an attack in the air starts to fall
	dive: number?,
	-- a step of the anim-kit, which keeps its own time (Data/KitTimings)
	drawn: boolean?,
	-- he hangs in the air while it lasts, or until dive
	air: boolean?,
	-- extra hits that follow on their own after the last swing
	waves: number?,
	-- a share of your own health, and a share of the damage dealt
	heal: number?,
	drain: number?,
	-- studs towards you, less than zero pushes away
	pull: number?,
	-- seconds
	stun: number?,
	guard: number?,
	-- how the body moves: studs, then speeds
	dash: number?,
	leap: number?,
	lunge: number?,
	-- how it looks and the weapon swings it is made of, see Attacks
	form: string?,
	parts: { { swing: string, at: number, speed: number } }?,
	-- heal, shield and buffs also reach allies near you
	team: boolean?,
	-- a share of health that soaks up blows
	shield: number?,
	buffs: { Effect }?,
	curses: { Effect }?,
	-- how many burns of the same player may run on one target, 1 when left out
	stack: number?,
	linger: Linger?,
	-- which blow brings the heal, shield, buffs, guard and what lingers: 1 when left out, 2 is the first of again
	grantsOn: number?,
	-- the one blow that pulls or pushes, every blow when left out
	pullOn: number?,
	-- the big one: a long cooldown and a high price, and a key of its own
	ultimate: boolean?,
	-- stamina on top of the mana, kept by the server in Rules/Stamina
	stamina: number?,
	-- when a skill may cut this move short, the same as open when left out
	cancel: number?,

	-- only moves of a kit have the rest, see src/shared/Data/Kits and docs/combat/AUTHORING.md
	-- the race whose kit it belongs to, filled in by KitIndex
	kit: string?,
	name: string?,
	about: string?,
	-- the animation in Data/Clips/<race>; until it exists the weapon swings in parts are played
	clip: string?,
	-- clip keeps the clip's legs all the way, walk lets them walk under the swing while moving
	legs: ("clip" | "walk")?,
	-- how fast you may walk until the move opens, 0.35 is a third of your speed (the default)
	burden: number?,
	-- closes the combo and counts as a finisher
	finisher: boolean?,
	-- how a training dummy takes the hit: light, heavy, launch or slam
	react: string?,
	timeline: { TimelineEvent }?,
}

-- what happens during a move besides damage. at is seconds or a name (hit1, windup, recover, open, end or any mark of
-- the clip), offset moves it. One event may do several things at once
-- shake, fov, punch, stop and everything that moves the body only run for the player who casts
export type TimelineEvent = {
	at: number | string,
	offset: number?,
	-- a function of src/client/KitFx/<race>.luau
	fx: string?,
	-- whoosh, impact, chime or an asset id
	sound: (string | number)?,
	pitch: number?,
	volume: number?,
	-- true and false for all blades, "right" or "left" for the blade in that hand only
	trail: (boolean | string)?,
	shake: number?,
	-- degrees the view opens up, or closes in when less than zero, and springs back
	fov: number?,
	-- a jolt of the camera in degrees: pitch, yaw, roll
	punch: { number }?,
	-- seconds the blow freezes when it touches somebody; always freezes without a hit too
	stop: number?,
	always: boolean?,
	-- studs a second forward, on top of what the body does
	push: number?,
	-- studs forward over some seconds, stops at walls; without over it is a blink
	dash: number?,
	over: number?,
	-- true runs past enemies, false stops in front of them; left out, only a move with a dash of its own runs past
	through: boolean?,
	-- false leaves out the after image of a dash, for a kit that draws its own
	ghost: boolean?,
	-- studs a second up, and forward with push
	leap: number?,
	-- seconds of hanging in the air, then studs a second straight down
	hang: number?,
	drop: number?,
}

local Moves: { [string]: Move } = {
	-- left click combos, named after the weapon type
	-- every combo deals about the same damage over time, a slow one simply lands it in fewer, bigger hits
	blade1 = {
		multiplier = 1.1,
		cooldown = 0.38,
		range = 9,
		duration = 0.62,
		hit = 0.27,
		open = 0.38,
		shape = { kind = "arc" },
	},
	blade2 = {
		multiplier = 1.15,
		cooldown = 0.38,
		range = 9,
		duration = 0.62,
		hit = 0.26,
		open = 0.38,
		shape = { kind = "arc" },
	},
	blade3 = {
		multiplier = 2.2,
		cooldown = 0.72,
		range = 11,
		duration = 1.05,
		hit = 0.44,
		open = 0.72,
		shape = { kind = "arc" },
	},
	greatsword1 = {
		multiplier = 3.6,
		cooldown = 1.15,
		range = 12,
		duration = 1.7,
		hit = 0.73,
		open = 1.15,
		shape = { kind = "arc" },
	},
	greatsword2 = {
		multiplier = 3.6,
		cooldown = 1.15,
		range = 12,
		duration = 1.7,
		hit = 0.73,
		open = 1.15,
		shape = { kind = "arc" },
	},
	greatsword3 = {
		multiplier = 5.9,
		cooldown = 1.85,
		range = 13,
		duration = 2.6,
		hit = 1.08,
		open = 1.85,
		shape = { kind = "arc" },
	},
	hammer1 = {
		multiplier = 4,
		cooldown = 1.3,
		range = 12,
		duration = 1.9,
		hit = 0.85,
		open = 1.3,
		shape = { kind = "arc" },
	},
	hammer2 = {
		multiplier = 4,
		cooldown = 1.3,
		range = 12,
		duration = 1.85,
		hit = 0.85,
		open = 1.3,
		shape = { kind = "arc" },
	},
	hammer3 = {
		multiplier = 6.7,
		cooldown = 2.1,
		range = 14,
		duration = 2.7,
		hit = 1.26,
		open = 2.1,
		shape = { kind = "arc" },
	},
	scythe1 = {
		multiplier = 2.5,
		cooldown = 0.85,
		range = 12,
		duration = 1.25,
		hit = 0.57,
		open = 0.85,
		shape = { kind = "arc" },
	},
	scythe2 = {
		multiplier = 2.5,
		cooldown = 0.85,
		range = 12,
		duration = 1.25,
		hit = 0.57,
		open = 0.85,
		shape = { kind = "arc" },
	},
	scythe3 = {
		multiplier = 4.3,
		cooldown = 1.35,
		range = 12,
		duration = 1.8,
		hit = 0.62,
		open = 1.35,
		again = { 1 },
		shape = { kind = "sphere" },
	},
	sword_shield1 = {
		multiplier = 1.4,
		cooldown = 0.46,
		range = 9,
		duration = 0.75,
		hit = 0.31,
		open = 0.46,
		shape = { kind = "arc" },
	},
	sword_shield2 = {
		multiplier = 1.1,
		cooldown = 0.44,
		range = 9,
		duration = 0.7,
		hit = 0.26,
		open = 0.44,
		shape = { kind = "line", halfWidth = 4, front = 9, back = 0 },
	},
	sword_shield3 = {
		multiplier = 2.55,
		cooldown = 0.78,
		range = 13,
		duration = 1.15,
		hit = 0.47,
		open = 0.78,
		shape = { kind = "line", halfWidth = 4, front = 13, back = 0 },
	},
	staff1 = {
		multiplier = 1.65,
		cooldown = 0.55,
		range = 16,
		duration = 0.85,
		hit = 0.38,
		open = 0.55,
		shape = { kind = "line", halfWidth = 4.5, front = 16, back = 0 },
	},
	staff2 = {
		multiplier = 1.9,
		cooldown = 0.64,
		range = 13,
		duration = 0.95,
		hit = 0.46,
		open = 0.64,
		shape = { kind = "arc" },
	},
	staff3 = {
		multiplier = 2.95,
		cooldown = 0.98,
		range = 13,
		duration = 1.4,
		hit = 0.62,
		open = 0.98,
		shape = { kind = "sphere" },
	},
	lute1 = {
		multiplier = 1.25,
		cooldown = 0.42,
		range = 12,
		duration = 0.68,
		hit = 0.3,
		open = 0.42,
		shape = { kind = "arc" },
	},
	lute2 = {
		multiplier = 1.25,
		cooldown = 0.42,
		range = 12,
		duration = 0.68,
		hit = 0.3,
		open = 0.42,
		shape = { kind = "arc" },
	},
	lute3 = {
		multiplier = 2,
		cooldown = 0.66,
		range = 10,
		duration = 0.95,
		hit = 0.36,
		open = 0.66,
		shape = { kind = "sphere" },
	},
	lute4 = {
		multiplier = 2.8,
		cooldown = 0.95,
		range = 14,
		duration = 1.3,
		hit = 0.6,
		open = 0.95,
		shape = { kind = "sphere" },
	},
	rapier1 = {
		multiplier = 0.8,
		cooldown = 0.28,
		range = 12,
		duration = 0.48,
		hit = 0.17,
		open = 0.28,
		shape = { kind = "line", halfWidth = 3.5, front = 12, back = 0 },
	},
	rapier2 = {
		multiplier = 0.85,
		cooldown = 0.3,
		range = 12,
		duration = 0.5,
		hit = 0.19,
		open = 0.3,
		shape = { kind = "line", halfWidth = 3.5, front = 12, back = 0 },
	},
	rapier3 = {
		multiplier = 0.9,
		cooldown = 0.31,
		range = 10,
		duration = 0.52,
		hit = 0.2,
		open = 0.31,
		shape = { kind = "arc" },
	},
	rapier4 = {
		multiplier = 2.1,
		cooldown = 0.66,
		range = 15,
		duration = 0.98,
		hit = 0.42,
		open = 0.66,
		shape = { kind = "line", halfWidth = 4, front = 15, back = 0 },
	},
	claws1 = {
		multiplier = 0.8,
		cooldown = 0.28,
		range = 8,
		duration = 0.46,
		hit = 0.18,
		open = 0.28,
		shape = { kind = "arc" },
	},
	claws2 = {
		multiplier = 0.8,
		cooldown = 0.28,
		range = 8,
		duration = 0.46,
		hit = 0.18,
		open = 0.28,
		shape = { kind = "arc" },
	},
	claws3 = {
		multiplier = 1.8,
		cooldown = 0.58,
		range = 10,
		duration = 0.85,
		hit = 0.26,
		open = 0.58,
		again = { 0.44 },
		shape = { kind = "line", halfWidth = 4, front = 10, back = 3 },
	},
	claws4 = {
		multiplier = 1.7,
		cooldown = 0.55,
		range = 9,
		duration = 0.85,
		hit = 0.33,
		open = 0.55,
		shape = { kind = "arc" },
	},
	daggers1 = {
		multiplier = 0.6,
		cooldown = 0.2,
		range = 7,
		duration = 0.36,
		hit = 0.13,
		open = 0.2,
		shape = { kind = "arc" },
	},
	daggers2 = {
		multiplier = 0.6,
		cooldown = 0.2,
		range = 7,
		duration = 0.36,
		hit = 0.13,
		open = 0.2,
		shape = { kind = "arc" },
	},
	daggers3 = {
		multiplier = 1,
		cooldown = 0.34,
		range = 8,
		duration = 0.56,
		hit = 0.2,
		open = 0.34,
		shape = { kind = "sphere" },
	},
	daggers4 = {
		multiplier = 1.55,
		cooldown = 0.5,
		range = 8,
		duration = 0.78,
		hit = 0.31,
		open = 0.5,
		shape = { kind = "arc" },
	},

	crescent = {
		multiplier = 2.0,
		cooldown = 3,
		range = 40,
		duration = 0.8,
		hit = 0.34,
		mana = 15,
		shape = { kind = "line", halfWidth = 8, front = 41, back = 0 },
	},
	starfall = {
		multiplier = 3.0,
		cooldown = 8,
		range = 18,
		duration = 1.35,
		hit = 0.78,
		mana = 40,
		shape = { kind = "sphere" },
	},

	emberCleave = {
		multiplier = 2.2,
		cooldown = 5,
		range = 13,
		duration = 1.0,
		hit = 0.34,
		mana = 20,
		shape = { kind = "arc" },
		element = "fire",
		burn = { multiplier = 0.3, duration = 4 },
	},
	flarebrand = {
		multiplier = 2.9,
		cooldown = 7,
		range = 27,
		duration = 0.95,
		hit = 0.3,
		mana = 25,
		shape = { kind = "line", halfWidth = 5, front = 26, back = 0 },
		element = "fire",
		burn = { multiplier = 0.6, duration = 4 },
	},
	cinderfall = {
		multiplier = 5.4,
		cooldown = 12,
		range = 16,
		duration = 1.5,
		hit = 0.75,
		mana = 45,
		shape = { kind = "sphere" },
		element = "fire",
		burn = { multiplier = 0.6, duration = 4 },
	},
}

ComboTimings.fill(Moves)
-- the plain swings of the weapons that have none of their own yet
for new, old in WeaponStandIns.moves do
	local borrowed = {}
	for id, move in Moves do
		local rest = if string.sub(id, 1, #old) == old then string.sub(id, #old + 1) else ""
		if string.match(rest, "^%d+$") or string.match(rest, "^_air%d$") or rest == "_charge" then
			local own = table.clone(move)
			if WeaponStandIns.noBolt[new] then
				own.bolt, own.element = nil, nil
			end
			borrowed[new .. rest] = own
		end
	end
	for id, move in borrowed do
		Moves[id] = move
	end
end
Attacks.fill(Moves)
KitIndex.fill(Moves)
KitTimings.fill(Moves, { "blade1", "blade5", "blade3", "blade2", "blade4", "blade6" })
ComboTimings.ORDER.blade = { 1, 5, 4, 6 }

return Moves
