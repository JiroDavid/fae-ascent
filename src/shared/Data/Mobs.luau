--!strict
-- every kind of enemy: what it gives, how it moves, what it can take and every attack it has
-- the clip names, joints and marks that belong to these numbers: docs/combat/ENEMIES.md
-- all times are seconds from the start of the attack's clip, all lengths are studs

local BossFights = require("./BossFights")
local NewMobs = require("./NewMobs")
local BossFight = require("../Rules/BossFight")

-- circle: round a point ahead of the body. cone: in front of the body, half is half the angle in degrees.
-- strip: a lane from the body outwards, or several at these angles (degrees to the left), all of them turned on by turn
-- with every further blow. ring: safe inside of inner
export type Shape =
	{ kind: "circle", ahead: number, radius: number }
	| { kind: "cone", radius: number, half: number }
	| { kind: "strip", length: number, half: number, angles: { number }?, turn: number? }
	| { kind: "ring", inner: number, radius: number }

-- patches on the ground that burst on their own: one lot for every moment in hits, marked warn seconds before
export type Zones = {
	-- under every player in the arena, or scattered over it
	at: "players" | "arena",
	radius: number,
	warn: number,
	-- how many for each player, or in all when scattered. More than one for a player lie round the first
	count: number,
	-- goes on hurting for this long after it burst, every half a second
	stay: number?,
	-- what comes out of the ground there (Rules/Hazard.GROUNDS)
	ground: string,
}

export type Attack = {
	style: "melee" | "charge" | "ranged" | "leap" | "cast",
	-- how far away the target may be for this attack to start
	from: number,
	to: number,
	-- the wind up ends and the fast part begins; it stops turning after its target at track
	track: number,
	release: number,
	-- begins like another attack and lands later: tools/floor_sim has players roll too soon at it
	late: boolean?,
	-- when the blow lands, the same moments as the marks hit1, hit2 in the clip
	hits: { number },
	duration: number,
	cooldown: number,
	-- times the damage of the kind
	damage: number,
	-- how the player it hits should take it
	blow: "light" | "heavy",
	-- "break": a held guard does not stop it and is knocked down, a perfect block still throws it back.
	-- "half": a held guard stops only half as much. "ignore": no guard does anything, only getting out of the way. Left out, every weapon guards it
	guard: ("break" | "ignore" | "half")?,
	-- throws whoever it hits to the ground, see Rules/Knock. Only the heaviest blow of a boss and the slam of the oni
	knock: boolean?,
	shape: Shape,
	-- the body itself travels. A leap covers only the way to its target, a charge always runs all of it
	-- steps: only at these moments does it, each time a share of the way. from and to are then the first and the last
	travel: { from: number, to: number, distance: number, steps: { { from: number, to: number, share: number } }? }?,
	-- the body hurts whoever it runs into between these two moments
	sweep: { from: number, to: number, radius: number }?,
	-- drop: studs a second squared it falls. lift: how high over the middle of the body it leaves. lob: it is thrown
	-- high and comes down after so many seconds on the spot under the target, hurting burst studs round it
	shot: { speed: number, radius: number, life: number, drop: number?, lift: number?, lob: number?, burst: number? }?,
	-- degrees each shot leaves aside of where the body looks, in the order of the hits
	fanned: { number }?,
	-- goes over whoever is off the ground
	jump: boolean?,
	-- blows count half against its stance during it, without this one and a half times
	armour: boolean?,
	-- nothing is drawn on the ground: the pose and a glint on the blade say it
	plain: boolean?,
	-- roots break along its mark when it lands (client/RootLane)
	roots: boolean?,
	-- only bosses use the rest, see Data/Bosses
	zones: Zones?,
	-- a wave that runs out over the ground from the first blow on: jump it or roll through it
	wave: { speed: number, reach: number }?,
	-- its heart lies open: blows count this many times against its stance, and breaking it stops the attack
	open: number?,
	-- calls for help at its first blow
	call: { kind: string, count: number, most: number }?,
	-- picked more often than one with less
	weight: number,
	-- has no clip of its own: it plays the one of another attack at other speeds. knots: { seconds into this attack,
	-- seconds into that clip }, going back in the clip winds up again
	clip: { of: string, knots: { { number } } }?,
}

-- somebody who fights like a person: he looks at you before he comes, waits and circles between his attacks, and
-- sometimes stands behind his blade. A light blow on that is thrown back, a heavy one breaks it and he goes to his knee
export type Duel = {
	-- seconds from noticing somebody until he moves
	alert: number,
	-- the least pause after an attack and how much chance adds
	breath: { number },
	-- he goes round the other way after so many seconds
	circle: number,
	-- he keeps so far away, a blade's length and not chest to chest
	room: number,
	-- how long the blade stays up, how long until the next time, from how close he does it, how long he kneels when it is
	-- broken, the seconds a parry takes and the attack that follows it
	guard: { up: number, every: number, near: number, broken: number, parry: number, answer: string },
}

export type Toughness = {
	-- how much impact it stands before it staggers (light 10, heavy 30, launch and slam 45)
	poise: number,
	-- after a stagger nothing builds up for this long
	guard: number,
	-- what happens when its stance breaks: "react" follows the blow, "kneel" goes to one knee and opens a finisher
	breaks: "react" | "kneel",
	kneel: number,
	-- 0 takes all of it, 1 takes none
	pull: number,
	stun: number,
}

export type Mob = {
	name: string,
	health: number,
	damage: number,
	xp: number,
	coins: number,
	drop: string,
	respawn: number,
	orbs: { health: number, mana: number },
	boss: boolean?,
	-- middle of the body above the ground, how wide it is and how tall
	stand: number,
	radius: number,
	height: number,
	-- squashes under a blow, and bursts instead of falling over
	soft: boolean?,
	walk: number,
	run: number,
	-- radians a second it can turn, 9 when left out
	turn: number?,
	-- unhurt it notices players this close, once hurt or hunting it keeps after them this far
	sight: number,
	keep: number,
	-- it gives up this far from home
	leash: number,
	-- where it waits for its turn to attack
	hold: number,
	-- nearer than this it gives way, whatever hold says
	keeps: number?,
	tough: Toughness,
	attacks: { [string]: Attack },
	duel: Duel?,
}

-- health follows from how long each one should last (Balance.TARGETS). Damage follows from how many blows somebody of the
-- right level, in the armour of that level, takes before he falls: five to eight from a hunted enemy, five to seven from
-- a boss (tests/difficulty.spec.luau, docs/combat/BALANCE.md)
local Mobs: { [string]: Mob } = {
	slime = {
		name = "Slime",
		health = 127,
		damage = 13,
		xp = 20,
		coins = 5,
		drop = "slime_gel",
		respawn = 12,
		orbs = { health = 2, mana = 2 },
		stand = 1.5,
		radius = 1.7,
		height = 3,
		soft = true,
		walk = 3.2,
		run = 8,
		sight = 9,
		keep = 60,
		leash = 60,
		hold = 7,
		tough = { poise = 10, guard = 0.9, breaks = "react", kneel = 1.5, pull = 0, stun = 0 },
		attacks = {
			bump = {
				style = "melee",
				from = 0,
				to = 5,
				track = 0.45,
				release = 0.58,
				hits = { 0.7 },
				duration = 1.5,
				cooldown = 1.6,
				damage = 1,
				blow = "light",
				shape = { kind = "circle", ahead = 1.5, radius = 3.4 },
				travel = { from = 0.58, to = 0.7, distance = 2 },
				weight = 3,
			},
			pounce = {
				style = "leap",
				from = 7,
				to = 15,
				track = 0.7,
				release = 0.8,
				hits = { 1.25 },
				duration = 2.1,
				cooldown = 7,
				damage = 1.5,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 4 },
				travel = { from = 0.8, to = 1.25, distance = 14 },
				weight = 1,
			},
			-- swells and holds, then bursts all round: walk out of it
			quake = {
				style = "melee",
				from = 0,
				to = 5,
				track = 0.4,
				release = 1.35,
				hits = { 1.45 },
				duration = 2.3,
				cooldown = 7,
				damage = 1.4,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 6.5 },
				weight = 1,
			},
		},
	},
	oni = {
		name = "Oni Warrior",
		health = 880,
		damage = 24,
		xp = 70,
		coins = 13,
		drop = "oni_horn",
		respawn = 8,
		orbs = { health = 4, mana = 4 },
		stand = 4,
		radius = 2.4,
		height = 8,
		walk = 4,
		run = 11,
		sight = 45,
		keep = 75,
		leash = 80,
		hold = 11,
		tough = { poise = 50, guard = 2, breaks = "react", kneel = 2, pull = 0.35, stun = 0.3 },
		attacks = {
			swing = {
				style = "melee",
				from = 0,
				to = 8,
				track = 0.5,
				release = 0.62,
				hits = { 0.72 },
				duration = 1.6,
				cooldown = 1.4,
				damage = 1,
				blow = "light",
				shape = { kind = "cone", radius = 9, half = 65 },
				travel = { from = 0.55, to = 0.72, distance = 2 },
				weight = 3,
			},
			slam = {
				style = "melee",
				from = 0,
				to = 9,
				track = 0.8,
				release = 0.98,
				hits = { 1.1 },
				duration = 2.3,
				cooldown = 7,
				damage = 1.8,
				blow = "heavy",
				knock = true,
				shape = { kind = "circle", ahead = 5, radius = 6 },
				armour = true,
				weight = 2,
			},
			charge = {
				style = "charge",
				from = 14,
				to = 34,
				track = 0.75,
				release = 0.9,
				hits = {},
				duration = 2.6,
				cooldown = 10,
				damage = 1.6,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 3.6 },
				travel = { from = 0.9, to = 1.75, distance = 42 },
				sweep = { from = 0.9, to = 1.75, radius = 3.6 },
				armour = true,
				weight = 2,
			},
		},
	},
	boar = {
		name = "Bristle Boar",
		health = 400,
		damage = 20,
		xp = 32,
		coins = 9,
		drop = "boar_tusk",
		respawn = 12,
		orbs = { health = 3, mana = 3 },
		stand = 2.2,
		radius = 2.2,
		height = 4.4,
		walk = 4,
		run = 13,
		sight = 24,
		keep = 70,
		leash = 80,
		hold = 16,
		tough = { poise = 50, guard = 1.6, breaks = "react", kneel = 1.8, pull = 0.3, stun = 0.2 },
		attacks = {
			gore = {
				style = "melee",
				from = 0,
				to = 6,
				track = 0.42,
				release = 0.55,
				hits = { 0.65 },
				duration = 1.4,
				cooldown = 1.8,
				damage = 1,
				blow = "light",
				shape = { kind = "cone", radius = 7, half = 55 },
				travel = { from = 0.52, to = 0.65, distance = 2 },
				weight = 2,
			},
			charge = {
				style = "charge",
				from = 10,
				to = 36,
				track = 0.85,
				release = 1,
				hits = {},
				duration = 3,
				cooldown = 6,
				damage = 2,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 3.2 },
				travel = { from = 1, to = 1.9, distance = 46 },
				sweep = { from = 1, to = 1.9, radius = 3.2 },
				armour = true,
				weight = 4,
			},
			-- tusks one way and back the other: guard both or get behind it
			thrash = {
				style = "melee",
				from = 0,
				to = 6.5,
				track = 0.5,
				release = 0.75,
				hits = { 0.85, 1.6 },
				duration = 2.3,
				cooldown = 6,
				damage = 0.8,
				blow = "light",
				shape = { kind = "cone", radius = 7.5, half = 70 },
				travel = { from = 0.72, to = 0.85, distance = 2 },
				clip = {
					of = "gore",
					knots = {
						{ 0, 0 },
						{ 0.75, 0.55 },
						{ 0.85, 0.65 },
						{ 1.05, 0.9 },
						{ 1.4, 0.5 },
						{ 1.6, 0.65 },
						{ 2.3, 1.4 },
					},
				},
				weight = 2,
			},
		},
	},
	wolf = {
		name = "Ridge Wolf",
		health = 390,
		damage = 24,
		xp = 34,
		coins = 9,
		drop = "wolf_pelt",
		respawn = 12,
		orbs = { health = 2, mana = 3 },
		stand = 2,
		radius = 1.8,
		height = 4,
		walk = 5,
		run = 19,
		sight = 35,
		keep = 85,
		leash = 95,
		hold = 12,
		tough = { poise = 30, guard = 1, breaks = "react", kneel = 1.5, pull = 0.1, stun = 0.1 },
		attacks = {
			bite = {
				style = "melee",
				from = 0,
				to = 5.5,
				track = 0.5,
				release = 0.5833,
				hits = { 0.6833 },
				duration = 1.3,
				cooldown = 1.6,
				damage = 1,
				blow = "light",
				shape = { kind = "cone", radius = 6, half = 55 },
				travel = { from = 0.5833, to = 0.6833, distance = 2.5 },
				weight = 3,
			},
			lunge = {
				style = "leap",
				from = 8,
				to = 18,
				track = 0.5,
				release = 0.6,
				hits = { 0.95 },
				duration = 1.7,
				cooldown = 5,
				damage = 1.5,
				blow = "heavy",
				shape = { kind = "circle", ahead = 1.5, radius = 3.6 },
				travel = { from = 0.6, to = 0.95, distance = 17 },
				weight = 3,
			},
			-- crouches and waits for the roll, then snaps: answer the snap, not the crouch
			feint = {
				style = "melee",
				from = 0,
				to = 6,
				track = 1.0,
				release = 1.25,
				hits = { 1.35 },
				duration = 2.1,
				cooldown = 6,
				damage = 1.5,
				blow = "heavy",
				shape = { kind = "cone", radius = 7, half = 55 },
				travel = { from = 1.25, to = 1.35, distance = 4 },
				weight = 2,
			},
		},
	},
	wendigo = {
		name = "Wild Wendigo",
		health = 970,
		damage = 40,
		xp = 90,
		coins = 16,
		drop = "wendigo_antler",
		respawn = 16,
		orbs = { health = 5, mana = 5 },
		stand = 4.5,
		radius = 2.2,
		height = 9,
		walk = 5,
		run = 15,
		sight = 45,
		keep = 80,
		leash = 90,
		hold = 13,
		tough = { poise = 75, guard = 2.4, breaks = "react", kneel = 2, pull = 0.4, stun = 0.4 },
		attacks = {
			claw = {
				style = "melee",
				from = 0,
				to = 8,
				track = 0.45,
				release = 0.55,
				hits = { 0.65, 1.05 },
				duration = 1.9,
				cooldown = 1.8,
				damage = 0.8,
				blow = "light",
				shape = { kind = "cone", radius = 9, half = 60 },
				travel = { from = 0.55, to = 1.05, distance = 4 },
				weight = 3,
			},
			lunge = {
				style = "leap",
				from = 12,
				to = 26,
				track = 0.65,
				release = 0.8,
				hits = { 1.25 },
				duration = 2.3,
				cooldown = 7,
				damage = 1.7,
				blow = "heavy",
				shape = { kind = "circle", ahead = 2, radius = 5 },
				travel = { from = 0.8, to = 1.25, distance = 24 },
				armour = true,
				weight = 3,
			},
			-- rears up and drives everything down round itself: get out
			quake = {
				style = "melee",
				from = 0,
				to = 8,
				track = 0.4,
				release = 1.4,
				hits = { 1.5 },
				duration = 2.5,
				cooldown = 9,
				damage = 1.5,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 10 },
				armour = true,
				weight = 2,
			},
		},
	},
	spitter = {
		name = "Briar Spitter",
		health = 280,
		damage = 22,
		xp = 30,
		coins = 8,
		drop = "briar_seed",
		respawn = 14,
		orbs = { health = 2, mana = 3 },
		stand = 2.5,
		radius = 1.6,
		height = 5,
		walk = 3,
		run = 7,
		sight = 45,
		keep = 70,
		leash = 60,
		hold = 26,
		tough = { poise = 30, guard = 1.2, breaks = "react", kneel = 1.5, pull = 0, stun = 0 },
		attacks = {
			spit = {
				style = "ranged",
				from = 9,
				to = 48,
				track = 0.75,
				release = 0.75,
				hits = { 0.85 },
				duration = 1.7,
				cooldown = 2.4,
				damage = 1,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 2 },
				shot = { speed = 46, radius = 1.4, life = 1.6 },
				weight = 3,
			},
			lash = {
				style = "melee",
				from = 0,
				to = 7,
				track = 0.5,
				release = 0.6,
				hits = { 0.72 },
				duration = 1.7,
				cooldown = 2.5,
				damage = 1.2,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 8 },
				weight = 3,
			},
			-- a long swell and two seeds: the second comes where a roll ends
			volley = {
				style = "ranged",
				from = 12,
				to = 48,
				track = 1.0,
				release = 1.15,
				hits = { 1.25, 1.85 },
				duration = 2.8,
				cooldown = 8,
				damage = 0.9,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 2 },
				shot = { speed = 46, radius = 1.4, life = 1.6 },
				clip = {
					of = "spit",
					knots = {
						{ 0, 0 },
						{ 1.15, 0.75 },
						{ 1.25, 0.85 },
						{ 1.45, 1.0 },
						{ 1.7, 0.6 },
						{ 1.85, 0.85 },
						{ 2.8, 1.7 },
					},
				},
				weight = 2,
			},
		},
	},
	-- a road robber with a chipped sword. Only the lab has a place for him so far
	bandit = {
		name = "Road Bandit",
		health = 620,
		damage = 26,
		xp = 44,
		coins = 14,
		drop = "iron_bar",
		respawn = 6,
		orbs = { health = 3, mana = 3 },
		stand = 3,
		radius = 1.1,
		height = 5.6,
		walk = 6,
		run = 15,
		sight = 34,
		keep = 75,
		leash = 80,
		hold = 9.5,
		tough = { poise = 30, guard = 1.9, breaks = "react", kneel = 1.8, pull = 0.1, stun = 0.2 },
		duel = {
			alert = 1,
			breath = { 1.2, 1.4 },
			circle = 2.4,
			room = 4.2,
			guard = { up = 1.3, every = 5, near = 11, broken = 1.8, parry = 0.5, answer = "riposte" },
		},
		attacks = {
			-- two quick ones, and a third that hangs over his head for most of a second
			string = {
				style = "melee",
				from = 0,
				to = 7,
				track = 0.5,
				release = 0.6167,
				hits = { 0.7, 1.15, 2.1 },
				duration = 3.5,
				cooldown = 1.2,
				damage = 1,
				blow = "light",
				shape = { kind = "cone", radius = 7, half = 60 },
				travel = {
					from = 0.6,
					to = 2.1,
					distance = 7,
					steps = {
						{ from = 0.6, to = 0.7, share = 0.35 },
						{ from = 1.03, to = 1.15, share = 0.3 },
						{ from = 1.98, to = 2.1, share = 0.35 },
					},
				},
				plain = true,
				weight = 3,
			},
			lunge = {
				style = "melee",
				from = 8,
				to = 18,
				track = 0.62,
				release = 0.7167,
				hits = { 0.9167 },
				duration = 2.2,
				cooldown = 5,
				damage = 1.7,
				blow = "heavy",
				shape = { kind = "strip", length = 7.5, half = 1.6 },
				travel = { from = 0.7167, to = 0.9167, distance = 14 },
				plain = true,
				weight = 3,
			},
			riposte = {
				style = "melee",
				from = 0,
				to = 6.5,
				track = 0.38,
				release = 0.45,
				hits = { 0.5333 },
				duration = 1.6,
				cooldown = 5,
				damage = 1.1,
				blow = "light",
				shape = { kind = "cone", radius = 7, half = 65 },
				travel = { from = 0.45, to = 0.5333, distance = 3 },
				plain = true,
				weight = 1,
			},
		},
	},
	-- the band (docs/combat/BANDITS.md): the man with the falchion. Only the lab has a camp so far
	road_cutter = {
		name = "Road Cutter",
		health = 620,
		damage = 24,
		xp = 44,
		coins = 14,
		drop = "iron_bar",
		respawn = 30,
		orbs = { health = 3, mana = 3 },
		stand = 3,
		radius = 1.1,
		height = 5.6,
		walk = 6,
		run = 15,
		sight = 34,
		keep = 75,
		leash = 80,
		hold = 9.5,
		tough = { poise = 30, guard = 1.9, breaks = "react", kneel = 1.8, pull = 0.1, stun = 0.2 },
		duel = {
			alert = 1,
			breath = { 1.2, 1.4 },
			circle = 2.4,
			room = 4.2,
			guard = { up = 1.3, every = 5, near = 11, broken = 1.8, parry = 0.5, answer = "riposte" },
		},
		attacks = {
			-- two quick ones, and a third that hangs over his head for most of a second
			string = {
				style = "melee",
				from = 0,
				to = 7,
				track = 0.5,
				release = 0.6167,
				hits = { 0.7, 1.15, 2.1 },
				duration = 3.5,
				cooldown = 1.2,
				damage = 1,
				blow = "light",
				shape = { kind = "cone", radius = 7, half = 60 },
				travel = {
					from = 0.6,
					to = 2.1,
					distance = 7,
					steps = {
						{ from = 0.6, to = 0.7, share = 0.35 },
						{ from = 1.03, to = 1.15, share = 0.3 },
						{ from = 1.98, to = 2.1, share = 0.35 },
					},
				},
				plain = true,
				weight = 3,
			},
			lunge = {
				style = "melee",
				from = 8,
				to = 18,
				track = 0.62,
				release = 0.7167,
				hits = { 0.9167 },
				duration = 2.2,
				cooldown = 5,
				damage = 1.7,
				blow = "heavy",
				shape = { kind = "strip", length = 7.5, half = 1.6 },
				travel = { from = 0.7167, to = 0.9167, distance = 14 },
				plain = true,
				weight = 3,
			},
			riposte = {
				style = "melee",
				from = 0,
				to = 6.5,
				track = 0.38,
				release = 0.45,
				hits = { 0.5333 },
				duration = 1.6,
				cooldown = 5,
				damage = 1.1,
				blow = "light",
				shape = { kind = "cone", radius = 7, half = 65 },
				travel = { from = 0.45, to = 0.5333, distance = 3 },
				plain = true,
				weight = 1,
			},
			-- the pommel into a held guard
			shove = {
				style = "melee",
				from = 0,
				to = 5.5,
				track = 0.45,
				release = 0.55,
				hits = { 0.65 },
				duration = 1.5,
				cooldown = 6,
				damage = 0.8,
				blow = "light",
				guard = "break",
				shape = { kind = "cone", radius = 4.5, half = 50 },
				travel = { from = 0.55, to = 0.65, distance = 2 },
				plain = true,
				weight = 2,
			},
			-- a false start, then it falls: wait for the second glint
			late = {
				style = "melee",
				from = 0,
				to = 7.5,
				track = 0.75,
				release = 0.9,
				hits = { 1 },
				duration = 2.4,
				cooldown = 8,
				damage = 1.6,
				blow = "heavy",
				late = true,
				shape = { kind = "cone", radius = 7.5, half = 60 },
				travel = { from = 0.9, to = 1.0, distance = 3 },
				plain = true,
				weight = 1,
			},
		},
	},
	-- stays well back and runs when somebody comes close
	road_bowman = {
		name = "Road Bowman",
		health = 550,
		damage = 37,
		xp = 40,
		coins = 13,
		drop = "iron_bar",
		respawn = 30,
		orbs = { health = 3, mana = 3 },
		stand = 3,
		radius = 1.1,
		height = 5.6,
		walk = 6,
		run = 17,
		sight = 45,
		keep = 75,
		leash = 80,
		hold = 36,
		tough = { poise = 25, guard = 1.6, breaks = "react", kneel = 1.8, pull = 0, stun = 0.2 },
		duel = {
			alert = 1,
			breath = { 0.3, 0.4 },
			circle = 3,
			room = 4,
			guard = { up = 0.8, every = 9, near = 8, broken = 1.5, parry = 0.5, answer = "swipe" },
		},
		attacks = {
			-- down on one knee: a flat arrow, roll or step aside
			aimed = {
				style = "ranged",
				from = 14,
				to = 60,
				track = 0.85,
				release = 0.9333,
				hits = { 1 },
				duration = 2.4,
				cooldown = 2.6,
				damage = 1,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 2 },
				shot = { speed = 80, radius = 0.8, life = 1.6, drop = 30, lift = 0.2 },
				weight = 3,
			},
			-- two arrows high that come down where you stood: walk out
			volley = {
				style = "ranged",
				from = 18,
				to = 50,
				track = 0.8,
				release = 0.8833,
				hits = { 0.95, 1.8 },
				duration = 3,
				cooldown = 10,
				damage = 0.8,
				blow = "light",
				guard = "ignore",
				shape = { kind = "circle", ahead = 0, radius = 5 },
				shot = { speed = 40, radius = 0.8, life = 1.1, drop = 60, lob = 1.1, burst = 5 },
				weight = 1,
			},
			-- the bow across your face, then he hops away (Rules/Band)
			swipe = {
				style = "melee",
				from = 0,
				to = 8,
				track = 0.3,
				release = 0.4167,
				hits = { 0.5 },
				duration = 1.7,
				cooldown = 2.5,
				damage = 0.8,
				blow = "light",
				shape = { kind = "cone", radius = 5, half = 70 },
				plain = true,
				weight = 3,
			},
		},
	},
	-- whistles the others in; when he falls they lose heart
	band_captain = {
		name = "Band Captain",
		health = 970,
		damage = 29,
		xp = 170,
		coins = 60,
		drop = "iron_bar",
		respawn = 30,
		orbs = { health = 3, mana = 3 },
		stand = 3.36,
		radius = 1.25,
		height = 6.3,
		walk = 5,
		run = 13,
		sight = 34,
		keep = 75,
		leash = 80,
		hold = 11,
		tough = { poise = 90, guard = 3, breaks = "kneel", kneel = 4, pull = 0.6, stun = 0.3 },
		duel = {
			alert = 1.4,
			breath = { 1, 1.2 },
			circle = 3.5,
			room = 4.8,
			guard = { up = 1.4, every = 6, near = 12, broken = 2.2, parry = 0.5, answer = "kick" },
		},
		attacks = {
			-- held over his head, then the whole slab: to the side
			cleave = {
				style = "melee",
				from = 0,
				to = 10,
				track = 0.75,
				release = 0.9167,
				hits = { 1.0333 },
				duration = 2.9,
				cooldown = 5,
				damage = 1.8,
				blow = "heavy",
				guard = "half",
				shape = { kind = "cone", radius = 9, half = 30 },
				travel = { from = 0.9167, to = 1.0333, distance = 2.5 },
				plain = true,
				weight = 3,
			},
			-- round at chest height: under it or over it
			sweep = {
				style = "melee",
				from = 0,
				to = 9,
				track = 0.55,
				release = 0.75,
				hits = { 0.8833 },
				duration = 2.5,
				cooldown = 4.5,
				damage = 1.3,
				blow = "heavy",
				jump = true,
				shape = { kind = "cone", radius = 8, half = 100 },
				travel = { from = 0.75, to = 0.8833, distance = 2.5 },
				plain = true,
				weight = 3,
			},
			-- a boot into a held guard
			kick = {
				style = "melee",
				from = 0,
				to = 5.5,
				track = 0.4,
				release = 0.4833,
				hits = { 0.5667 },
				duration = 1.5,
				cooldown = 5,
				damage = 0.8,
				blow = "light",
				guard = "break",
				shape = { kind = "cone", radius = 5, half = 35 },
				plain = true,
				weight = 2,
			},
			-- shoulder first: to the side
			rush = {
				style = "charge",
				from = 7,
				to = 10,
				track = 0.65,
				release = 0.8,
				hits = {},
				duration = 2.6,
				cooldown = 9,
				damage = 1.4,
				blow = "heavy",
				shape = { kind = "strip", length = 16, half = 2 },
				travel = { from = 0.8, to = 1.2, distance = 15 },
				sweep = { from = 0.8, to = 1.2, radius = 2.2 },
				weight = 2,
			},
			-- the others come together (Rules/Band says when, never picked by itself)
			whistle = {
				style = "melee",
				from = 8,
				to = 60,
				track = 0.4,
				release = 0.55,
				hits = { 0.6 },
				duration = 1.8,
				cooldown = 8,
				damage = 0,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 0.5 },
				plain = true,
				weight = 0,
			},
		},
	},
	-- a Road Cutter the red kept: slow, one root arm that drags its fist, hardly stopped by a light blow
	swallowed_bandit = {
		name = "Swallowed Bandit",
		health = 880,
		damage = 27,
		xp = 90,
		coins = 24,
		drop = "iron_bar",
		respawn = 30,
		orbs = { health = 4, mana = 3 },
		stand = 3,
		radius = 1.8,
		height = 6.4,
		walk = 3,
		run = 9,
		turn = 5,
		sight = 30,
		keep = 60,
		leash = 45,
		hold = 10,
		tough = { poise = 80, guard = 2.4, breaks = "react", kneel = 1.8, pull = 0.5, stun = 0.3 },
		attacks = {
			-- the fist scrapes, then comes up: roll
			drag = {
				style = "melee",
				from = 0,
				to = 6.5,
				track = 0.75,
				release = 0.8667,
				hits = { 0.9667 },
				duration = 2.6,
				cooldown = 3.5,
				damage = 1.2,
				blow = "heavy",
				shape = { kind = "cone", radius = 6.5, half = 60 },
				guard = "break",
				travel = { from = 0.8667, to = 0.9667, distance = 1.4 },
				weight = 3,
			},
			-- held far too long
			cleaver = {
				style = "melee",
				from = 0,
				to = 6,
				track = 1.1,
				release = 1.3,
				hits = { 1.4167 },
				duration = 3.0,
				cooldown = 5,
				damage = 1.4,
				blow = "heavy",
				shape = { kind = "cone", radius = 5.5, half = 35 },
				late = true,
				travel = { from = 1.3, to = 1.4167, distance = 1.6 },
				plain = true,
				weight = 3,
			},
			-- all round him: get out
			burst = {
				style = "melee",
				from = 0,
				to = 6,
				track = 0.6,
				release = 1.0833,
				hits = { 1.1833 },
				duration = 3.2,
				cooldown = 9,
				damage = 1.5,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 7 },
				guard = "ignore",
				weight = 2,
			},
		},
	},
	-- the Silk Matron's soldier: upright, quick, one long lance arm
	needle_drone = {
		name = "Needle Drone",
		health = 780,
		damage = 35,
		xp = 55,
		coins = 16,
		drop = "fae_dust",
		respawn = 24,
		orbs = { health = 3, mana = 3 },
		stand = 3.15,
		radius = 1.4,
		height = 6.5,
		walk = 5,
		run = 14,
		sight = 36,
		keep = 65,
		leash = 45,
		hold = 10,
		tough = { poise = 30, guard = 1.6, breaks = "react", kneel = 1.8, pull = 0.1, stun = 0.2 },
		attacks = {
			lance = {
				style = "melee",
				from = 0,
				to = 8,
				track = 0.6,
				release = 0.6667,
				hits = { 0.7667 },
				duration = 2.0,
				cooldown = 2.5,
				damage = 1,
				blow = "light",
				shape = { kind = "cone", radius = 8, half = 20 },
				travel = { from = 0.6667, to = 0.7667, distance = 1.2 },
				weight = 3,
			},
			-- the wings buzz, then it is on you: roll
			hop = {
				style = "leap",
				from = 8,
				to = 14,
				track = 0.7,
				release = 0.7667,
				hits = { 1.1833 },
				duration = 2.4,
				cooldown = 7,
				damage = 1.4,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 4.5 },
				guard = "break",
				travel = { from = 0.7667, to = 1.1667, distance = 9 },
				weight = 2,
			},
			-- round at the shins: jump
			tail = {
				style = "melee",
				from = 0,
				to = 5.5,
				track = 0.55,
				release = 0.7167,
				hits = { 0.8 },
				duration = 2.3,
				cooldown = 5,
				damage = 1.1,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 6 },
				jump = true,
				weight = 2,
			},
		},
	},
	-- her swarm: small, in threes
	silk_grub = {
		name = "Silk Grub",
		health = 230,
		damage = 24,
		xp = 12,
		coins = 3,
		drop = "fae_dust",
		respawn = 18,
		orbs = { health = 1, mana = 2 },
		stand = 1.12,
		radius = 1.3,
		height = 2.2,
		walk = 3,
		run = 7,
		sight = 30,
		keep = 55,
		leash = 40,
		hold = 7,
		tough = { poise = 10, guard = 0.9, breaks = "react", kneel = 1.5, pull = 0, stun = 0 },
		attacks = {
			nip = {
				style = "melee",
				from = 0,
				to = 4.5,
				track = 0.3,
				release = 0.4,
				hits = { 0.5 },
				duration = 1.45,
				cooldown = 2.5,
				damage = 1,
				blow = "light",
				shape = { kind = "cone", radius = 4.5, half = 45 },
				travel = { from = 0.4, to = 0.5, distance = 1.4 },
				weight = 3,
			},
			-- rolled shut: out of its way
			curl = {
				style = "charge",
				from = 6,
				to = 11,
				track = 0.6,
				release = 0.7167,
				hits = {},
				duration = 2.6,
				cooldown = 9,
				damage = 1.3,
				blow = "heavy",
				shape = { kind = "strip", length = 12, half = 1.6 },
				guard = "break",
				travel = { from = 0.7167, to = 1.55, distance = 11 },
				sweep = { from = 0.7167, to = 1.55, radius = 1.7 },
				weight = 2,
			},
			spit = {
				style = "ranged",
				from = 8,
				to = 28,
				track = 0.75,
				release = 0.8333,
				hits = { 0.8667 },
				duration = 2.0,
				cooldown = 6,
				damage = 0.8,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 1.5 },
				shot = { speed = 40, radius = 1, life = 1.4 },
				weight = 2,
			},
		},
	},
	-- only ever called up by the Red Cradle
	redroot_growth = {
		name = "Redroot Growth",
		health = 400,
		damage = 49,
		xp = 8,
		coins = 1,
		drop = "fae_dust",
		respawn = 18,
		orbs = { health = 1, mana = 2 },
		stand = 1.46,
		radius = 1.7,
		height = 2.8,
		walk = 3,
		run = 7,
		sight = 60,
		keep = 70,
		leash = 60,
		hold = 7,
		tough = { poise = 10, guard = 0.9, breaks = "react", kneel = 1.5, pull = 0, stun = 0 },
		attacks = {
			nip = {
				style = "melee",
				from = 0,
				to = 4.5,
				track = 0.3,
				release = 0.4,
				hits = { 0.5 },
				duration = 1.45,
				cooldown = 2.5,
				damage = 1,
				blow = "light",
				shape = { kind = "cone", radius = 4.5, half = 45 },
				travel = { from = 0.4, to = 0.5, distance = 1.4 },
				weight = 3,
			},
			-- rolled shut: out of its way
			curl = {
				style = "charge",
				from = 6,
				to = 11,
				track = 0.6,
				release = 0.7167,
				hits = {},
				duration = 2.6,
				cooldown = 9,
				damage = 1.3,
				blow = "heavy",
				shape = { kind = "strip", length = 12, half = 1.6 },
				guard = "break",
				travel = { from = 0.7167, to = 1.55, distance = 11 },
				sweep = { from = 0.7167, to = 1.55, radius = 1.7 },
				weight = 2,
			},
			spit = {
				style = "ranged",
				from = 8,
				to = 28,
				track = 0.75,
				release = 0.8333,
				hits = { 0.8667 },
				duration = 2.0,
				cooldown = 6,
				damage = 0.8,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 1.5 },
				shot = { speed = 40, radius = 1, life = 1.4 },
				weight = 2,
			},
		},
	},
	bramble_witch = {
		name = "Bramble Witch",
		health = 11500,
		damage = 100,
		xp = 250,
		coins = 250,
		drop = "bramble_thorn",
		respawn = 180,
		orbs = { health = 8, mana = 8 },
		boss = true,
		stand = 4.2,
		radius = 2,
		height = 8.4,
		walk = 8,
		run = 17,
		turn = 5,
		sight = 30,
		keep = 80,
		leash = 56,
		hold = 15,
		tough = { poise = 240, guard = 8, breaks = "kneel", kneel = 4, pull = 1, stun = 1 },
		attacks = {
			-- roots: they break along the whole of the lane or ring when it lands (client/RootLane), drawing only
			lash = {
				style = "melee",
				from = 0,
				to = 27,
				track = 0.6,
				release = 0.75,
				hits = { 0.85 },
				duration = 1.7,
				cooldown = 2,
				damage = 1,
				blow = "light",
				shape = { kind = "strip", length = 30, half = 2.2 },
				roots = true,
				weight = 4,
			},
			fan = {
				style = "melee",
				from = 0,
				to = 27,
				track = 0.8,
				release = 1.05,
				hits = { 1.2 },
				duration = 2.3,
				cooldown = 6,
				damage = 1.2,
				blow = "light",
				shape = { kind = "strip", length = 30, half = 2.2, angles = { -36, 0, 36 } },
				roots = true,
				weight = 3,
			},
			coil = {
				style = "melee",
				from = 0,
				to = 24,
				track = 0.9,
				release = 1.15,
				hits = { 1.3 },
				duration = 2.5,
				cooldown = 9,
				damage = 1.6,
				blow = "heavy",
				shape = { kind = "ring", inner = 7.5, radius = 25 },
				roots = true,
				armour = true,
				weight = 3,
			},
			thorns = {
				style = "melee",
				from = 0,
				to = 7.5,
				track = 0.6,
				release = 0.7,
				hits = { 0.82 },
				duration = 1.8,
				cooldown = 7,
				damage = 1,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 9 },
				weight = 4,
			},
			vault = {
				style = "leap",
				from = 20,
				to = 64,
				track = 0.8,
				release = 0.95,
				hits = { 1.45 },
				duration = 2.6,
				cooldown = 9,
				damage = 1.7,
				blow = "heavy",
				knock = true,
				shape = { kind = "circle", ahead = 1.5, radius = 6 },
				travel = { from = 0.95, to = 1.45, distance = 48 },
				armour = true,
				weight = 4,
			},
			roots = {
				style = "cast",
				from = 0,
				to = 120,
				track = 0.2,
				release = 1.1,
				hits = { 1.2, 1.9, 2.6 },
				duration = 3.4,
				cooldown = 9,
				damage = 1,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 5 },
				zones = { at = "players", radius = 5, warn = 0.9, count = 1, ground = "thorn" },
				weight = 3,
			},
			thicket = {
				style = "cast",
				from = 0,
				to = 120,
				track = 0.3,
				release = 1.5,
				hits = { 1.7 },
				duration = 2.8,
				cooldown = 20,
				damage = 0.9,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 6.5 },
				zones = { at = "arena", radius = 6.5, warn = 1.3, count = 12, stay = 7, ground = "thorn" },
				weight = 3,
			},
		},
	},
	thorn_golem = {
		name = "Thorn Golem",
		health = 20000,
		damage = 108,
		xp = 500,
		coins = 600,
		drop = "golem_heart",
		respawn = 300,
		orbs = { health = 10, mana = 10 },
		boss = true,
		stand = 8.5,
		radius = 5,
		height = 17,
		walk = 7,
		run = 14,
		-- slow enough to get behind him
		turn = 1.8,
		sight = 38,
		keep = 100,
		leash = 72,
		hold = 9,
		tough = { poise = 320, guard = 10, breaks = "kneel", kneel = 5, pull = 1, stun = 1 },
		attacks = {
			sweep = {
				style = "melee",
				from = 0,
				to = 15,
				track = 0.65,
				release = 0.85,
				hits = { 1 },
				duration = 2.2,
				cooldown = 2.5,
				damage = 1,
				blow = "light",
				shape = { kind = "cone", radius = 18, half = 75 },
				weight = 4,
			},
			pound = {
				style = "melee",
				from = 0,
				to = 19,
				track = 1.1,
				release = 1.5,
				hits = { 1.65 },
				duration = 3.2,
				cooldown = 6,
				damage = 1.8,
				blow = "heavy",
				shape = { kind = "circle", ahead = 11, radius = 8 },
				armour = true,
				weight = 3,
			},
			-- begins as the pound does and falls much later, one fist lowered meanwhile: a roll on the pound's beat is caught
			hammer = {
				style = "melee",
				from = 0,
				to = 19,
				track = 1.6,
				release = 2.3,
				hits = { 2.45 },
				duration = 4,
				cooldown = 9,
				damage = 1.3,
				blow = "heavy",
				shape = { kind = "circle", ahead = 11, radius = 8 },
				armour = true,
				late = true,
				weight = 3,
			},
			stomp = {
				style = "melee",
				from = 0,
				to = 45,
				track = 0.4,
				release = 1.1,
				hits = { 1.25 },
				duration = 2.8,
				cooldown = 11,
				damage = 1.3,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 9 },
				wave = { speed = 32, reach = 60 },
				armour = true,
				weight = 3,
			},
			boulder = {
				style = "ranged",
				from = 18,
				to = 120,
				track = 1,
				release = 1.1,
				hits = { 1.25 },
				duration = 2.4,
				cooldown = 5,
				damage = 1.4,
				blow = "heavy",
				shape = { kind = "circle", ahead = 0, radius = 3 },
				shot = { speed = 62, radius = 2.6, life = 1.8 },
				weight = 3,
			},
			call = {
				style = "cast",
				from = 0,
				to = 120,
				track = 0.4,
				release = 1.3,
				hits = { 1.5 },
				duration = 2.8,
				cooldown = 45,
				damage = 0.8,
				blow = "light",
				shape = { kind = "circle", ahead = 0, radius = 9 },
				call = { kind = "spitter", count = 2, most = 3 },
				weight = 1,
			},
			spines = {
				style = "cast",
				from = 0,
				to = 55,
				track = 0.3,
				release = 1.25,
				hits = { 1.4, 2.5 },
				duration = 3.8,
				cooldown = 15,
				damage = 1.2,
				blow = "light",
				shape = { kind = "strip", length = 55, half = 3, angles = { 0, 60, 120, 180, 240, 300 }, turn = 30 },
				armour = true,
				weight = 3,
			},
			heart = {
				style = "cast",
				from = 0,
				to = 120,
				track = 0.3,
				release = 5,
				hits = { 5.2 },
				duration = 7,
				cooldown = 34,
				damage = 2.4,
				blow = "heavy",
				knock = true,
				shape = { kind = "circle", ahead = 0, radius = 32 },
				open = 5,
				weight = 2,
			},
		},
	},
}

-- the fights that are rows (Data/BossFights)
Mobs.silk_matron = BossFight.mob(BossFights.silk_matron, {
	xp = 1400,
	coins = 1400,
	drop = "matron_silk",
	respawn = 600,
	orbs = { health = 12, mana = 12 },
	sight = 44,
	keep = 70,
	leash = 80,
})
Mobs.drowned_toll = BossFight.mob(BossFights.drowned_toll, {
	xp = 450,
	coins = 450,
	drop = "toll_bronze",
	respawn = 600,
	orbs = { health = 12, mana = 12 },
	sight = 70,
	keep = 100,
	leash = 110,
})
Mobs.red_cradle = BossFight.mob(BossFights.red_cradle, {
	xp = 800,
	coins = 800,
	drop = "cradle_cord",
	respawn = 600,
	orbs = { health = 12, mana = 12 },
	sight = 36,
	keep = 70,
	leash = 80,
})
Mobs.aurel = BossFight.mob(BossFights.aurel, {
	xp = 1100,
	coins = 1100,
	drop = "aurel_gilt",
	respawn = 600,
	orbs = { health = 12, mana = 12 },
	sight = 34,
	keep = 70,
	leash = 80,
	duel = {
		alert = 2.4,
		breath = { 0.7, 0.7 },
		circle = 3,
		room = 8,
		guard = { up = 0.8, every = 7, near = 13, broken = 5, parry = 0.5, answer = "breakwater" },
	},
})
Mobs.vaelith = BossFight.mob(BossFights.vaelith, {
	xp = 900,
	coins = 900,
	drop = "warden_bark",
	respawn = 600,
	orbs = { health = 12, mana = 12 },
	sight = 34,
	keep = 70,
	leash = 80,
	duel = {
		alert = 2.4,
		breath = { 0.55, 0.6 },
		circle = 3,
		room = 8,
		guard = { up = 0.8, every = 6, near = 11, broken = 5, parry = 0.5, answer = "riposte" },
	},
})
Mobs.antler_king = BossFight.mob(BossFights.antler_king, {
	xp = 600,
	coins = 600,
	drop = "crown_tine",
	respawn = 600,
	orbs = { health = 12, mana = 12 },
	sight = 44,
	keep = 70,
	leash = 80,
})
Mobs.hesta = BossFight.mob(BossFights.hesta, {
	xp = 350,
	coins = 350,
	drop = "bellows_ember",
	respawn = 600,
	orbs = { health = 12, mana = 12 },
	sight = 30,
	keep = 70,
	leash = 80,
})
Mobs.dust_heir = BossFight.mob(BossFights.dust_heir, {
	xp = 1600,
	coins = 1600,
	drop = "heir_glass",
	respawn = 600,
	orbs = { health = 12, mana = 12 },
	sight = 44,
	keep = 70,
	leash = 80,
})

-- the two boars of CREATURES.md move on the old boar's clips, so their attacks keep its timing
local function likeBoar(over: { [string]: any }): Mob
	local mob: any = table.clone(Mobs.boar)
	mob.attacks = table.clone(mob.attacks)
	for key, value in over do
		mob[key] = value
	end
	return mob
end

Mobs.bristle_boar = likeBoar({ stand = 2.508 })
Mobs.redroot_boar = likeBoar({
	name = "Redroot Boar",
	health = 780,
	damage = 38,
	xp = 70,
	coins = 18,
	respawn = 20,
	orbs = { health = 3, mana = 3 },
	stand = 2.508,
	height = 5.6,
	run = 14,
	tough = { poise = 65, guard = 1.6, breaks = "react", kneel = 1.8, pull = 0.35, stun = 0.15 },
})
-- the red growth on its flank is too heavy to stop on a guard
local redCharge = table.clone(Mobs.redroot_boar.attacks.charge)
redCharge.guard = "break"
Mobs.redroot_boar.attacks.charge = redCharge

-- the golem built again (art/mobs/thorn_golem_new.py): the same fight on the new body
local newGolem = table.clone(Mobs.thorn_golem)
newGolem.stand, newGolem.height = 4.9, 15
Mobs.thorn_golem_new = newGolem

-- the slime built again (art/mobs/mire_slime.py): the old one's life and blows, and it spits. The clips are timed to
-- these rows, the flat slam is the old quake
local function mireSlime(name: string, stand: number, radius: number, height: number, wide: number): Mob
	local mob: any = table.clone(Mobs.slime)
	mob.name, mob.stand, mob.radius, mob.height = name, stand, radius, height
	-- the slime's blows at the slime's times, reaching as far as this much bigger body does
	local bump: any = table.clone(Mobs.slime.attacks.bump)
	bump.to, bump.shape = 5 * wide, { kind = "circle", ahead = 1.5 * wide, radius = 3.4 * wide }
	local pounce: any = table.clone(Mobs.slime.attacks.pounce)
	pounce.from, pounce.to, pounce.shape = 7 * wide, 14 * wide, { kind = "circle", ahead = 0, radius = 4 * wide }
	pounce.travel = { from = pounce.travel.from, to = pounce.travel.to, distance = 14 * wide }
	local slam: any = table.clone(Mobs.slime.attacks.quake)
	slam.to, slam.shape = 5 * wide, { kind = "circle", ahead = 0, radius = 6.5 * wide }
	mob.attacks = {
		bump = bump,
		pounce = pounce,
		slam = slam,
		spit = {
			style = "ranged",
			from = 9,
			to = 22,
			track = 0.55,
			release = 0.7,
			hits = { 0.8 },
			duration = 1.6,
			cooldown = 8,
			damage = 1,
			blow = "light",
			shape = { kind = "circle", ahead = 0, radius = 2 },
			shot = { speed = 34, radius = 0.9, life = 1.3, drop = 24, lift = 0.2 },
			weight = 1,
		},
	}
	return mob
end

Mobs.mire_slime = mireSlime("Mire Slime", 1.63, 2.6, 4.2, 1.2)
Mobs.mire_slime_big = mireSlime("Great Mire Slime", 2.8, 4.4, 6.6, 1.55)

-- the oni built again (art/mobs/cloister_oni_v2.py): the old one's life, its own blows (art/mobs/clips_cloister_oni_v2.py)
local newOni: any = table.clone(Mobs.oni)
newOni.name, newOni.stand = "Cloister Oni", 3.45
newOni.attacks = {
	swing = {
		style = "melee",
		from = 0,
		to = 10,
		track = 0.45,
		release = 0.57,
		hits = { 0.72 },
		duration = 1.6,
		cooldown = 1.4,
		damage = 1,
		blow = "light",
		shape = { kind = "cone", radius = 11, half = 80 },
		travel = { from = 0.52, to = 0.76, distance = 3.5 },
		weight = 3,
	},
	rend = {
		style = "melee",
		from = 0,
		to = 11,
		track = 0.55,
		release = 0.6,
		hits = { 0.76, 1.48 },
		duration = 2.45,
		cooldown = 6,
		damage = 1.1,
		blow = "heavy",
		shape = { kind = "cone", radius = 10.5, half = 70 },
		travel = {
			from = 0.56,
			to = 1.5,
			distance = 7,
			steps = { { from = 0.56, to = 0.8, share = 0.5 }, { from = 1.24, to = 1.5, share = 0.5 } },
		},
		armour = true,
		weight = 1,
	},
	slam = {
		style = "melee",
		from = 0,
		to = 11,
		track = 0.8,
		release = 0.98,
		hits = { 1.12 },
		duration = 2.4,
		cooldown = 7,
		damage = 1.8,
		blow = "heavy",
		knock = true,
		shape = { kind = "circle", ahead = 8, radius = 5 },
		travel = { from = 0.88, to = 1.14, distance = 3.5 },
		armour = true,
		weight = 2,
	},
	hold = {
		style = "melee",
		from = 0,
		to = 11,
		track = 1.2,
		release = 1.48,
		late = true,
		hits = { 1.63 },
		duration = 3.0,
		cooldown = 11,
		damage = 1.8,
		blow = "heavy",
		shape = { kind = "circle", ahead = 8, radius = 5 },
		travel = { from = 1.4, to = 1.65, distance = 4 },
		armour = true,
		weight = 1,
	},
	leap = {
		style = "leap",
		from = 12,
		to = 26,
		track = 0.7,
		release = 0.74,
		hits = { 1.45 },
		duration = 2.8,
		cooldown = 9,
		damage = 1.8,
		blow = "heavy",
		shape = { kind = "circle", ahead = 7, radius = 6 },
		travel = { from = 0.74, to = 1.45, distance = 18 },
		armour = true,
		weight = 2,
	},
	charge = {
		style = "charge",
		from = 14,
		to = 34,
		track = 0.75,
		release = 0.9,
		hits = {},
		duration = 2.7,
		cooldown = 10,
		damage = 1.6,
		blow = "heavy",
		shape = { kind = "circle", ahead = 0, radius = 3.6 },
		travel = { from = 0.9, to = 1.75, distance = 42 },
		sweep = { from = 0.9, to = 1.75, radius = 3.6 },
		armour = true,
		weight = 2,
	},
}
Mobs.cloister_oni = newOni

-- the witch built again (art/mobs/bramble_witch_new.py): the same life and blows
local newWitch = table.clone(Mobs.bramble_witch)
newWitch.height = 8.8
-- she floats (art/mobs/clips_bramble_witch_new.py), and her areas are wider with a longer warning each
newWitch.attacks = table.clone(newWitch.attacks)
local function wider(name: string, over: { [string]: any })
	local row: any = table.clone(newWitch.attacks[name])
	for key, value in over do
		row[key] = value
	end
	newWitch.attacks[name] = row
end
wider("thorns", {
	to = 14,
	release = 0.87,
	hits = { 1.0 },
	duration = 1.98,
	shape = { kind = "circle", ahead = 0, radius = 11 },
})
wider("vault", {
	release = 1.2,
	hits = { 1.75 },
	duration = 2.9,
	shape = { kind = "circle", ahead = 1.5, radius = 10 },
	travel = { from = 1.2, to = 1.75, distance = 48 },
})
wider("roots", {
	shape = { kind = "circle", ahead = 0, radius = 8 },
	zones = { at = "players", radius = 8, warn = 1.1, count = 1, ground = "thorn" },
})
-- a floating caster: she holds off and glides away from whoever comes near (Rules/Enemy)
newWitch.hold = 24
newWitch.keeps = 18
wider("thicket", {
	shape = { kind = "circle", ahead = 0, radius = 7.5 },
	zones = { at = "arena", radius = 7.5, warn = 1.5, count = 12, stay = 7, ground = "thorn" },
})
Mobs.bramble_witch_new = newWitch

-- The Assayer and the clerks it calls (Data/BossFights, docs/combat/ASSAYER.md)
Mobs.assayer = BossFight.mob(BossFights.assayer, {
	xp = 1100,
	coins = 1100,
	drop = "assayer_essence",
	respawn = 600,
	orbs = { health = 12, mana = 12 },
	sight = 34,
	keep = 80,
	leash = 90,
})

local function witness(name: string): any
	local function blow(over: { [string]: any }): any
		local out: any = { style = "melee", from = 0, to = 8, track = 0.6, damage = 1, blow = "heavy", weight = 3 }
		for key, value in over do
			out[key] = value
		end
		return out
	end
	return {
		name = name,
		health = 1500,
		damage = 65,
		xp = 0,
		coins = 0,
		drop = "fae_dust",
		respawn = 600,
		orbs = { health = 4, mana = 4 },
		stand = 3.5,
		radius = 2,
		height = 8,
		walk = 4,
		run = 7,
		turn = 4,
		sight = 45,
		keep = 80,
		leash = 90,
		hold = 7,
		tough = { poise = 60, guard = 2, breaks = "react", kneel = 2, pull = 0.5, stun = 0.5 },
		-- seconds it takes to step down, and the six things of which each holds one
		entrance = 2.6,
		holds = { "Bell", "Lamp", "Balance", "Hammer", "Bowl", "Tablet" },
		attacks = {
			jab = blow({
				release = 0.55,
				hits = { 0.72 },
				duration = 1.8,
				cooldown = 3,
				track = 0.4,
				damage = 0.7,
				blow = "light",
				shape = { kind = "cone", radius = 7, half = 40 },
			}),
			smash = blow({
				release = 0.95,
				hits = { 1.12 },
				duration = 2.3,
				cooldown = 4,
				damage = 1.3,
				shape = { kind = "circle", ahead = 4, radius = 4 },
			}),
			sweep = blow({
				release = 0.88,
				hits = { 1.08 },
				duration = 2.3,
				cooldown = 6,
				shape = { kind = "cone", radius = 8, half = 90 },
			}),
		},
	}
end

Mobs.assayer_witness = witness("Witness")
Mobs.assayer_witness_cracked = witness("Cracked Witness")

Mobs.slagback = BossFight.mob(BossFights.slagback, {
	xp = 420,
	coins = 320,
	drop = "iron_bar",
	respawn = 600,
	orbs = { health = 8, mana = 8 },
	sight = 34,
	keep = 70,
	leash = 80,
})

-- the wolf and the spitter built again (art/mobs/ridge_wolf.py, briar_lurker.py): the old numbers on the new bodies
local ridge: any = table.clone(Mobs.wolf)
ridge.stand = 2.3
-- the same spring from further off
local ridgeLunge: any = table.clone(Mobs.wolf.attacks.lunge)
ridgeLunge.to = ridgeLunge.to + 8
ridgeLunge.travel = { from = ridgeLunge.travel.from, to = ridgeLunge.travel.to, distance = 25 }
-- the same snap thrown twice as far, all four paws off the ground
local ridgeBite: any = table.clone(Mobs.wolf.attacks.bite)
ridgeBite.travel = { from = ridgeBite.travel.from, to = ridgeBite.travel.to, distance = 5 }
ridge.attacks = {
	bite = ridgeBite,
	lunge = ridgeLunge,
	-- one snap, and the second while you answer the first
	double = {
		style = "melee",
		from = 0,
		to = 6,
		track = 0.5,
		-- a long crouch before it: answer the snap, not the crouch
		release = 1.0,
		hits = { 1.12, 1.85 },
		duration = 2.5,
		cooldown = 6,
		damage = 0.75,
		blow = "light",
		shape = { kind = "cone", radius = 7, half = 55 },
		travel = { from = 1.0, to = 1.12, distance = 4 },
		weight = 2,
	},
}
-- a quarter bigger than the rows above (the Elderwood grass hid it), matching the rig's scale
local BIG = 1.25
ridge.stand, ridge.radius, ridge.height = ridge.stand * BIG, ridge.radius * BIG, ridge.height * BIG
for id, own in ridge.attacks do
	local attack: any = table.clone(own)
	attack.from, attack.to = attack.from * BIG, attack.to * BIG
	local shape: any = table.clone(attack.shape)
	shape.radius = shape.radius * BIG
	if shape.ahead then
		shape.ahead = shape.ahead * BIG
	end
	attack.shape = shape
	if attack.travel then
		local travel: any = table.clone(attack.travel)
		travel.distance = travel.distance * BIG
		attack.travel = travel
	end
	ridge.attacks[id] = attack
end
Mobs.ridge_wolf = ridge

-- the clips of its spit and lash keep the spitter's timing, and the volley is the same clip at other speeds
local lurker: any = table.clone(Mobs.spitter)
-- a nervous skirmisher: always sidling, away from anybody close (Rules/Enemy)
lurker.skittish, lurker.walk, lurker.run = 12, 5, 13
lurker.attacks = table.clone(lurker.attacks)
local pod: any = table.clone(lurker.attacks.spit)
pod.duration, pod.cooldown = 1.4, 1
-- thrown back by its own shot, and a step aside with it
pod.moves = { { from = 0.9, to = 1.35, ahead = -3, right = 3 } }
local spread: any = table.clone(lurker.attacks.volley)
spread.clip, spread.duration, spread.cooldown, spread.track = nil, 2.2, 16, 1
spread.damage = 0.9
spread.release, spread.hits, spread.fanned = 1.05, { 1.15, 1.3, 1.45 }, { -13, 0, 13 }
spread.moves = { { from = 0.25, to = 2, ahead = 0, right = 9 } }
-- cornered: a hop at him and the whole bulb swings round
local kick: any = table.clone(lurker.attacks.lash)
kick.damage = 1
kick.moves = { { from = 0.45, to = 0.68, ahead = 3, right = 0 } }
lurker.attacks.spit, lurker.attacks.volley, lurker.attacks.lash = pod, spread, kick
Mobs.briar_lurker = lurker

-- the wendigo built again (art/mobs/wendigo_v2.py): the old one's life, its own rakes and a creeping rush
-- (art/mobs/clips_wendigo_v2.py)
local stalker: any = table.clone(Mobs.wendigo)
stalker.stand = 3.4
stalker.height = 8
stalker.attacks = table.clone(stalker.attacks)
local rakes = table.clone(stalker.attacks.claw)
rakes.shape = { kind = "cone", radius = 9, half = 70 }
rakes.travel = {
	from = 0.52,
	to = 1.08,
	distance = 4,
	steps = { { from = 0.52, to = 0.68, share = 0.5 }, { from = 0.9, to = 1.08, share = 0.5 } },
}
stalker.attacks.claw = rakes
stalker.attacks.stalk = {
	style = "melee",
	from = 9,
	to = 19,
	track = 0.8,
	release = 0.8,
	hits = { 1.62 },
	duration = 2.7,
	cooldown = 11,
	damage = 1.2,
	blow = "heavy",
	shape = { kind = "cone", radius = 9, half = 75 },
	travel = { from = 0.8, to = 1.5, distance = 14 },
	weight = 2,
}
Mobs.wendigo_new = stalker

-- the same fights for higher levels, in the fields of Forge and Moonmere (Data/NewMobs)
local function stronger(kind: string, name: string, health: number, damage: number, xp: number, coins: number)
	local mob = table.clone(Mobs[NewMobs.like[kind]])
	mob.name, mob.health, mob.damage, mob.xp, mob.coins = name, health, damage, xp, coins
	Mobs[kind] = mob
end
stronger("slag_oni", "Slag Oni", 1300, 32, 110, 20)
stronger("ore_thief", "Ore Thief", 1150, 41, 100, 22)
stronger("moon_wolf", "Moon Wolf", 790, 46, 95, 18)
stronger("pale_wendigo", "Pale Wendigo", 1580, 59, 130, 26)

return Mobs
