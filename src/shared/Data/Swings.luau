--!strict
-- the left click combo of every weapon, drawn as key poses that src/client/Rig.luau turns into joint angles
--
-- studs from the middle of the body: +x right, +y up, -z forward, the floor is at -3
-- body  { x, y, z, pitch, yaw, roll } moves the whole body, a negative pitch leans forward, a positive yaw turns left
-- chest { pitch, yaw, roll } on top of the body
-- right and left { position, where the weapon points, where the knuckles push (worked out when left out) }
-- grip 1 puts the left hand on the handle of the weapon in the right
-- feet { x, z, height, turn }
-- a key only names what changes, everything else carries on from the key before
-- ease is how a key is reached: in speeds up into it, out slows down into it, heavy lands and sinks
-- rides keeps the hands and feet with the body while it spins or rolls
local ChargePoses = require("./ChargePoses")
local ComboPoses = require("./ComboPoses")
local Timing = require("./Moves")

export type Key = {
	t: number,
	ease: string?,
	body: { number },
	chest: { number },
	right: { any },
	left: { any },
	grip: number,
	rightFoot: { number },
	leftFoot: { number },
}

local Swings = {}

Swings.JOINTS = {
	"Root",
	"Waist",
	"Neck",
	"RightShoulder",
	"RightElbow",
	"RightWrist",
	"LeftShoulder",
	"LeftElbow",
	"LeftWrist",
	"RightHip",
	"RightKnee",
	"RightAnkle",
	"LeftHip",
	"LeftKnee",
	"LeftAnkle",
}
-- how far below the right hand the left one holds on
Swings.GRIP = 0.8

local function fill(key: any, before: any): Key
	local out = table.clone(before)
	out.ease = nil
	for name, value in key do
		out[name] = value
	end
	for _, name in { "rightFoot", "leftFoot" } do
		local f = out[name]
		out[name] = { f[1], f[2], f[3] or 0, f[4] or 0, f[5] or 0 }
	end
	return out
end

local REST = {
	t = 0,
	body = { 0, 0, 0, 0, 0, 0 },
	chest = { 0, 0, 0 },
	right = { { 1.5, -0.9, 0 }, { 0, 0, -1 } },
	left = { { -1.5, -0.9, 0 }, { 0, 0, -1 } },
	grip = 0,
	rightFoot = { 0.5, 0 },
	leftFoot = { -0.5, 0 },
}

local guards: { [string]: Key } = {}
local moves: { [string]: any } = {}

-- keys run from the start of the swing back to the guard
local function swing(id: string, guard: Key, props: { [string]: any }, keys: { any })
	local move = props
	local timing = Timing[id]
	move.name = id
	move.duration, move.hit = timing.duration, timing.hit
	local whole = { fill({ t = 0 }, guard) }
	for _, key in keys do
		table.insert(whole, fill(key, whole[#whole]))
	end
	local last = fill({ t = timing.duration }, guard)
	if move.rides then
		-- whole turns are kept, or the body would spin back the other way
		local body = whole[#whole].body
		last.body = table.clone(last.body)
		for i = 4, 6 do
			last.body[i] += math.round(body[i] / 360) * 360
		end
	end
	table.insert(whole, last)
	move.keys = whole
	moves[id] = move
end

-- the same key seen in a mirror
local function flip(key: any): any
	local function side(v: { number }?): { number }?
		return v and { -v[1], v[2], v[3] }
	end
	local function hand(h: { any }?): { any }?
		return h and { side(h[1]), side(h[2]), side(h[3]) }
	end
	local function sole(f: { number }?): { number }?
		return f and { -f[1], f[2], f[3] or 0, -(f[4] or 0) }
	end
	local b, c = key.body, key.chest
	return {
		t = key.t,
		ease = key.ease,
		body = b and { -b[1], b[2], b[3], b[4], -b[5], -b[6] },
		chest = c and { c[1], -c[2], -c[3] },
		right = hand(key.left),
		left = hand(key.right),
		rightFoot = sole(key.leftFoot),
		leftFoot = sole(key.rightFoot),
	}
end

---------------------------------------------------------------- blade: clean cuts, then a drawn strike from the hip
guards.blade = fill({
	body = { 0, -0.15, 0, 0, -14, 0 },
	chest = { -3, 8, 0 },
	right = { { 0.75, -0.2, -1.1 }, { -0.15, 0.5, -0.85 } },
	left = { { -1.2, -0.5, -0.5 }, { 0.3, 0, -1 } },
	rightFoot = { 0.6, -0.45 },
	leftFoot = { -0.6, 0.55, 0, 25 },
}, REST)
swing(
	"blade1",
	guards.blade,
	{ fx = "arc", radius = 6, thick = 1.8, tilt = 38, pitch = 1.05, push = { { 0.2, 14 } } },
	{
		{
			t = 0.15,
			body = { 0.1, -0.15, 0.2, 2, -26, 0 },
			chest = { 6, -26, 0 },
			right = { { 1.35, 1.15, 0.1 }, { 0.25, 0.7, 0.65 } },
			left = { { -0.9, 0.3, -1.1 }, { 0.3, 0, -1 } },
		},
		{ t = 0.21, ease = "in", right = { { 1.1, 1.1, -0.9 }, { 0.35, 0.75, -0.55 } } },
		{
			t = 0.27,
			ease = "lin",
			body = { 0, -0.4, -0.3, -4, 12, 0 },
			chest = { -10, 18, 0 },
			right = { { 0.3, 0.05, -1.5 }, { -0.15, -0.05, -1 } },
			left = { { -1.4, -0.3, 0.1 }, { -0.2, -0.2, -1 } },
			rightFoot = { 0.5, -1.2 },
		},
		{
			t = 0.38,
			ease = "out",
			body = { 0, -0.45, -0.35, -4, 24, 0 },
			chest = { -12, 28, 0 },
			right = { { -0.55, -0.6, -1 }, { -0.85, -0.45, -0.25 } },
		},
	}
)
swing("blade2", guards.blade, { fx = "arc", radius = 6, thick = 1.8, tilt = -8, pitch = 1.2, push = { { 0.2, 12 } } }, {
	{
		t = 0.15,
		body = { -0.1, -0.35, -0.1, 0, 34, 0 },
		chest = { -4, 32, 0 },
		right = { { -0.75, 0.15, -0.75 }, { -0.75, 0.05, 0.65 } },
		left = { { -1.3, -0.4, 0.3 }, { -0.3, -0.2, -1 } },
		rightFoot = { 0.5, -0.9 },
	},
	{ t = 0.21, ease = "in", right = { { -0.4, 0.15, -1.3 }, { -0.95, 0, -0.3 } } },
	{
		t = 0.26,
		ease = "lin",
		body = { 0, -0.4, -0.25, 0, -6, 0 },
		chest = { -4, -12, 0 },
		right = { { 0.45, 0.2, -1.5 }, { 0, 0, -1 } },
		leftFoot = { -0.6, -0.5 },
	},
	{
		t = 0.38,
		ease = "out",
		body = { 0, -0.35, -0.2, 0, -28, 0 },
		chest = { 0, -36, 0 },
		right = { { 1.5, 0.35, -0.5 }, { 0.85, 0.1, 0.4 } },
		left = { { -0.9, -0.1, -1 }, { 0.3, 0, -1 } },
	},
})
swing(
	"blade3",
	guards.blade,
	{ fx = "arc", radius = 8, thick = 2.6, tilt = 12, pitch = 0.9, shake = 0.5, stop = 0.1, push = { { 0.4, 40 } } },
	{
		{
			t = 0.2,
			body = { 0, -0.6, 0.2, -6, -32, 0 },
			chest = { -4, -34, 0 },
			right = { { 1.5, 0.55, 0 }, { 0.5, 0.35, 0.8 } },
			left = { { -0.9, 0.1, -1.1 }, { 0.3, 0.1, -1 } },
			rightFoot = { 0.6, 0.9, 0, -35 },
			leftFoot = { -0.6, -0.7 },
		},
		{ t = 0.34, body = { 0, -0.85, 0.3, -8, -42, 0 }, right = { { 1.4, 0.25, 0.3 }, { 0.35, 0.1, 0.93 } } },
		{ t = 0.4, ease = "in", right = { { 1.35, 0.15, -0.75 }, { 0.9, 0.05, -0.45 } } },
		{
			t = 0.44,
			ease = "lin",
			body = { 0, -0.75, -0.6, -8, 12, 0 },
			chest = { -10, 18, 0 },
			right = { { 0.3, 0, -1.5 }, { -0.15, -0.05, -1 } },
			left = { { -1.4, -0.2, 0.4 }, { -0.3, -0.3, -1 } },
			leftFoot = { -0.55, -1.9 },
		},
		{
			t = 0.56,
			ease = "out",
			body = { 0, -0.8, -0.7, -6, 34, 0 },
			chest = { -8, 34, 0 },
			right = { { -0.65, -0.2, -0.95 }, { -0.9, -0.1, 0.2 } },
		},
		{ t = 0.82, body = { 0, -0.75, -0.65, -5, 36, 0 } },
	}
)

---------------------------------------------------------------- greatsword: hauled, not swung
guards.greatsword = fill({
	body = { 0, -0.18, 0, 0, -12, 0 },
	chest = { -2, 4, 2 },
	right = { { 1.15, 0.05, -0.8 }, { 0.05, 0.78, 0.62 } },
	left = { { -1.4, -0.75, -0.2 }, { 0, -0.2, -1 } },
	rightFoot = { 0.65, 0.4, 0, -15 },
	leftFoot = { -0.6, -0.5 },
}, REST)
swing("greatsword1", guards.greatsword, {
	fx = "arc",
	radius = 8,
	thick = 3.2,
	tilt = 36,
	shake = 0.8,
	stop = 0.15,
	trail = 0.12,
	pitch = 0.62,
	lead = 0.07,
	burden = 0.3,
	push = { { 0.66, 20 } },
}, {
	{
		t = 0.32,
		body = { 0.15, -0.4, 0.15, 0, -30, 0 },
		chest = { 2, -28, 0 },
		right = { { 1.05, 0.5, -0.15 }, { 0.3, 0.6, 0.74 } },
		grip = 1,
		rightFoot = { 0.75, 0.8, 0, -35 },
	},
	{
		t = 0.57,
		body = { 0.2, -0.6, 0.3, 2, -38, 0 },
		chest = { 8, -36, 0 },
		right = { { 1.15, 0.75, 0.2 }, { 0.42, 0.22, 0.88 } },
	},
	{ t = 0.67, ease = "in", right = { { 0.95, 1, -0.85 }, { 0.5, 0.7, -0.5 } } },
	{
		t = 0.73,
		ease = "lin",
		body = { 0, -0.75, -0.4, -6, 16, 0 },
		chest = { -16, 22, 0 },
		right = { { 0.15, -0.1, -1.35 }, { -0.1, -0.14, -1 } },
		leftFoot = { -0.65, -1.45 },
	},
	{
		t = 0.88,
		ease = "out",
		body = { -0.1, -0.95, -0.5, -8, 32, 0 },
		chest = { -24, 32, 0 },
		right = { { -0.6, -0.75, -1 }, { -0.85, -0.36, -0.35 } },
	},
	{
		t = 1.15,
		ease = "out",
		body = { -0.15, -1, -0.5, -8, 38, 0 },
		chest = { -24, 36, 0 },
		right = { { -0.75, -0.8, -0.8 }, { -0.9, -0.36, 0.1 } },
	},
	{
		t = 1.45,
		body = { 0, -0.5, -0.2, 0, 6, 0 },
		chest = { -6, 10, 0 },
		right = { { 0.5, -0.1, -1.1 }, { -0.1, 0.75, -0.6 } },
	},
})
swing("greatsword2", guards.greatsword, {
	fx = "arc",
	radius = 8.5,
	thick = 3.2,
	tilt = -10,
	shake = 0.8,
	stop = 0.15,
	trail = 0.12,
	pitch = 0.68,
	lead = 0.07,
	burden = 0.3,
	push = { { 0.66, 20 } },
}, {
	{
		t = 0.32,
		body = { -0.15, -0.75, -0.1, -4, 38, 0 },
		chest = { -14, 32, 0 },
		right = { { -0.85, -0.45, -0.7 }, { -0.85, -0.2, 0.4 } },
		grip = 1,
		leftFoot = { -0.75, -0.6, 0, 35 },
		rightFoot = { 0.6, 0.2 },
	},
	{
		t = 0.57,
		body = { -0.2, -0.8, 0.1, -2, 46, 0 },
		chest = { -8, 38, 0 },
		right = { { -0.95, -0.15, -0.5 }, { -0.62, 0.02, 0.78 } },
	},
	{ t = 0.67, ease = "in", right = { { -0.55, 0, -1.15 }, { -0.95, 0, -0.3 } } },
	{
		t = 0.73,
		ease = "lin",
		body = { 0, -0.65, -0.4, -4, -4, 0 },
		chest = { -8, -12, 0 },
		right = { { 0.3, 0.05, -1.35 }, { -0.05, 0.02, -1 } },
		rightFoot = { 0.65, -1.35 },
		leftFoot = { -0.65, 0.5, 0, 25 },
	},
	{
		t = 0.9,
		ease = "out",
		body = { 0.15, -0.6, -0.4, -2, -34, 0 },
		chest = { -4, -36, 0 },
		right = { { 1.2, 0.3, -0.75 }, { 0.92, 0.2, -0.2 } },
	},
	{
		t = 1.18,
		ease = "out",
		body = { 0.2, -0.6, -0.3, 0, -42, 0 },
		chest = { 2, -40, 0 },
		right = { { 1.3, 0.45, -0.25 }, { 0.72, 0.3, 0.62 } },
	},
	{ t = 1.45, body = { 0.1, -0.35, 0, 0, -26, 0 }, right = { { 1.2, 0.35, -0.5 }, { 0.3, 0.7, 0.65 } }, grip = 0.5 },
})
swing("greatsword3", guards.greatsword, {
	fx = "slam",
	radius = 9.5,
	thick = 4,
	tilt = 90,
	shake = 1.5,
	stop = 0.2,
	trail = 0.14,
	pitch = 0.5,
	lead = 0.08,
	burden = 0.15,
	push = { { 0.98, 24 } },
}, {
	{
		t = 0.34,
		body = { 0.1, -0.85, 0.2, -2, -22, 0 },
		chest = { -10, -18, 0 },
		right = { { 0.95, -0.35, -0.5 }, { 0.6, -0.1, 0.8 } },
		grip = 1,
		rightFoot = { 0.75, 0.75, 0, -25 },
		leftFoot = { -0.7, -0.4 },
	},
	{
		t = 0.74,
		body = { 0, 0, 0.1, 6, -4, 0 },
		chest = { 18, 0, 0 },
		right = { { 0.2, 1.95, -0.15 }, { 0, 0.05, 1 } },
		rightFoot = { 0.7, 0.75, 0.15, -10 },
	},
	{
		t = 0.94,
		body = { 0, 0.08, 0.15, 8, 0, 0 },
		chest = { 24, 0, 0 },
		right = { { 0.2, 2, 0 }, { 0, -0.3, 0.95 } },
		leftFoot = { -0.6, -0.9, 0.5 },
	},
	{ t = 1.03, ease = "in", right = { { 0.15, 1.75, -0.95 }, { 0, 0.85, -0.52 } } },
	{
		t = 1.08,
		ease = "lin",
		body = { 0, -1.05, -0.6, -10, 0, 0 },
		chest = { -34, 0, 0 },
		right = { { 0.15, -0.65, -1.4 }, { 0, -0.36, -0.93 } },
		leftFoot = { -0.65, -1.7 },
		rightFoot = { 0.65, 0.9 },
	},
	{
		t = 1.5,
		ease = "heavy",
		body = { 0, -1.2, -0.6, -12, 0, 0 },
		chest = { -38, 0, 0 },
		right = { { 0.15, -0.75, -1.4 }, { 0, -0.36, -0.93 } },
	},
	-- the blade has to be pulled back out of the ground
	{
		t = 1.85,
		body = { 0, -0.9, -0.1, 0, -8, 0 },
		chest = { -10, -8, 0 },
		right = { { 0.45, -0.5, -1.1 }, { 0.05, -0.3, -0.95 } },
	},
	{
		t = 2.25,
		body = { 0, -0.45, 0, 0, -14, 0 },
		chest = { 4, -8, 0 },
		right = { { 0.9, 0.2, -0.95 }, { 0.15, 0.95, -0.2 } },
	},
})

---------------------------------------------------------------- hammer: the head is the heavy end, the body hangs off it
guards.hammer = fill({
	body = { 0, -0.25, 0, -4, -18, 0 },
	chest = { -8, 4, 0 },
	right = { { 0.8, -0.5, -0.95 }, { 0.5, -0.54, -0.68 } },
	left = { { -1.2, -0.7, -0.4 }, { 0.2, 0, -1 } },
	grip = 1,
	rightFoot = { 0.7, 0.3, 0, -20 },
	leftFoot = { -0.65, -0.45 },
}, REST)
swing("hammer1", guards.hammer, {
	fx = "arc",
	radius = 7,
	thick = 3.6,
	tilt = -62,
	shake = 0.9,
	stop = 0.17,
	trail = 0.12,
	pitch = 0.55,
	lead = 0.08,
	burden = 0.25,
	push = { { 0.78, 18 } },
}, {
	{
		t = 0.4,
		body = { 0.2, -0.7, 0.2, -2, -38, 4 },
		chest = { -14, -30, 0 },
		right = { { 1.1, -0.7, -0.05 }, { 0.55, -0.38, 0.75 } },
		rightFoot = { 0.8, 0.9, 0, -35 },
	},
	{
		t = 0.68,
		body = { 0.25, -0.85, 0.3, 0, -46, 6 },
		chest = { -12, -36, 0 },
		right = { { 1.2, -0.6, 0.2 }, { 0.4, -0.28, 0.88 } },
	},
	{ t = 0.79, ease = "in", right = { { 0.9, -0.95, -0.75 }, { 0.65, -0.5, -0.55 } } },
	{
		t = 0.85,
		ease = "lin",
		body = { 0, -0.5, -0.4, 0, 8, 0 },
		chest = { 0, 14, 0 },
		right = { { 0.25, -0.35, -1.4 }, { 0, -0.05, -1 } },
		leftFoot = { -0.65, -1.3 },
	},
	{
		t = 1.02,
		ease = "out",
		body = { -0.1, 0, -0.35, 6, 30, 0 },
		chest = { 14, 30, 0 },
		right = { { -0.4, 1.05, -1 }, { -0.5, 0.82, -0.25 } },
		rightFoot = { 0.7, 0.7, 0.3 },
	},
	{
		t = 1.35,
		ease = "out",
		body = { -0.1, -0.15, -0.2, 8, 36, 0 },
		chest = { 12, 34, 0 },
		right = { { -0.5, 1.25, -0.55 }, { -0.5, 0.6, 0.62 } },
	},
	{
		t = 1.65,
		body = { 0, -0.35, 0, 0, 0, 0 },
		chest = { 0, 6, 0 },
		right = { { 0.4, 0.3, -1.1 }, { 0, 0.5, -0.85 } },
	},
})
swing("hammer2", guards.hammer, {
	fx = "arc",
	radius = 7,
	thick = 3.6,
	tilt = -48,
	shake = 1,
	stop = 0.17,
	trail = 0.12,
	pitch = 0.6,
	lead = 0.08,
	burden = 0.25,
	push = { { 0.78, 18 } },
}, {
	{
		t = 0.36,
		body = { -0.15, -0.2, 0, 4, 34, 0 },
		chest = { 10, 30, 0 },
		right = { { -0.55, 1.05, -0.65 }, { -0.5, 0.6, 0.62 } },
		leftFoot = { -0.75, -0.2, 0, 30 },
	},
	{
		t = 0.68,
		body = { -0.2, -0.05, 0.2, 8, 40, 0 },
		chest = { 16, 34, 0 },
		right = { { -0.5, 1.4, -0.4 }, { -0.45, 0.2, 0.87 } },
		rightFoot = { 0.6, 0.1, 0.35 },
	},
	{ t = 0.79, ease = "in", right = { { -0.15, 1.55, -1 }, { -0.35, 0.82, -0.45 } } },
	{
		t = 0.85,
		ease = "lin",
		body = { 0, -0.7, -0.4, -6, -8, 0 },
		chest = { -20, -14, 0 },
		right = { { 0.4, -0.3, -1.4 }, { 0.15, -0.25, -0.95 } },
		rightFoot = { 0.65, -1.35 },
		leftFoot = { -0.65, 0.5, 0, 20 },
	},
	{
		t = 1,
		ease = "out",
		body = { 0.15, -1, -0.45, -8, -28, 0 },
		chest = { -26, -30, 0 },
		right = { { 0.95, -0.85, -1 }, { 0.7, -0.44, -0.5 } },
	},
	{
		t = 1.4,
		ease = "out",
		body = { 0.15, -1.05, -0.4, -8, -34, 0 },
		right = { { 1.05, -0.9, -0.8 }, { 0.8, -0.42, -0.1 } },
	},
})
swing("hammer3", guards.hammer, {
	fx = "slam",
	radius = 9,
	thick = 4.4,
	tilt = 90,
	shake = 1.9,
	stop = 0.24,
	trail = 0.5,
	pitch = 0.42,
	lead = 0.06,
	burden = 0.1,
	rides = true,
	push = { { 0.95, 30 } },
}, {
	{
		t = 0.36,
		body = { 0, -0.6, 0, 0, -18, 0 },
		chest = { -6, -20, 0 },
		right = { { 1.05, -0.35, -0.7 }, { 0.88, -0.2, 0.4 } },
		rightFoot = { 0.8, 0.5 },
		leftFoot = { -0.8, -0.4 },
	},
	{
		t = 0.64,
		ease = "in",
		body = { 0, -0.5, 0, 0, 90, -8 },
		chest = { 0, -8, 0 },
		right = { { 0.75, -0.05, -1.2 }, { 0.75, 0, -0.66 } },
	},
	{
		t = 0.88,
		ease = "lin",
		body = { 0, -0.3, -0.1, 2, 280, -6 },
		chest = { 4, 0, 0 },
		right = { { 0.45, 0.75, -1.2 }, { 0.3, 0.6, -0.74 } },
		leftFoot = { -0.6, -0.3, 0.6 },
	},
	{
		t = 1.1,
		ease = "out",
		body = { 0, 0.75, -0.3, 8, 360, 0 },
		chest = { 22, 0, 0 },
		right = { { 0.2, 1.95, -0.2 }, { 0, 0.2, 0.98 } },
		rightFoot = { 0.6, 0.7, 0.7 },
		leftFoot = { -0.6, -0.1, 0.9 },
	},
	{ t = 1.21, ease = "in", right = { { 0.15, 1.7, -1 }, { 0, 0.9, -0.43 } } },
	{
		t = 1.26,
		ease = "lin",
		body = { 0, -1.1, -0.6, 0, 360, 0 },
		chest = { -42, 0, 0 },
		right = { { 0.15, 0.2, -1.65 }, { 0, -0.25, -0.97 } },
		rightFoot = { 0.75, 1, 1.1 },
		leftFoot = { -0.75, -0.9, 1.1 },
	},
	{
		t = 1.75,
		ease = "heavy",
		body = { 0, -1.2, -0.6, 0, 360, 0 },
		chest = { -46, 0, 0 },
	},
	{
		t = 2.2,
		body = { 0, -0.6, -0.2, 0, 350, 0 },
		chest = { -16, 0, 0 },
		rightFoot = { 0.7, 0.6, 0.6 },
		leftFoot = { -0.7, -0.6, 0.6 },
	},
})

---------------------------------------------------------------- scythe: wide reaping arcs led by the hook
guards.scythe = fill({
	body = { 0, -0.1, 0, 0, -16, 0 },
	chest = { 0, 10, 0 },
	right = { { 1.3, -0.35, -0.65 }, { 0.12, 0.98, 0.1 }, { -0.2, 0, -1 } },
	left = { { -1.3, -0.8, 0.1 }, { 0, -0.1, -1 } },
	rightFoot = { 0.5, 0.35, 0, -20 },
	leftFoot = { -0.5, -0.35 },
}, REST)
swing("scythe1", guards.scythe, {
	fx = "arc",
	radius = 8,
	thick = 2.2,
	tilt = 6,
	shake = 0.4,
	stop = 0.09,
	trail = 0.14,
	pitch = 0.85,
	lead = 0.05,
	burden = 0.55,
	push = { { 0.5, 12 } },
}, {
	{
		t = 0.24,
		body = { 0.1, -0.4, 0.1, 0, -36, 0 },
		chest = { -6, -30, 0 },
		right = { { 1.3, -0.1, -0.2 }, { 0.85, 0.25, 0.45 }, { 0.5, -0.1, -0.85 } },
		grip = 1,
		rightFoot = { 0.75, 0.6, 0, -30 },
	},
	{
		t = 0.42,
		body = { 0.15, -0.6, 0.2, -2, -44, 0 },
		chest = { -8, -36, 0 },
		right = { { 1.3, -0.1, 0.2 }, { 0.65, 0.1, 0.75 }, { 0.75, 0, -0.65 } },
	},
	{ t = 0.51, ease = "in", right = { { 0.95, -0.35, -0.9 }, { 0.92, -0.08, -0.4 }, { -0.4, 0, -0.92 } } },
	{
		t = 0.57,
		ease = "lin",
		body = { 0, -0.7, -0.2, -6, 8, 0 },
		chest = { -14, 18, 0 },
		right = { { 0.2, -0.4, -1.4 }, { 0.1, -0.12, -1 }, { -1, 0, -0.1 } },
		leftFoot = { -0.8, -0.9 },
	},
	{
		t = 0.7,
		ease = "out",
		body = { -0.1, -0.75, -0.25, -6, 34, 0 },
		chest = { -12, 34, 0 },
		right = { { -0.75, -0.3, -1 }, { -0.9, -0.05, -0.4 }, { -0.4, 0, 0.92 } },
	},
	{
		t = 0.95,
		ease = "out",
		body = { -0.1, -0.7, -0.2, -4, 42, 0 },
		right = { { -0.95, -0.2, -0.6 }, { -0.85, 0.05, 0.5 }, { 0.5, 0, 0.86 } },
	},
})
swing("scythe2", guards.scythe, {
	fx = "arc",
	radius = 8,
	thick = 2.2,
	tilt = 52,
	shake = 0.4,
	stop = 0.09,
	trail = 0.14,
	pitch = 0.95,
	lead = 0.05,
	burden = 0.55,
	push = { { 0.5, 12 } },
}, {
	{
		t = 0.26,
		body = { -0.1, -0.85, 0, -4, 34, 0 },
		chest = { -16, 34, 0 },
		right = { { -0.85, -0.55, -0.7 }, { -0.8, -0.3, 0.5 }, { -0.5, -0.2, -0.82 } },
		grip = 1,
		leftFoot = { -0.8, -0.5, 0, 30 },
	},
	{
		t = 0.43,
		body = { -0.1, -0.95, 0.1, -4, 40, 0 },
		right = { { -0.9, -0.6, -0.55 }, { -0.65, -0.3, 0.7 }, { -0.7, 0, -0.65 } },
	},
	{ t = 0.51, ease = "in", right = { { -0.4, -0.55, -1.2 }, { -0.8, -0.35, -0.5 }, { 0.5, -0.1, -0.85 } } },
	{
		t = 0.57,
		ease = "lin",
		body = { 0, -0.4, -0.2, 0, -4, 0 },
		chest = { -2, -10, 0 },
		right = { { 0.35, 0.1, -1.4 }, { 0.05, 0.15, -1 }, { 1, 0, 0.05 } },
		rightFoot = { 0.6, -0.9 },
	},
	{
		t = 0.72,
		ease = "out",
		body = { 0.1, 0.05, -0.2, 4, -30, 0 },
		chest = { 14, -32, 0 },
		right = { { 1.1, 1.15, -0.65 }, { 0.65, 0.75, 0 }, { 0.5, -0.4, 0.75 } },
		leftFoot = { -0.5, 0.4, 0.35 },
	},
	{
		t = 0.98,
		ease = "out",
		body = { 0.1, 0, -0.1, 4, -36, 0 },
		right = { { 1.15, 1.2, -0.4 }, { 0.55, 0.7, 0.45 }, { 0.6, -0.1, 0.75 } },
	},
})
swing("scythe3", guards.scythe, {
	fx = "whirl",
	radius = 9,
	thick = 2.4,
	tilt = 4,
	shake = 0.7,
	stop = 0.08,
	trail = 0.42,
	pitch = 0.75,
	lead = 0.02,
	burden = 0.4,
	rides = true,
	push = { { 0.4, 16 }, { 0.75, 16 } },
}, {
	{
		t = 0.28,
		body = { 0, -0.5, 0, 0, -60, 0 },
		chest = { -4, -30, 0 },
		right = { { 1.1, -0.1, -0.75 }, { 0.9, 0.05, 0.1 }, { 0.05, 0, -1 } },
		grip = 1,
		rightFoot = { 0.6, 0.3 },
		leftFoot = { -0.6, -0.3 },
	},
	{
		t = 0.5,
		ease = "in",
		body = { 0, -0.2, 0, -4, 100, 6 },
		chest = { -4, 10, 0 },
		right = { { 0.45, -0.1, -1.4 }, { 0.6, -0.05, -0.8 }, { -0.8, 0, -0.6 } },
		leftFoot = { -0.5, 0.2, 1 },
	},
	{ t = 0.82, ease = "lin", body = { 0, -0.1, 0, -4, 380, 6 } },
	{ t = 1.15, ease = "lin", body = { 0, -0.35, 0, -2, 640, 4 } },
	{ t = 1.45, ease = "out", body = { 0, -0.6, 0, 0, 740, 0 }, chest = { -8, 20, 0 }, leftFoot = { -0.7, -0.5 } },
})

---------------------------------------------------------------- sword and shield: nothing leaves the line of the shield
local ACROSS, DOWN = { 1, 0, 0.12 }, { 0, -1, 0 }
guards.sword_shield = fill({
	body = { 0, -0.3, 0, -2, -22, 0 },
	chest = { -4, 8, 0 },
	right = { { 1.35, -0.35, -0.4 }, { 0.05, 0.3, -0.95 } },
	left = { { -0.75, -0.05, -1 }, ACROSS, DOWN },
	rightFoot = { 0.65, 0.55, 0, -25 },
	leftFoot = { -0.55, -0.55 },
}, REST)
swing("sword_shield1", guards.sword_shield, {
	fx = "arc",
	radius = 5.5,
	thick = 1.8,
	tilt = 78,
	shake = 0.35,
	stop = 0.08,
	pitch = 0.95,
	push = { { 0.26, 14 } },
}, {
	{
		t = 0.18,
		body = { 0.1, -0.2, 0.1, 2, -32, 0 },
		chest = { 8, -18, 0 },
		right = { { 1.2, 1.4, 0 }, { 0.1, 0.75, 0.65 } },
		left = { { -0.5, 0.1, -1.15 }, ACROSS, DOWN },
	},
	{ t = 0.25, ease = "in", right = { { 1, 1.5, -0.7 }, { 0.05, 0.9, -0.45 } } },
	{
		t = 0.31,
		ease = "lin",
		body = { 0, -0.55, -0.35, -6, -2, 0 },
		chest = { -16, 10, 0 },
		right = { { 0.65, 0.05, -1.5 }, { 0, -0.15, -1 } },
		left = { { -0.95, -0.1, -0.85 }, ACROSS, DOWN },
		leftFoot = { -0.55, -1.2 },
	},
	{
		t = 0.44,
		ease = "out",
		body = { 0, -0.65, -0.4, -6, 6, 0 },
		right = { { 0.5, -0.65, -1.25 }, { -0.15, -0.6, -0.78 } },
	},
})
swing(
	"sword_shield2",
	guards.sword_shield,
	{ fx = "bash", radius = 5, tilt = 0, shake = 0.7, stop = 0.14, pitch = 0.7, push = { { 0.2, 34 } } },
	{
		{
			t = 0.16,
			body = { 0, -0.65, 0.25, -4, 26, 0 },
			chest = { -8, 22, 0 },
			right = { { 1.3, -0.5, -0.5 }, { 0.2, 0.5, -0.85 } },
			left = { { -1.15, -0.1, -0.35 }, { 0.8, 0, -0.5 }, DOWN },
			rightFoot = { 0.65, 0.9, 0, -25 },
		},
		{
			t = 0.26,
			ease = "in",
			body = { 0, -0.5, -0.75, -14, -34, 0 },
			chest = { -6, -26, 0 },
			right = { { 1.3, -0.2, 0.5 }, { 0.5, 0.4, -0.7 } },
			left = { { -0.1, 0.25, -1.95 }, ACROSS, DOWN },
			leftFoot = { -0.5, -1.5 },
			rightFoot = { 0.6, 0.95, 0.3 },
		},
		{ t = 0.42, ease = "out", body = { 0, -0.5, -0.8, -12, -36, 0 } },
	}
)
swing(
	"sword_shield3",
	guards.sword_shield,
	{ fx = "pierce", tilt = 0, shake = 0.8, stop = 0.13, pitch = 0.85, push = { { 0.42, 46 } } },
	{
		-- curls up behind the shield
		{
			t = 0.22,
			body = { 0, -1.05, 0.2, -6, -18, 0 },
			chest = { -14, -16, 0 },
			right = { { 1.35, 0.1, 0.45 }, { 0, 0.05, -1 }, { 0, -1, 0 } },
			left = { { -0.25, 0.1, -1.15 }, ACROSS, DOWN },
			rightFoot = { 0.7, 0.9, 0, -30 },
			leftFoot = { -0.6, -0.8 },
		},
		{ t = 0.39, body = { 0, -1.15, 0.3, -6, -36, 0 } },
		-- throws it open and drives the point through
		{
			t = 0.47,
			ease = "in",
			body = { 0, -0.75, -0.8, -12, 34, 0 },
			chest = { -8, 26, 0 },
			right = { { 0.15, 0.25, -2.15 }, { -0.05, -0.05, -1 }, { 0, -1, -0.3 } },
			left = { { -1.7, 0.1, 0.3 }, { 0.35, 0, -0.95 }, DOWN },
			rightFoot = { 0.5, -1.7 },
			leftFoot = { -0.6, 0.9, 0.2, 25 },
		},
		{ t = 0.75, ease = "out", body = { 0, -0.8, -0.85, -12, 36, 0 } },
	}
)

---------------------------------------------------------------- staff: conducted like a wand, finished like a tide
guards.staff = fill({
	body = { 0, -0.05, 0, 0, -14, 0 },
	chest = { 2, 8, 0 },
	right = { { 1.4, -0.35, -0.8 }, { 0, 1, -0.06 }, { 0, 0, -1 } },
	left = { { -1.05, 0.05, -0.95 }, { 0.2, 0.9, -0.3 }, { 0, 0.3, -1 } },
	rightFoot = { 0.5, 0.2, 0, -20 },
	leftFoot = { -0.45, -0.3 },
}, REST)
swing("staff1", guards.staff, {
	fx = "water",
	radius = 6.5,
	thick = 1.6,
	tilt = 30,
	shake = 0.2,
	stop = 0.06,
	trail = 0.16,
	pitch = 1.05,
	lead = 0.05,
	burden = 0.7,
}, {
	-- the tip draws a small circle before it is thrown forward
	{
		t = 0.14,
		body = { 0.05, -0.1, 0.1, 2, -24, 0 },
		chest = { 8, -20, 0 },
		right = { { 1.35, 0.75, -0.5 }, { 0.55, 0.8, 0.1 } },
		left = { { -1.5, 0.35, -0.5 }, { -0.3, 0.8, -0.5 }, { -0.5, 0.2, -0.8 } },
	},
	{ t = 0.26, ease = "lin", right = { { 1.15, 1.2, -0.2 }, { -0.1, 0.65, 0.75 } } },
	{ t = 0.32, ease = "lin", right = { { 1, 1.15, -0.9 }, { 0.1, 0.9, -0.4 } } },
	{
		t = 0.38,
		ease = "lin",
		body = { 0, -0.35, -0.3, -4, 14, 0 },
		chest = { -8, 18, 0 },
		right = { { 0.45, 0.35, -1.6 }, { -0.1, 0.12, -1 } },
		left = { { -1.6, 0.5, 0.35 }, { -0.8, 0.4, 0.2 }, { -1, 0, 0.4 } },
		rightFoot = { 0.45, -0.9 },
	},
	{ t = 0.56, ease = "out", chest = { -8, 28, 0 }, right = { { -0.1, 0.3, -1.45 }, { -0.75, 0.12, -0.62 } } },
})
swing("staff2", guards.staff, {
	fx = "water",
	radius = 7,
	thick = 1.8,
	tilt = -6,
	shake = 0.25,
	stop = 0.06,
	trail = 0.34,
	pitch = 1.2,
	lead = 0.04,
	burden = 0.7,
}, {
	-- twirled right round in front of the body, then swept across
	{
		t = 0.1,
		body = { 0, -0.2, 0, 0, 4, 0 },
		chest = { 0, 6, 0 },
		right = { { 0.55, 0.3, -1.45 }, { -0.97, 0.1, -0.2 }, { 0, 0, -1 } },
		left = { { -1.5, 0.5, 0 }, { -0.6, 0.7, 0 }, { -1, 0.2, 0 } },
	},
	{ t = 0.18, ease = "lin", right = { { 0.55, 0.3, -1.45 }, { -0.1, -0.97, -0.2 }, { 0, 0, -1 } } },
	{
		t = 0.26,
		ease = "lin",
		right = { { 0.6, 0.35, -1.4 }, { 0.97, 0, -0.2 }, { 0, 0, -1 } },
		chest = { 0, 14, 0 },
	},
	{
		t = 0.34,
		ease = "lin",
		right = { { 0.2, 0.5, -1.35 }, { 0, 0.97, -0.2 }, { 0, 0, -1 } },
		chest = { 0, 24, 0 },
	},
	{ t = 0.4, ease = "in", right = { { -0.3, 0.3, -1.4 }, { -0.85, 0.1, -0.5 } } },
	{
		t = 0.46,
		ease = "lin",
		body = { 0, -0.35, -0.3, -2, -8, 0 },
		chest = { -4, -8, 0 },
		right = { { 0.55, 0.25, -1.6 }, { 0, 0.05, -1 } },
		leftFoot = { -0.5, -1 },
	},
	{
		t = 0.64,
		ease = "out",
		body = { 0, -0.3, -0.3, 0, -24, 0 },
		chest = { 0, -28, 0 },
		right = { { 1.5, 0.4, -0.75 }, { 0.9, 0.2, -0.25 } },
	},
})
swing("staff3", guards.staff, {
	fx = "tide",
	radius = 11,
	thick = 2.4,
	tilt = 0,
	shake = 0.9,
	stop = 0.1,
	trail = 0.1,
	pitch = 0.8,
	lead = 0.04,
	burden = 0.3,
}, {
	{
		t = 0.2,
		body = { 0, -0.6, 0.05, -4, 0, 0 },
		chest = { -14, 0, 0 },
		right = { { 0.55, -0.35, -1.2 }, { 0, 1, -0.05 }, { -0.3, 0, -1 } },
		left = { { -0.35, 0.3, -1.2 }, { 0, 1, -0.05 }, { 0.3, 0, -1 } },
		rightFoot = { 0.6, 0.2 },
		leftFoot = { -0.6, -0.1 },
	},
	-- drawn up with the whole body, onto the toes
	{
		t = 0.48,
		body = { 0, 0.4, 0, 6, 0, 0 },
		chest = { 16, 0, 0 },
		right = { { 0.45, 1.6, -0.95 }, { 0, 1, 0.1 }, { -0.2, 0.4, -1 } },
		left = { { -0.35, 1.95, -0.85 }, { 0, 1, 0.1 }, { 0.2, 0.4, -1 } },
		rightFoot = { 0.45, 0.1, 0.55 },
		leftFoot = { -0.45, 0, 0.55 },
	},
	{ t = 0.54, body = { 0, 0.45, 0, 7, 0, 0 } },
	{
		t = 0.62,
		ease = "in",
		body = { 0, -0.75, -0.1, -4, 0, 0 },
		chest = { -18, 0, 0 },
		right = { { 0.45, -0.5, -1.35 }, { 0, 1, -0.08 }, { -0.3, 0, -1 } },
		left = { { -0.35, 0.1, -1.4 }, { 0, 1, -0.08 }, { 0.3, 0, -1 } },
		rightFoot = { 0.75, 0.3 },
		leftFoot = { -0.75, -0.2 },
	},
	{ t = 0.95, ease = "heavy", body = { 0, -0.85, -0.1, -4, 0, 0 } },
})

---------------------------------------------------------------- lute: really played, and danced to
local UP = { 0, 1, 0.1 }
local NECK = { { -1.55, 0.4, -0.85 }, { 0.93, -0.32, 0.05 }, UP }
local PICK = { -0.75, -0.1, -0.4 }
guards.lute = fill({
	body = { 0, -0.05, 0, 0, -10, 0 },
	chest = { 2, 6, -3 },
	right = { { 1.1, -0.15, -1.25 }, PICK, { -0.5, -0.8, -0.2 } },
	left = NECK,
	rightFoot = { 0.45, 0.15, 0, -15 },
	leftFoot = { -0.45, -0.2, 0, 15 },
}, REST)
swing(
	"lute1",
	guards.lute,
	{ fx = "music", radius = 7, tilt = 0, shake = 0.15, stop = 0.04, pitch = 1.1, note = 1, burden = 0.8 },
	{
		{
			t = 0.14,
			body = { 0.35, -0.1, 0, 0, 12, 7 },
			chest = { 6, 10, -8 },
			right = { { 1.2, 0.6, -1.15 }, PICK, { -0.5, -0.2, -0.8 } },
			rightFoot = { 0.95, 0.1, 0, -20 },
			leftFoot = { -0.2, 0.05, 0.35 },
		},
		{
			t = 0.3,
			ease = "in",
			body = { -0.35, -0.35, -0.2, -4, -16, -8 },
			chest = { -8, -10, 10 },
			right = { { 1, -0.85, -1.25 }, PICK, { -0.4, -0.9, -0.1 } },
			leftFoot = { -1, -0.45, 0, 20 },
		},
		{ t = 0.44, ease = "out", rightFoot = { 0.3, 0.3, 0.3 } },
	}
)
swing(
	"lute2",
	guards.lute,
	{ fx = "music", radius = 7, tilt = 0, shake = 0.15, stop = 0.04, pitch = 1.25, note = 2, burden = 0.8 },
	{
		-- the other way, stepping across
		{
			t = 0.14,
			body = { -0.45, -0.5, 0, -4, -30, -12 },
			chest = { -10, -20, 10 },
			right = { { 1.3, -1.2, -0.8 }, PICK, { -0.4, -0.9, -0.1 } },
			leftFoot = { -0.95, -0.2, 0, 20 },
			rightFoot = { 0, -0.5, 0.35 },
		},
		{
			t = 0.3,
			ease = "in",
			body = { 0.35, 0, -0.2, 4, 22, 8 },
			chest = { 10, 18, -10 },
			right = { { 1.25, 0.85, -1.15 }, PICK, { 0.2, 0.3, -1 } },
			rightFoot = { 0.75, -0.7, 0, -20 },
			leftFoot = { -0.5, 0.5, 0.5 },
		},
	}
)
swing("lute3", guards.lute, {
	fx = "whirl",
	radius = 6.5,
	thick = 1.8,
	tilt = -6,
	shake = 0.3,
	stop = 0.07,
	trail = 0.22,
	pitch = 0.95,
	note = 3,
	rides = true,
	lead = 0.02,
	burden = 0.8,
	push = { { 0.2, 14 } },
}, {
	-- a pirouette with the lute swung out at arm's length
	{
		t = 0.16,
		body = { 0, -0.35, 0, 0, 34, 0 },
		chest = { -4, 24, 0 },
		right = { { 1.3, 0.3, -0.9 }, { -0.5, 0.4, -0.7 } },
		left = { { -1.35, 0.1, -0.85 }, { 0.2, -0.15, -0.95 }, UP },
	},
	{
		t = 0.4,
		ease = "in",
		body = { 0, 0.1, 0, 0, -190, 4 },
		chest = { 0, 10, 0 },
		right = { { 1.75, 1.35, 0 }, { 0.3, 0.9, 0 }, { 1, 0.5, 0 } },
		left = { { -1.9, 0.35, -0.75 }, { -0.75, 0, -0.65 }, UP },
		rightFoot = { 0.75, -0.15, 1.1, -40 },
		leftFoot = { -0.15, 0, 0 },
	},
	{ t = 0.62, ease = "out", body = { 0, 0, 0, 0, -350, 0 }, rightFoot = { 0.6, 0.1, 0.4 } },
	{ t = 0.75, body = { 0, -0.1, 0, 0, -370, 0 }, left = NECK },
})
swing(
	"lute4",
	guards.lute,
	{ fx = "chord", radius = 12, tilt = 0, shake = 0.9, stop = 0.1, pitch = 0.8, note = 4, burden = 0.4 },
	{
		-- leans right back, one leg kicked up, arm wound to the sky
		{
			t = 0.3,
			body = { 0.1, -0.25, 0.35, 16, -12, 0 },
			chest = { 18, -10, -6 },
			right = { { 1.55, 1.85, -0.25 }, { -0.3, 0.6, -0.7 }, { 0.2, 1, 0 } },
			leftFoot = { -0.55, -1.25, 1.1 },
			rightFoot = { 0.45, 0.5, 0, -20 },
		},
		{ t = 0.46, body = { 0.1, -0.3, 0.45, 20, -14, 0 } },
		{
			t = 0.6,
			ease = "in",
			body = { -0.1, -0.75, -0.35, -10, 8, 0 },
			chest = { -24, 10, 4 },
			right = { { 1, -0.95, -1.5 }, PICK, { -0.4, -0.9, -0.1 } },
			leftFoot = { -0.85, -0.9, 0, 15 },
			rightFoot = { 0.7, 0.6, 0.2, -20 },
		},
		{
			t = 0.95,
			ease = "heavy",
			body = { -0.1, -0.85, -0.35, -12, 10, 0 },
			right = { { 1.4, -1.2, -0.7 }, PICK, { 0, -1, 0 } },
		},
	}
)

---------------------------------------------------------------- rapier: side on, all point
guards.rapier = fill({
	body = { 0, -0.35, 0, 0, 42, 0 },
	chest = { 0, 8, 0 },
	right = { { 0.45, 0.2, -1.5 }, { -0.05, 0.16, -1 }, { 0, -1, -0.3 } },
	left = { { -1.15, 1.35, 0.95 }, { -0.2, 0.9, 0.2 }, { 0, 0.4, 1 } },
	rightFoot = { 0.25, -0.75 },
	leftFoot = { -0.5, 0.8, 0, 70 },
}, REST)
swing(
	"rapier1",
	guards.rapier,
	{ fx = "pierce", tilt = 0, shake = 0.15, stop = 0.04, pitch = 1.35, push = { { 0.12, 22 } } },
	{
		{
			t = 0.1,
			body = { 0, -0.5, 0.25, 0, 40, 0 },
			right = { { 0.85, 0.05, -0.85 }, { -0.05, 0.1, -1 }, { 0, -1, -0.3 } },
			rightFoot = { 0.25, -0.9, 0.35 },
		},
		{
			t = 0.17,
			ease = "in",
			body = { 0, -0.85, -0.75, -8, 52, 0 },
			chest = { -6, 16, 0 },
			right = { { 0, 0.3, -2.75 }, { -0.02, 0, -1 }, { 0, -0.8, -0.8 } },
			left = { { -1, -0.1, 1.2 }, { -0.2, 0.1, 1 }, { 0, -0.3, 1 } },
			rightFoot = { 0.2, -2.2 },
			leftFoot = { -0.5, 1, 0, 70 },
		},
		{ t = 0.28, ease = "out", body = { 0, -0.9, -0.8, -8, 52, 0 } },
	}
)
swing(
	"rapier2",
	guards.rapier,
	{ fx = "pierce", tilt = 0, shake = 0.15, stop = 0.04, pitch = 1.5, push = { { 0.14, 22 } } },
	{
		-- the point slips under the guard before it goes in
		{
			t = 0.07,
			body = { 0, -0.6, -0.1, 0, 40, 0 },
			right = { { 0.5, -0.1, -1.4 }, { 0.45, -0.1, -0.88 }, { 0, -1, -0.2 } },
		},
		{
			t = 0.12,
			ease = "lin",
			right = { { 0.35, -0.5, -1.3 }, { 0, -0.5, -0.87 }, { 0, -1, 0 } },
			rightFoot = { 0.25, -1, 0.35 },
		},
		{
			t = 0.19,
			ease = "in",
			body = { 0, -1.1, -0.75, -14, 50, 0 },
			chest = { -10, 14, 0 },
			right = { { -0.1, -0.25, -2.7 }, { -0.03, 0.22, -1 }, { 0, -0.9, -0.6 } },
			left = { { -1, 0.3, 1.2 }, { -0.2, 0.2, 1 }, { 0, 0, 1 } },
			rightFoot = { 0.2, -2.2 },
		},
		{ t = 0.3, ease = "out", body = { 0, -1.15, -0.75, -14, 50, 0 } },
	}
)
swing("rapier3", guards.rapier, {
	fx = "arc",
	radius = 7,
	thick = 0.9,
	tilt = -50,
	shake = 0.2,
	stop = 0.05,
	trail = 0.12,
	pitch = 1.6,
	push = { { 0.16, 10 } },
}, {
	-- a whipped cut, up and away
	{
		t = 0.12,
		body = { 0, -0.65, 0, -4, 58, 0 },
		chest = { -8, 22, 0 },
		right = { { -0.65, -0.45, -1.3 }, { -0.8, -0.45, -0.3 } },
	},
	{
		t = 0.2,
		ease = "in",
		body = { 0, -0.3, -0.3, 0, 26, 0 },
		chest = { 2, -6, 0 },
		right = { { 0.55, 0.35, -1.75 }, { 0.05, 0.15, -1 } },
		rightFoot = { 0.3, -1.3 },
	},
	{
		t = 0.31,
		ease = "out",
		body = { 0, -0.15, -0.3, 4, 6, 0 },
		chest = { 8, -20, 0 },
		right = { { 1.55, 1.4, -0.65 }, { 0.6, 0.78, -0.15 } },
	},
})
swing(
	"rapier4",
	guards.rapier,
	{ fx = "pierce", tilt = 0, shake = 0.5, stop = 0.09, trail = 0.14, pitch = 1.05, push = { { 0.36, 60 } } },
	{
		-- a salute, then the whole body thrown behind the point
		{
			t = 0.16,
			body = { 0, -0.1, 0.2, 2, 46, 0 },
			right = { { 0.45, 0.95, -0.95 }, { 0, 1, -0.05 }, { 0, 0, -1 } },
			rightFoot = { 0.2, -0.1 },
			leftFoot = { -0.4, 0.5, 0, 70 },
		},
		{
			t = 0.33,
			body = { 0, -0.75, 0.45, 4, 34, 0 },
			right = { { 1.1, 0.35, -0.2 }, { -0.05, 0.02, -1 }, { 0, -1, 0 } },
			left = { { -0.8, 0.5, -1 }, { 0.2, 0.2, -1 } },
		},
		{
			t = 0.42,
			ease = "in",
			body = { 0, 0.15, -1.1, -34, 54, 0 },
			chest = { -8, 16, 0 },
			right = { { -0.1, 0.1, -3.1 }, { 0, -0.02, -1 }, { 0, -0.7, -0.9 } },
			left = { { -0.8, 0.1, 1.2 }, { -0.2, 0.1, 1 }, { 0, 0, 1 } },
			rightFoot = { 0.2, -0.6, 0.9 },
			leftFoot = { -0.3, 1.9, 1.1, 40 },
		},
		{
			t = 0.56,
			ease = "out",
			body = { 0, -0.6, -0.9, -14, 50, 0 },
			rightFoot = { 0.25, -2 },
			leftFoot = { -0.5, 0.9, 0, 60 },
		},
		{ t = 0.72, body = { 0, -0.75, -0.8, -10, 50, 0 } },
	}
)

---------------------------------------------------------------- claws: a big cat, mostly on all fours
guards.claws = fill({
	body = { 0, -0.95, 0.1, -38, 0, 0 },
	chest = { -14, 0, 0 },
	right = { { 0.85, -1.7, -1.75 }, { 0.05, 0.1, -1 }, { 0, -1, -0.1 } },
	left = { { -0.85, -1.2, -1.75 }, { -0.05, 0.2, -1 }, { 0, -1, -0.3 } },
	rightFoot = { 0.75, 0.1, 0, -20 },
	leftFoot = { -0.75, 0.5, 0, 20 },
}, REST)
local CROUCH = { 0, -1.35, 0.35, -62, 0, 0 }
local PAW = { { -0.75, -2.7, -1.6 }, { -0.05, 0.1, -1 }, { 0, -1, 0 } }
local swipe = {
	{
		t = 0.1,
		body = CROUCH,
		chest = { -6, -24, 10 },
		right = { { 1.7, -0.75, -1 }, { 0.6, 0.6, -0.4 } },
		left = PAW,
		rightFoot = { 0.75, 0.2, 0, -20 },
		leftFoot = { -0.7, 1.3, 0.25, 10 },
	},
	{
		t = 0.18,
		ease = "in",
		body = { 0, -1.25, -0.35, -56, 14, -10 },
		chest = { -2, 26, -8 },
		right = { { 0.15, -1, -2.75 }, { -0.45, 0, -0.9 }, { -0.7, -0.3, -0.5 } },
		rightFoot = { 0.7, -0.6 },
	},
	{
		t = 0.27,
		ease = "out",
		body = { -0.15, -1.3, -0.4, -58, 22, -12 },
		right = { { -0.9, -1.6, -2.2 }, { -0.85, -0.2, -0.45 }, { -0.5, -0.8, 0 } },
	},
}
swing(
	"claws1",
	guards.claws,
	{ fx = "claw", radius = 5, tilt = 24, shake = 0.2, stop = 0.04, pitch = 1.4, push = { { 0.06, 26 } } },
	swipe
)
local other = {}
for _, key in swipe do
	table.insert(other, flip(key))
end
swing(
	"claws2",
	guards.claws,
	{ fx = "claw", radius = 5, tilt = -24, shake = 0.2, stop = 0.04, pitch = 1.55, push = { { 0.06, 26 } } },
	other
)
swing("claws3", guards.claws, {
	fx = "wheel",
	radius = 5.5,
	tilt = 90,
	shake = 0.5,
	stop = 0.06,
	trail = 0.3,
	pitch = 1.15,
	rides = true,
	lead = 0,
	push = { { 0.12, 46 }, { 0.3, 30 } },
}, {
	{
		t = 0.12,
		body = { 0, -1.1, 0.3, -30, 0, 0 },
		chest = { -20, 0, 0 },
		right = { { 0.9, 0.4, -1.3 }, { 0.1, 0.5, -0.9 } },
		left = { { -0.9, 0.4, -1.3 }, { -0.1, 0.5, -0.9 } },
		rightFoot = { 0.55, -0.3, 0.7 },
		leftFoot = { -0.55, -0.3, 0.7 },
	},
	-- tucked into a ball, claws on the outside of the wheel
	{
		t = 0.24,
		ease = "in",
		body = { 0, 0.5, -0.2, -130, 0, 0 },
		chest = { -38, 0, 0 },
		right = { { 0.75, 1.3, -1.35 }, { 0, 0.85, -0.5 }, { 0, 0.5, -0.85 } },
		left = { { -0.75, 1.3, -1.35 }, { 0, 0.85, -0.5 }, { 0, 0.5, -0.85 } },
		rightFoot = { 0.5, -0.75, 1.35 },
		leftFoot = { -0.5, -0.75, 1.35 },
	},
	{ t = 0.42, ease = "lin", body = { 0, 0.45, -0.4, -310, 0, 0 } },
	{
		t = 0.52,
		ease = "lin",
		body = { 0, -0.6, -0.4, -392, 0, 0 },
		chest = { -24, 0, 0 },
		rightFoot = { 0.6, 0.2, 0.8 },
		leftFoot = { -0.6, 0.3, 0.8 },
	},
	{
		t = 0.64,
		ease = "out",
		body = { 0, -1.2, -0.2, -404, 0, 0 },
		chest = { -14, 0, 0 },
		right = { { 0.8, 0.2, -1.5 }, { 0.05, 0.6, -0.8 }, { 0, -0.6, -0.8 } },
		left = { { -0.8, 0.2, -1.5 }, { -0.05, 0.6, -0.8 }, { 0, -0.6, -0.8 } },
		rightFoot = { 0.7, 0.4, 0.85 },
		leftFoot = { -0.7, 0.5, 0.85 },
	},
})
swing(
	"claws4",
	guards.claws,
	{ fx = "maul", radius = 6, tilt = 38, shake = 0.6, stop = 0.09, trail = 0.12, pitch = 1, push = { { 0.14, 34 } } },
	{
		-- rears up on the hind legs, then both paws come down
		{
			t = 0.2,
			body = { 0, 0.55, 0.1, 10, 0, 0 },
			chest = { 20, 0, 0 },
			right = { { 1.55, 1.95, -0.1 }, { 0.25, 0.9, -0.2 }, { 0.3, 0.8, -0.5 } },
			left = { { -1.55, 1.95, -0.1 }, { -0.25, 0.9, -0.2 }, { -0.3, 0.8, -0.5 } },
			rightFoot = { 0.6, 0.3, 0.75 },
			leftFoot = { -0.6, 0.7, 0.95 },
		},
		{
			t = 0.33,
			ease = "in",
			body = { 0, -1.1, -0.4, -52, 0, 0 },
			chest = { -18, 0, 0 },
			right = { { -0.15, -1.5, -2.5 }, { -0.45, -0.3, -0.85 }, { -0.5, -0.8, -0.2 } },
			left = { { 0.15, -1.2, -2.6 }, { 0.45, -0.3, -0.85 }, { 0.5, -0.8, -0.2 } },
			rightFoot = { 0.75, -0.3 },
			leftFoot = { -0.75, 0.6 },
		},
		{
			t = 0.52,
			ease = "out",
			body = { 0, -1.35, -0.2, -60, 0, 0 },
			right = { { 0.95, -2.65, -2 }, { 0.2, 0.1, -1 }, { 0, -1, 0 } },
			left = { { -0.95, -2.65, -2 }, { -0.2, 0.1, -1 }, { 0, -1, 0 } },
		},
	}
)

---------------------------------------------------------------- daggers: flickers, one blade held backwards
guards.daggers = fill({
	body = { 0, -0.55, 0, -10, 24, 0 },
	chest = { -10, 4, 0 },
	right = { { 0.75, -0.05, -1.95 }, { -0.35, 0.35, -0.87 } },
	left = { { -0.95, -0.2, -1 }, { -0.35, -0.25, 0.9 }, { -0.5, -0.2, -0.9 } },
	rightFoot = { 0.5, -0.7 },
	-- the back heel is up, with the foot flat the shin was in the floor
	leftFoot = { -0.6, 0.6, 0, 40, 25 },
}, REST)
swing("daggers1", guards.daggers, {
	fx = "arc",
	radius = 4.2,
	thick = 0.8,
	tilt = 20,
	shake = 0.12,
	stop = 0.03,
	trail = 0.07,
	pitch = 1.6,
	push = { { 0.06, 14 } },
}, {
	{
		t = 0.06,
		body = { 0, -0.5, 0.1, -6, -8, 0 },
		chest = { -4, -24, 0 },
		right = { { 1.6, 0.55, -0.75 }, { 0.6, 0.35, -0.7 } },
	},
	{
		t = 0.13,
		ease = "in",
		body = { 0, -0.7, -0.35, -12, 34, 0 },
		chest = { -12, 24, 0 },
		right = { { 0.1, 0.15, -2 }, { -0.4, -0.05, -0.9 } },
		rightFoot = { 0.4, -1.2 },
	},
	{ t = 0.2, ease = "out", right = { { -0.75, -0.15, -1.4 }, { -0.95, -0.15, -0.2 } } },
})
swing("daggers2", guards.daggers, {
	fx = "arc",
	radius = 4.2,
	thick = 0.8,
	tilt = -14,
	shake = 0.12,
	stop = 0.03,
	trail = 0.07,
	pitch = 1.8,
	push = { { 0.06, 14 } },
}, {
	-- the reversed blade rips back across
	{
		t = 0.06,
		body = { 0, -0.75, -0.1, -14, -20, 0 },
		chest = { -14, -30, 0 },
		right = { { 1.2, -0.3, -0.4 }, { 0.2, 0.3, -0.9 } },
		left = { { 0.45, 0.3, -1.35 }, { 0.75, 0.1, 0.5 }, { 0.4, 0, -1 } },
	},
	{
		t = 0.13,
		ease = "in",
		body = { 0, -0.65, -0.35, -10, 18, 0 },
		chest = { -8, 16, 0 },
		left = { { -0.6, 0.25, -1.85 }, { 0.6, 0.05, -0.3 }, { -0.5, 0, -0.9 } },
		leftFoot = { -0.5, -0.4, 0, 20 },
	},
	{
		t = 0.2,
		ease = "out",
		chest = { -6, 34, 0 },
		left = { { -1.75, 0.35, -0.8 }, { -0.2, 0.05, -0.97 }, { -1, 0, 0 } },
	},
})
swing("daggers3", guards.daggers, {
	fx = "whirl",
	radius = 4.8,
	thick = 0.8,
	tilt = 8,
	shake = 0.2,
	stop = 0.04,
	trail = 0.16,
	pitch = 1.45,
	rides = true,
	lead = 0.01,
	push = { { 0.1, 22 } },
}, {
	{
		t = 0.08,
		body = { 0, -0.75, 0, -6, 50, 0 },
		chest = { -10, 24, 0 },
		right = { { -0.1, 0, -1.4 }, { -0.8, 0.1, -0.5 } },
		left = { { -0.6, -0.1, -1 }, { 0.5, 0, 0.7 }, { 0, 0, -1 } },
	},
	{
		t = 0.23,
		ease = "in",
		body = { 0, -0.35, -0.2, -6, -230, 8 },
		chest = { -4, -10, 0 },
		right = { { 1.85, 0.4, -0.55 }, { 0.75, 0.05, -0.6 } },
		left = { { -1.85, 0.2, -0.45 }, { -0.5, 0, 0.8 }, { -1, 0, 0 } },
		leftFoot = { -0.5, 0.5, 0.6 },
	},
	{ t = 0.38, ease = "out", body = { 0, -0.6, -0.2, -8, -350, 0 } },
})
swing("daggers4", guards.daggers, {
	fx = "cross",
	radius = 5,
	thick = 1.1,
	tilt = 42,
	shake = 0.45,
	stop = 0.08,
	trail = 0.12,
	pitch = 1.2,
	push = { { 0.12, 40 } },
}, {
	-- up and over, both points down
	{
		t = 0.18,
		body = { 0, 0.95, 0, 8, 10, 0 },
		chest = { 20, 0, 0 },
		right = { { 1.1, 2.1, -0.25 }, { 0.1, -0.3, -0.95 }, { 0.1, 1, 0 } },
		left = { { -1.1, 2.1, -0.25 }, { -0.1, -0.3, -0.95 }, { -0.1, 1, 0 } },
		rightFoot = { 0.5, 0.3, 1.5 },
		leftFoot = { -0.5, 0.7, 1.7 },
	},
	{
		t = 0.31,
		ease = "in",
		body = { 0, -1, -0.4, -22, 0, 0 },
		chest = { -24, 0, 0 },
		right = { { 0.35, -0.75, -1.95 }, { -0.1, -0.75, -0.65 }, { -0.1, -0.3, -1 } },
		left = { { -0.35, -0.75, -1.95 }, { 0.1, -0.75, -0.65 }, { 0.1, -0.3, -1 } },
		rightFoot = { 0.6, -0.9 },
		leftFoot = { -0.6, 0.6, 0.2 },
	},
	{ t = 0.5, ease = "out", body = { 0, -1.15, -0.4, -24, 0, 0 } },
})

ComboPoses(swing, guards)

-- the wind up of every weapon, it stays at its last key for as long as the button is down
local charges: { [string]: any } = {}
for kind, hold in ChargePoses(swing, guards) do
	local stages = (Timing[kind .. "_charge"] :: any).charge
	local first = fill(hold.keys[1], guards[kind])
	first.t, first.ease = 0.26, "out"
	local deep = fill(hold.keys[2], first)
	deep.t = stages[2]
	charges[kind] = {
		name = kind .. "_hold",
		tip = hold.tip,
		duration = stages[2],
		hit = stages[2],
		keys = { fill({ t = 0 }, guards[kind]), first, deep },
	}
end
Swings.charges = charges

-- the shield goes up and everything else gets behind it
local brace = fill({
	t = 0.12,
	ease = "out",
	body = { 0, -0.6, -0.1, -8, -30, 0 },
	chest = { -10, 6, 0 },
	right = { { 1.45, -0.6, -0.1 }, { 0.2, 0.35, -0.9 } },
	left = { { -0.1, 0.55, -1.55 }, ACROSS, DOWN },
	rightFoot = { 0.7, 0.8, 0, -30 },
	leftFoot = { -0.5, -0.8 },
}, guards.sword_shield)
Swings.brace = { name = "brace", duration = 0.12, hit = 0.1, keys = { fill({ t = 0 }, guards.sword_shield), brace } }

-- a guard is the weapon put between the blow and the body, low behind it. Without one of its own a weapon
-- only stands in its ready stance, which reads as nothing happening
local LOW = { 0, -0.6, 0.15, -8, -8, 0 }
local FRONT, BACK = { -0.6, -0.7 }, { 0.75, 0.7, 0, -30 }
local function behind(kind: string, right: any, left: any, grip: number?, body: any?): any
	local key = fill({
		t = 0.12,
		ease = "out",
		body = body or LOW,
		chest = { -10, 0, 0 },
		right = right,
		left = left,
		grip = grip or 0,
		rightFoot = BACK,
		leftFoot = FRONT,
	}, guards[kind])
	return { name = "brace", duration = 0.12, hit = 0.1, keys = { fill({ t = 0 }, guards[kind]), key } }
end

Swings.braces = {
	sword_shield = Swings.brace,
	-- the flat of the blade across the body, the free hand under its far end
	greatsword = behind(
		"greatsword",
		{ { 0.95, -0.35, -1.35 }, { -0.72, 0.69, -0.05 } },
		{ { -0.55, 0.6, -1.45 }, ACROSS, DOWN }
	),
	-- the haft level between both fists, the head out to the right
	hammer = behind(
		"hammer",
		{ { 0.6, 0.35, -1.45 }, { 0.98, 0.18, -0.05 } },
		{ { -0.6, 0.2, -1.45 }, { 0.2, 0, -1 } },
		1
	),
	-- the staff held level before the face, the head out to the left
	staff = behind(
		"staff",
		{ { 0.65, 0.6, -1.45 }, { -0.98, 0.18, 0 }, { 0, 0, -1 } },
		{ { -0.6, 0.5, -1.45 }, { 0.2, 0.9, -0.3 } },
		1
	),
	-- the shaft stands across the body, the blade hangs over the far shoulder
	scythe = behind(
		"scythe",
		{ { 0.35, 0.25, -1.45 }, { -0.42, 0.9, -0.05 }, { -0.9, -0.42, -0.1 } },
		{ { -0.3, -0.6, -1.3 }, { 0, -0.1, -1 } },
		1
	),
	blade = behind("blade", { { 0.6, 0, -1.45 }, { -0.65, 0.75, -0.1 } }, { { -0.6, 0.3, -1.35 }, ACROSS, DOWN }),
	daggers = behind(
		"daggers",
		{ { 0.2, 0.3, -1.45 }, { -0.62, 0.78, -0.1 } },
		{ { -0.2, 0.3, -1.4 }, { 0.62, 0.78, -0.1 }, { 0, 0, -1 } }
	),
	rapier = behind(
		"rapier",
		{ { 0.7, 0.05, -1.6 }, { -0.55, 0.83, -0.1 }, { 0, -1, -0.3 } },
		nil,
		0,
		{ 0, -0.55, 0.1, -4, 30, 0 }
	),
	claws = behind(
		"claws",
		{ { -0.25, 0.45, -1.4 }, { -0.5, 0.86, 0 }, { 0, 0, -1 } },
		{ { 0.25, 0.25, -1.55 }, { 0.5, 0.86, 0 }, { 0, 0, -1 } }
	),
	lute = behind(
		"lute",
		{ { 0.6, 0.45, -1.5 }, { -0.75, -0.1, -0.4 }, { -0.5, -0.8, -0.2 } },
		{ { -1.0, 1.0, -1.2 }, { 0.8, -0.6, 0.05 }, { 0, 1, 0.1 } }
	),
}

-- the weapons that have no swings of their own yet swing like the one they borrow from
for new, old in require("./WeaponStandIns").moves do
	guards[new] = guards[old]
	charges[new] = charges[old]
	Swings.braces[new] = Swings.braces[old]
	local borrowed = {}
	for id, one in moves do
		local rest = if string.sub(id, 1, #old) == old then string.sub(id, #old + 1) else ""
		if string.match(rest, "^%d+$") or string.match(rest, "^_air%d$") or rest == "_charge" then
			borrowed[new .. rest] = one
		end
	end
	for id, one in borrowed do
		moves[id] = one
	end
end

Swings.guards = guards
Swings.moves = moves

return Swings
