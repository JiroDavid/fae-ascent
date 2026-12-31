--!strict
-- the movement clips of every race: how long each takes in the game, what it touches and a stand-in pose for as long as
-- the clip itself is not drawn. The clips are in Data/Clips/movement, movement_more and, for a size of weapon, movement_weapons
-- (art/combat/moves.py); a drawn one brings its own length, windows and way, see src/client/MoveSampler.luau.
--
-- windows bend the way of the root so that a part of the body meets a point in the world, see src/client/Warp.luau:
-- from and to are seconds, or marks of the clip. rise is when it has its height, cross when it starts to go sideways,
-- which is how a body gets round an edge instead of through it
export type Window = {
	from: number | string,
	to: number | string,
	target: "hand" | "foot" | "victim",
	rotate: ("face" | "match")?,
	rise: number?,
	cross: number?,
}
export type Spec = {
	length: number,
	loop: boolean?,
	windows: { Window }?,
	-- hands are held on the lip from the first moment to the second
	pin: { number }?,
	stand: any,
}

local MoveSet = {}

-- the terms of Data/Swings: body, chest, hands and feet in studs from the middle of the body
local REST = {
	body = { 0, 0, 0, 0, 0, 0 },
	chest = { 0, 0, 0 },
	right = { { 1.4, -0.7, -0.2 }, { 0, -0.2, -1 } },
	left = { { -1.4, -0.7, -0.2 }, { 0, -0.2, -1 } },
	grip = 0,
	rightFoot = { 0.5, 0, 0, 0, 0 },
	leftFoot = { -0.5, 0, 0, 0, 0 },
}

-- a key only names what is different from the one before it
local function stand(duration: number, keys: { any }, rides: boolean?): any
	local out, before = {}, REST :: any
	for _, key in keys do
		local full = table.clone(before)
		full.ease = nil
		for name, value in key do
			full[name] = value
		end
		table.insert(out, full)
		before = full
	end
	return { duration = duration, keys = out, rides = rides }
end

local function mirror(key: any): any
	local out = table.clone(key)
	local function hand(spec: any): any
		return { { -spec[1][1], spec[1][2], spec[1][3] }, { -spec[2][1], spec[2][2], spec[2][3] } }
	end
	local function foot(f: any): any
		return { -f[1], f[2], f[3], -(f[4] or 0), f[5] }
	end
	out.right, out.left = key.left and hand(key.left), key.right and hand(key.right)
	out.rightFoot, out.leftFoot = key.leftFoot and foot(key.leftFoot), key.rightFoot and foot(key.rightFoot)
	if key.body then
		local b = key.body
		out.body = { -b[1], b[2], b[3], b[4], -b[5], -b[6] }
	end
	if key.chest then
		out.chest = { key.chest[1], -key.chest[2], -key.chest[3] }
	end
	return out
end

local function mirrored(keys: { any }): { any }
	local out = {}
	for i, key in keys do
		out[i] = mirror(key)
	end
	return out
end

local AHEAD = { 0, 0.2, -1 }

local JUMP = {
	{
		t = 0,
		body = { 0, -0.5, 0, -14, 0, 0 },
		right = { { 1.1, -1, 0.7 }, AHEAD },
		left = { { -1.1, -1, 0.7 }, AHEAD },
		rightFoot = { 0.5, -0.5, 0, 0, 0 },
		leftFoot = { -0.5, 0.6, 0, 0, 30 },
	},
	{
		t = 0.18,
		body = { 0, 0.1, 0, -10, 0, 0 },
		right = { { 1.2, 1, -0.9 }, AHEAD },
		left = { { -1.4, 0.2, 0.3 }, AHEAD },
		rightFoot = { 0.4, 0.5, 0.2, 0, 0 },
		leftFoot = { -0.4, -0.8, 1.4, 0, 0 },
	},
}
local RISE = {
	t = 0,
	body = { 0, 0.1, 0, -8, 0, 0 },
	right = { { 1.5, 0.7, -0.6 }, AHEAD },
	left = { { -1.5, 0.5, -0.2 }, AHEAD },
	rightFoot = { 0.4, 0.5, 0.3, 0, 0 },
	leftFoot = { -0.4, -0.7, 1.2, 0, 0 },
}
local FALL = {
	t = 0,
	body = { 0, 0, 0, -12, 0, 0 },
	right = { { 1.9, 1.1, -0.2 }, AHEAD },
	left = { { -1.9, 1.1, -0.2 }, AHEAD },
	rightFoot = { 0.6, -0.5, 0.7, 0, 0 },
	leftFoot = { -0.6, 0.3, 0.3, 0, 0 },
}
local CROUCH = {
	body = { 0, -0.75, 0, -18, 0, 0 },
	right = { { 1.5, -0.8, -0.6 }, AHEAD },
	left = { { -1.5, -0.8, -0.6 }, AHEAD },
	rightFoot = { 0.6, -0.5, 0, 0, 0 },
	leftFoot = { -0.6, 0.4, 0, 0, 0 },
}
local function at(t: number, pose: any, ease: string?): any
	local out = table.clone(pose)
	out.t, out.ease = t, ease
	return out
end

-- the hands are 1.7 studs apart on the lip, the arms still bent so there is room to sink
local HANG = {
	body = { 0, 0, 0.1, 6, 0, 0 },
	right = { { 0.85, 1.95, -0.8 }, AHEAD },
	left = { { -0.85, 1.95, -0.8 }, AHEAD },
	rightFoot = { 0.35, -0.5, 1, 0, 0 },
	leftFoot = { -0.35, -0.35, 0.6, 0, 0 },
}
-- the right knee drives up and the left leg trails, both come together for the landing
local HOP = {
	at(0, JUMP[1]),
	{
		t = 0.12,
		ease = "out",
		body = { 0, 0.1, 0, -14, 8, 0 },
		chest = { 0, 10, 0 },
		right = { { 1.3, -0.3, 0.6 }, AHEAD },
		left = { { -1.2, 1, -0.9 }, AHEAD },
		rightFoot = { 0.45, -0.7, 1.7, 0, 0 },
		leftFoot = { -0.45, 1.3, 0.6, 0, 35 },
	},
	{
		t = 0.29,
		body = { 0, 0.1, 0, -20, 0, 0 },
		chest = { -6, 0, 0 },
		right = { { 1.6, 0.4, -0.1 }, AHEAD },
		left = { { -1.6, 0.6, -0.3 }, AHEAD },
		rightFoot = { 0.45, -0.6, 1.4, 0, 0 },
		leftFoot = { -0.45, -0.1, 1.2, 0, 0 },
	},
	{
		t = 0.45,
		body = { 0, -0.2, 0, -8, 0, 0 },
		chest = { 0, 0, 0 },
		rightFoot = { 0.5, -0.3, 0, 0, 0 },
		leftFoot = { -0.5, 0.3, 0, 0, 0 },
	},
}
local VAULT = {
	at(0, RISE),
	{
		t = 0.1,
		body = { 0, -0.2, 0, -24, 0, 10 },
		right = { { 0.6, -1.1, -1.1 }, { 0, -0.3, -1 } },
		left = { { -1.6, 0.3, -0.3 }, AHEAD },
		rightFoot = { 0.5, 0.4, 1.5, 0, 0 },
		leftFoot = { -0.8, -0.9, 1.8, 0, 0 },
	},
	{
		t = 0.25,
		body = { 0, -0.4, 0, -14, 0, 0 },
		right = { { 1.3, -0.6, 0.4 }, AHEAD },
		left = { { -1.3, -0.2, -0.7 }, AHEAD },
		rightFoot = { 0.5, 0.5, 0.2, 0, 0 },
		leftFoot = { -0.5, -0.6, 0, 0, 0 },
	},
}

-- hands and feet of a roll are given as if the body stood, they turn with it
local TUCK = {
	right = { { 0.7, -0.5, -0.95 }, { -0.5, 0, -1 } },
	left = { { -0.7, -0.5, -0.95 }, { 0.5, 0, -1 } },
	chest = { -34, 0, 0 },
	rightFoot = { 0.4, -0.7, 1.5, 0, 0 },
	leftFoot = { -0.4, -0.6, 1.4, 0, 0 },
}
local function roll(way: number): any
	local function turned(t: number, y: number, pitch: number): any
		local out = table.clone(TUCK) :: any
		out.t, out.body, out.ease = t, { 0, y, 0, pitch * way, 0, 0 }, "lin"
		return out
	end
	return stand(0.36, {
		at(0, REST),
		turned(0.034, -0.8, -62),
		turned(0.14, -1, -205),
		turned(0.27, -0.9, -340),
		at(0.36, {
			body = { 0, -0.75, 0, -360 * way - 14, 0, 0 },
			chest = { -6, 0, 0 },
			right = CROUCH.right,
			left = CROUCH.left,
			rightFoot = CROUCH.rightFoot,
			leftFoot = CROUCH.leftFoot,
		}, "out"),
	}, true)
end

MoveSet.moves = {
	jump_r = { length = 0.18, stand = stand(0.18, JUMP) },
	jump_l = { length = 0.18, stand = stand(0.18, mirrored(JUMP)) },
	rise = { length = 0.6, loop = true, stand = stand(0.6, { RISE, at(0.6, RISE) }) },
	fall = { length = 0.6, loop = true, stand = stand(0.6, { FALL, at(0.6, FALL) }) },
	land = { length = 0.12, stand = stand(0.12, { at(0, FALL), at(0.05, CROUCH, "out"), at(0.12, REST) }) },
	land_run = { length = 0.14, stand = stand(0.14, { at(0, FALL), at(0.05, CROUCH, "out"), at(0.14, REST) }) },
	land_heavy = {
		length = 0.35,
		stand = stand(0.35, {
			at(0, FALL),
			{
				t = 0.06,
				ease = "out",
				body = { 0, -1.3, 0, -30, 0, 0 },
				right = { { 1.1, -2.4, -1 }, { 0, -0.6, -1 } },
				left = { { -1.6, -0.3, 0.6 }, AHEAD },
				rightFoot = { 0.7, 0.7, 0, 0, 35 },
				leftFoot = { -0.7, -0.7, 0, 0, 0 },
			},
			{ t = 0.2, body = { 0, -1.2, 0, -26, 0, 0 } },
			at(0.35, CROUCH),
		}),
	},
	hang_in = {
		length = 0.1,
		windows = { { from = 0, to = 0.1, target = "hand", rotate = "face" } },
		pin = { 0.08, 0.1 },
		stand = stand(0.1, { at(0, RISE), at(0.1, HANG, "out") }),
	},
	hang_idle = { length = 2, loop = true, pin = { 0, 2 }, stand = stand(2, { at(0, HANG), at(2, HANG) }) },
	mantle = {
		length = 0.34,
		windows = {
			{ from = 0, to = 0.07, target = "hand", rotate = "face" },
			{ from = 0.07, to = 0.32, target = "foot", rise = 0.24, cross = 0.16 },
		},
		pin = { 0.06, 0.2 },
		stand = stand(0.34, {
			at(0, HANG),
			at(0.07, HANG),
			{
				t = 0.2,
				body = { 0, -0.5, 0, -46, 0, 0 },
				right = { { 0.5, -1.4, -1.2 }, { 0, -0.4, -1 } },
				left = { { -0.5, -1.4, -1.2 }, { 0, -0.4, -1 } },
				rightFoot = { 0.5, -0.6, 1.3, 0, 0 },
				leftFoot = { -0.4, 0.6, 0.4, 0, 0 },
			},
			{
				t = 0.28,
				body = { 0, -0.8, 0, -24, 0, 0 },
				rightFoot = { 0.5, -0.5, 0, 0, 0 },
				leftFoot = { -0.5, 0.5, 0, 0, 25 },
			},
			at(0.34, CROUCH),
		}),
	},
	vault_r = {
		length = 0.25,
		windows = { { from = 0, to = 0.25, target = "foot", rotate = "face", rise = 0.11, cross = 0 } },
		stand = stand(0.25, VAULT),
	},
	vault_l = {
		length = 0.25,
		windows = { { from = 0, to = 0.25, target = "foot", rotate = "face", rise = 0.11, cross = 0 } },
		stand = stand(0.25, mirrored(VAULT)),
	},
	-- as long as the flight, see Traverse.arc
	hop = {
		length = 0.45,
		windows = { { from = 0.1, to = 0.45, target = "foot", rotate = "face" } },
		stand = stand(0.45, HOP),
	},
	-- leads with the other leg
	hop_l = {
		length = 0.45,
		windows = { { from = 0.1, to = 0.45, target = "foot", rotate = "face" } },
		stand = stand(0.45, mirrored(HOP)),
	},
	-- a long one: stretched out with the arms back, the legs come forward late
	hop_far = {
		length = 0.45,
		windows = { { from = 0.1, to = 0.45, target = "foot", rotate = "face" } },
		stand = stand(0.45, {
			at(0, JUMP[1]),
			{
				t = 0.13,
				ease = "out",
				body = { 0, 0.1, 0, -34, 0, 0 },
				chest = { -8, 0, 0 },
				right = { { 1.5, -0.1, 0.9 }, { 0.2, 0, 1 } },
				left = { { -1.5, -0.1, 0.9 }, { -0.2, 0, 1 } },
				rightFoot = { 0.4, 1.2, 0.8, 0, 30 },
				leftFoot = { -0.4, 1.8, 1.2, 0, 40 },
			},
			{
				t = 0.31,
				body = { 0, 0.2, 0, -12, 0, 0 },
				chest = { -14, 0, 0 },
				right = { { 1.7, 0.7, -0.3 }, { 0.3, 0.2, -1 } },
				left = { { -1.7, 0.7, -0.3 }, { -0.3, 0.2, -1 } },
				rightFoot = { 0.45, -0.8, 1.3, 0, 0 },
				leftFoot = { -0.45, -0.5, 1.6, 0, 0 },
			},
			{
				t = 0.45,
				body = { 0, -0.2, 0, -8, 0, 0 },
				chest = { 0, 0, 0 },
				rightFoot = { 0.5, -0.3, 0, 0, 0 },
				leftFoot = { -0.5, 0.3, 0, 0, 0 },
			},
		}),
	},
	hop_land = {
		length = 0.16,
		stand = stand(0.16, {
			{ t = 0, body = { 0, -0.2, 0, -8, 0, 0 }, rightFoot = { 0.5, -0.3, 0 }, leftFoot = { -0.5, 0.3, 0 } },
			{ t = 0.05, ease = "out", body = { 0, -0.9, 0, -24, 0, 0 } },
			{ t = 0.16, body = { 0, -0.3, 0, -8, 0, 0 } },
		}),
	},
	push_off = {
		length = 0.3,
		stand = stand(0.3, {
			at(0, HANG),
			{
				t = 0.08,
				ease = "out",
				body = { 0, 0, 0.3, 24, 0, 0 },
				right = { { 1.2, 0.6, -1 }, AHEAD },
				left = { { -1.2, 0.6, -1 }, AHEAD },
				rightFoot = { 0.4, -1.2, 0.8, 0, 0 },
				leftFoot = { -0.4, -0.9, 0.3, 0, 0 },
			},
			at(0.3, FALL),
		}),
	},
	roll_f = { length = 0.36, stand = roll(1) },
	roll_b = { length = 0.36, stand = roll(-1) },
	roll_l = { length = 0.36, stand = roll(1) },
	roll_r = { length = 0.36, stand = roll(1) },
	crouch_up = { length = 0.2, stand = stand(0.2, { at(0, CROUCH), at(0.2, REST) }) },
	-- the rest is drawn, these only keep a body from freezing should a clip get lost
	double_jump = { length = 0.45, stand = stand(0.45, { at(0, JUMP[1]), at(0.2, JUMP[2]), at(0.45, RISE) }) },
	sprint_start = { length = 0.2, stand = stand(0.2, { at(0, REST), at(0.2, CROUCH) }) },
	sprint_stop = { length = 0.3, stand = stand(0.3, { at(0, REST), at(0.1, CROUCH), at(0.3, REST) }) },
	turn_180 = { length = 0.28, stand = stand(0.28, { at(0, REST), at(0.1, CROUCH), at(0.28, REST) }) },
	dash = { length = 0.4, stand = stand(0.4, { at(0, RISE), at(0.4, REST) }) },
	wall_up = { length = 0.4, stand = stand(0.4, { at(0, RISE), at(0.4, HANG) }) },
	glide = { length = 1.5, loop = true, stand = stand(1.5, { at(0, FALL), at(1.5, FALL) }) },
	wall_run_l = { length = 0.37, loop = true, stand = stand(0.37, { at(0, RISE), at(0.37, RISE) }) },
	wall_run_r = { length = 0.37, loop = true, stand = stand(0.37, { at(0, RISE), at(0.37, RISE) }) },
} :: { [string]: Spec }

-- which size of weapon asks for its own version of a clip
MoveSet.SIZES = {
	base = { "blade", "rapier", "sword_shield", "fan", "katana", "light_greatsword" },
	light = { "dual_blades", "claws" },
	long = { "umbrella", "scythe", "spear" },
	heavy = { "greatsword", "hammer" },
}

return MoveSet
