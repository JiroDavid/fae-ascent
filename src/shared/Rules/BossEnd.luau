--!strict
-- how a boss dies, on one clock for everybody: it falls, lies still, and breaks up into what it was made of.
-- MobEnd draws it, MobService keeps the body for as long, the card of the victory waits for it. No engine types
local BossEnd = {}

type Rgb = { number }
-- one kind of thing that flies off. picture: a name of Data/BossFx.TEXTURES; rise: studs a second squared, up is more
export type Layer = {
	picture: string,
	-- cells a side of its picture, and whether they play as a film
	grid: number?,
	film: boolean?,
	colours: { Rgb },
	-- particles for the whole body
	n: number,
	size: number,
	life: number,
	speed: number,
	rise: number,
	drag: number,
	spin: number,
	-- 0 to 1: how much of its own light it has
	light: number?,
	clear: number?,
}
export type Style = {
	-- the body goes this way first
	tint: Rgb,
	-- where a piece goes while it breaks up, in studs: down, away from the middle
	down: number,
	out: number,
	-- "in": from the ends of the limbs to the heart. "up": from the ground. "down": from the top
	order: string,
	layers: { Layer },
}
-- down: seconds into the clip of its death at which it has come down. begins: at which it starts to break up
export type Row = { style: string, down: number, begins: number }

BossEnd.STILL, BossEnd.BREAKS = 1.5, 2
-- what flies off is in the air for this much longer
local AFTER = 1
-- what the slow first half second (Rules/BossScene.slow) costs
local LATE = 0.35
-- after a finisher it lies there already
local HELD = 2.6

local function row(style: string, down: number, begins: number?): Row
	return { style = style, down = down, begins = math.max(begins or 0, down + BossEnd.STILL) }
end

BossEnd.ROWS = {
	vaelith = row("petals", 5.1),
	antler_king = row("leaves", 3.8),
	drowned_toll = row("water", 3.05, 4.6),
	hesta = row("ash", 2.7),
	dust_heir = row("scales", 3.55),
	silk_matron = row("silk", 2.95, 4.6),
	aurel = row("tide", 0.9, 2.6),
	red_cradle = row("roots", 1.7, 5),
	assayer = row("stone", 2.5, 4.9),
	slagback = row("slag", 2.95, 4.9),
	thorn_golem_new = row("stone", 3, 4.6),
	bramble_witch_new = row("roots", 2.25, 4.6),
} :: { [string]: Row }
local OTHER = row("dust", 0.9)

BossEnd.STYLES = {
	petals = {
		tint = { 150, 120, 104 },
		down = 0,
		out = 0.3,
		order = "in",
		layers = {
			{
				picture = "leaf",
				colours = { { 140, 47, 58 }, { 94, 127, 114 }, { 178, 52, 48 } },
				n = 170,
				size = 0.5,
				life = 1.9,
				speed = 3.5,
				rise = -2,
				drag = 1.2,
				spin = 150,
			},
			{
				picture = "spore",
				colours = { { 204, 196, 178 } },
				n = 50,
				size = 0.28,
				life = 1.6,
				speed = 2,
				rise = 0.8,
				drag = 1,
				spin = 30,
				light = 0.3,
			},
		},
	},
	leaves = {
		tint = { 128, 118, 92 },
		down = 0.5,
		out = 0.2,
		order = "in",
		layers = {
			{
				picture = "leaf",
				colours = { { 140, 144, 122 }, { 122, 90, 60 }, { 82, 90, 70 } },
				n = 190,
				size = 0.7,
				life = 2,
				speed = 4,
				rise = -2.5,
				drag = 1.2,
				spin = 140,
			},
			{
				picture = "bristle_2x2",
				grid = 2,
				colours = { { 96, 80, 62 } },
				n = 40,
				size = 0.7,
				life = 1,
				speed = 4,
				rise = -16,
				drag = 1,
				spin = 160,
			},
		},
	},
	water = {
		tint = { 70, 98, 104 },
		down = 1.6,
		out = 0,
		order = "down",
		layers = {
			{
				picture = "drop",
				colours = { { 150, 186, 190 }, { 86, 134, 140 } },
				n = 200,
				size = 0.42,
				life = 0.9,
				speed = 2,
				rise = -34,
				drag = 0.2,
				spin = 0,
				light = 0.1,
			},
			{
				picture = "smoke_puff_4x4",
				grid = 4,
				film = true,
				colours = { { 150, 172, 174 } },
				n = 26,
				size = 3,
				life = 1.6,
				speed = 1.5,
				rise = 0.6,
				drag = 1,
				spin = 5,
				clear = 0.72,
			},
		},
	},
	ash = {
		tint = { 70, 66, 64 },
		down = 0.4,
		out = 0.1,
		order = "down",
		layers = {
			{
				picture = "dust_scale",
				colours = { { 96, 92, 88 }, { 58, 54, 52 }, { 140, 134, 128 } },
				n = 170,
				size = 0.4,
				life = 1.9,
				speed = 2.5,
				rise = 2.4,
				drag = 0.8,
				spin = 110,
			},
			{
				picture = "ember",
				colours = { { 222, 112, 50 } },
				n = 34,
				size = 0.3,
				life = 1.5,
				speed = 3,
				rise = 5,
				drag = 0.6,
				spin = 60,
				light = 0.7,
			},
		},
	},
	scales = {
		tint = { 168, 156, 132 },
		down = 0,
		out = 0.5,
		order = "in",
		layers = {
			{
				picture = "dust_scale",
				colours = { { 236, 228, 212 }, { 185, 150, 84 }, { 150, 132, 104 } },
				n = 220,
				size = 0.42,
				life = 1.9,
				speed = 4,
				rise = 0.6,
				drag = 1.3,
				spin = 120,
				light = 0.15,
			},
		},
	},
	silk = {
		tint = { 176, 170, 156 },
		down = 0.7,
		out = 0.2,
		order = "in",
		layers = {
			{
				picture = "silk_strand",
				colours = { { 236, 228, 212 }, { 204, 196, 178 } },
				n = 120,
				size = 1.7,
				life = 1.9,
				speed = 3,
				rise = -1.2,
				drag = 1.4,
				spin = 50,
				clear = 0.25,
			},
			{
				picture = "dust_scale",
				colours = { { 220, 210, 191 } },
				n = 90,
				size = 0.4,
				life = 1.7,
				speed = 3,
				rise = -0.6,
				drag = 1,
				spin = 100,
			},
		},
	},
	tide = {
		tint = { 118, 138, 146 },
		down = 0.8,
		out = 0,
		order = "down",
		layers = {
			{
				picture = "drop",
				colours = { { 196, 214, 218 }, { 86, 134, 150 } },
				n = 170,
				size = 0.3,
				life = 0.8,
				speed = 1.5,
				rise = -30,
				drag = 0.2,
				spin = 0,
				light = 0.15,
			},
			{
				picture = "smoke_puff_4x4",
				grid = 4,
				film = true,
				colours = { { 186, 200, 204 } },
				n = 18,
				size = 2.2,
				life = 1.6,
				speed = 1,
				rise = 0.4,
				drag = 1,
				spin = 5,
				clear = 0.76,
			},
		},
	},
	roots = {
		tint = { 104, 84, 74 },
		down = 1.4,
		out = 0.1,
		order = "in",
		layers = {
			{
				picture = "splinter_2x2",
				grid = 2,
				colours = { { 92, 66, 52 }, { 122, 90, 70 } },
				n = 130,
				size = 0.9,
				life = 1.1,
				speed = 5,
				rise = -22,
				drag = 0.8,
				spin = 170,
			},
			{
				picture = "spore",
				colours = { { 178, 82, 72 }, { 204, 196, 178 } },
				n = 90,
				size = 0.34,
				life = 1.9,
				speed = 2.5,
				rise = 1,
				drag = 1,
				spin = 40,
				light = 0.25,
			},
		},
	},
	stone = {
		tint = { 150, 146, 138 },
		down = 2.2,
		out = 0.3,
		order = "down",
		layers = {
			{
				picture = "chip_2x2",
				grid = 2,
				colours = { { 176, 168, 152 }, { 120, 114, 104 } },
				n = 170,
				size = 0.7,
				life = 1,
				speed = 5,
				rise = -34,
				drag = 0.4,
				spin = 220,
			},
			{
				picture = "smoke_puff_4x4",
				grid = 4,
				film = true,
				colours = { { 172, 162, 144 } },
				n = 34,
				size = 3.4,
				life = 1.5,
				speed = 3,
				rise = -0.5,
				drag = 2,
				spin = 5,
				clear = 0.6,
			},
		},
	},
	slag = {
		tint = { 66, 62, 60 },
		down = 1.3,
		out = 0.2,
		order = "in",
		layers = {
			{
				picture = "chip_2x2",
				grid = 2,
				colours = { { 84, 78, 74 }, { 58, 54, 52 } },
				n = 150,
				size = 0.7,
				life = 1,
				speed = 5,
				rise = -34,
				drag = 0.4,
				spin = 220,
			},
			{
				picture = "ember",
				colours = { { 222, 112, 50 } },
				n = 44,
				size = 0.36,
				life = 1.5,
				speed = 4,
				rise = 3,
				drag = 0.8,
				spin = 60,
				light = 0.7,
			},
			{
				picture = "smoke_puff_4x4",
				grid = 4,
				film = true,
				colours = { { 92, 86, 82 } },
				n = 20,
				size = 3,
				life = 1.6,
				speed = 2,
				rise = 1,
				drag = 1.5,
				spin = 5,
				clear = 0.66,
			},
		},
	},
	dust = {
		tint = { 150, 136, 114 },
		down = 0.6,
		out = 0.2,
		order = "in",
		layers = {
			{
				picture = "dust_scale",
				colours = { { 172, 158, 134 }, { 122, 104, 82 } },
				n = 170,
				size = 0.4,
				life = 1.7,
				speed = 3,
				rise = -0.4,
				drag = 1,
				spin = 110,
			},
		},
	},
} :: { [string]: Style }

function BossEnd.row(kind: string): Row
	return BossEnd.ROWS[kind] or OTHER
end

function BossEnd.style(kind: string): Style
	return BossEnd.STYLES[BossEnd.row(kind).style]
end

-- seconds after its death at which it begins to break up. held: a finisher has laid it down
function BossEnd.begins(kind: string, held: boolean): number
	return if held then math.min(HELD, BossEnd.row(kind).begins) else BossEnd.row(kind).begins
end

-- how long the server keeps the body
function BossEnd.remains(kind: string): number
	return LATE + BossEnd.row(kind).begins + BossEnd.BREAKS + AFTER
end

-- how far a piece is gone, x seconds after the breaking up began. share: its place in the order, 0 goes first. The last
-- one is gone when the time is over
local ONE = 0.6
function BossEnd.gone(share: number, x: number): number
	local from = math.clamp(share, 0, 1) * (BossEnd.BREAKS - ONE)
	local e = math.clamp((x - from) / ONE, 0, 1)
	return e * e * (3 - 2 * e)
end

return BossEnd
