--!strict
local Timing = require("./Moves")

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

-- wrist means the keys pose the wrist themselves, otherwise it whips through on its own
Moves.EmberCleave = {
	duration = Timing.emberCleave.duration,
	hit = Timing.emberCleave.hit,
	fire = true,
	wrist = true,
	tilt = 0,
	keys = {
		k(0, guard),
		k(0.21, {
			Waist = { -5, -60, 0 },
			Neck = { 0, 45, 0 },
			RightShoulder = { 15, 0, 82 },
			RightElbow = { 12, 0, 0 },
			LeftShoulder = { 85, -55, 0 },
			LeftElbow = { 30, 0, 0 },
			LeftHip = { 30, 0, -10 },
			LeftKnee = { -40, 0, 0 },
			RightHip = { -20, 0, 14 },
			RightKnee = { -25, 0, 0 },
		}),
		k(0.35, {
			Waist = { -14, 42, 0 },
			Neck = { 8, -30, 0 },
			RightShoulder = { 25, 0, 86 },
			LeftShoulder = { 45, -20, -30 },
			LeftElbow = { 20, 0, 0 },
			LeftHip = { 55, 0, -12 },
			LeftKnee = { -65, 0, 0 },
			RightHip = { -38, 0, 12 },
			RightKnee = { -15, 0, 0 },
		}),
		k(0.62, {
			Waist = { -14, 64, 0 },
			Neck = { 8, -50, 0 },
			RightShoulder = { 30, 10, 92 },
			RightElbow = { 10, 0, 0 },
			LeftShoulder = { -25, 0, -50 },
			LeftHip = { 55, 0, -12 },
			LeftKnee = { -65, 0, 0 },
			RightHip = { -38, 0, 12 },
			RightKnee = { -15, 0, 0 },
		}),
		k(1, guard),
	},
}

Moves.Flarebrand = {
	duration = Timing.flarebrand.duration,
	hit = Timing.flarebrand.hit,
	fire = true,
	wrist = true,
	lunge = 46,
	tilt = 0,
	keys = {
		k(0, guard),
		k(0.18, {
			Waist = { -4, -48, 0 },
			Neck = { 0, 42, 0 },
			RightShoulder = { -38, 0, 18 },
			RightElbow = { 96, 0, 0 },
			RightWrist = { -58, 0, 0 },
			LeftShoulder = { 82, 25, 0 },
			LeftElbow = { 10, 0, 0 },
			LeftHip = { 20, 0, -8 },
			LeftKnee = { -45, 0, 0 },
			RightHip = { -15, 0, 12 },
			RightKnee = { -45, 0, 0 },
		}),
		k(0.31, {
			Waist = { -16, 38, 0 },
			Neck = { 12, -32, 0 },
			RightShoulder = { 104, -38, 0 },
			RightElbow = { 0, 0, 0 },
			RightWrist = { -88, 0, 0 },
			LeftShoulder = { -45, 0, -35 },
			LeftHip = { 72, 0, -8 },
			LeftKnee = { -72, 0, 0 },
			RightHip = { -48, 0, 8 },
			RightKnee = { -8, 0, 0 },
		}),
		k(0.58, {
			Waist = { -16, 42, 0 },
			Neck = { 12, -36, 0 },
			RightShoulder = { 102, -42, 0 },
			RightElbow = { 4, 0, 0 },
			RightWrist = { -88, 0, 0 },
			LeftShoulder = { -50, 0, -38 },
			LeftHip = { 72, 0, -8 },
			LeftKnee = { -72, 0, 0 },
			RightHip = { -48, 0, 8 },
			RightKnee = { -8, 0, 0 },
		}),
		k(0.95, guard),
	},
}

Moves.Cinderfall = {
	duration = Timing.cinderfall.duration,
	hit = Timing.cinderfall.hit,
	fire = true,
	wrist = true,
	leap = 70,
	tilt = 0,
	keys = {
		k(0, guard),
		k(0.12, {
			Waist = { -25, 0, 0 },
			RightShoulder = { -30, 0, 25 },
			LeftShoulder = { -30, 0, -25 },
			LeftHip = { 60, 0, -8 },
			LeftKnee = { -95, 0, 0 },
			RightHip = { 60, 0, 8 },
			RightKnee = { -95, 0, 0 },
		}),
		k(0.4, {
			Waist = { 28, 0, 0 },
			Neck = { -18, 0, 0 },
			RightShoulder = { 190, 0, 8 },
			RightElbow = { 40, 0, 0 },
			LeftShoulder = { 185, 0, -8 },
			LeftElbow = { 50, 0, 0 },
			LeftHip = { 70, 0, -10 },
			LeftKnee = { -100, 0, 0 },
			RightHip = { -15, 0, 10 },
			RightKnee = { -75, 0, 0 },
		}),
		k(0.64, {
			Waist = { 34, 0, 0 },
			Neck = { -20, 0, 0 },
			RightShoulder = { 202, 0, 8 },
			RightElbow = { 52, 0, 0 },
			LeftShoulder = { 196, 0, -8 },
			LeftElbow = { 60, 0, 0 },
			LeftHip = { 78, 0, -10 },
			LeftKnee = { -105, 0, 0 },
			RightHip = { -15, 0, 10 },
			RightKnee = { -85, 0, 0 },
		}),
		k(0.76, {
			Waist = { -48, 0, 0 },
			Neck = { 34, 0, 0 },
			RightShoulder = { 62, -8, 0 },
			RightWrist = { -42, 0, 0 },
			LeftShoulder = { 60, 8, 0 },
			LeftElbow = { 10, 0, 0 },
			LeftHip = { 92, 0, -15 },
			LeftKnee = { -105, 0, 0 },
			RightHip = { -20, 0, 15 },
			RightKnee = { -78, 0, 0 },
		}),
		k(1.15, {
			Waist = { -50, 0, 0 },
			Neck = { 34, 0, 0 },
			RightShoulder = { 58, -8, 0 },
			RightWrist = { -42, 0, 0 },
			LeftShoulder = { 56, 8, 0 },
			LeftElbow = { 12, 0, 0 },
			LeftHip = { 92, 0, -15 },
			LeftKnee = { -105, 0, 0 },
			RightHip = { -20, 0, 15 },
			RightKnee = { -78, 0, 0 },
		}),
		k(1.5, guard),
	},
}

Moves.EmberCleave.root =
	{ { 0, 0, 0, 0 }, { 0.21, -45, 3, -0.4 }, { 0.35, 48, -8, -0.7 }, { 0.62, 62, -8, -0.7 }, { 1, 0, 0, 0 } }
Moves.Flarebrand.root =
	{ { 0, 0, 0, 0 }, { 0.18, -12, 4, -0.5 }, { 0.31, 0, -12, -0.8 }, { 0.58, 0, -12, -0.8 }, { 0.95, 0, 0, 0 } }
Moves.Cinderfall.root = {
	{ 0, 0, 0, 0 },
	{ 0.12, 0, -14, -1.1 },
	{ 0.4, 0, 14, 0.2 },
	{ 0.64, 0, 20, 0.2 },
	{ 0.76, 0, -14, -1.4 },
	{ 1.15, 0, -14, -1.4 },
	{ 1.5, 0, 0, 0 },
}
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
