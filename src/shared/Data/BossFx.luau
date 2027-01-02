--!strict
-- what the ten new bosses and two boars throw, leave and light up. Data only; when it happens is in Rules/BossFx, how
-- it is drawn in client/BossFx. The answer of an attack (parry, dodge, jump, out) is not written here: it is the one
-- of Data/BossSounds, so what is seen and what is heard can never differ
--
-- A bit is one thing drawn. fx: puff, pieces, ring, crack, rays, streak, glint, light, mist, motes, thread. at: tip
-- (the end of the limb that strikes), floor (the ground under it), feet (the ground under the body), body, front, or the
-- name of a part of the rig (its upper end). colour: a key of the creature's palette

local NewMobs = require("./NewMobs")

export type Rgb = { number }
export type Bit = {
	fx: string,
	at: string?,
	colour: string?,
	n: number?,
	size: number?,
	life: number?,
	-- pieces: chip, splinter, leaf, coin, drop, bristle, bark, cloth (pictures on particles, never parts)
	shape: string?,
	-- studs a second a piece or a particle leaves at
	speed: number?,
	-- seconds after its cue
	wait: number?,
}
export type Attack = {
	-- at most two parts that carry the strike; whichever moves is trailed, whichever is lowest makes the contact
	parts: { string }?,
	-- instead of the contact of the creature
	hit: { Bit }?,
	-- instead of what every hit does: only the bits of this hit, 1 up
	hits: { { Bit } }?,
	release: { Bit }?,
	-- parts of glow.parts brighten from the start and cool after the blow
	heat: boolean?,
	-- no trail: nothing swings
	still: boolean?,
}
export type Moment = { clip: string, mark: string?, share: number?, bits: { Bit } }
export type Creature = {
	steam: { clip: string, every: number, bits: { Bit } }?,
	boss: boolean,
	palette: { [string]: Rgb },
	-- the part whose middle is "body" and whose look is "front"
	body: string,
	-- the picture of what hangs in the air around it (TEXTURES)
	motes: string?,
	-- a second colour in the body of the trail
	blush: string?,
	-- sparks of its glow colour are embers
	embers: boolean?,
	parts: { string },
	-- part that carries a weapon -> the part that holds it, for the far end
	holders: { [string]: string }?,
	trail: string,
	-- studs from the middle of a camera shake, 0 to 1
	weight: number,
	gather: { Bit },
	contact: { Bit },
	release: { Bit }?,
	attacks: { [string]: Attack },
	marks: { [string]: { Bit } },
	entrance: Moment?,
	phase: Moment?,
	posture: { Bit }?,
	death: { Bit }?,
	breath: { every: { number }, bits: { Bit } }?,
	-- its spells fill their whole area (client/SpellFx)
	spells: boolean?,
	-- a shadow clings to it and its blows throw black water (client/ShadowFx)
	shadow: boolean?,
	-- moved by weight (client/GiantFx): "own" where that draws all of it, "too" where it adds to the bits here
	weighty: string?,
	-- cooling: seconds for the heat to fall to about a third
	glow: { parts: { string }, colour: string, cooling: number }?,
}

local BossFx = {}

-- the same answer, the same sight, on every creature (docs/combat/CREATURES.md, Answers)
BossFx.ANSWERS = {
	parry = { 240, 244, 252 },
	dodge = { 255, 150, 60 },
} :: { [string]: Rgb }

-- our own pictures (art/fx_textures_boss.py, art/out/fx/fx_<file>.png): white and grey on alpha. 0 until uploaded,
-- then what is drawn now stays in its place
BossFx.TEXTURES = {
	dust_scale = 83329026436825,
	spore = 117301219453854,
	leaf = 79466350653366,
	ember = 104281435410746,
	coin = 113314325507140,
	silk_strand = 128594271012822,
	chalk_stroke = 137867258004924,
	crack_small = 84396736725935,
	crack_mid = 121082831380103,
	crack_large = 102250952882713,
	crack_open_4x4 = 106820504724450,
	slash_arc = 84739624183159,
	smoke_puff_4x4 = 78591824417934,
	water_splash_4x4 = 106778283572289,
	chip_2x2 = 103787719910883,
	splinter_2x2 = 74904945688960,
	bristle_2x2 = 81911461064763,
	drop = 140076578728548,
	cloth_4x4 = 79939771884846,
	dust_ring = 106994844318966,
	-- drawn by art/fx/spells.py
	splat_ground = 128449981695843,
	wisp_flame_4x4 = 93024662638352,
	shadow_pool = 134366413746213,
} :: { [string]: number }

-- per creature, at once
BossFx.PARTICLES, BossFx.LIGHTS, BossFx.TRAILS, BossFx.PIECES = 150, 3, 2, 60

local IRON, TIMBER, DARKWOOD = { 58, 54, 52 }, { 122, 90, 60 }, { 82, 58, 40 }
local ORANGE, EMBER = { 222, 138, 69 }, { 255, 112, 36 }
local STONE, DARKSTONE = { 220, 210, 191 }, { 195, 183, 161 }
local NAVY, TEAL, PALE, GOLD = { 44, 74, 134 }, { 42, 125, 133 }, { 236, 228, 212 }, { 185, 138, 62 }
local WINE, RED, MOSS = { 140, 47, 58 }, { 178, 52, 48 }, { 94, 127, 114 }
local SLATE, GREY, TURF, LEAF = { 78, 66, 58 }, { 160, 156, 150 }, { 82, 90, 70 }, { 140, 144, 122 }
local BONE, BANNER = { 204, 196, 178 }, { 84, 30, 30 }

local function dust(n: number, size: number, at: string?): Bit
	return { fx = "puff", at = at or "floor", colour = "dust", n = n, size = size }
end
local function chips(n: number, shape: string, colour: string, speed: number?, at: string?): Bit
	return { fx = "pieces", at = at or "floor", colour = colour, n = n, shape = shape, speed = speed or 16 }
end
local function sparks(n: number, colour: string, at: string?, speed: number?): Bit
	return { fx = "motes", at = at or "tip", colour = colour, n = n, speed = speed or 22, life = 0.4 }
end
local function ring(size: number, colour: string, at: string?, wait: number?): Bit
	return { fx = "ring", at = at or "floor", colour = colour, size = size, life = 0.5, wait = wait }
end
local function crack(size: number, at: string?): Bit
	return { fx = "crack", at = at or "floor", colour = "dark", size = size, life = 3 }
end
local function mist(n: number, size: number, colour: string, at: string?): Bit
	return { fx = "mist", at = at or "floor", colour = colour, n = n, size = size, life = 1.3 }
end
local function light(colour: string, size: number, life: number, at: string?): Bit
	return { fx = "light", at = at or "tip", colour = colour, size = size, life = life }
end

local TOLL_STROKE: { Bit } = {
	mist(5, 2.4, "glow", "Bell"),
	chips(5, "drop", "accent", 9, "Bell"),
	light("glow", 9, 0.5, "Bell"),
}
local CHIMNEYS: { Bit } = { mist(3, 2.2, "smoke", "ChimneyL"), mist(3, 2.2, "smoke", "ChimneyR") }
local HAMMER: { Bit } = {
	sparks(14, "glow", "floor", 28),
	sparks(6, "accent", "floor", 18),
	dust(10, 4),
	crack(4.5),
	chips(6, "chip", "dark", 18),
	mist(3, 2.2, "smoke", "ChimneyL"),
	mist(3, 2.2, "smoke", "ChimneyR"),
	light("glow", 9, 0.3, "floor"),
}
-- her blows that carry her a step: the same, with the dust under the foot she plants
local PLANTED: { Bit } = table.clone(HAMMER)
table.insert(PLANTED, dust(5, 2.4, "feet"))
local BOAR_CONTACT: { Bit } = { dust(8, 2.6), chips(6, "chip", "turf", 14), chips(6, "bristle", "dark", 10, "body") }
local function boar(body: Rgb, bark: Rgb): Creature
	return {
		boss = false,
		palette = { dust = TIMBER, turf = DARKWOOD, dark = IRON, accent = body, bark = bark, smoke = GREY },
		body = "Chest",
		parts = { "Head" },
		trail = "dark",
		weight = 0.35,
		gather = { dust(4, 2, "feet") },
		contact = BOAR_CONTACT,
		attacks = {
			charge = { release = { dust(10, 3, "feet"), chips(6, "chip", "turf", 14, "feet") } },
			gore = {
				hit = { dust(6, 2, "tip"), chips(6, "chip", "turf", 16, "tip"), chips(4, "bristle", "dark", 10, "tip") },
			},
		},
		marks = {
			step = {},
			mud = { dust(5, 2.2, "body"), chips(4, "chip", "turf", 8, "body") },
			dirt = { dust(6, 2, "front"), chips(5, "chip", "turf", 12, "front") },
			bark = { chips(5, "bark", "bark", 9, "body") },
		},
		posture = { dust(6, 2.4, "feet") },
		death = { dust(14, 4, "feet"), chips(8, "bristle", "dark", 8, "body") },
		breath = { every = { 2.2, 3.4 }, bits = { mist(3, 0.9, "smoke", "front") } },
	}
end

local CREATURES: { [string]: Creature } = {
	drowned_toll = {
		boss = true,
		palette = { dust = DARKSTONE, accent = TEAL, glow = TEAL, deep = NAVY, dark = IRON, gold = GOLD },
		body = "Bell",
		weighty = "own",
		parts = { "MiddleL", "MiddleR" },
		trail = "accent",
		weight = 0.7,
		gather = { mist(4, 2.2, "glow", "Bell"), chips(3, "drop", "accent", 3, "Bell") },
		contact = { ring(7, "accent"), dust(8, 3), crack(3.5), chips(7, "drop", "accent", 14), mist(3, 2, "glow") },
		attacks = {
			flick = { hit = { chips(10, "drop", "accent", 24, "tip"), ring(3, "accent") } },
			clap = { hit = { chips(12, "drop", "accent", 22, "tip"), mist(5, 2.6, "glow", "tip") } },
			palm = {},
			drag = {},
			-- its rings come with the stroke mark of the same moment
			toll = { parts = { "Trail" }, still = true, hit = {} },
			under = { still = true, hit = { ring(11, "accent", "feet"), crack(6, "feet"), mist(8, 3, "glow", "feet") } },
		},
		marks = {
			stroke = TOLL_STROKE,
			drum = { ring(3, "deep", "feet") },
			shadow = { mist(5, 2.4, "deep", "floor") },
			open = { mist(6, 2.6, "glow", "Bell"), light("glow", 10, 1.2, "Bell") },
			fall = { crack(7, "feet"), dust(16, 5, "feet"), ring(10, "accent", "feet") },
		},
		entrance = {
			clip = "wake",
			mark = "stroke3",
			bits = {
				ring(16, "accent", "feet"),
				ring(16, "glow", "feet", 0.2),
				crack(8, "feet"),
				mist(14, 3.5, "glow", "feet"),
				chips(12, "drop", "accent", 16, "Bell"),
			},
		},
		phase = {
			clip = "roar",
			mark = "stroke3",
			bits = { ring(14, "glow", "feet"), mist(12, 3.5, "glow", "Bell"), light("glow", 12, 0.9, "Bell") },
		},
		death = { mist(14, 3, "glow", "Bell"), chips(14, "drop", "accent", 8, "Bell") },
		breath = { every = { 2.6, 4 }, bits = { chips(2, "drop", "accent", 1, "Bell") } },
	},
	hesta = {
		boss = true,
		palette = {
			dust = DARKSTONE,
			accent = ORANGE,
			glow = EMBER,
			dark = IRON,
			smoke = GREY,
			timber = TIMBER,
			-- an opening, as the gem over an enemy
			gold = GOLD,
		},
		-- while she stands overheated: the hot parts stay lit, and these come again and again
		steam = {
			clip = "overheated",
			every = 0.3,
			bits = {
				mist(6, 3, "smoke", "ChimneyL"),
				mist(6, 3, "smoke", "ChimneyR"),
				sparks(10, "glow", "Door", 18),
				sparks(5, "glow", "ChimneyL", 14),
				light("glow", 12, 0.35, "Door"),
				{ fx = "ring", at = "feet", colour = "gold", size = 13, life = 0.45 },
			},
		},
		body = "UpperTorso",
		embers = true,
		parts = { "Hammer" },
		holders = { Hammer = "RightHand" },
		trail = "accent",
		weight = 0.7,
		gather = { mist(3, 1.6, "smoke", "ChimneyL"), mist(3, 1.6, "smoke", "ChimneyR") },
		contact = HAMMER,
		attacks = {
			anvil = { heat = true, hit = PLANTED },
			leap = {
				heat = true,
				release = { dust(8, 3, "feet"), sparks(8, "glow", "ChimneyL", 14) },
				hit = { sparks(16, "glow", "floor", 26), dust(12, 4), crack(6) },
			},
			beats = { heat = true, hit = PLANTED },
			rush = { parts = { "UpperTorso" }, release = { dust(8, 3, "feet"), sparks(10, "glow", "ChimneyL", 16) } },
			ring = {
				heat = true,
				hit = { sparks(16, "glow", "floor", 26), dust(12, 4), dust(5, 2.4, "feet"), crack(5) },
			},
			coals = {
				parts = { "LeftHand" },
				heat = true,
				hit = { sparks(16, "glow", "tip", 20), chips(6, "chip", "glow", 20, "tip") },
			},
			vent = {
				still = true,
				heat = true,
				hit = { mist(10, 4, "smoke", "feet"), sparks(24, "glow", "body", 30), ring(8, "accent", "feet") },
			},
		},
		marks = {
			stroke = CHIMNEYS,
			heat = { sparks(20, "glow", "Door", 18), light("glow", 10, 1, "Door") },
			down = { dust(12, 4, "feet") },
			out = { mist(8, 2.5, "smoke", "body") },
		},
		entrance = {
			clip = "up",
			mark = "stroke1",
			bits = {
				mist(10, 3.5, "smoke", "ChimneyL"),
				mist(10, 3.5, "smoke", "ChimneyR"),
				sparks(30, "glow", "ChimneyL", 24),
				light("glow", 12, 0.8, "ChimneyL"),
			},
		},
		phase = {
			clip = "roar",
			mark = "heat",
			bits = {
				sparks(30, "glow", "ChimneyL", 30),
				sparks(30, "glow", "ChimneyR", 30),
				ring(10, "accent", "feet"),
				light("glow", 14, 1.2, "Door"),
			},
		},
		death = { mist(12, 3, "smoke", "body"), sparks(20, "glow", "Door", 10) },
		breath = { every = { 1.8, 2.8 }, bits = { mist(2, 1.3, "smoke", "ChimneyL") } },
		glow = { parts = { "HammerHot" }, colour = "glow", cooling = 1.4 },
	},
	slagback = {
		weighty = "too",
		boss = true,
		palette = { dust = GREY, accent = ORANGE, glow = EMBER, dark = IRON, stone = DARKSTONE },
		body = "Chest",
		embers = true,
		parts = { "Head" },
		trail = "accent",
		weight = 0.9,
		gather = { dust(5, 3, "feet"), sparks(5, "glow", "Lantern", 6) },
		contact = { dust(12, 5), chips(9, "chip", "dark", 18), sparks(10, "glow", "floor", 18), crack(5.5) },
		attacks = {
			chomp = { hit = { chips(8, "chip", "stone", 16, "tip"), sparks(10, "glow", "tip", 18), dust(5, 2.5) } },
			club = { parts = { "Tail4" }, heat = true },
			club_double = { parts = { "Tail4" }, heat = true },
			roll = {
				parts = { "Plate3" },
				heat = true,
				hit = { dust(20, 7, "feet"), crack(7, "feet"), ring(9, "accent", "feet") },
			},
			slide = { release = { dust(14, 5, "feet"), sparks(12, "glow", "floor", 14) } },
			spit = {
				parts = { "Head" },
				heat = true,
				hit = { chips(8, "drop", "glow", 14), sparks(10, "glow", "floor", 14), mist(3, 2, "dark") },
			},
			flare = { still = true, heat = true, hit = { sparks(30, "glow", "body", 30), ring(10, "accent", "feet") } },
		},
		marks = {
			step = { dust(3, 2.5, "feet") },
			thud = { dust(12, 5, "feet"), crack(4, "feet") },
			shake = { dust(6, 3, "body"), chips(5, "chip", "stone", 7, "body") },
			yawn = { mist(6, 2.5, "dust", "front") },
			drum = { dust(5, 3, "feet") },
			shed = { chips(14, "chip", "stone", 14, "body"), dust(10, 4, "body") },
		},
		entrance = {
			clip = "wake",
			mark = "shake1",
			bits = { dust(24, 7, "body"), chips(16, "chip", "stone", 16, "body"), sparks(20, "glow", "Lantern", 14) },
		},
		phase = {
			clip = "roar2",
			mark = "shed1",
			bits = {
				chips(18, "chip", "dark", 22, "body"),
				sparks(30, "glow", "body", 28),
				ring(12, "accent", "feet"),
				light("glow", 14, 1, "Lantern"),
			},
		},
		death = { dust(24, 7, "feet"), mist(8, 3, "dark", "body") },
		breath = { every = { 3, 4.4 }, bits = { mist(3, 1.4, "dust", "front"), sparks(3, "glow", "Lantern", 3) } },
		glow = { parts = { "Lantern", "Throat" }, colour = "glow", cooling = 1.6 },
	},
	antler_king = {
		weighty = "too",
		boss = true,
		palette = { dust = SLATE, turf = TURF, leaf = LEAF, dark = IRON, breath = GREY, bone = BONE, banner = BANNER },
		body = "Chest",
		parts = { "AntlerLeft", "AntlerRight" },
		holders = { AntlerLeft = "Head", AntlerRight = "Head" },
		trail = "bone",
		weight = 0.8,
		gather = { mist(5, 1.8, "breath", "front"), chips(3, "leaf", "leaf", 3, "body") },
		contact = { dust(10, 4), chips(8, "chip", "turf", 18), chips(5, "leaf", "leaf", 12), crack(4) },
		attacks = {
			kick = {
				parts = { "BackLeftFoot", "BackRightFoot" },
				hit = { chips(10, "chip", "turf", 20, "tip"), dust(5, 2.5, "tip") },
			},
			rear = { parts = { "FrontLeftFoot", "FrontRightFoot" } },
			thrash = {},
			sweep = {},
			roots = {
				parts = { "FrontLeftFoot", "FrontRightFoot" },
				still = true,
				hit = {
					chips(8, "chip", "turf", 16, "feet"),
				},
			},
			charge = { release = { dust(14, 4, "feet"), chips(10, "chip", "turf", 18, "feet") } },
			charge_turn = { release = { dust(14, 4, "feet"), chips(10, "chip", "turf", 18, "feet") } },
			leap = { hit = { dust(20, 7, "feet"), chips(14, "chip", "turf", 22, "feet"), crack(7, "feet") } },
			feint = {},
		},
		marks = {
			step = { chips(2, "leaf", "leaf", 5, "feet") },
			lift = { chips(6, "chip", "turf", 14, "feet") },
			shed = { chips(20, "leaf", "leaf", 10, "body") },
			fall = { dust(18, 6, "feet"), chips(12, "leaf", "leaf", 9, "feet") },
		},
		entrance = {
			clip = "roar",
			share = 0.3,
			bits = { mist(14, 3, "breath", "front"), chips(20, "leaf", "leaf", 14, "body"), ring(10, "leaf", "feet") },
		},
		phase = {
			clip = "roar2",
			mark = "shed",
			bits = { chips(28, "leaf", "leaf", 18, "body"), dust(18, 6, "feet"), mist(10, 3, "breath", "front") },
		},
		death = { chips(16, "leaf", "leaf", 5, "body") },
		breath = { every = { 2, 3 }, bits = { mist(4, 1.3, "breath", "front") } },
	},
	vaelith = {
		boss = true,
		palette = { dust = SLATE, accent = GOLD, moss = MOSS, wine = WINE, wood = DARKWOOD, dark = IRON, pale = PALE },
		body = "UpperTorso",
		parts = { "Sword" },
		holders = { Sword = "RightHand" },
		trail = "pale",
		blush = "wine",
		weight = 0.5,
		gather = { chips(3, "leaf", "moss", 3, "body") },
		contact = { dust(6, 2.6), chips(10, "chip", "dark", 16), sparks(4, "accent", "tip", 16) },
		attacks = {
			leaves = { hit = { chips(5, "leaf", "moss", 14, "tip"), chips(1, "leaf", "wine", 12, "tip") } },
			thrust = {},
			slam = { hit = { dust(8, 4), chips(10, "chip", "dark", 18), crack(5) } },
			leap = { hit = { dust(10, 5), chips(8, "chip", "dark", 20), crack(6) } },
			roots = {
				hits = {
					{
						chips(6, "splinter", "wood", 14, "feet"),
					},
					{ chips(5, "splinter", "wood", 16, "front") },
					{ chips(5, "splinter", "wood", 16, "front") },
				},
			},
			sidecut = {},
			backcut = {},
			riposte = {},
			draw = {},
			grab = {
				parts = { "LeftHand" },
				hit = { chips(8, "splinter", "wine", 8, "tip"), mist(3, 1.4, "wine", "tip") },
			},
			flurry = { hit = { sparks(4, "accent", "tip", 14) } },
		},
		marks = {
			parry = {
				{ fx = "glint", at = "tip", colour = "pale", size = 2.4, life = 0.14 },
				sparks(12, "accent", "tip", 24),
			},
			plant = { dust(5, 2, "feet"), chips(5, "splinter", "wood", 9, "feet") },
			down = { dust(8, 3, "feet") },
			tear = { chips(4, "cloth", "wine", 7, "body") },
			burst = {},
			fall = { dust(10, 3.5, "feet"), chips(8, "leaf", "moss", 6, "body") },
		},
		entrance = {
			clip = "roar",
			share = 0.4,
			bits = { chips(8, "leaf", "moss", 12, "feet"), ring(8, "moss", "feet") },
		},
		-- the turn of the fight: as wide as a slam, wood thrown off him and leaves coming down after it
		phase = {
			clip = "roar2",
			mark = "burst1",
			bits = {
				{ fx = "dustring", at = "feet", colour = "dust", size = 13, life = 0.7 },
				chips(12, "splinter", "wood", 22, "body"),
				dust(12, 4, "feet"),
				crack(5.5, "feet"),
				light("pale", 14, 0.4, "body"),
				chips(8, "drift", "moss", 9, "Head"),
				{ fx = "pieces", at = "Head", colour = "moss", n = 6, shape = "drift", speed = 6, wait = 0.5 },
			},
		},
		death = { chips(8, "leaf", "moss", 3, "body") },
	},
	-- nearly nothing: one line of light where the blade went, and the cut that opens a moment later
	aurel = {
		boss = true,
		palette = { dust = STONE, accent = PALE, deep = NAVY, teal = TEAL, dark = IRON },
		body = "UpperTorso",
		parts = { "Weapon" },
		holders = { Weapon = "RightHand" },
		trail = "accent",
		weight = 0.3,
		gather = {},
		contact = { { fx = "streak", at = "tip", colour = "accent", size = 0.09, life = 0.3 } },
		attacks = {
			measure = {},
			measure_delayed = {},
			tides = {},
			ebb = {},
			undertow = {},
			breakwater = {},
			highwater = {},
			riposte = {},
			feint = {},
			spring_tide = {},
			backwash = {},
			tide_step = {},
		},
		shadow = true,
		marks = {
			scrape = { sparks(6, "accent", "tip", 12) },
			parry = { { fx = "glint", at = "tip", colour = "accent", size = 2, life = 0.12 } },
			salute = { { fx = "glint", at = "tip", colour = "accent", size = 2.6, life = 0.3 } },
			down = { dust(3, 1.6, "feet") },
		},
		entrance = {
			clip = "salute",
			mark = "salute1",
			bits = { { fx = "glint", at = "tip", colour = "accent", size = 4, life = 0.4 }, ring(6, "teal", "feet") },
		},
		phase = {
			clip = "roar2",
			mark = "burst1",
			bits = { ring(14, "accent", "feet"), dust(10, 3, "feet"), light("accent", 12, 0.6, "body") },
		},
		death = {},
	},
	silk_matron = {
		weighty = "too",
		boss = true,
		palette = { dust = PALE, accent = GOLD, silk = PALE, wood = TIMBER, dark = IRON, eye = GOLD },
		body = "Thorax",
		motes = "dust_scale",
		parts = { "ForeBladeL", "ForeBladeR" },
		holders = { ForeBladeL = "ForeShinL", ForeBladeR = "ForeShinR" },
		trail = "silk",
		weight = 0.6,
		gather = { sparks(8, "dust", "body", 3) },
		contact = {
			dust(6, 3),
			sparks(10, "dust", "floor", 9),
			{ fx = "thread", at = "tip", colour = "silk", n = 3, life = 1.6 },
			crack(2.5),
		},
		attacks = {
			stab = {},
			feint = {},
			silk = {
				hit = { { fx = "thread", at = "floor", colour = "silk", n = 8, size = 5, life = 2.4 }, dust(6, 3) },
			},
			dust = {
				parts = { "WingL", "WingR" },
				hit = { mist(10, 4, "dust", "body"), sparks(24, "accent", "body", 14) },
			},
			eggs = {
				still = true,
				hit = { { fx = "thread", at = "floor", colour = "silk", n = 6, size = 3, life = 2 }, dust(8, 3) },
			},
			shriek = {
				still = true,
				hit = { sparks(8, "eye", "WingL", 6), sparks(8, "eye", "WingR", 6) },
			},
			roll = {
				parts = { "Thorax" },
				hit = { dust(18, 6, "feet"), crack(6, "feet"), sparks(16, "dust", "body", 16) },
			},
			rush = {},
			pounce = { hit = { dust(18, 6, "feet"), crack(6, "feet"), sparks(16, "dust", "body", 16) } },
			drop = { hit = { dust(18, 7, "feet"), crack(7, "feet"), sparks(20, "dust", "body", 18) } },
		},
		marks = {
			step = { dust(2, 2, "feet") },
			fall = { dust(18, 6, "feet"), sparks(20, "dust", "body", 8) },
			tear = {
				{ fx = "thread", at = "body", colour = "silk", n = 7, size = 6, life = 2 },
				sparks(12, "dust", "body", 12),
			},
			stroke = { ring(12, "silk", "feet") },
		},
		entrance = {
			clip = "roar3",
			mark = "stroke1",
			bits = {
				{ fx = "glint", at = "WingL", colour = "eye", size = 4, life = 0.3 },
				{ fx = "glint", at = "WingR", colour = "eye", size = 4, life = 0.3 },
				sparks(36, "dust", "body", 18),
				ring(12, "silk", "feet"),
			},
		},
		phase = {
			clip = "roar2",
			mark = "stroke1",
			bits = {
				{ fx = "thread", at = "body", colour = "silk", n = 12, size = 8, life = 2.4 },
				sparks(36, "dust", "body", 22),
				{ fx = "glint", at = "WingL", colour = "eye", size = 4, life = 0.3 },
				{ fx = "glint", at = "WingR", colour = "eye", size = 4, life = 0.3 },
			},
		},
		death = { sparks(30, "dust", "body", 5) },
		breath = { every = { 1.6, 2.6 }, bits = { sparks(4, "dust", "body", 2) } },
	},
	dust_heir = {
		boss = true,
		palette = { dust = PALE, accent = GOLD, silk = PALE, wood = DARKWOOD, dark = IRON, eye = GOLD },
		body = "UpperTorso",
		motes = "dust_scale",
		parts = { "LeftNeedle", "RightNeedle" },
		holders = { LeftNeedle = "LeftHand", RightNeedle = "RightHand" },
		trail = "silk",
		weight = 0.4,
		gather = { sparks(6, "dust", "body", 3) },
		contact = { sparks(10, "dust", "tip", 12), sparks(4, "accent", "tip", 18), dust(3, 1.6) },
		attacks = {
			needle = {},
			needle_late = {},
			blink = {},
			wingcut = { parts = { "WingL1Tip", "WingR1Tip" } },
			pounce = { hit = { dust(10, 3.5), sparks(14, "dust", "floor", 14), crack(3) } },
			veil = { still = true, hit = { mist(10, 3.5, "dust", "body"), sparks(20, "accent", "body", 12) } },
			challenge = {},
			feint = {},
		},
		marks = {
			step = {},
			flash = {
				{ fx = "glint", at = "WingL1", colour = "eye", size = 3.5, life = 0.22 },
				{ fx = "glint", at = "WingR1", colour = "eye", size = 3.5, life = 0.22 },
			},
			vanish = { mist(6, 2.4, "dust", "body"), sparks(20, "dust", "body", 8) },
			appear = { sparks(20, "accent", "body", 14), ring(5, "silk", "feet") },
			point = { { fx = "glint", at = "tip", colour = "accent", size = 2.4, life = 0.2 } },
			fall = { dust(8, 3, "feet"), sparks(14, "dust", "body", 6) },
		},
		entrance = {
			clip = "up",
			mark = "notice1",
			bits = {
				{ fx = "glint", at = "WingL1", colour = "eye", size = 4, life = 0.3 },
				{ fx = "glint", at = "WingR1", colour = "eye", size = 4, life = 0.3 },
				sparks(30, "dust", "body", 14),
			},
		},
		phase = {
			clip = "roar2",
			mark = "tear1",
			bits = {
				sparks(36, "dust", "body", 24),
				{ fx = "thread", at = "body", colour = "silk", n = 8, size = 4, life = 1.6 },
				ring(9, "silk", "feet"),
			},
		},
		death = { sparks(24, "dust", "body", 4) },
		breath = { every = { 1.4, 2.2 }, bits = { sparks(3, "dust", "body", 1) } },
	},
	-- roots, bark, husks and the pulse of the core: nothing here may read as anything of a body
	red_cradle = {
		boss = true,
		palette = { dust = DARKWOOD, bark = SLATE, wine = WINE, glow = RED, spore = BONE, dark = IRON },
		body = "Core",
		motes = "spore",
		parts = { "RootLeft", "RootRight" },
		trail = "bark",
		weight = 0.8,
		gather = { sparks(8, "spore", "body", 3), light("glow", 8, 0.6, "Core") },
		contact = {
			dust(10, 4),
			chips(8, "bark", "bark", 14),
			chips(5, "splinter", "dust", 16),
			crack(4.5),
			sparks(8, "spore", "floor", 6),
		},
		attacks = {
			stab = {},
			trap = {},
			pendulum = { parts = { "Sac" } },
			spill = { still = true, hit = { mist(8, 3.5, "wine", "floor"), sparks(20, "spore", "floor", 8) } },
			lines = {
				hit = {
					chips(10, "bark", "bark", 12, "feet"),
				},
			},
			brood = { still = true, hit = { sparks(30, "spore", "body", 12), chips(10, "bark", "bark", 8, "body") } },
		},
		marks = {
			fall = { dust(20, 7, "feet"), chips(16, "bark", "bark", 8, "body") },
			step = { dust(2, 2, "feet"), chips(1, "bark", "bark", 3, "feet") },
			stroke = { sparks(10, "spore", "body", 6) },
			shadow = { mist(5, 2.4, "wine", "feet") },
			open = { sparks(18, "spore", "body", 9), light("glow", 10, 1, "Core") },
		},
		entrance = {
			clip = "wake",
			share = 0.6,
			bits = {
				sparks(36, "spore", "body", 10),
				chips(18, "bark", "bark", 7, "body"),
				light("glow", 14, 1.2, "Core"),
			},
		},
		phase = {
			clip = "roar2",
			share = 0.5,
			bits = {
				sparks(36, "spore", "body", 16),
				chips(20, "bark", "bark", 14, "body"),
				ring(11, "wine", "feet"),
				light("glow", 16, 1.2, "Core"),
			},
		},
		death = { chips(20, "bark", "bark", 5, "body"), sparks(20, "spore", "body", 3) },
		breath = {
			every = { 1.9, 2.1 },
			bits = { light("glow", 7, 0.8, "Core"), sparks(3, "spore", "body", 1), chips(1, "bark", "bark", 1, "body") },
		},
	},
	assayer = {
		boss = true,
		palette = { dust = DARKSTONE, accent = GOLD, chalk = PALE, dark = IRON, wood = DARKWOOD },
		body = "Torso",
		parts = { "RightHand", "LeftHand" },
		trail = "accent",
		weight = 0.9,
		gather = { chips(2, "coin", "accent", 3, "PanR") },
		contact = { dust(12, 5), chips(8, "chip", "dust", 14), chips(5, "coin", "accent", 12), crack(5) },
		attacks = {
			pan_drop = { parts = { "PanR", "PanL" } },
			sweep = { parts = { "Beam" } },
			counterweight = { parts = { "PanL", "PanR" } },
			coins = { still = true, hit = { chips(22, "coin", "accent", 18, "floor"), dust(6, 3) } },
			verdict = {
				still = true,
				hit = {
					{ fx = "rays", at = "feet", colour = "chalk", n = 1, size = 24, life = 2.2 },
					dust(10, 3, "front"),
				},
			},
			court = { still = true, hit = { ring(14, "chalk", "feet"), dust(14, 4, "feet") } },
		},
		marks = {
			step = { dust(3, 2.5, "feet") },
			fall = { dust(20, 7, "feet"), chips(20, "coin", "accent", 10, "body") },
		},
		entrance = {
			clip = "wake",
			share = 0.6,
			bits = { dust(24, 6, "feet"), chips(16, "coin", "accent", 14, "PanR"), ring(12, "chalk", "feet") },
		},
		phase = {
			clip = "roar2",
			share = 0.5,
			bits = { chips(30, "coin", "accent", 20, "body"), dust(16, 5, "feet"), ring(14, "chalk", "feet") },
		},
		death = { dust(20, 6, "feet") },
	},
	bristle_boar = boar(TIMBER, DARKWOOD),
	redroot_boar = boar(WINE, DARKWOOD),
}
-- the Bramble Witch in both bodies: the bits here are what her own body gives off, the areas are client/SpellFx's
local function witch(parts: { string }, holders: { [string]: string }?, lit: { string }?): Creature
	local gather = { mist(4, 1.8, "moss", "body"), chips(3, "leaf", "leaf", 3, "body") }
	local attacks: { [string]: Attack } = {}
	for _, name in { "lash", "fan", "coil", "thorns", "vault", "roots", "thicket" } do
		attacks[name] = { heat = lit ~= nil, hit = { dust(4, 2.4, "tip") } }
	end
	return {
		boss = true,
		palette = { dust = TIMBER, leaf = LEAF, moss = MOSS, dark = DARKWOOD, pale = PALE, glow = EMBER },
		body = "UpperTorso",
		parts = parts,
		holders = holders,
		trail = "moss",
		weight = 0.45,
		spells = true,
		gather = gather,
		contact = { dust(4, 2, "floor") },
		release = { mist(5, 2.2, "moss", "tip"), chips(6, "splinter", "dark", 14, "tip") },
		attacks = attacks,
		marks = {},
		entrance = {
			clip = "roar",
			share = 0.45,
			bits = { chips(14, "leaf", "leaf", 14, "body"), dust(12, 4, "feet"), crack(6, "feet") },
		},
		phase = {
			clip = "phase2",
			share = 0.4,
			bits = { chips(20, "splinter", "dark", 20, "body"), mist(10, 4, "moss", "body"), dust(12, 4, "feet") },
		},
		death = { chips(14, "leaf", "leaf", 4, "body"), mist(6, 3, "dark", "body") },
		glow = if lit then { parts = lit, colour = "glow", cooling = 0.7 } else nil,
	}
end
CREATURES.bramble_witch = witch({ "Whip10", "Whip7" }, nil, nil)
CREATURES.bramble_witch_new = witch(
	{ "Staff", "LeftHand" },
	{ Staff = "RightHand" },
	{ "LitMantle", "LitLeft", "LitRight" }
)

BossFx.CREATURES = CREATURES

-- the ordinary enemies: only what their beats do not have yet, the blow and what it throws up. No warning of their
-- own, no entrance, no shake, and nothing that is drawn elsewhere is turned off. Bandits are MobSteel's
local function ordinary(
	body: string,
	part: string,
	palette: { [string]: Rgb },
	trail: string,
	attacks: { [string]: Attack }
): Creature
	return {
		boss = false,
		palette = palette,
		body = body,
		parts = { part },
		trail = trail,
		weight = 0.3,
		gather = {},
		contact = { dust(5, 2, "feet") },
		attacks = attacks,
		marks = {},
	}
end

local EARTH = { dust = TIMBER, turf = DARKWOOD, dark = IRON, pale = PALE }
local function lands(size: number): { Bit }
	return { dust(8, size, "feet"), chips(6, "chip", "turf", 13, "feet") }
end

local ORDINARY: { [string]: Creature } = {
	wolf = ordinary("Chest", "Head", EARTH, "pale", {
		bite = { still = true, hit = { dust(4, 1.6, "feet") } },
		feint = { still = true, hit = { dust(4, 1.6, "feet") } },
		lunge = { still = true, hit = lands(2.4) },
	}),
	ridge_wolf = ordinary("Chest", "Head", EARTH, "pale", {
		bite = { still = true, hit = { dust(4, 1.6, "feet") } },
		double = { still = true, hit = { dust(4, 1.6, "feet") } },
		lunge = { still = true, hit = lands(2.4) },
	}),
	briar_lurker = ordinary("Body", "Head", { dust = TIMBER, leaf = MOSS, sap = TURF }, "leaf", {
		lash = { hit = { chips(6, "leaf", "leaf", 10, "tip"), dust(4, 1.6, "tip") } },
		spit = { still = true, hit = { chips(8, "drop", "sap", 12, "front"), mist(3, 1.2, "sap", "front") } },
		volley = { still = true, hit = { chips(8, "drop", "sap", 12, "front"), mist(3, 1.2, "sap", "front") } },
	}),
	boar = ordinary("Chest", "Head", EARTH, "pale", {
		gore = { still = true, hit = { dust(5, 2, "tip"), chips(6, "chip", "turf", 14, "tip") } },
		charge = { still = true, release = lands(3) },
	}),
	slime = ordinary("Body", "Body", { dust = TIMBER, gel = MOSS, dark = IRON }, "gel", {
		bump = { still = true, hit = { chips(8, "drop", "gel", 12, "front") } },
		pounce = {
			still = true,
			hit = { ring(6, "gel", "feet"), chips(12, "drop", "gel", 14, "feet"), dust(5, 2, "feet") },
		},
		quake = {
			still = true,
			hit = { ring(10, "gel", "feet"), crack(4, "feet"), chips(12, "drop", "gel", 16, "feet") },
		},
	}),
	spitter = ordinary("Head", "LeftVine3", { dust = TIMBER, leaf = MOSS, sap = TURF }, "leaf", {
		lash = {
			parts = { "LeftVine3", "RightVine3" },
			hit = { chips(6, "leaf", "leaf", 10, "tip"), dust(4, 1.6, "tip") },
		},
		spit = { still = true, hit = { chips(8, "drop", "sap", 12, "front"), mist(3, 1.2, "sap", "front") } },
	}),
	wendigo = ordinary(
		"UpperTorso",
		"RightHand",
		{ dust = DARKSTONE, turf = DARKWOOD, pale = BONE, dark = IRON },
		"pale",
		{
			claw = {
				parts = { "RightHand", "LeftHand" },
				hit = { dust(4, 2, "floor"), chips(5, "splinter", "turf", 14, "tip") },
			},
			lunge = { parts = { "RightHand", "LeftHand" }, hit = lands(3) },
			quake = {
				parts = { "RightHand", "LeftHand" },
				hit = { dust(14, 4.5, "feet"), crack(5, "feet"), ring(8, "pale", "feet") },
			},
		}
	),
	oni = ordinary("UpperTorso", "Club", { dust = TIMBER, turf = DARKWOOD, dark = IRON, iron = GREY }, "iron", {
		swing = { hit = { dust(5, 2.5), chips(5, "chip", "turf", 14) } },
		slam = { hit = { dust(12, 4), crack(4.5), chips(10, "chip", "turf", 18) } },
		charge = { still = true, release = lands(3) },
	}),
}
ORDINARY.oni.holders = { Club = "RightHand" }
ORDINARY.mire_slime = ordinary("Body", "Lantern", { dust = TIMBER, gel = MOSS, dark = IRON }, "gel", {
	bump = { still = true, hit = { chips(8, "drop", "gel", 12, "front") } },
	pounce = {
		still = true,
		hit = { ring(6, "gel", "feet"), chips(12, "drop", "gel", 14, "feet"), dust(5, 2, "feet") },
	},
	slam = { still = true, hit = { ring(10, "gel", "feet"), crack(4, "feet"), chips(12, "drop", "gel", 16, "feet") } },
	spit = { still = true, release = { chips(8, "drop", "gel", 12, "front") } },
})
ORDINARY.mire_slime.weighty = "too"
ORDINARY.mire_slime_big = ORDINARY.mire_slime
ORDINARY.wendigo_new = table.clone(ORDINARY.wendigo)
ORDINARY.wendigo_new.attacks = table.clone(ORDINARY.wendigo.attacks)
ORDINARY.wendigo_new.attacks.stalk =
	{ parts = { "RightHand", "LeftHand" }, hit = { dust(8, 3, "floor"), chips(8, "splinter", "turf", 16, "tip") } }
ORDINARY.wendigo.weighty = "too"
ORDINARY.wendigo_new.weighty = "too"
ORDINARY.cloister_oni = ordinary(
	"Chest",
	"Club",
	{ dust = TIMBER, turf = DARKWOOD, dark = IRON, iron = GREY },
	"iron",
	{
		swing = { hit = { dust(5, 2.5), chips(5, "chip", "turf", 14) } },
		slam = { hit = { dust(12, 4), crack(4.5), chips(10, "chip", "turf", 18) } },
		hold = { hit = { dust(12, 4), crack(4.5), chips(10, "chip", "turf", 18) } },
		rend = { hit = { dust(8, 3), chips(7, "chip", "turf", 16) } },
		leap = { hit = { dust(14, 4.5), crack(5), chips(10, "chip", "turf", 18) } },
		charge = { still = true, release = lands(3) },
	}
)
ORDINARY.cloister_oni.holders = { Club = "RightForearm" }
BossFx.ORDINARY = NewMobs.dress(ORDINARY)

-- unused palette entries would let a colour creep in that nothing shows, so the tests walk every bit
BossFx.COLOURS = {
	IRON,
	TIMBER,
	DARKWOOD,
	ORANGE,
	EMBER,
	STONE,
	DARKSTONE,
	NAVY,
	TEAL,
	PALE,
	GOLD,
	WINE,
	RED,
	MOSS,
	SLATE,
	GREY,
	TURF,
	LEAF,
	BONE,
	BANNER,
}

return BossFx
