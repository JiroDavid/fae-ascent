--!strict
-- Angles in degrees. Right arm out = +z, left arm out = -z, arm or leg forward = +x, knee bend = -x.
local function k(t: number, pose: { [string]: { number } })
	return { t = t, pose = pose }
end

local guard = {
	Waist = { 0, -10, 0 },
	Neck = { 0, 8, 0 },
	RightShoulder = { 25, 0, 15 },
	RightElbow = { 45, 0, 0 },
	LeftShoulder = { 10, 0, -20 },
	LeftElbow = { 30, 0, 0 },
	RightHip = { -8, 0, 5 },
	RightKnee = { -15, 0, 0 },
	LeftHip = { 18, 0, -5 },
	LeftKnee = { -25, 0, 0 },
}

local Moves = {}

Moves.Slash1 = {
	duration = 0.55,
	hit = 0.22,
	damage = 12,
	range = 9,
	cooldown = 0.35,
	fx = "arc",
	tilt = 35,
	keys = {
		k(0, guard),
		k(0.13, {
			Waist = { 0, -45, 0 },
			RightShoulder = { 140, 0, 50 },
			RightElbow = { 60, 0, 0 },
			LeftShoulder = { 40, 0, -35 },
			LeftHip = { 30, 0, -8 },
			LeftKnee = { -40, 0, 0 },
			RightHip = { -20, 0, 8 },
		}),
		k(0.23, {
			Waist = { -12, 50, 0 },
			RightShoulder = { 55, -60, -10 },
			RightElbow = { 10, 0, 0 },
			LeftShoulder = { -30, 0, -40 },
			LeftHip = { 45, 0, -8 },
			LeftKnee = { -55, 0, 0 },
			RightHip = { -30, 0, 8 },
			RightKnee = { -10, 0, 0 },
		}),
		k(0.36, {
			Waist = { -12, 58, 0 },
			RightShoulder = { 40, -70, -15 },
			RightElbow = { 15, 0, 0 },
			LeftShoulder = { -35, 0, -40 },
			LeftHip = { 45, 0, -8 },
			LeftKnee = { -55, 0, 0 },
			RightHip = { -30, 0, 8 },
		}),
		k(0.55, guard),
	},
}

Moves.Slash2 = {
	duration = 0.55,
	hit = 0.2,
	damage = 14,
	range = 9,
	cooldown = 0.35,
	fx = "arc",
	tilt = -30,
	keys = {
		k(0, guard),
		k(0.1, {
			Waist = { 0, 55, 0 },
			RightShoulder = { 80, -75, 0 },
			RightElbow = { 85, 0, 0 },
			LeftShoulder = { -20, 0, -45 },
		}),
		k(0.21, {
			Waist = { 0, -55, 0 },
			RightShoulder = { 90, 0, 85 },
			RightElbow = { 0, 0, 0 },
			LeftShoulder = { 45, 0, -30 },
			RightHip = { 35, 0, 10 },
			RightKnee = { -45, 0, 0 },
			LeftHip = { -25, 0, -8 },
		}),
		k(0.36, {
			Waist = { 0, -65, 0 },
			RightShoulder = { 100, 10, 95 },
			RightElbow = { 10, 0, 0 },
			LeftShoulder = { 45, 0, -30 },
			RightHip = { 35, 0, 10 },
			RightKnee = { -45, 0, 0 },
		}),
		k(0.55, guard),
	},
}

Moves.Slash3 = {
	duration = 0.85,
	hit = 0.38,
	damage = 24,
	range = 11,
	cooldown = 0.7,
	fx = "slam",
	tilt = 90,
	keys = {
		k(0, guard),
		k(0.26, {
			Waist = { 25, 0, 0 },
			Neck = { -15, 0, 0 },
			RightShoulder = { 185, 0, 10 },
			RightElbow = { 50, 0, 0 },
			LeftShoulder = { 175, 0, -10 },
			LeftElbow = { 70, 0, 0 },
			LeftHip = { 40, 0, -8 },
			LeftKnee = { -70, 0, 0 },
			RightHip = { 5, 0, 8 },
			RightKnee = { -50, 0, 0 },
		}),
		k(0.38, {
			Waist = { -45, 0, 0 },
			Neck = { 30, 0, 0 },
			RightShoulder = { 45, 0, 5 },
			RightElbow = { 0, 0, 0 },
			LeftShoulder = { -40, 0, -35 },
			LeftHip = { 75, 0, -8 },
			LeftKnee = { -85, 0, 0 },
			RightHip = { -30, 0, 8 },
			RightKnee = { -35, 0, 0 },
		}),
		k(0.62, {
			Waist = { -48, 0, 0 },
			Neck = { 30, 0, 0 },
			RightShoulder = { 38, 0, 5 },
			RightElbow = { 5, 0, 0 },
			LeftShoulder = { -45, 0, -38 },
			LeftHip = { 75, 0, -8 },
			LeftKnee = { -85, 0, 0 },
			RightHip = { -30, 0, 8 },
			RightKnee = { -35, 0, 0 },
		}),
		k(0.85, guard),
	},
}

Moves.Crescent = {
	duration = 0.8,
	hit = 0.34,
	damage = 30,
	range = 40,
	cooldown = 3,
	fx = "wave",
	tilt = 20,
	keys = {
		k(0, guard),
		k(0.25, {
			Waist = { 0, -70, 0 },
			Neck = { 0, 55, 0 },
			RightShoulder = { -40, 0, 55 },
			RightElbow = { 30, 0, 0 },
			LeftShoulder = { 80, 0, -15 },
			LeftHip = { 45, 0, -10 },
			LeftKnee = { -60, 0, 0 },
			RightHip = { -30, 0, 10 },
			RightKnee = { -30, 0, 0 },
		}),
		k(0.35, {
			Waist = { -10, 60, 0 },
			Neck = { 0, -45, 0 },
			RightShoulder = { 110, -50, 10 },
			RightElbow = { 0, 0, 0 },
			LeftShoulder = { -45, 0, -50 },
			LeftHip = { 55, 0, -10 },
			LeftKnee = { -65, 0, 0 },
			RightHip = { -35, 0, 10 },
		}),
		k(0.58, {
			Waist = { -10, 70, 0 },
			Neck = { 0, -55, 0 },
			RightShoulder = { 120, -60, 15 },
			LeftShoulder = { -45, 0, -50 },
			LeftHip = { 55, 0, -10 },
			LeftKnee = { -65, 0, 0 },
			RightHip = { -35, 0, 10 },
		}),
		k(0.8, guard),
	},
}

Moves.VoidStep = {
	duration = 0.6,
	hit = 0.2,
	damage = 26,
	range = 14,
	cooldown = 4,
	fx = "dash",
	tilt = 0,
	dash = 26,
	keys = {
		k(0, guard),
		k(0.08, {
			Waist = { -30, -40, 0 },
			Neck = { 25, 30, 0 },
			RightShoulder = { -30, 0, 30 },
			LeftShoulder = { 60, 0, -20 },
			LeftHip = { 60, 0, -5 },
			LeftKnee = { -80, 0, 0 },
			RightHip = { -40, 0, 5 },
			RightKnee = { -30, 0, 0 },
		}),
		k(0.22, {
			Waist = { -35, 45, 0 },
			Neck = { 30, -35, 0 },
			RightShoulder = { 85, 0, 90 },
			RightElbow = { 0, 0, 0 },
			LeftShoulder = { -55, 0, -35 },
			LeftHip = { 65, 0, -5 },
			LeftKnee = { -75, 0, 0 },
			RightHip = { -50, 0, 5 },
			RightKnee = { -15, 0, 0 },
		}),
		k(0.45, {
			Waist = { -30, 55, 0 },
			Neck = { 25, -45, 0 },
			RightShoulder = { 70, 0, 100 },
			LeftShoulder = { -55, 0, -35 },
			LeftHip = { 65, 0, -5 },
			LeftKnee = { -75, 0, 0 },
			RightHip = { -50, 0, 5 },
		}),
		k(0.6, guard),
	},
}

Moves.Starfall = {
	duration = 1.35,
	hit = 0.78,
	damage = 55,
	range = 18,
	cooldown = 8,
	fx = "nova",
	tilt = 90,
	leap = 62,
	keys = {
		k(0, guard),
		k(0.14, {
			Waist = { -25, 0, 0 },
			RightShoulder = { -40, 0, 25 },
			LeftShoulder = { -40, 0, -25 },
			LeftHip = { 70, 0, -8 },
			LeftKnee = { -110, 0, 0 },
			RightHip = { 70, 0, 8 },
			RightKnee = { -110, 0, 0 },
		}),
		k(0.45, {
			Waist = { 30, 0, 0 },
			Neck = { -20, 0, 0 },
			RightShoulder = { 195, 0, 10 },
			RightElbow = { 55, 0, 0 },
			LeftShoulder = { 180, 0, -10 },
			LeftElbow = { 75, 0, 0 },
			LeftHip = { 80, 0, -10 },
			LeftKnee = { -100, 0, 0 },
			RightHip = { -10, 0, 10 },
			RightKnee = { -80, 0, 0 },
		}),
		k(0.68, {
			Waist = { 35, 0, 0 },
			Neck = { -20, 0, 0 },
			RightShoulder = { 205, 0, 10 },
			RightElbow = { 60, 0, 0 },
			LeftShoulder = { 190, 0, -10 },
			LeftElbow = { 80, 0, 0 },
			LeftHip = { 80, 0, -10 },
			LeftKnee = { -105, 0, 0 },
			RightHip = { -10, 0, 10 },
			RightKnee = { -85, 0, 0 },
		}),
		k(0.8, {
			Waist = { -50, 0, 0 },
			Neck = { 35, 0, 0 },
			RightShoulder = { 40, 0, 0 },
			RightElbow = { 0, 0, 0 },
			LeftShoulder = { -30, 0, -55 },
			LeftHip = { 95, 0, -15 },
			LeftKnee = { -110, 0, 0 },
			RightHip = { -20, 0, 15 },
			RightKnee = { -80, 0, 0 },
		}),
		k(1.1, {
			Waist = { -50, 0, 0 },
			Neck = { 35, 0, 0 },
			RightShoulder = { 40, 0, 0 },
			LeftShoulder = { -30, 0, -55 },
			LeftHip = { 95, 0, -15 },
			LeftKnee = { -110, 0, 0 },
			RightHip = { -20, 0, 15 },
			RightKnee = { -80, 0, 0 },
		}),
		k(1.35, guard),
	},
}

Moves.Slash1.root =
	{ { 0, 0, 0, 0 }, { 0.13, -35, 4, -0.15 }, { 0.23, 25, -10, -0.55 }, { 0.36, 30, -10, -0.55 }, { 0.55, 0, 0, 0 } }
Moves.Slash2.root =
	{ { 0, 0, 0, 0 }, { 0.1, 40, 0, -0.3 }, { 0.21, -35, -8, -0.5 }, { 0.36, -45, -8, -0.5 }, { 0.55, 0, 0, 0 } }
Moves.Slash3.root =
	{ { 0, 0, 0, 0 }, { 0.14, -50, 0, -0.6 }, { 0.26, 80, 6, 1.6 }, { 0.38, 360, -12, -0.9 }, { 0.85, 360, 0, 0 } }
Moves.Crescent.root =
	{ { 0, 0, 0, 0 }, { 0.25, -60, 5, -0.7 }, { 0.35, 45, -14, -0.8 }, { 0.58, 55, -12, -0.7 }, { 0.8, 0, 0, 0 } }
Moves.VoidStep.root =
	{ { 0, 0, 0, 0 }, { 0.08, -40, -25, -1 }, { 0.22, 30, -35, -1.1 }, { 0.45, 35, -28, -1 }, { 0.6, 0, 0, 0 } }
Moves.Starfall.root = {
	{ 0, 0, 0, 0 },
	{ 0.14, 0, -20, -1.1 },
	{ 0.45, 0, -200, 0 },
	{ 0.66, 0, -360, 0.3 },
	{ 0.8, 0, -382, -1.4 },
	{ 1.1, 0, -382, -1.4 },
	{ 1.35, 0, -360, 0 },
}
Moves.guard = guard

return Moves
