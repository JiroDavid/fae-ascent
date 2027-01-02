--!strict
-- every moment that makes a sound. Code only knows these names; what they are made of is here, where the takes lie in the
-- files is in SoundBanks and how they are made is in art/sfx/recipes.py
--
-- a layer is one sound of a bank. {race}, {kind}, {ground} and {contact} are filled in by who plays it, a layer that
-- does not exist is left out
local NewMobs = require("./NewMobs")

export type Layer = { sound: string, volume: number }
export type Cue = {
	-- what one should hear
	words: string,
	bus: "World" | "Warn" | "UI",
	layers: { Layer },
	-- how much faster or slower a take may be, 0.04 is 4% either way
	vary: number,
	-- studs: full volume up to near, silent from far. Only for a cue with a place
	near: number,
	far: number,
	-- how many of it may sound at once, and the seconds between two of them
	most: number,
	gap: number,
	-- who has to be quiet when there are too many: the lowest first
	rank: number,
	-- the rest of the world gets this much quieter for some seconds
	duck: { to: number, time: number }?,
	-- the old catalogue sound until the bank is uploaded
	stand: { sound: string, volume: number, pitch: number }?,
}

local SoundMap = {}

-- the fader of each bus
SoundMap.BUSES = { World = 0.85, Warn = 1, UI = 0.7 } :: { [string]: number }
-- layers that may sound at the same time, over all cues
SoundMap.VOICES = 28
-- the loudest moment of a swing comes this long before the blow
SoundMap.LEAD = 0.025

type Given = {
	vary: number?,
	near: number?,
	far: number?,
	most: number?,
	gap: number?,
	duck: { to: number, time: number }?,
	stand: { sound: string, volume: number, pitch: number }?,
}
local function cue(bus: "World" | "Warn" | "UI", rank: number, words: string, layers: { Layer }, given: Given?): Cue
	local more: Given = given or {}
	return {
		words = words,
		bus = bus,
		layers = layers,
		rank = rank,
		vary = more.vary or 0.04,
		near = more.near or 16,
		far = more.far or 100,
		most = more.most or 3,
		gap = more.gap or 0.05,
		duck = more.duck,
		stand = more.stand,
	}
end
local function layer(sound: string, volume: number?): Layer
	return { sound = sound, volume = volume or 1 }
end
local function stand(sound: string, volume: number, pitch: number)
	return { sound = sound, volume = volume, pitch = pitch }
end

SoundMap.CUES = {
	-- swings. A blow that meets nothing is only this
	swing_light = cue(
		"World",
		3,
		"a thin quick cut through the air, over in a tenth of a second",
		{ layer("swing_light", 0.65), layer("{race}_swing", 0.5) },
		{ far = 80, most = 4, stand = stand("whoosh", 0.45, 1.35) }
	),
	swing_medium = cue(
		"World",
		3,
		"a broad cut through the air, rising into the blow",
		{ layer("swing_medium", 0.65), layer("{race}_swing", 0.55) },
		{ far = 80, most = 4, stand = stand("whoosh", 0.55, 0.95) }
	),
	swing_heavy = cue(
		"World",
		4,
		"a low slow beat of air, the weight can be heard coming",
		{ layer("swing_heavy", 0.75), layer("{race}_swing", 0.65) },
		{ far = 95, most = 4, stand = stand("whoosh", 0.6, 0.65) }
	),

	-- blows, contact and body and low on top of each other. Only the low layer and the length make one heavy
	hit_light = cue(
		"World",
		6,
		"a sharp short crack with a little flesh behind it, and a spark of the race",
		{ layer("{contact}", 0.8), layer("body", 0.7), layer("{race}_hit", 0.5) },
		{ far = 110, most = 4, gap = 0.035, stand = stand("impact", 0.5, 1.05) }
	),
	hit_heavy = cue(
		"World",
		7,
		"the same crack with a deep push under it, the element of the race opens up",
		{ layer("{contact}", 0.85), layer("body", 0.85), layer("low", 0.65), layer("{race}_hit", 0.75) },
		{ far = 130, most = 3, gap = 0.035, stand = stand("impact", 0.65, 0.8) }
	),
	hit_finisher = cue(
		"World",
		9,
		"a crack, a long boom, and the element of the race in it",
		{ layer("{contact}", 0.7), layer("finish", 0.75), layer("{race}_hit", 0.7) },
		{ far = 160, most = 2, gap = 0.1, duck = { to = 0.6, time = 0.35 }, stand = stand("impact", 0.8, 0.6) }
	),
	slam = cue(
		"World",
		6,
		"a weapon or a body driven into the ground: earth, then small stones falling",
		{ layer("slam", 0.9) },
		{ far = 130, most = 3, gap = 0.08, stand = stand("impact", 0.6, 0.55) }
	),
	block = cue(
		"World",
		8,
		"a dull iron plate, the blow stops dead",
		{ layer("block") },
		{ far = 90, stand = stand("impact", 0.7, 1.2) }
	),
	block_perfect = cue(
		"World",
		9,
		"a clear high bell that opens upwards, nothing else in a fight rings this long",
		{ layer("perfect"), layer("low", 0.35) },
		{ far = 110, vary = 0, duck = { to = 0.55, time = 0.3 }, stand = stand("impact", 0.7, 1.6) }
	),
	deflect = cue(
		"World",
		6,
		"the blade skids off: thin, high and falling, no weight at all",
		{ layer("deflect") },
		{ far = 80, stand = stand("impact", 0.4, 1.9) }
	),
	hurt_light = cue(
		"World",
		9,
		"you are hit: two dull beats and a short falling groan, darker than any blow you give",
		{ layer("hurt", 0.8) },
		{ most = 2, gap = 0.08 }
	),
	hurt_heavy = cue(
		"World",
		10,
		"you are hit hard: the same with the ground giving way",
		{ layer("hurt"), layer("low", 0.7) },
		{ most = 2, gap = 0.08, duck = { to = 0.5, time = 0.25 } }
	),
	shield_up = cue(
		"World",
		4,
		"leather pulled tight and a catch falling shut",
		{ layer("shield_up") },
		{ far = 60, stand = stand("whoosh", 0.4, 0.7) }
	),

	-- the magic of each race, see RACES for what it is made of
	cast = cue(
		"World",
		5,
		"the element of the race wakes up in the hand",
		{ layer("{race}_cast", 0.9) },
		{ far = 90, stand = stand("chime", 0.4, 1) }
	),
	burst = cue(
		"World",
		8,
		"the element of the race let loose, for ultimates and explosions",
		{ layer("{race}_burst") },
		{ far = 170, most = 2, gap = 0.12, duck = { to = 0.65, time = 0.4 }, stand = stand("impact", 0.7, 0.5) }
	),

	-- enemies. The warning says what to do and is the same whoever strikes, the voice says who it is
	warn_light = cue(
		"Warn",
		10,
		"two quick bright notes going up: a normal blow is coming, block or step away",
		{ layer("warn_light", 0.8) },
		{ vary = 0, near = 24, far = 120, gap = 0.08, stand = stand("whoosh", 0.6, 0.55) }
	),
	warn_heavy = cue(
		"Warn",
		11,
		"a low sour horn that trembles: a heavy blow, get out",
		{ layer("warn_heavy", 0.9) },
		{ vary = 0, near = 28, far = 140, most = 2, gap = 0.08, stand = stand("chime", 0.6, 0.5) }
	),
	warn_ranged = cue(
		"Warn",
		10,
		"a string pulled tighter and tighter: something is about to fly",
		{ layer("warn_ranged", 0.8) },
		{ vary = 0, near = 24, far = 140, gap = 0.08, stand = stand("chime", 0.6, 1.25) }
	),
	warn_behind = cue(
		"Warn",
		11,
		"the two warning notes again and higher: the blow comes from somebody you cannot see",
		{ layer("warn_light", 0.9) },
		{ vary = 0, near = 40, far = 140, most = 2, gap = 0.2, stand = stand("chime", 0.6, 1.6) }
	),
	warn_boss = cue(
		"Warn",
		12,
		"the heavy horn while everything else holds its breath, only for the big attacks of a boss",
		{ layer("warn_heavy"), layer("low", 0.6) },
		{ vary = 0, near = 60, far = 220, most = 1, duck = { to = 0.35, time = 0.7 }, stand = stand("chime", 0.8, 0.4) }
	),
	voice_attack = cue(
		"World",
		5,
		"the enemy itself: slime gulps, oni and wolf growl, boar snorts, wendigo screeches, the golem creaks",
		{ layer("{kind}_attack", 0.75) },
		{ far = 90, gap = 0.12, vary = 0.06 }
	),
	voice_death = cue(
		"World",
		5,
		"the same voice breaking off downwards",
		{ layer("{kind}_death", 0.8) },
		{ far = 90, gap = 0.1, vary = 0.06 }
	),
	stagger = cue(
		"World",
		8,
		"its stance cracks and rings: now is the moment",
		{ layer("stagger") },
		{ far = 110, most = 2, gap = 0.1, stand = stand("chime", 0.5, 1.6) }
	),
	footfall = cue(
		"World",
		4,
		"a great weight set down: the earth gives, a few small stones jump",
		{ layer("slam", 0.5) },
		{ near = 14, far = 100, most = 3, gap = 0.08, vary = 0.06, stand = stand("impact", 0.35, 0.45) }
	),
	toll = cue(
		"World",
		8,
		"a deep bell inside a gate that rings on, every stroke a tone higher than the last",
		{ layer("perfect") },
		{ near = 30, far = 170, most = 6, gap = 0.1, vary = 0, stand = stand("chime", 0.6, 4) }
	),
	shot = cue("World", 6, "something wet leaves a throat at speed", { layer("shot", 0.8) }, { far = 110 }),

	-- moving
	roll = cue(
		"World",
		4,
		"cloth, a shoulder and a heel on the ground",
		{ layer("roll", 0.8) },
		{ far = 55, most = 2, stand = stand("whoosh", 0.3, 1.1) }
	),
	jump = cue("World", 2, "a push off the ground and cloth", { layer("jump", 0.7) }, { far = 40, most = 2 }),
	flip = cue(
		"World",
		3,
		"air turning around the body",
		{ layer("flip", 0.8) },
		{ far = 55, most = 2, stand = stand("whoosh", 0.5, 1.5) }
	),
	hop = cue("World", 3, "a tap on stone and a short flight", { layer("hop", 0.8) }, { far = 50, most = 2 }),
	dash = cue(
		"World",
		4,
		"the air bursts and closes behind you",
		{ layer("dash", 0.9) },
		{ far = 75, most = 2, stand = stand("whoosh", 0.7, 1.8) }
	),
	grab = cue(
		"World",
		3,
		"two palms slap onto an edge, cloth swings after",
		{ layer("grab", 0.9) },
		{ far = 50, most = 2 }
	),
	mantle = cue(
		"World",
		2,
		"a scuff over the edge and a foot set down",
		{ layer("mantle", 0.8) },
		{ far = 45, most = 2 }
	),
	wallkick = cue(
		"World",
		3,
		"a boot against a wall and air",
		{ layer("wallkick", 0.9) },
		{ far = 55, most = 2, stand = stand("whoosh", 0.5, 1.3) }
	),
	land = cue(
		"World",
		2,
		"two feet and whatever they stand on",
		{ layer("land", 0.8), layer("step_{ground}", 0.8) },
		{ far = 45, most = 2, gap = 0.1 }
	),
	land_hard = cue(
		"World",
		5,
		"the whole weight comes down, the ground answers",
		{ layer("land_hard", 0.9), layer("step_{ground}") },
		{ far = 75, most = 2, gap = 0.1 }
	),
	step = cue(
		"World",
		1,
		"heel and ball of a foot on this ground",
		{ layer("step_{ground}") },
		{ near = 8, far = 45, most = 5, gap = 0.03, vary = 0.07 }
	),

	-- water and ladders, made of the library only
	splash_in = cue("World", 5, "a body goes into the water, broad and heavy after a fall", {}, { far = 80, most = 2 }),
	splash_out = cue("World", 3, "water runs off a body that comes out", {}, { far = 55, most = 2 }),
	swim_stroke = cue(
		"World",
		2,
		"a hand goes into the water ahead",
		{},
		{ near = 10, far = 45, gap = 0.12, vary = 0.08 }
	),
	swim_under = cue(
		"World",
		2,
		"arms push water back, bubbles rise",
		{},
		{ near = 10, far = 40, gap = 0.3, vary = 0.08 }
	),
	ladder = cue("World", 1, "a palm and a sole on a wooden rung", {}, { near = 8, far = 40, vary = 0.08 }),

	-- ui and rewards
	ui_click = cue("UI", 5, "a small wooden tick", { layer("ui_click") }, { most = 2, gap = 0.03, vary = 0.01 }),
	ui_hover = cue("UI", 1, "half a tick", { layer("ui_hover") }, { most = 1, gap = 0.04, vary = 0.01 }),
	ui_open = cue("UI", 5, "a page rises and settles on a note", { layer("ui_open") }, { most = 1, vary = 0 }),
	ui_close = cue("UI", 5, "the page sinks back", { layer("ui_close") }, { most = 1, vary = 0 }),
	ui_error = cue(
		"UI",
		7,
		"two dark notes down: this does not work",
		{ layer("ui_error") },
		{ most = 1, gap = 0.2, vary = 0 }
	),
	ui_refuse = cue(
		"UI",
		6,
		"a soft double knock: not yet, no stamina, no mana, not enough coins",
		{ layer("ui_refuse") },
		{ most = 1, gap = 0.25, vary = 0 }
	),
	skill_ready = cue("UI", 3, "two faint notes up", { layer("skill_ready") }, { most = 1, gap = 0.15, vary = 0 }),
	charge_one = cue(
		"UI",
		7,
		"two notes: the first stage is held",
		{ layer("charge_one") },
		{ most = 1, vary = 0, stand = stand("chime", 0.45, 1.35) }
	),
	charge_two = cue(
		"UI",
		8,
		"three notes with weight: it is full, let go",
		{ layer("charge_two") },
		{ most = 1, vary = 0, stand = stand("chime", 0.55, 1.7) }
	),
	combo_lit = cue(
		"UI",
		8,
		"a breath in, then the weapon catches light",
		{ layer("combo_lit") },
		{ most = 1, vary = 0 }
	),
	heal = cue(
		"UI",
		6,
		"three warm notes and air",
		{ layer("heal") },
		{ most = 1, gap = 0.2, vary = 0, stand = stand("chime", 0.5, 1.3) }
	),
	pickup = cue("UI", 3, "one drop of glass", { layer("pickup", 0.8) }, { gap = 0.045, vary = 0 }),
	quest = cue("UI", 8, "three notes up, calm", { layer("quest") }, { most = 1, vary = 0 }),
	reward = cue("UI", 8, "three bright notes and glitter", { layer("reward") }, { most = 1, vary = 0 }),
	level_up = cue(
		"UI",
		12,
		"four notes up into a chord that stays",
		{ layer("level_up") },
		{ most = 1, vary = 0, duck = { to = 0.5, time = 1.2 } }
	),
} :: { [string]: Cue }

-- what each race is made of, the four sounds are swing, hit, cast and burst
SoundMap.RACES = {
	cindren = "roaring flame that flutters, embers cracking",
	umbral = "whispers running backwards into sudden silence, two low tones that rub",
	zephyrin = "a thin whistle bending through the air, a dry snap",
	felyn = "three claws one after another and a throat behind them",
	undra = "running water, bubbles rising, a wave breaking",
	noxling = "a cracked bell with a minor third, hollow air",
	melodin = "plucked strings on G, always in tune with each other",
	terran = "stone grinding on stone, cracks and gravel",
	forgekin = "an anvil, a ratchet and steam",
} :: { [string]: string }

-- the enemies that have a voice, any other attacks without one
SoundMap.VOICED = { "slime", "oni", "boar", "wolf", "wendigo", "spitter", "bramble_witch", "thorn_golem" }
-- a body built again speaks with the old one's takes
SoundMap.SAME_VOICE = {
	thorn_golem_new = "thorn_golem",
	bramble_witch_new = "bramble_witch",
	ridge_wolf = "wolf",
	briar_lurker = "spitter",
	cloister_oni = "oni",
	wendigo_new = "wendigo",
	mire_slime = "slime",
	mire_slime_big = "slime",
} :: { [string]: string }
NewMobs.dress(SoundMap.SAME_VOICE)

-- races whose weapon does not cut
SoundMap.BLUNT = { forgekin = true, melodin = true, undra = true } :: { [string]: boolean }

-- which cue a move on the wire (Rules/MoveWire) makes, for yourself and for everyone else
SoundMap.MOVES = {
	roll_f = "roll",
	roll_b = "roll",
	hop = "hop",
	hang = "grab",
	mantle = "mantle",
	vault_l = "mantle",
	vault_r = "mantle",
	push_off = "wallkick",
	wall_up = "wallkick",
	dash = "dash",
	flip = "flip",
} :: { [string]: string }

-- by the name of Enum.Material, of the terrain and of parts. Whatever is missing sounds like stone
SoundMap.GROUND = {
	Grass = "grass",
	LeafyGrass = "leaves",
	Fabric = "cloth",
	Carpet = "cloth",
	Leather = "cloth",
	Snow = "snow",
	Ground = "dirt",
	Mud = "mud",
	Sand = "sand",
	Salt = "sand",
	Pebble = "gravel",
	CrackedLava = "gravel",
	Ice = "ice",
	Glacier = "ice",
	Glass = "ice",
	Wood = "wood",
	WoodPlanks = "wood",
	Cardboard = "wood",
	Metal = "metal",
	CorrodedMetal = "metal",
	DiamondPlate = "metal",
	Foil = "metal",
	Water = "water",
} :: { [string]: string }

-- the own bank knows six grounds. A finer one that has no row in SoundLibrary takes the nearest of them
SoundMap.NEAREST = {
	leaves = "grass",
	cloth = "grass",
	snow = "grass",
	mud = "dirt",
	sand = "dirt",
	gravel = "dirt",
	ice = "stone",
} :: { [string]: string }

return SoundMap
