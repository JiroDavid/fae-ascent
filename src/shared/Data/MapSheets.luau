--!strict
-- the sheets of the big map: what each shows, the colours of the land on paper and on the minimap, and the uploaded
-- pictures. tools/mapsheet.sh paints the pictures out of the same colours into art/out/maps
local MapSheets = {}

-- middle and half the width of each sheet, in studs. The names are the ones WorldMap and the areas use
export type View = { id: string, tab: string, name: string, x: number, z: number, span: number }
MapSheets.views = {
	{ id = "aster", tab = "Aster", name = "City of Aster", x = -200, z = 0, span = 1640 },
	{ id = "elderwood", tab = "Elderwood", name = "Elderwood", x = -5580, z = 0, span = 1500 },
	{ id = "forge", tab = "Forge", name = "The Forge", x = 2280, z = -4560, span = 1880 },
	{ id = "moonmere", tab = "Moonmere", name = "Moonmere", x = 2300, z = 4350, span = 1800 },
} :: { View }

-- image ids, 0 while a picture is not uploaded: the land is drawn out of frames then.
-- sheet is <id>.png on the big map, ground is <id>_ground.png under the minimap. After painting again upload again
MapSheets.pictures = {
	aster = { sheet = 136879570522934, ground = 86457826556678 },
	elderwood = { sheet = 112607122140131, ground = 127583184329524 },
	forge = { sheet = 110916547341509, ground = 83347750047497 },
	moonmere = { sheet = 86190294974383, ground = 90826993496281 },
} :: { [string]: { sheet: number, ground: number } }

export type Tone = { number }
export type Tones = { [string]: Tone }
MapSheets.PAPER = { 205, 211, 202 }
MapSheets.WAVE = { 186, 197, 192 }
MapSheets.INK = { 74, 58, 46 }
-- quiet versions of the colours each island has in the world, on the same paper
MapSheets.paper = {
	aster = {
		grass = { 190, 188, 142 },
		moss = { 180, 184, 134 },
		sand = { 226, 212, 178 },
		rock = { 184, 172, 150 },
		path = { 240, 233, 214 },
		lava = { 214, 124, 74 },
		water = { 205, 211, 202 },
		roof = { 166, 92, 66 },
		tree = { 126, 142, 96 },
	},
	elderwood = {
		grass = { 172, 172, 124 },
		moss = { 158, 172, 118 },
		sand = { 224, 212, 178 },
		rock = { 170, 160, 140 },
		path = { 226, 212, 180 },
		lava = { 214, 124, 74 },
		water = { 205, 211, 202 },
		roof = { 118, 88, 98 },
		tree = { 88, 120, 80 },
	},
	forge = {
		grass = { 172, 152, 134 },
		moss = { 166, 160, 126 },
		sand = { 206, 188, 162 },
		rock = { 136, 124, 120 },
		path = { 222, 206, 186 },
		lava = { 214, 124, 74 },
		water = { 205, 211, 202 },
		roof = { 184, 92, 52 },
		tree = { 134, 132, 92 },
	},
	moonmere = {
		grass = { 172, 186, 162 },
		moss = { 160, 180, 154 },
		sand = { 222, 214, 194 },
		rock = { 170, 168, 174 },
		path = { 234, 230, 224 },
		lava = { 214, 124, 74 },
		water = { 205, 211, 202 },
		roof = { 92, 106, 146 },
		tree = { 118, 154, 128 },
		blossom = { 206, 158, 178 },
	},
} :: { [string]: Tones }

MapSheets.SEA = { 72, 148, 196 }
-- the minimap, by the name of the island
MapSheets.ground = {
	["City of Aster"] = {
		grass = { 112, 160, 76 },
		moss = { 96, 148, 72 },
		sand = { 206, 188, 146 },
		rock = { 150, 142, 126 },
		path = { 204, 192, 164 },
		water = { 84, 160, 204 },
		lava = { 232, 112, 44 },
		roof = { 172, 72, 60 },
		great = { 172, 72, 60 },
		leaf = { 58, 104, 48 },
	},
	Elderwood = {
		-- the bare earth between the mosses
		grass = { 142, 134, 82 },
		moss = { 110, 144, 78 },
		sand = { 208, 192, 150 },
		rock = { 128, 126, 110 },
		path = { 214, 194, 152 },
		water = { 84, 160, 204 },
		lava = { 232, 112, 44 },
		roof = { 124, 80, 128 },
		great = { 92, 58, 112 },
		leaf = { 48, 98, 50 },
	},
	["The Forge"] = {
		grass = { 122, 106, 98 },
		moss = { 116, 122, 84 },
		sand = { 178, 156, 130 },
		rock = { 92, 82, 88 },
		path = { 190, 170, 148 },
		water = { 84, 160, 204 },
		lava = { 240, 124, 44 },
		roof = { 196, 92, 48 },
		great = { 146, 56, 40 },
		leaf = { 74, 96, 56 },
	},
	Moonmere = {
		grass = { 118, 158, 114 },
		moss = { 100, 146, 110 },
		sand = { 212, 202, 176 },
		rock = { 134, 132, 144 },
		path = { 208, 202, 192 },
		water = { 84, 160, 204 },
		lava = { 232, 112, 44 },
		roof = { 76, 88, 142 },
		great = { 54, 60, 112 },
		leaf = { 60, 112, 72 },
	},
} :: { [string]: Tones }

return MapSheets
