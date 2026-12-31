--!strict
-- every weapon built from simple pieces, for a place without the uploaded models. Other items: Data/ItemMeshes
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
	light_greatsword = {
		edge = { 0.7, 5.6 },
		pieces = {
			{ size = { 0.2, 0.8, 4.5 }, at = { 0, 0, -3 }, paint = "main" },
			{ size = { 0.2, 0.56, 0.56 }, at = { 0, 0, -5.25 }, turn = { 45, 0, 0 }, paint = "main" },
			{ size = { 0.36, 1.5, 0.28 }, at = { 0, 0, -0.65 }, paint = "trim" },
			rod(1.4, 0.28, 0, "grip"),
		},
	},
	katana = {
		edge = { 0.7, 4.3 },
		pieces = {
			{ size = { 0.12, 0.38, 3.8 }, at = { 0, 0, -2.5 }, paint = "main" },
			{ size = { 0.12, 0.27, 0.27 }, at = { 0, 0, -4.4 }, turn = { 45, 0, 0 }, paint = "main" },
			{ size = { 0.5, 0.6, 0.14 }, at = { 0, 0, -0.6 }, paint = "trim" },
			rod(1.3, 0.26, 0, "grip"),
		},
	},
	dual_blades = {
		both = true,
		edge = { 0.7, 4.3 },
		pieces = {
			{ size = { 0.14, 0.5, 3.4 }, at = { 0, 0, -2.4 }, paint = "main" },
			{ size = { 0.14, 0.35, 0.35 }, at = { 0, 0, -4.1 }, turn = { 45, 0, 0 }, paint = "main" },
			{ size = { 0.4, 0.9, 0.16 }, at = { 0, 0, -0.65 }, paint = "trim" },
			rod(1.3, 0.28, 0, "grip"),
		},
	},
	spear = {
		edge = { 3, 6 },
		pieces = {
			rod(6.8, 0.24, 1.2, "grip"),
			rod(0.5, 0.42, 4.6, "trim"),
			{ size = { 0.14, 0.7, 1.3 }, at = { 0, 0, -5.3 }, paint = "main" },
			{ size = { 0.14, 0.5, 0.5 }, at = { 0, 0, -5.9 }, turn = { 45, 0, 0 }, paint = "main" },
			rod(0.4, 0.36, -2.2, "trim"),
		},
	},
	umbrella = {
		edge = { 2, 5.2 },
		pieces = {
			rod(6, 0.22, 1.7, "trim"),
			rod(1.1, 0.3, 0, "grip"),
			{ size = { 2.8, 0.9, 0.9 }, at = { 0, 0, -3 }, turn = { 0, 90, 0 }, paint = "main", shape = "Cylinder" },
			{ size = { 1.3, 0.6, 0.6 }, at = { 0, 0, -4.9 }, turn = { 0, 90, 0 }, paint = "main", shape = "Cylinder" },
			rod(0.25, 1, 4.4, "trim"),
			{ size = { 0.3, 0.3, 0.3 }, at = { 0, 0, -5.7 }, paint = "trim", shape = "Ball" },
		},
	},
	fan = {
		lefty = true,
		edge = { 0.6, 3 },
		pieces = {
			{ size = { 0.12, 0.34, 2.4 }, at = { 0, 0, -1.6 }, paint = "trim" },
			{ size = { 0.06, 1, 1.5 }, at = { 0, 0.6, -2 }, turn = { 26, 0, 0 }, paint = "main" },
			{ size = { 0.06, 1, 1.5 }, at = { 0, -0.6, -2 }, turn = { -26, 0, 0 }, paint = "main" },
			{ size = { 0.06, 1.2, 1.2 }, at = { 0, 0, -2.6 }, paint = "main" },
			rod(0.6, 0.24, 0, "grip"),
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

return { PAINT = PAINT, weapons = weapons }
