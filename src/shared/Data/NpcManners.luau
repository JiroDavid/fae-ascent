--!strict
-- how each NPC stands, fidgets, greets and works: poses in degrees per joint, added together by NpcMotion.client.
-- Axes: arm or leg forward = +x, right arm out = +z, left arm out = -z, elbow bend = +x, knee bend = -x,
-- right shoulder +y turns a bent forearm in across the body (left -y), neck +x looks up, +y turns to the NPC's left.
-- RootP is a root offset in studs. Townsfolk jobs are loops; gestures play once over a weight envelope.

export type Pose = { [string]: { number } }
export type Key = { t: number, pose: Pose }
export type Clip = { length: number, keys: { Key }, loop: boolean? }
export type Manner = {
	stance: string,
	gestures: { string },
	greet: string,
	job: string?,
	hunch: number?,
	wide: number?,
	sway: number?,
	pace: number?,
}

local M = {}

-- joint short names to rig joint names
M.JOINTS = {
	R = "Root",
	W = "Waist",
	N = "Neck",
	RS = "RightShoulder",
	LS = "LeftShoulder",
	RE = "RightElbow",
	LE = "LeftElbow",
	RW = "RightWrist",
	LW = "LeftWrist",
	RH = "RightHip",
	LH = "LeftHip",
	RK = "RightKnee",
	LK = "LeftKnee",
	RA = "RightAnkle",
	LA = "LeftAnkle",
}

local function k(t: number, pose: Pose): Key
	return { t = t, pose = pose }
end

M.stances = {
	relaxed = { RS = { 4, 0, 6 }, LS = { 4, 0, -6 }, RE = { 16, 0, 0 }, LE = { 16, 0, 0 } },
	hips = { RS = { -108, 30, 59 }, RE = { 111, 0, 0 }, LS = { -108, -30, -59 }, LE = { 111, 0, 0 } },
	hipL = { RS = { 4, 0, 6 }, RE = { 18, 0, 0 }, LS = { -108, -30, -59 }, LE = { 111, 0, 0 } },
	hipR = { LS = { 4, 0, -6 }, LE = { 18, 0, 0 }, RS = { -108, 30, 59 }, RE = { 111, 0, 0 } },
	crossed = { RS = { 80, 50, -72 }, RE = { 51, 0, 0 }, LS = { 74, -50, 72 }, LE = { 56, 0, 0 } },
	behind = { RS = { -52, 57, -23 }, RE = { 60, 0, 0 }, LS = { -52, -57, 23 }, LE = { 60, 0, 0 } },
	folded = { RS = { 14, 36, -40 }, RE = { 62, 0, 0 }, LS = { 14, -36, 40 }, LE = { 62, 0, 0 } },
	-- left hand carries a light item in front (book, scroll, teapot, lantern), right hangs
	holdL = { LS = { 16, -52, 0 }, LE = { 66, 0, 0 }, RS = { 4, 0, 6 }, RE = { 18, 0, 0 } },
	-- right hand grounds a long weapon (spear, staff, axe) upright beside the body
	poleR = { RS = { -10, -1, 9 }, RE = { 79, 0, 0 }, RW = { -66, 0, 0 }, LS = { 4, 0, -6 }, LE = { 16, 0, 0 } },
	-- a one-handed blade held low at the side
	bladeR = { RS = { -1, -10, 1 }, RE = { 41, 0, 0 }, RW = { -30, 0, 0 }, LS = { 4, 0, -6 }, LE = { 16, 0, 0 } },
	-- shield forearm across the front, blade low
	shield = { LS = { -10, -54, -14 }, LE = { 82, 0, 0 }, RS = { -1, -10, 1 }, RE = { 41, 0, 0 }, RW = { -30, 0, 0 } },
	-- rod held out over the water
	rod = { RS = { 20, 47, 26 }, RE = { 38, 0, 0 }, LS = { 4, 0, -6 }, LE = { 24, 0, 0 } },
	-- hammer resting up against the shoulder
	shoulderHammer = { RS = { 2, 19, 8 }, RE = { 143, 0, 0 }, LS = { 4, 0, -8 }, LE = { 24, 0, 0 } },
}

local HIP_L = { { -108, -30, -59 }, { 111, 0, 0 } }
local BEHIND_L = { { -52, -57, 23 }, { 60, 0, 0 } }
local BEHIND_R = { { -52, 57, -23 }, { 60, 0, 0 } }

-- a stance plus a second layer on one arm (e.g. pole in the right hand and the left behind the back)
M.combos = {
	poleBehind = { "poleR", { LS = BEHIND_L[1], LE = BEHIND_L[2] } },
	poleHip = { "poleR", { LS = HIP_L[1], LE = HIP_L[2] } },
	poleHoldL = { "poleR", { LS = { 16, -52, 0 }, LE = { 66, 0, 0 } } },
	poleShield = { "poleR", { LS = { -10, -54, -14 }, LE = { 82, 0, 0 } } },
	bladeBehind = { "bladeR", { LS = BEHIND_L[1], LE = BEHIND_L[2] } },
	holdLBehind = { "holdL", { RS = BEHIND_R[1], RE = BEHIND_R[2] } },
	holdLPole = { "holdL", { RS = { -10, -1, 9 }, RE = { 79, 0, 0 }, RW = { -66, 0, 0 } } },
}

local function clip(length: number, keys: { Key }, loop: boolean?): Clip
	return { length = length, keys = keys, loop = loop }
end

-- gestures: additive on top of the stance; first and last key are the stance (empty pose)
M.gestures = {
	wave = clip(2.2, {
		k(0, {}),
		k(0.35, { RS = { 10, 0, 120 }, RE = { 0, 0, 70 }, N = { 4, 0, 0 } }),
		k(0.65, { RS = { 10, 0, 120 }, RE = { 0, 0, 105 }, N = { 4, 0, 0 } }),
		k(0.95, { RS = { 10, 0, 120 }, RE = { 0, 0, 65 }, N = { 4, 0, 0 } }),
		k(1.25, { RS = { 10, 0, 120 }, RE = { 0, 0, 105 }, N = { 4, 0, 0 } }),
		k(1.55, { RS = { 10, 0, 120 }, RE = { 0, 0, 75 }, N = { 4, 0, 0 } }),
		k(2.2, {}),
	}),
	waveL = clip(2.2, {
		k(0, {}),
		k(0.35, { LS = { 10, 0, -120 }, LE = { 0, 0, -70 }, N = { 4, 0, 0 } }),
		k(0.65, { LS = { 10, 0, -120 }, LE = { 0, 0, -105 }, N = { 4, 0, 0 } }),
		k(0.95, { LS = { 10, 0, -120 }, LE = { 0, 0, -65 }, N = { 4, 0, 0 } }),
		k(1.25, { LS = { 10, 0, -120 }, LE = { 0, 0, -105 }, N = { 4, 0, 0 } }),
		k(2.2, {}),
	}),
	nod = clip(1.2, {
		k(0, {}),
		k(0.25, { N = { -16, 0, 0 } }),
		k(0.5, { N = { 2, 0, 0 } }),
		k(0.75, { N = { -12, 0, 0 } }),
		k(1.2, {}),
	}),
	nodSlow = clip(2.0, {
		k(0, {}),
		k(0.6, { N = { -14, 0, 0 }, W = { -3, 0, 0 } }),
		k(1.2, { N = { -14, 0, 0 }, W = { -3, 0, 0 } }),
		k(2.0, {}),
	}),
	bow = clip(2.4, {
		k(0, {}),
		k(0.6, { W = { -26, 0, 0 }, N = { -10, 0, 0 }, RP = { 0, -0.05, 0 } }),
		k(1.3, { W = { -26, 0, 0 }, N = { -10, 0, 0 }, RP = { 0, -0.05, 0 } }),
		k(2.4, {}),
	}),
	lookAround = clip(4.0, {
		k(0, {}),
		k(0.8, { N = { 0, 48, 0 }, W = { 0, 12, 0 } }),
		k(1.7, { N = { 0, 48, 0 }, W = { 0, 12, 0 } }),
		k(2.5, { N = { 2, -44, 0 }, W = { 0, -10, 0 } }),
		k(3.3, { N = { 2, -44, 0 }, W = { 0, -10, 0 } }),
		k(4.0, {}),
	}),
	lookUp = clip(3.2, {
		k(0, {}),
		k(0.9, { N = { 28, 10, 0 }, W = { 6, 0, 0 } }),
		k(2.3, { N = { 30, -8, 0 }, W = { 6, 0, 0 } }),
		k(3.2, {}),
	}),
	headTilt = clip(1.8, { k(0, {}), k(0.4, { N = { 0, 0, 14 } }), k(1.2, { N = { 0, 0, 14 } }), k(1.8, {}) }),
	shrug = clip(1.6, {
		k(0, {}),
		k(0.35, {
			RS = { 0, 0, 18 },
			LS = { 0, 0, -18 },
			RE = { 50, 0, 0 },
			LE = { 50, 0, 0 },
			N = { 0, 0, 8 },
			W = { 0, 0, 0 },
		}),
		k(0.9, { RS = { 0, 0, 18 }, LS = { 0, 0, -18 }, RE = { 50, 0, 0 }, LE = { 50, 0, 0 }, N = { 0, 0, 8 } }),
		k(1.6, {}),
	}),
	stretch = clip(3.0, {
		k(0, {}),
		k(0.8, {
			RS = { 0, 0, 160 },
			LS = { 0, 0, -160 },
			RE = { 0, 0, 0 },
			LE = { 0, 0, 0 },
			W = { 8, 0, 0 },
			N = { 14, 0, 0 },
		}),
		k(1.6, { RS = { 0, 0, 165 }, LS = { 0, 0, -165 }, W = { 10, 0, 6 }, N = { 16, 0, 0 } }),
		k(3.0, {}),
	}),
	wipeBrow = clip(2.0, {
		k(0, {}),
		k(0.5, { RS = { 120, 60, 10 }, RE = { 70, 0, 0 }, N = { 6, 0, 0 } }),
		k(0.9, { RS = { 115, 40, 20 }, RE = { 70, 0, 0 }, N = { 6, -10, 0 } }),
		k(1.2, { RS = { 115, 40, 20 }, RE = { 70, 0, 0 }, N = { 6, -10, 0 } }),
		k(2.0, {}),
	}),
	scratchHead = clip(2.2, {
		k(0, {}),
		k(0.5, { RS = { 140, 30, 30 }, RE = { 110, 0, 0 }, N = { -6, 0, -6 } }),
		k(0.8, { RS = { 140, 30, 34 }, RE = { 118, 0, 0 }, N = { -6, 0, -6 } }),
		k(1.1, { RS = { 140, 30, 30 }, RE = { 110, 0, 0 }, N = { -6, 0, -6 } }),
		k(1.4, { RS = { 140, 30, 34 }, RE = { 118, 0, 0 }, N = { -6, 0, -6 } }),
		k(2.2, {}),
	}),
	scratchChin = clip(2.6, {
		k(0, {}),
		k(0.6, { RS = { 75, 60, 0 }, RE = { 120, 0, 0 }, N = { -6, 0, 4 } }),
		k(2.0, { RS = { 75, 60, 0 }, RE = { 125, 0, 0 }, N = { -6, 0, 6 } }),
		k(2.6, {}),
	}),
	shadeEyes = clip(3.2, {
		k(0, {}),
		k(0.6, { LS = { 120, -50, -20 }, LE = { 95, 0, 0 }, N = { 6, -12, 0 } }),
		k(2.4, { LS = { 120, -50, -20 }, LE = { 95, 0, 0 }, N = { 6, 18, 0 } }),
		k(3.2, {}),
	}),
	pointL = clip(2.4, {
		k(0, {}),
		k(0.4, { LS = { 82, 0, -18 }, LE = { 4, 0, 0 }, N = { 0, 14, 0 }, W = { 0, 8, 0 } }),
		k(1.7, { LS = { 84, 0, -20 }, LE = { 2, 0, 0 }, N = { 0, 16, 0 }, W = { 0, 8, 0 } }),
		k(2.4, {}),
	}),
	pointR = clip(2.4, {
		k(0, {}),
		k(0.4, { RS = { 82, 0, 18 }, RE = { 4, 0, 0 }, N = { 0, -14, 0 }, W = { 0, -8, 0 } }),
		k(1.7, { RS = { 84, 0, 20 }, RE = { 2, 0, 0 }, N = { 0, -16, 0 }, W = { 0, -8, 0 } }),
		k(2.4, {}),
	}),
	rollShoulders = clip(1.8, {
		k(0, {}),
		k(0.4, { RS = { -10, 0, 6 }, LS = { -10, 0, -6 }, N = { -8, 0, 10 }, W = { 0, 0, 3 } }),
		k(0.9, { RS = { 10, 0, 6 }, LS = { 10, 0, -6 }, N = { -8, 0, -10 }, W = { 0, 0, -3 } }),
		k(1.8, {}),
	}),
	salute = clip(2.0, {
		k(0, {}),
		k(0.35, { RS = { 60, 50, 0 }, RE = { 110, 0, 0 }, N = { 4, 0, 0 }, W = { 3, 0, 0 } }),
		k(1.3, { RS = { 60, 50, 0 }, RE = { 110, 0, 0 }, N = { 4, 0, 0 }, W = { 3, 0, 0 } }),
		k(2.0, {}),
	}),
	raiseTool = clip(1.8, {
		k(0, {}),
		k(0.4, { RS = { 150, 0, 12 }, RE = { 10, 0, 0 }, N = { 10, 0, 0 } }),
		k(1.1, { RS = { 155, 0, 12 }, RE = { 6, 0, 0 }, N = { 10, 0, 0 } }),
		k(1.8, {}),
	}),
	laugh = clip(1.8, {
		k(0, {}),
		k(0.25, { W = { 8, 0, 0 }, N = { 14, 0, 0 } }),
		k(0.45, { W = { 4, 0, 0 }, N = { 8, 0, 0 } }),
		k(0.65, { W = { 9, 0, 0 }, N = { 16, 0, 0 } }),
		k(0.85, { W = { 4, 0, 0 }, N = { 8, 0, 0 } }),
		k(1.8, {}),
	}),
	stamp = clip(1.6, {
		k(0, {}),
		k(0.35, { RH = { 40, 0, 0 }, RK = { -60, 0, 0 }, RA = { 10, 0, 0 }, W = { -4, 0, 0 } }),
		k(0.55, { RH = { 0, 0, 0 }, RK = { 0, 0, 0 }, W = { -6, 0, 0 }, N = { -6, 0, 0 } }),
		k(1.6, {}),
	}),
	turnPage = clip(1.6, {
		k(0, {}),
		k(0.4, { RS = { 40, 50, 0 }, RE = { 70, 0, 0 }, N = { -14, 0, 0 } }),
		k(0.8, { RS = { 40, 20, 10 }, RE = { 60, 0, 0 }, N = { -14, 0, 0 } }),
		k(1.6, {}),
	}),
	readDown = clip(3.4, {
		k(0, {}),
		k(0.6, { N = { -22, 0, 0 }, W = { -4, 0, 0 } }),
		k(2.8, { N = { -22, -6, 0 }, W = { -4, 0, 0 } }),
		k(3.4, {}),
	}),
	crouchLook = clip(3.4, {
		k(0, {}),
		k(0.8, {
			W = { -34, 0, 0 },
			N = { -14, 0, 0 },
			RH = { 30, 0, 0 },
			LH = { 30, 0, 0 },
			RK = { -60, 0, 0 },
			LK = { -60, 0, 0 },
			RA = { 30, 0, 0 },
			LA = { 30, 0, 0 },
			RP = { 0, -0.5, 0 },
		}),
		k(2.6, {
			W = { -34, 0, 0 },
			N = { -14, 10, 0 },
			RH = { 30, 0, 0 },
			LH = { 30, 0, 0 },
			RK = { -60, 0, 0 },
			LK = { -60, 0, 0 },
			RA = { 30, 0, 0 },
			LA = { 30, 0, 0 },
			RP = { 0, -0.5, 0 },
		}),
		k(3.4, {}),
	}),
	flipBlade = clip(1.4, {
		k(0, {}),
		k(0.35, { RE = { 60, 0, 0 }, RW = { 0, 180, 0 } }),
		k(0.7, { RE = { 60, 0, 0 }, RW = { 0, 360, 0 } }),
		k(1.4, {}),
	}),
	pour = clip(2.4, {
		k(0, {}),
		k(0.6, { LS = { 50, -10, 0 }, LE = { 30, 0, 0 }, LW = { 0, 0, -40 }, N = { -10, 0, 0 } }),
		k(1.6, { LS = { 50, -10, 0 }, LE = { 30, 0, 0 }, LW = { 0, 0, -50 }, N = { -10, 0, 0 } }),
		k(2.4, {}),
	}),
	tug = clip(1.4, {
		k(0, {}),
		k(0.25, { RS = { 30, 0, 0 }, RE = { 10, 0, 0 }, W = { 5, 0, 0 } }),
		k(0.6, { RS = { 40, 0, 0 }, RE = { 20, 0, 0 }, W = { 2, 0, 0 } }),
		k(1.4, {}),
	}),
	talk = clip(3.0, {
		k(0, {}),
		k(0.4, { RE = { 40, 0, 0 }, RS = { 16, 20, 0 }, N = { -4, 0, 4 } }),
		k(0.9, { RE = { 25, 0, 0 }, RS = { 10, 10, 6 }, N = { 2, 0, 0 } }),
		k(1.4, { LE = { 40, 0, 0 }, LS = { 16, -20, 0 }, N = { -6, 0, -4 } }),
		k(2.0, { RE = { 36, 0, 0 }, RS = { 16, 24, 0 }, N = { -2, 6, 0 } }),
		k(3.0, {}),
	}),
}

-- work loops for townsfolk (and a few named NPCs), played instead of a gesture while working
M.jobs = {
	hammer = clip(1.4, {
		k(0, { RS = { 120, 20, 10 }, RE = { 50, 0, 0 }, W = { 6, 0, 0 }, N = { -14, 0, 0 } }),
		k(0.55, { RS = { 150, 20, 10 }, RE = { 60, 0, 0 }, W = { 8, 0, 0 }, N = { -12, 0, 0 } }),
		k(0.8, { RS = { 40, 20, 6 }, RE = { 30, 0, 0 }, W = { -10, 0, 0 }, N = { -22, 0, 0 } }),
		k(1.0, { RS = { 46, 20, 6 }, RE = { 36, 0, 0 }, W = { -8, 0, 0 }, N = { -20, 0, 0 } }),
		k(1.4, { RS = { 120, 20, 10 }, RE = { 50, 0, 0 }, W = { 6, 0, 0 }, N = { -14, 0, 0 } }),
	}, true),
	sweep = clip(2.0, {
		k(0, {
			RS = { 40, 40, 0 },
			RE = { 30, 0, 0 },
			LS = { 50, -40, 0 },
			LE = { 50, 0, 0 },
			W = { -14, 26, 0 },
			N = { -14, -10, 0 },
		}),
		k(1.0, {
			RS = { 40, 40, 0 },
			RE = { 30, 0, 0 },
			LS = { 50, -40, 0 },
			LE = { 50, 0, 0 },
			W = { -14, -26, 0 },
			N = { -14, 10, 0 },
		}),
		k(2.0, {
			RS = { 40, 40, 0 },
			RE = { 30, 0, 0 },
			LS = { 50, -40, 0 },
			LE = { 50, 0, 0 },
			W = { -14, 26, 0 },
			N = { -14, -10, 0 },
		}),
	}, true),
	fish = clip(4.0, {
		k(0, { W = { -3, 0, 0 } }),
		k(1.6, { RS = { 4, 0, 0 }, W = { -3, 0, 0 } }),
		k(2.4, { RS = { -2, 0, 0 }, W = { -4, 0, 0 } }),
		k(4.0, { W = { -3, 0, 0 } }),
	}, true),
	strum = clip(0.8, {
		k(0, { RS = { 30, 50, 0 }, RE = { 70, 0, 0 }, LS = { 40, -30, -20 }, LE = { 90, 0, 0 }, N = { -8, 0, 6 } }),
		k(0.4, { RS = { 22, 56, 0 }, RE = { 82, 0, 0 }, LS = { 40, -30, -20 }, LE = { 92, 0, 0 }, N = { -6, 0, 6 } }),
		k(0.8, { RS = { 30, 50, 0 }, RE = { 70, 0, 0 }, LS = { 40, -30, -20 }, LE = { 90, 0, 0 }, N = { -8, 0, 6 } }),
	}, true),
	read = clip(5.0, {
		k(0, { LS = { 32, -22, 0 }, LE = { 70, 0, 0 }, RS = { 30, 30, 0 }, RE = { 70, 0, 0 }, N = { -24, 0, 0 } }),
		k(3.6, { LS = { 32, -22, 0 }, LE = { 70, 0, 0 }, RS = { 30, 30, 0 }, RE = { 70, 0, 0 }, N = { -24, -6, 0 } }),
		k(4.2, { LS = { 32, -22, 0 }, LE = { 70, 0, 0 }, RS = { 40, 60, 0 }, RE = { 70, 0, 0 }, N = { -24, 0, 0 } }),
		k(5.0, { LS = { 32, -22, 0 }, LE = { 70, 0, 0 }, RS = { 30, 30, 0 }, RE = { 70, 0, 0 }, N = { -24, 0, 0 } }),
	}, true),
	weave = clip(1.6, {
		k(0, { RS = { 34, 40, 0 }, RE = { 70, 0, 0 }, LS = { 30, -40, 0 }, LE = { 64, 0, 0 }, N = { -20, 0, 0 } }),
		k(0.8, { RS = { 30, 30, 0 }, RE = { 62, 0, 0 }, LS = { 34, -30, 0 }, LE = { 72, 0, 0 }, N = { -20, 0, 0 } }),
		k(1.6, { RS = { 34, 40, 0 }, RE = { 70, 0, 0 }, LS = { 30, -40, 0 }, LE = { 64, 0, 0 }, N = { -20, 0, 0 } }),
	}, true),
	garden = clip(5.0, {
		k(0, {
			W = { -40, 0, 0 },
			N = { -10, 0, 0 },
			RS = { 50, 0, 6 },
			RE = { 20, 0, 0 },
			RH = { 30, 0, 0 },
			LH = { 30, 0, 0 },
			RK = { -60, 0, 0 },
			LK = { -60, 0, 0 },
			RA = { 30, 0, 0 },
			LA = { 30, 0, 0 },
			RP = { 0, -0.5, 0 },
		}),
		k(1.2, {
			W = { -40, 0, 0 },
			N = { -10, 0, 0 },
			RS = { 70, 0, 10 },
			RE = { 10, 0, 0 },
			RH = { 30, 0, 0 },
			LH = { 30, 0, 0 },
			RK = { -60, 0, 0 },
			LK = { -60, 0, 0 },
			RA = { 30, 0, 0 },
			LA = { 30, 0, 0 },
			RP = { 0, -0.5, 0 },
		}),
		k(2.4, {
			W = { -40, 6, 0 },
			N = { -10, 0, 0 },
			RS = { 50, 0, 6 },
			RE = { 30, 0, 0 },
			RH = { 30, 0, 0 },
			LH = { 30, 0, 0 },
			RK = { -60, 0, 0 },
			LK = { -60, 0, 0 },
			RA = { 30, 0, 0 },
			LA = { 30, 0, 0 },
			RP = { 0, -0.5, 0 },
		}),
		k(3.4, { W = { -4, 0, 0 }, N = { 4, 0, 0 } }),
		k(4.2, { W = { -4, 0, 0 }, N = { 4, 20, 0 } }),
		k(5.0, {
			W = { -40, 0, 0 },
			N = { -10, 0, 0 },
			RS = { 50, 0, 6 },
			RE = { 20, 0, 0 },
			RH = { 30, 0, 0 },
			LH = { 30, 0, 0 },
			RK = { -60, 0, 0 },
			LK = { -60, 0, 0 },
			RA = { 30, 0, 0 },
			LA = { 30, 0, 0 },
			RP = { 0, -0.5, 0 },
		}),
	}, true),
	crier = clip(4.0, {
		k(0, { RS = { 150, 0, 20 }, RE = { 20, 0, 0 }, N = { 10, 0, 0 }, W = { 4, 0, 0 } }),
		k(1.2, { RS = { 155, 0, 24 }, RE = { 16, 0, 0 }, N = { 12, 20, 0 }, W = { 4, 8, 0 } }),
		k(2.0, { RS = { 20, 0, 10 }, RE = { 30, 0, 0 }, N = { 0, 0, 0 } }),
		k(3.0, { RS = { 150, 0, 20 }, RE = { 20, 0, 0 }, N = { 12, -20, 0 }, W = { 4, -8, 0 } }),
		k(4.0, { RS = { 150, 0, 20 }, RE = { 20, 0, 0 }, N = { 10, 0, 0 }, W = { 4, 0, 0 } }),
	}, true),
	lantern = clip(6.0, {
		k(0, { LS = { 30, -22, -4 }, LE = { 62, 0, 0 } }),
		k(1.0, { LS = { 160, 0, -12 }, LE = { 10, 0, 0 }, N = { 26, 6, 0 }, W = { 6, 0, 0 } }),
		k(3.0, { LS = { 162, 0, -12 }, LE = { 8, 0, 0 }, N = { 28, 6, 0 }, W = { 6, 0, 0 } }),
		k(4.0, { LS = { 30, -22, -4 }, LE = { 62, 0, 0 } }),
		k(6.0, { LS = { 30, -22, -4 }, LE = { 62, 0, 0 } }),
	}, true),
	stir = clip(2.0, {
		k(0, { RS = { 40, 30, 10 }, RE = { 50, 0, 0 }, N = { -18, 0, 0 }, W = { -6, 0, 0 } }),
		k(0.5, { RS = { 46, 50, 4 }, RE = { 60, 0, 0 }, N = { -18, 0, 0 }, W = { -6, 4, 0 } }),
		k(1.0, { RS = { 40, 30, -4 }, RE = { 70, 0, 0 }, N = { -18, 0, 0 }, W = { -6, 0, 0 } }),
		k(1.5, { RS = { 34, 14, 4 }, RE = { 60, 0, 0 }, N = { -18, 0, 0 }, W = { -6, -4, 0 } }),
		k(2.0, { RS = { 40, 30, 10 }, RE = { 50, 0, 0 }, N = { -18, 0, 0 }, W = { -6, 0, 0 } }),
	}, true),
	-- standing guard: still, with a slow scan
	watch = clip(9.0, {
		k(0, {}),
		k(2.5, { N = { 0, 30, 0 }, W = { 0, 6, 0 } }),
		k(4.5, { N = { 0, 30, 0 }, W = { 0, 6, 0 } }),
		k(6.5, { N = { 0, -30, 0 }, W = { 0, -6, 0 } }),
		k(9.0, {}),
	}, true),
	dance = clip(2.4, {
		k(0, {
			RS = { 20, 0, 70 },
			LS = { 20, 0, -40 },
			RE = { 0, 0, 40 },
			LE = { 40, 0, 0 },
			W = { 0, 20, 6 },
			RP = { 0, 0, 0 },
		}),
		k(0.6, {
			RS = { 20, 0, 40 },
			LS = { 20, 0, -70 },
			RE = { 40, 0, 0 },
			LE = { 0, 0, -40 },
			W = { 0, -20, -6 },
			RH = { 20, 0, 0 },
			RK = { -40, 0, 0 },
			RP = { 0, 0.15, 0 },
		}),
		k(1.2, {
			RS = { 20, 0, 70 },
			LS = { 20, 0, -40 },
			RE = { 0, 0, 40 },
			LE = { 40, 0, 0 },
			W = { 0, 20, 6 },
			RP = { 0, 0, 0 },
		}),
		k(1.8, {
			RS = { 20, 0, 40 },
			LS = { 20, 0, -70 },
			RE = { 40, 0, 0 },
			LE = { 0, 0, -40 },
			W = { 0, -20, -6 },
			LH = { 20, 0, 0 },
			LK = { -40, 0, 0 },
			RP = { 0, 0.15, 0 },
		}),
		k(2.4, {
			RS = { 20, 0, 70 },
			LS = { 20, 0, -40 },
			RE = { 0, 0, 40 },
			LE = { 40, 0, 0 },
			W = { 0, 20, 6 },
			RP = { 0, 0, 0 },
		}),
	}, true),
}

-- arms while walking with something held: these replace the arm swing
M.carry = {
	crate = { RS = { 60, 20, 4 }, RE = { 50, 0, 0 }, LS = { 60, -20, -4 }, LE = { 50, 0, 0 } },
	front = { LS = { 30, -22, -4 }, LE = { 62, 0, 0 } },
	pole = { RS = { 12, 0, 12 }, RE = { 60, 0, 0 }, RW = { -40, 0, 0 } },
	shoulder = { RS = { 40, 30, 22 }, RE = { 130, 0, 0 }, RW = { -30, 0, 0 } },
	behind = { RS = { -52, 57, -23 }, RE = { 60, 0, 0 }, LS = { -52, -57, 23 }, LE = { 60, 0, 0 } },
}

local function m(stance: string, greet: string, gestures: { string }, extra: { [string]: any }?): Manner
	local r: any = { stance = stance, greet = greet, gestures = gestures }
	if extra then
		for key, v in extra do
			r[key] = v
		end
	end
	return r :: Manner
end

-- named NPCs, by NpcCast id; stances follow what each holds (NpcLooks wear and weapons)
M.named = {
	hilda = m("shoulderHammer", "raiseTool", { "wipeBrow", "rollShoulders", "lookAround", "laugh" }, { wide = 5 }),
	brannoc = m("poleHip", "nod", { "lookAround", "pointL", "nod", "rollShoulders" }, { wide = 7 }),
	tamsin = m("holdLBehind", "nodSlow", { "scratchChin", "lookAround", "nodSlow" }, { hunch = 10, pace = 0.8 }),
	grenmar = m("shield", "nod", { "stamp", "lookAround", "nod" }, { wide = 8, pace = 0.85 }),
	selune = m("folded", "bow", { "bow", "pour", "lookAround", "headTilt" }, { pace = 0.8, sway = 0.6 }),
	ondo = m("rod", "nod", { "tug", "lookAround", "headTilt" }, { job = "fish", pace = 0.8 }),
	kaida = m("crossed", "headTilt", { "headTilt", "lookAround", "flipBlade" }, { sway = 1.3 }),
	fennick = m("hipR", "wave", { "wipeBrow", "crouchLook", "stretch", "scratchHead" }),
	lyra = m("holdL", "wave", { "readDown", "headTilt", "talk", "lookAround" }, { sway = 1.1 }),
	sylvan = m("bladeBehind", "nod", { "shadeEyes", "pointL", "lookAround" }),
	varro = m("bladeBehind", "salute", { "pointL", "nod", "lookAround", "rollShoulders" }, { wide = 6 }),
	mirelle = m("holdLPole", "nod", { "turnPage", "readDown", "headTilt" }),
	osric = m("poleShield", "nod", { "lookAround", "nod" }, { wide = 5, sway = 0.5 }),
	bessa = m("hipL", "waveL", { "laugh", "headTilt", "lookAround", "stretch" }, { sway = 1.2 }),
	corin = m("hipR", "wave", { "shadeEyes", "lookAround", "scratchChin", "laugh" }, { wide = 5 }),
	wenna = m("relaxed", "waveL", { "shadeEyes", "headTilt", "lookAround", "stretch" }, { sway = 1.2 }),
	dorrik = m("crossed", "nod", { "wipeBrow", "rollShoulders", "lookAround", "laugh" }, { wide = 8 }),
	shiori = m("folded", "bow", { "nodSlow", "headTilt", "lookAround" }, { pace = 0.8, sway = 0.6 }),
	nerin = m("behind", "nodSlow", { "scratchChin", "shadeEyes", "nodSlow" }, { hunch = 10, pace = 0.7 }),
	guide = m("holdL", "wave", { "wave", "pointR", "talk", "lookAround" }, { sway = 1.3, pace = 1.1 }),
	blacksmith = m("shoulderHammer", "nod", { "rollShoulders", "wipeBrow", "nod" }, { wide = 6 }),
	cook = m("hipL", "waveL", { "laugh", "lookAround", "headTilt" }, { job = "stir" }),
	tower_keeper = m("poleHoldL" :: string, "nodSlow", { "nodSlow", "lookAround", "lookUp" }, { pace = 0.8 }),
	elf_elder = m("poleBehind", "bow", { "nodSlow", "lookUp", "lookAround" }, { hunch = 8, pace = 0.7 }),
	flight_master = m("poleHip", "waveL", { "shadeEyes", "lookUp", "stretch" }, { sway = 1.2 }),
	elf_weaver = m("holdL", "bow", { "turnPage", "readDown", "headTilt" }, { job = "read" }),
}

-- ambient townsfolk work loops and walking carries by job word
M.townJobs = {
	porter = { carry = "shoulder" },
	hauler = {},
	smith = { job = "hammer" },
	miner = { carry = "shoulder" },
	guard = { carry = "pole", job = "watch" },
	sweeper = { job = "sweep" },
	merchant = { job = "crier" },
	apprentice = { carry = "front" },
	keeper = { job = "watch" },
	lanternlighter = { job = "lantern", carry = "front" },
	fisher = { job = "fish" },
	server = { carry = "front" },
	scholar = { carry = "front", job = "read" },
	gardener = { job = "garden" },
	forager = { carry = "front" },
	musician = { job = "strum" },
	scout = { carry = "behind" },
	weaver = { job = "weave" },
	hunter = { carry = "pole" },
	dancer = { job = "dance" },
	student = { carry = "front", job = "read" },
	noble = { carry = "behind" },
	trainee = { carry = "pole" },
	crier = { job = "crier" },
}

function M.resolveStance(name: string): Pose
	local s = (M.stances :: any)[name]
	if s then
		return s
	end
	local c = (M.combos :: any)[name]
	if not c then
		return M.stances.relaxed
	end
	local out: Pose = table.clone((M.stances :: any)[c[1]])
	for key, v in c[2] do
		out[key] = v
	end
	return out
end

local function smooth(a: number): number
	return a * a * (3 - 2 * a)
end

-- adds clip pose at time t (seconds) times weight w into acc
function M.sample(c: Clip, t: number, w: number, acc: { [string]: { number } })
	local keys = c.keys
	if c.loop then
		t = t % c.length
	else
		t = math.clamp(t, 0, c.length)
	end
	local i = 1
	while i < #keys and keys[i + 1].t < t do
		i += 1
	end
	local a, b = keys[i], keys[math.min(i + 1, #keys)]
	local span = b.t - a.t
	local f = if span > 0 then smooth(math.clamp((t - a.t) / span, 0, 1)) else 0
	local seen: { [string]: boolean } = {}
	for _, pose in { a.pose, b.pose } do
		for key in pose do
			if not seen[key] then
				seen[key] = true
				local va = a.pose[key]
				local vb = b.pose[key]
				local o = acc[key]
				if not o then
					o = { 0, 0, 0 }
					acc[key] = o
				end
				for j = 1, 3 do
					local x = (if va then va[j] else 0) * (1 - f) + (if vb then vb[j] else 0) * f
					o[j] += x * w
				end
			end
		end
	end
end

function M.add(pose: Pose, w: number, acc: { [string]: { number } })
	for key, v in pose do
		local o = acc[key]
		if not o then
			o = { 0, 0, 0 }
			acc[key] = o
		end
		o[1] += v[1] * w
		o[2] += v[2] * w
		o[3] += v[3] * w
	end
end

return M
