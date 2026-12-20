--!strict
-- every weapon and item built from simple pieces, so no uploaded models are needed
-- weapon space: the hand is at 0, the tip points to -z, the blade is wide along y
-- size and at are studs, turn is degrees; paint is a key of PAINT or one of wood or any colour
export type Piece = {
	size: { number },
	at: { number },
	turn: { number }?,
	paint: string,
	shape: ("Ball" | "Cylinder")?,
	left: boolean?,
}
-- edge is where the swing trail starts and ends along the weapon
-- lefty is held by the neck in the left hand, so the right one can play it
export type Look = { pieces: { Piece }, edge: { number }?, both: boolean?, lefty: boolean? }

-- main, trim and grip change with what the weapon is made of
local PAINT: { [string]: { [string]: { number } } } = {
	wood = { main = { 176, 132, 84 }, trim = { 104, 70, 42 }, grip = { 70, 44, 36 } },
	any = {
		water = { 92, 190, 255 },
		string = { 236, 226, 200 },
		hole = { 40, 26, 22 },
		slime = { 110, 220, 130 },
		shine = { 235, 255, 240 },
		copper = { 196, 112, 62 },
		rock = { 96, 92, 100 },
		carrot = { 255, 140, 40 },
		leaf = { 84, 170, 72 },
		fish = { 120, 180, 220 },
		fin = { 74, 124, 176 },
		eye = { 24, 26, 34 },
		paper = { 244, 232, 204 },
		fold = { 206, 188, 150 },
		wax = { 200, 52, 48 },
		stone = { 78, 74, 96 },
		ember = { 190, 120, 255 },
	},
}

local function rod(length: number, width: number, along: number, paint: string): Piece
	return {
		size = { length, width, width },
		at = { 0, 0, -along },
		turn = { 0, 90, 0 },
		paint = paint,
		shape = "Cylinder",
	}
end

local weapons: { [string]: Look } = {
	blade = {
		edge = { 0.7, 4.3 },
		pieces = {
			{ size = { 0.14, 0.5, 3.4 }, at = { 0, 0, -2.4 }, paint = "main" },
			{ size = { 0.14, 0.35, 0.35 }, at = { 0, 0, -4.1 }, turn = { 45, 0, 0 }, paint = "main" },
			{ size = { 0.4, 0.9, 0.16 }, at = { 0, 0, -0.65 }, paint = "trim" },
			rod(1.3, 0.28, 0, "grip"),
		},
	},
	greatsword = {
		edge = { 0.7, 5.8 },
		pieces = {
			{ size = { 0.22, 0.95, 4.6 }, at = { 0, 0, -3.3 }, paint = "main" },
			{ size = { 0.3, 0.26, 4.2 }, at = { 0, 0, -3.1 }, paint = "trim" },
			{ size = { 0.22, 0.67, 0.67 }, at = { 0, 0, -5.6 }, turn = { 45, 0, 0 }, paint = "main" },
			{ size = { 0.42, 2.1, 0.36 }, at = { 0, 0, -0.85 }, paint = "trim" },
			rod(1.9, 0.3, -0.2, "grip"),
			{ size = { 0.46, 0.46, 0.46 }, at = { 0, 0, 1.25 }, turn = { 45, 0, 0 }, paint = "trim" },
		},
	},
	daggers = {
		both = true,
		edge = { 0.4, 2.2 },
		pieces = {
			{ size = { 0.12, 0.42, 1.5 }, at = { 0, 0, -1.2 }, paint = "main" },
			{ size = { 0.12, 0.3, 0.3 }, at = { 0, 0, -1.95 }, turn = { 45, 0, 0 }, paint = "main" },
			{ size = { 0.3, 0.8, 0.16 }, at = { 0, 0, -0.42 }, paint = "trim" },
			rod(0.85, 0.24, 0, "grip"),
			{ size = { 0.32, 0.32, 0.32 }, at = { 0, 0, 0.5 }, paint = "trim", shape = "Ball" },
		},
	},
	rapier = {
		edge = { 0.6, 4.9 },
		pieces = {
			rod(4.2, 0.13, 2.7, "main"),
			rod(1.2, 0.2, 1.1, "main"),
			{ size = { 0.85, 0.85, 0.4 }, at = { 0, 0, -0.5 }, paint = "trim", shape = "Ball" },
			{ size = { 0.14, 1.4, 0.14 }, at = { 0, 0, -0.4 }, paint = "trim" },
			rod(0.95, 0.22, 0, "grip"),
			{ size = { 0.34, 0.34, 0.34 }, at = { 0, 0, 0.6 }, paint = "trim", shape = "Ball" },
		},
	},
	claws = {
		both = true,
		edge = { 0.6, 2.1 },
		pieces = {
			{ size = { 1.15, 0.4, 0.5 }, at = { 0, 0.1, -0.4 }, paint = "trim" },
			{ size = { 1.2, 0.3, 0.9 }, at = { 0, 0.55, 0 }, paint = "grip" },
			{ size = { 0.12, 0.3, 1.6 }, at = { -0.4, 0.1, -1.3 }, turn = { 0, 5, 0 }, paint = "main" },
			{ size = { 0.12, 0.3, 1.8 }, at = { 0, 0.1, -1.4 }, paint = "main" },
			{ size = { 0.12, 0.3, 1.6 }, at = { 0.4, 0.1, -1.3 }, turn = { 0, -5, 0 }, paint = "main" },
		},
	},
	staff = {
		edge = { 2, 4.6 },
		pieces = {
			rod(6, 0.28, 0.9, "main"),
			rod(0.5, 0.42, 3.4, "trim"),
			rod(0.4, 0.42, -2, "trim"),
			rod(1.2, 0.34, 0, "grip"),
			{ size = { 0.9, 0.9, 0.9 }, at = { 0, 0, -4.4 }, paint = "water", shape = "Ball" },
			{ size = { 0.2, 0.24, 1.2 }, at = { 0, 0.55, -4.1 }, turn = { -22, 0, 0 }, paint = "trim" },
			{ size = { 0.2, 0.24, 1.2 }, at = { 0, -0.55, -4.1 }, turn = { 22, 0, 0 }, paint = "trim" },
		},
	},
	scythe = {
		edge = { 2, 4.6 },
		pieces = {
			rod(6.2, 0.26, 1.1, "trim"),
			rod(1.2, 0.34, 0, "grip"),
			{ size = { 0.4, 0.6, 0.7 }, at = { 0, 0, -4 }, paint = "trim" },
			{ size = { 0.14, 1.3, 0.85 }, at = { 0, -0.75, -4.1 }, turn = { -8, 0, 0 }, paint = "main" },
			{ size = { 0.14, 1.2, 0.66 }, at = { 0, -1.75, -3.83 }, turn = { -24, 0, 0 }, paint = "main" },
			{ size = { 0.14, 1.1, 0.42 }, at = { 0, -2.5, -3.35 }, turn = { -42, 0, 0 }, paint = "main" },
			{ size = { 0.14, 0.8, 0.2 }, at = { 0, -3.05, -2.78 }, turn = { -52, 0, 0 }, paint = "main" },
		},
	},
	lute = {
		lefty = true,
		edge = { 1.2, 4 },
		pieces = {
			{ size = { 0.8, 2, 2.4 }, at = { 0, 0, -2.9 }, paint = "main", shape = "Ball" },
			{ size = { 0.7, 1.4, 1.4 }, at = { 0, 0, -2 }, paint = "main", shape = "Ball" },
			{ size = { 0.1, 0.7, 0.7 }, at = { 0.4, 0, -2.6 }, paint = "hole", shape = "Cylinder" },
			{ size = { 0.12, 0.9, 0.2 }, at = { 0.4, 0, -3.5 }, paint = "trim" },
			{ size = { 0.26, 0.34, 2.6 }, at = { 0.1, 0, -0.2 }, paint = "grip" },
			{ size = { 0.24, 0.6, 0.8 }, at = { 0.1, 0, 1.35 }, turn = { 18, 0, 0 }, paint = "trim" },
			{ size = { 0.05, 0.05, 4.4 }, at = { 0.46, 0.1, -1.5 }, paint = "string" },
			{ size = { 0.05, 0.05, 4.4 }, at = { 0.46, -0.1, -1.5 }, paint = "string" },
		},
	},
	sword_shield = {
		edge = { 0.6, 3.6 },
		pieces = {
			{ size = { 0.16, 0.62, 2.7 }, at = { 0, 0, -2 }, paint = "main" },
			{ size = { 0.16, 0.44, 0.44 }, at = { 0, 0, -3.35 }, turn = { 45, 0, 0 }, paint = "main" },
			{ size = { 0.34, 1.3, 0.22 }, at = { 0, 0, -0.6 }, paint = "trim" },
			rod(1, 0.26, 0, "grip"),
			{ size = { 0.28, 2.7, 2.2 }, at = { -0.6, 0.5, 0 }, paint = "main", left = true },
			{ size = { 0.24, 1.56, 1.56 }, at = { -0.6, -0.85, 0 }, turn = { 45, 0, 0 }, paint = "main", left = true },
			{ size = { 0.36, 2.9, 0.3 }, at = { -0.62, 0.3, 0 }, paint = "trim", left = true },
			{ size = { 0.36, 0.3, 2.3 }, at = { -0.62, 0.7, 0 }, paint = "trim", left = true },
			{ size = { 0.6, 0.8, 0.8 }, at = { -0.72, 0.7, 0 }, paint = "trim", shape = "Ball", left = true },
		},
	},
	hammer = {
		edge = { 2.6, 4.6 },
		pieces = {
			rod(4.8, 0.32, 1.3, "grip"),
			{ size = { 1.25, 2.5, 1.35 }, at = { 0, 0, -3.8 }, paint = "main" },
			{ size = { 1.45, 0.4, 1.55 }, at = { 0, 1.1, -3.8 }, paint = "trim" },
			{ size = { 1.45, 0.4, 1.55 }, at = { 0, -1.1, -3.8 }, paint = "trim" },
			rod(0.5, 0.6, 4.6, "trim"),
			{ size = { 0.5, 0.5, 0.5 }, at = { 0, 0, 1.15 }, paint = "trim", shape = "Ball" },
		},
	},
}

local items: { [string]: Look } = {
	slime_gel = {
		pieces = {
			{ size = { 2, 1.6, 2.2 }, at = { 0, 0, 0 }, paint = "slime", shape = "Ball" },
			{ size = { 1.2, 1, 1.2 }, at = { 0, 0.4, -1.1 }, paint = "slime", shape = "Ball" },
			{ size = { 0.4, 0.4, 0.5 }, at = { 0.8, 0.5, 0.2 }, paint = "shine", shape = "Ball" },
		},
	},
	copper_ore = {
		pieces = {
			{ size = { 1.6, 1.8, 1.8 }, at = { 0, 0, 0 }, turn = { 25, 20, 15 }, paint = "rock" },
			{ size = { 1.2, 1.2, 1.2 }, at = { 0.2, -0.5, -1 }, turn = { 10, 40, 30 }, paint = "rock" },
			{ size = { 0.6, 0.7, 0.7 }, at = { 0.8, 0.4, 0 }, turn = { 45, 10, 0 }, paint = "copper" },
			{ size = { 0.5, 0.5, 0.5 }, at = { 0.7, -0.4, -0.9 }, turn = { 30, 0, 45 }, paint = "copper" },
			{ size = { 0.5, 0.4, 0.6 }, at = { 0.8, -0.5, 0.5 }, turn = { 10, 0, 20 }, paint = "copper" },
		},
	},
	carrot = {
		pieces = {
			rod(0.9, 0.9, 0.3, "carrot"),
			rod(0.8, 0.7, -0.5, "carrot"),
			rod(0.8, 0.45, -1.2, "carrot"),
			rod(0.7, 0.22, -1.9, "carrot"),
			{ size = { 0.2, 0.3, 1.2 }, at = { 0, 0, -1.3 }, paint = "leaf" },
			{ size = { 0.2, 0.3, 1.1 }, at = { 0, 0.35, -1.2 }, turn = { 35, 0, 0 }, paint = "leaf" },
			{ size = { 0.2, 0.3, 1.1 }, at = { 0, -0.35, -1.2 }, turn = { -35, 0, 0 }, paint = "leaf" },
		},
	},
	river_fish = {
		pieces = {
			{ size = { 0.7, 1.3, 2.6 }, at = { 0, 0, 0 }, paint = "fish", shape = "Ball" },
			{ size = { 0.16, 0.8, 0.8 }, at = { 0, 0, 1.5 }, turn = { 45, 0, 0 }, paint = "fin" },
			{ size = { 0.14, 0.6, 0.6 }, at = { 0, 0.55, 0.1 }, turn = { 45, 0, 0 }, paint = "fin" },
			{ size = { 0.2, 0.24, 0.24 }, at = { 0.26, 0.15, -0.85 }, paint = "eye", shape = "Ball" },
		},
	},
	pip_letter = {
		pieces = {
			{ size = { 0.1, 1.8, 2.6 }, at = { 0, 0, 0 }, paint = "paper" },
			{ size = { 0.12, 0.08, 1.6 }, at = { 0.02, 0.42, -0.62 }, turn = { -35, 0, 0 }, paint = "fold" },
			{ size = { 0.12, 0.08, 1.6 }, at = { 0.02, 0.42, 0.62 }, turn = { 35, 0, 0 }, paint = "fold" },
			{ size = { 0.2, 0.55, 0.55 }, at = { 0.05, 0, 0 }, paint = "wax", shape = "Cylinder" },
		},
	},
	gate_shard = {
		pieces = {
			{ size = { 0.7, 1, 2.2 }, at = { 0, 0, 0 }, turn = { 8, 0, 20 }, paint = "stone" },
			{ size = { 0.6, 0.7, 0.7 }, at = { 0, 0.1, -1.1 }, turn = { 45, 0, 20 }, paint = "stone" },
			{ size = { 0.5, 0.6, 1.2 }, at = { 0, -0.5, 0.5 }, turn = { -15, 0, 10 }, paint = "stone" },
			{ size = { 0.76, 0.12, 1.6 }, at = { 0, 0, -0.1 }, turn = { 20, 0, 20 }, paint = "ember" },
		},
	},
}

return { PAINT = PAINT, weapons = weapons, items = items }
