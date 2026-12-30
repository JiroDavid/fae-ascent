--!strict
-- sounds of the Creator Store (Pro Sound Effects) that take the place of a cue's own layers, by race; common is for
-- everybody. Chosen in docs/combat/SOUND_CANDIDATES.md, the loudness curves were measured in Studio.
-- id, first and last second played, gain that brings it to the level of the others, and for swings the second after
-- the start at which it is loudest. The seven races after forgekin are set by the numbers of the lab's SoundBoardData
-- (level, loudest moment) and not yet measured in Play. ground_<name> is what a foot or a body makes on that ground,
-- the names are those of SoundMap.GROUND
export type Take = { id: number, from: number, to: number, gain: number, peak: number? }
-- pitch: the same take made to sound like something else, 1 when left out
export type Layer = { volume: number, takes: { Take }, pitch: number? }
export type Cues = { [string]: { Layer } }

local function take(id: number, from: number, to: number, gain: number, peak: number?): Take
	return { id = id, from = from, to = to, gain = gain, peak = peak }
end
local function layer(volume: number, ...: Take): Layer
	return { volume = volume, takes = { ... } }
end

-- cindren: a slab of iron that burns
local TORCH = {
	take(9114446852, 0.08, 0.52, 2, 0.14),
	take(9114444052, 0.2, 0.44, 2.2, 0.08),
	take(9114446277, 0.2, 0.5, 1.3, 0.14),
}
local AIR = take(9120742729, 0.04, 0.54, 1.6, 0.2)
local FLESH, STEEL = take(9113573987, 0, 0.2, 1), take(9119746598, 0.05, 0.3, 0.6)
local METAL, LOW = take(9116907550, 0.03, 0.4, 1.3), take(9114361757, 0, 1.1, 2)
local POOF, SPURT = take(9125616715, 0.07, 0.9, 1.6), take(9117987278, 0.38, 0.85, 0.8)
local BLAST, BURN = take(9120009199, 0.18, 1.08, 0.9), take(9125615451, 0.05, 0.6, 2)

-- forgekin: an anvil on a stick
local THICK, FAT = take(9120742716, 0.02, 0.54, 1), take(9119057924, 0.9, 1.6, 1)
local ANVIL = { take(9113447467, 0, 0.7, 2), take(9113445305, 0, 0.7, 1.6), take(9113447191, 0, 0.7, 2) }
local RAIL, POUND = take(9125669515, 0, 1.4, 1.2), take(9116908193, 0, 1.01, 0.8)

-- pushes from below that several races share
local WHOMP, DEEP = take(9113042060, 0, 0.6, 2.2), take(9125484700, 0, 3, 0.5)
local QUICK = take(9120742710, 0, 0.45, 1.8, 0.1)
local KNOCK = take(9120880067, 0, 0.3, 3)

-- umbral: a foil and a ghost behind it
local FOIL = { take(9119750035, 0, 0.3, 3, 0.04), take(9126013811, 0.1, 0.42, 1.3, 0.06) }
local GHOST, HISS = take(9125991236, 0.62, 1.02, 3, 0.14), take(9116428382, 0.06, 0.36, 1.5)
local STABS = { take(9116197520, 0, 0.35, 1.2), take(9116197790, 0.03, 0.45, 2.3) }
local ZING, SHADOW = take(9116912010, 0.12, 0.5, 2.9), take(9119882039, 0.02, 0.8, 1.6)
local CUT, TORN = take(9119746592, 0.12, 0.8, 0.5), take(9117293487, 0.78, 1.7, 1.6)

-- zephyrin: a whistle, then a snap
local WHISTLE = take(9117999877, 0.06, 0.4, 2.9, 0.06)
local THIN = { take(9114164475, 0, 0.25, 0.9, 0.06), take(9116904242, 0, 0.28, 2.6, 0.06) }
local GUST = take(9126229280, 0.08, 0.6, 0.5, 0.14)
local SNAPS = { take(9113611449, 0.02, 0.4, 2.6), take(9113162983, 0.58, 0.75, 3) }
local WHIP, GALE = take(9126212438, 0.08, 1, 1.6), take(9125577695, 0.18, 1.3, 1)

-- felyn: cloth tears, and a throat behind it
local SWIPE, FLICK = take(9118001124, 0.08, 0.4, 2.3, 0.06), take(9119742292, 0, 0.3, 3, 0.04)
local LEAP, THROAT = take(9125715103, 0.16, 0.6, 0.65, 0.06), take(9125470399, 0.05, 0.6, 2, 0.15)
local RIPS = { take(9113827415, 0.05, 0.45, 2), take(9125724621, 0.12, 0.5, 0.9) }
local BITE, RAKE = take(9125467223, 0.04, 0.4, 0.65), take(9113716572, 0.1, 0.95, 0.6)
local GORE, BONE = take(9116197517, 0, 0.45, 2.6), take(9119559518, 0.54, 0.79, 3)
local ROAR = take(9116302323, 0.04, 1.2, 1.3)

-- undra: a staff that drags the water along
local STREAM = { take(9118859153, 0.1, 0.6, 0.75, 0.2), take(9118859144, 0.1, 0.65, 1, 0.12) }
local BUBBLES = take(9114454508, 0.1, 0.5, 2.6, 0.16)
local SPLASH = { take(9117945931, 0.1, 0.6, 2.6), take(9125702439, 0.2, 0.68, 3) }
local SPLAT, POOL = take(9120586893, 0.62, 1.7, 2.3), take(9117823374, 0.16, 1.4, 2.9)
local THUNK, SPRAY = take(9119477732, 0.44, 1.6, 1.3), take(9120589380, 0.2, 1.7, 0.8)

-- noxling: a slow blade, dry bones, a bell far off
local SWEEP, RING = take(9119227601, 0, 0.65, 3, 0.28), take(9116909912, 0.04, 0.6, 2.3, 0.22)
local SPIRIT = take(9125990638, 0.76, 1.3, 3, 0.24)
local BONES = { take(9113542386, 0.22, 0.75, 1.3), take(9113538757, 0.18, 0.8, 2) }
local SLICE, VOID = take(9119746751, 0, 0.5, 0.6), take(9113948074, 0.28, 1.6, 1)
local OMEN, BELL = take(9117323053, 0.06, 1.3, 1), take(9113804421, 0.1, 2, 2.3)

-- melodin: strings, a drum under the heavy beats
local SHIMMER = take(9125646918, 1.06, 1.6, 3, 0.2)
local PLUCKS = {
	take(9126161628, 0.02, 0.65, 2.9),
	take(9126163252, 0, 0.6, 1.8),
	take(9120433452, 0, 0.65, 3),
}
local STRINGS, TOM = take(9117323019, 0.04, 1.4, 1.3), take(9125514674, 0, 1.2, 0.5)
local CRASH = take(9113966034, 1.74, 3.08, 2)

-- terran: rock on rock, a shield in front of it
local STICK, HEAVE = take(9114162620, 0.04, 0.5, 3, 0.08), take(9120629501, 0, 0.6, 1.6, 0.18)
local GRAVEL = take(9118691819, 0.1, 0.6, 0.75, 0.1)
local STONES = {
	take(9118598279, 0, 0.38, 1),
	take(9119039998, 0, 0.33, 1),
	take(9118617342, 0.06, 0.5, 0.3),
}
local ROCK, BREAK = take(9118612665, 0.09, 1.3, 0.52), take(9125869505, 0, 1.3, 1.3)
local SHIELD = take(9119072660, 0, 0.65, 0.35)

-- feet. The store has no plain human steps, so every ground is made of two of these at a pitch of its own
local STOMP, SOLE = take(9114523345, 0, 0.32, 3), take(9118250959, 0, 0.3, 0.8)
local EARTH = { take(9118686201, 0, 0.4, 3), take(9118687051, 0, 0.4, 3) }
local CRUNCH, SAND = take(9113660777, 0, 0.36, 1.3), take(9118768256, 0.18, 0.56, 3)
local CREAK, TREAD = take(9120833128, 0.06, 0.6, 3), take(9118244756, 0.57, 1, 0.75)
local PUDDLE, CLOTH = take(9125702803, 0, 0.5, 3), take(9113823745, 0.12, 0.42, 3)

local function pitched(volume: number, pitch: number, ...: Take): Layer
	return { volume = volume, takes = { ... }, pitch = pitch }
end
-- one step, and out of the same two feet at once with a body behind them, and a fall that goes to the bones.
-- more is what only a hard landing wakes up
local function ground(step: { Layer }, more: Layer?): Cues
	local land, hard = {}, {}
	for _, one in step do
		local pitch = one.pitch or 1
		table.insert(land, pitched(math.min(one.volume * 1.25, 1.2), pitch * 0.92, table.unpack(one.takes)))
		table.insert(hard, pitched(math.min(one.volume * 1.6, 1.2), pitch * 0.82, table.unpack(one.takes)))
	end
	table.insert(land, pitched(0.4, 0.9, KNOCK))
	table.insert(hard, pitched(0.7, 0.8, KNOCK))
	table.insert(hard, layer(0.45, LOW))
	if more then
		table.insert(hard, more)
	end
	return { step = step, land = land, land_hard = hard }
end

return {
	-- a weapon without any magic in it (Rules/Imbue): air, what it is made of, and the body it meets
	plain_wood = {
		swing_light = { layer(0.7, QUICK) },
		swing_medium = { layer(0.7, QUICK), layer(0.5, AIR) },
		swing_heavy = { layer(0.9, AIR), layer(0.6, THICK) },
		hit_light = { pitched(0.9, 1.2, KNOCK), layer(0.8, FLESH) },
		hit_heavy = { layer(1, KNOCK), layer(0.8, WHOMP), layer(0.8, FLESH) },
		hit_finisher = { pitched(1.1, 0.85, KNOCK), layer(1, WHOMP), layer(1, LOW), layer(0.8, FLESH) },
		slam = { pitched(0.9, 0.8, KNOCK), layer(0.9, LOW) },
	},
	plain_iron = {
		swing_light = { layer(0.5, table.unpack(THIN)), layer(0.5, QUICK) },
		swing_medium = { layer(0.7, AIR), layer(0.45, table.unpack(THIN)) },
		swing_heavy = { layer(0.9, AIR), layer(0.6, THICK), layer(0.4, table.unpack(THIN)) },
		hit_light = { layer(0.7, STEEL), layer(0.8, FLESH), layer(0.5, SLICE) },
		hit_heavy = { layer(0.8, CUT), layer(0.8, METAL), layer(0.8, WHOMP), layer(0.7, FLESH) },
		hit_finisher = {
			layer(1, CUT),
			layer(1.1, METAL),
			layer(1, WHOMP),
			layer(1.1, LOW),
			layer(0.8, FLESH),
		},
		slam = { layer(0.9, METAL), layer(0.5, POUND), layer(1, LOW) },
	},
	plain_blunt = {
		swing_light = { layer(0.7, THICK) },
		swing_medium = { layer(0.8, THICK), layer(0.4, AIR) },
		swing_heavy = { layer(1, THICK), layer(0.7, AIR) },
		hit_light = { layer(0.6, POUND), layer(0.8, FLESH), layer(0.6, KNOCK) },
		hit_heavy = { layer(0.9, POUND), layer(0.6, METAL), layer(0.8, LOW), layer(0.7, FLESH) },
		hit_finisher = { layer(1.2, POUND), layer(0.9, METAL), layer(1.2, LOW), layer(0.8, FLESH) },
		slam = { layer(1, POUND), layer(1, LOW) },
	},
	-- wood with strings on it cannot help ringing a little
	plain_lute = {
		swing_light = { layer(0.7, QUICK) },
		swing_medium = { layer(0.7, QUICK), layer(0.4, AIR) },
		swing_heavy = { layer(0.9, AIR), layer(0.5, QUICK) },
		hit_light = { pitched(0.8, 1.15, KNOCK), layer(0.8, FLESH), layer(0.3, table.unpack(PLUCKS)) },
		hit_heavy = { layer(1, KNOCK), layer(0.8, WHOMP), layer(0.7, FLESH), layer(0.4, table.unpack(PLUCKS)) },
		hit_finisher = {
			pitched(1.1, 0.85, KNOCK),
			layer(1, WHOMP),
			layer(1, LOW),
			layer(0.8, FLESH),
			layer(0.5, table.unpack(PLUCKS)),
		},
		slam = { pitched(0.9, 0.8, KNOCK), layer(0.9, LOW) },
	},
	cindren = {
		swing_light = { layer(0.7, table.unpack(TORCH)), layer(0.5, AIR) },
		swing_medium = { layer(0.8, table.unpack(TORCH)), layer(0.7, AIR) },
		swing_heavy = { layer(0.85, table.unpack(TORCH)), layer(0.9, AIR) },
		hit_light = { layer(0.75, POOF, SPURT, BURN), layer(0.8, FLESH), layer(0.6, STEEL), layer(0.5, METAL) },
		hit_heavy = {
			layer(0.9, BURN, BLAST, POOF),
			layer(0.9, METAL),
			layer(0.8, LOW),
			layer(0.7, FLESH),
			layer(0.5, STEEL),
		},
		hit_finisher = {
			layer(1.2, BLAST),
			layer(1.2, BURN),
			layer(1, POOF),
			layer(1.2, METAL),
			layer(1.2, LOW),
			layer(0.8, FLESH),
			layer(0.5, STEEL),
		},
		slam = { layer(0.9, BLAST), layer(0.9, METAL), layer(1, LOW) },
		cast = { layer(0.8, take(9114442751, 0.22, 0.7, 0.9), take(9114446277, 0.2, 0.5, 1.4)) },
		burst = {
			layer(0.8, take(9114554567, 0, 4.03, 0.8), take(9114554766, 0, 4.24, 0.7)),
			layer(1, LOW),
		},
	},
	forgekin = {
		swing_light = { layer(0.8, THICK), layer(0.4, FAT) },
		swing_medium = { layer(0.9, THICK), layer(0.6, FAT) },
		swing_heavy = { layer(1, THICK), layer(0.9, FAT) },
		hit_light = { layer(0.5, table.unpack(ANVIL)), layer(0.8, FLESH), layer(0.5, POUND) },
		hit_heavy = { layer(1, RAIL), layer(0.9, POUND), layer(0.8, LOW), layer(0.7, FLESH) },
		hit_finisher = { layer(1.2, RAIL), layer(1.2, POUND), layer(1.2, LOW), layer(1, METAL), layer(0.8, FLESH) },
		slam = { layer(1, POUND), layer(0.45, table.unpack(ANVIL)), layer(1, LOW) },
	},
	umbral = {
		swing_light = { layer(0.6, table.unpack(FOIL)), layer(0.4, GHOST) },
		swing_medium = { layer(0.7, table.unpack(FOIL)), layer(0.6, GHOST) },
		swing_heavy = { layer(0.75, table.unpack(FOIL)), layer(0.85, GHOST), layer(0.5, AIR) },
		hit_light = { layer(0.5, HISS), layer(0.8, table.unpack(STABS)), layer(0.5, ZING) },
		hit_heavy = {
			layer(0.9, SHADOW),
			layer(0.9, CUT),
			layer(0.8, table.unpack(STABS)),
			layer(0.7, LOW),
			layer(0.5, HISS),
		},
		hit_finisher = {
			layer(1.2, SHADOW),
			layer(1, TORN),
			layer(1.1, CUT),
			layer(1.1, LOW),
			layer(0.9, table.unpack(STABS)),
		},
		slam = { layer(0.9, SHADOW), layer(0.6, CUT), layer(1, LOW) },
		cast = { layer(0.8, take(9113069138, 0.3, 1.1, 1.8)), layer(0.5, take(9116428382, 0.02, 0.8, 1.5)) },
		burst = {
			layer(0.9, take(9117293487, 0.38, 2.2, 1.6)),
			layer(0.7, take(9119467693, 0.28, 2.09, 2.3)),
			layer(1, DEEP),
		},
	},
	zephyrin = {
		swing_light = { layer(0.6, WHISTLE), layer(0.45, table.unpack(THIN)) },
		swing_medium = { layer(0.7, WHISTLE), layer(0.6, table.unpack(THIN)) },
		swing_heavy = { layer(0.75, WHISTLE), layer(0.6, table.unpack(THIN)), layer(0.7, GUST) },
		hit_light = { layer(0.75, table.unpack(SNAPS)), layer(0.5, FLESH), layer(0.6, STEEL) },
		hit_heavy = { layer(0.9, WHIP), layer(0.8, STEEL), layer(0.9, WHOMP), layer(0.7, FLESH), layer(0.5, GUST) },
		hit_finisher = { layer(1.2, WHIP), layer(1.2, GALE), layer(1.1, LOW), layer(0.8, STEEL), layer(0.8, FLESH) },
		slam = { layer(0.9, GALE), layer(0.5, WHIP), layer(1, LOW) },
		cast = { layer(0.8, take(9125647922, 0.3, 1.1, 1.3)), layer(0.5, GUST) },
		burst = {
			layer(0.9, take(9120769331, 0.22, 4.2, 0.35), take(9119382815, 0.3, 4.3, 0.55)),
			layer(0.8, GALE),
			layer(0.8, LOW),
		},
	},
	felyn = {
		swing_light = { layer(0.6, SWIPE), layer(0.6, FLICK) },
		swing_medium = { layer(0.7, SWIPE), layer(0.6, LEAP) },
		swing_heavy = { layer(0.75, SWIPE), layer(0.85, LEAP), layer(0.5, THROAT) },
		hit_light = { layer(0.75, table.unpack(RIPS)), layer(0.8, FLESH), layer(0.5, BITE) },
		hit_heavy = { layer(0.9, RAKE), layer(0.8, GORE), layer(0.7, BONE), layer(0.8, LOW), layer(0.7, FLESH) },
		hit_finisher = {
			layer(1.2, RAKE),
			layer(0.9, ROAR),
			layer(1, BITE),
			layer(1, GORE),
			layer(1.2, LOW),
			layer(0.8, FLESH),
		},
		slam = { layer(0.8, RAKE), layer(0.7, GORE), layer(1, LOW) },
		cast = { layer(0.8, take(9120038999, 0.5, 1.3, 0.4), take(9125470399, 0, 1, 2)) },
		burst = {
			layer(0.9, take(9125629454, 0.36, 3.6, 0.8), take(9120049293, 0.3, 3.22, 0.45)),
			layer(0.7, RAKE),
			layer(1, DEEP),
		},
	},
	undra = {
		swing_light = { layer(0.6, BUBBLES, table.unpack(STREAM)), layer(0.45, QUICK) },
		swing_medium = { layer(0.75, table.unpack(STREAM)), layer(0.6, QUICK) },
		swing_heavy = { layer(0.85, table.unpack(STREAM)), layer(0.8, AIR) },
		hit_light = { layer(0.8, table.unpack(SPLASH)), layer(0.8, FLESH), layer(0.6, KNOCK) },
		hit_heavy = { layer(0.9, SPLAT, POOL), layer(0.8, THUNK), layer(0.9, WHOMP), layer(0.7, FLESH) },
		hit_finisher = { layer(1, POOL), layer(1, SPLAT), layer(1.2, THUNK), layer(1.2, LOW), layer(0.8, FLESH) },
		slam = { layer(0.9, SPRAY), layer(0.9, THUNK), layer(1, LOW) },
		cast = { layer(0.8, take(9120310564, 0.1, 0.9, 0.8)), layer(0.4, take(9116409574, 1, 1.84, 2.4)) },
		burst = {
			layer(0.9, take(9120589380, 0.04, 4.2, 0.8)),
			layer(0.8, take(9120611452, 0.7, 4.6, 2)),
			layer(1, LOW),
		},
	},
	noxling = {
		swing_light = { layer(0.5, SPIRIT), layer(0.4, RING) },
		swing_medium = { layer(0.7, SPIRIT), layer(0.8, SWEEP), layer(0.4, RING) },
		swing_heavy = { layer(0.8, SPIRIT), layer(1, SWEEP), layer(0.5, RING), layer(0.5, AIR) },
		hit_light = { layer(0.65, table.unpack(BONES)), layer(0.8, FLESH), layer(0.7, SLICE) },
		hit_heavy = {
			layer(1, VOID),
			layer(0.8, SLICE),
			layer(0.6, OMEN),
			layer(0.6, table.unpack(BONES)),
			layer(0.8, LOW),
			layer(0.6, FLESH),
		},
		hit_finisher = {
			layer(1.2, VOID),
			layer(0.9, BELL),
			layer(1, SLICE),
			layer(0.8, table.unpack(BONES)),
			layer(1.2, LOW),
			layer(0.8, FLESH),
		},
		slam = { layer(0.9, VOID), layer(0.5, SLICE), layer(1, LOW) },
		cast = { layer(0.8, take(9125990792, 1.2, 2.02, 2.3)), layer(0.4, take(9119076916, 0.1, 1, 1.3)) },
		burst = {
			layer(0.9, take(9114352428, 1.25, 5.18, 2.9)),
			layer(0.8, take(9117876706, 0.08, 4, 0.75)),
			layer(0.8, LOW),
		},
	},
	melodin = {
		swing_light = { layer(0.8, SHIMMER), layer(0.45, QUICK) },
		swing_medium = { layer(0.9, SHIMMER), layer(0.65, QUICK) },
		swing_heavy = { layer(1, SHIMMER), layer(0.6, QUICK), layer(0.7, AIR) },
		hit_light = { layer(0.8, table.unpack(PLUCKS)), layer(0.8, FLESH), layer(0.5, KNOCK) },
		hit_heavy = { layer(0.8, STRINGS), layer(1, TOM), layer(0.7, LOW), layer(0.7, FLESH) },
		hit_finisher = { layer(1.2, TOM), layer(1.1, STRINGS), layer(0.8, CRASH), layer(1.2, LOW), layer(0.8, FLESH) },
		slam = { layer(1, TOM), layer(0.5, STRINGS), layer(1, LOW) },
		cast = { layer(0.6, take(9120288772, 0.08, 0.9, 0.9)), layer(0.6, take(9125644321, 0.4, 1.2, 2.3)) },
		burst = {
			layer(0.8, take(9120365917, 0.06, 4.22, 0.75)),
			layer(0.7, take(9117325570, 0.4, 4.28, 0.95)),
			layer(1, DEEP),
		},
	},
	terran = {
		swing_light = { layer(0.6, STICK), layer(0.45, AIR) },
		swing_medium = { layer(0.7, HEAVE), layer(0.6, STICK), layer(0.3, GRAVEL) },
		swing_heavy = { layer(0.95, HEAVE), layer(0.6, STICK), layer(0.45, GRAVEL) },
		hit_light = { layer(0.75, table.unpack(STONES)), layer(0.8, FLESH), layer(0.5, STEEL) },
		hit_heavy = {
			layer(0.9, ROCK, BREAK),
			layer(0.9, LOW),
			layer(0.7, FLESH),
			layer(0.6, STEEL),
			layer(0.5, SHIELD),
		},
		hit_finisher = { layer(1.2, ROCK), layer(1, BREAK), layer(0.9, SHIELD), layer(1.2, LOW), layer(0.8, FLESH) },
		slam = { layer(1, ROCK, BREAK), layer(0.6, table.unpack(STONES)), layer(1, LOW) },
		cast = { layer(0.8, take(9118691819, 0, 0.9, 0.75)), layer(0.7, take(9113220677, 0.36, 1.2, 1.1)) },
		burst = {
			layer(0.9, take(9114224593, 0.2, 4.4, 1.8)),
			layer(0.8, take(9113216700, 0.55, 2.73, 0.75), take(9125366799, 0.3, 3.2, 1.2)),
			layer(1, LOW),
		},
	},
	ground_stone = ground({ layer(0.5, STOMP, SOLE), pitched(0.3, 1.2, table.unpack(EARTH)) }),
	ground_wood = ground({ pitched(0.75, 1.1, KNOCK), pitched(0.3, 0.8, STOMP, SOLE) }, layer(0.6, CREAK)),
	ground_metal = ground({ pitched(0.45, 1.1, TREAD), layer(0.3, STOMP, SOLE) }),
	ground_ice = ground({ pitched(0.45, 1.4, STOMP, SOLE), pitched(0.2, 1.5, SAND) }),
	ground_cloth = ground({ pitched(0.5, 0.8, table.unpack(EARTH)), layer(0.25, CLOTH) }),
	ground_grass = ground({ pitched(0.35, 0.9, CRUNCH), pitched(0.45, 0.9, table.unpack(EARTH)) }),
	ground_leaves = ground({ pitched(0.5, 1.15, CRUNCH), pitched(0.35, 0.9, table.unpack(EARTH)) }),
	ground_snow = ground({ pitched(0.5, 0.62, CRUNCH), pitched(0.3, 0.7, SAND) }),
	ground_dirt = ground({ layer(0.8, table.unpack(EARTH)) }, pitched(0.6, 0.9, GRAVEL)),
	ground_gravel = ground({ pitched(0.65, 1.2, table.unpack(EARTH)), pitched(0.35, 1.3, SAND) }, layer(0.7, GRAVEL)),
	ground_sand = ground({ pitched(0.5, 0.9, SAND), pitched(0.3, 0.8, table.unpack(EARTH)) }),
	ground_mud = ground({ pitched(0.4, 0.75, PUDDLE), pitched(0.6, 0.85, table.unpack(EARTH)) }),
	ground_water = ground({ layer(0.4, PUDDLE, table.unpack(SPLASH)) }, layer(0.5, POOL)),
	common = {
		splash_in = { layer(0.8, POOL, SPLAT), layer(0.4, table.unpack(SPLASH)) },
		splash_out = { layer(0.6, table.unpack(SPLASH)), layer(0.25, table.unpack(STREAM)) },
		swim_stroke = { layer(0.4, PUDDLE, table.unpack(SPLASH)) },
		swim_under = { layer(0.4, BUBBLES, table.unpack(STREAM)), pitched(0.2, 0.8, take(9120310564, 0.1, 0.9, 0.8)) },
		ladder = { pitched(0.3, 1.25, KNOCK), layer(0.2, CLOTH) },
	},
} :: { [string]: Cues }
