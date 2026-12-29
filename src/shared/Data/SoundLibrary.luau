--!strict
-- sounds of the Creator Store (Pro Sound Effects) that take the place of a cue's own layers, by race; common is for
-- everybody. Chosen in docs/combat/SOUND_CANDIDATES.md, the loudness curves were measured in Studio.
-- id, first and last second played, gain that brings it to the level of the others, and for swings the second after
-- the start at which it is loudest
export type Take = { id: number, from: number, to: number, gain: number, peak: number? }
export type Layer = { volume: number, takes: { Take } }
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

local function earth(volume: number): Layer
	return layer(volume, take(9118686201, 0, 0.4, 3), take(9118687051, 0, 0.4, 3))
end

return {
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
	common = {
		step = { earth(0.8) },
	},
} :: { [string]: Cues }
