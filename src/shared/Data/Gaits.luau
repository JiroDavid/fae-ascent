--!strict
-- how the owner of every weapon stands around, walks and runs, in the same terms as Swings
-- Rules/Gait turns a Stride into steps, src/client/Locomotion plays them
--
-- rate is full cycles a second, stride is studs a foot travels on the ground, duty is the share of a cycle it stays there
-- lift, bob, sway, roll, twist are how far feet, body and hips move with every step
-- armR and armL swing the hands, heft lets a weapon lag behind the body, right, left and grip are where they hang
local Swings = require("./Swings")

export type Stride = {
	rate: number,
	stride: number,
	duty: number,
	lift: number,
	width: number,
	sink: number,
	bob: number,
	lean: number,
	roll: number,
	twist: number,
	sway: number,
	chest: { number },
	right: { any },
	left: { any },
	grip: number?,
	armR: number?,
	armL: number?,
	heft: number?,
	strum: number?,
	-- the tip of a weapon this long scrapes over the ground
	drag: number?,
	-- the weapon is set down with every second step like a walking stick
	stick: boolean?,
	-- feet never touch the ground
	hover: number?,
	-- hands are front paws, this is how far ahead they land
	paws: number?,
	-- how far the claws of those paws point outward
	splay: number?,
}
export type Act = { duration: number, keys: { any } }
export type Style = { idle: any, breath: number, strum: number?, acts: { Act }, walk: Stride, run: Stride }

local Gaits = {}
local styles: { [string]: Style } = {}
Gaits.styles = styles

local UP, DOWN, FORWARD = { 0, 1, 0 }, { 0, -1, 0 }, { 0, 0, -1 }
local ACROSS = { 1, 0, 0.12 }

local function fill(key: any, before: any): any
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

local LONG = {
	b = "body",
	c = "chest",
	r = "right",
	l = "left",
	g = "grip",
	rf = "rightFoot",
	lf = "leftFoot",
	e = "ease",
	t = "t",
}
local function long(key: any): any
	local out = {}
	for name, value in key do
		out[LONG[name]] = value
	end
	return out
end

-- an act starts and ends in the idle pose
local function act(idle: any, duration: number, keys: { any }): Act
	local whole = { fill({ t = 0 }, idle) }
	for _, key in keys do
		table.insert(whole, fill(long(key), whole[#whole]))
	end
	table.insert(whole, fill({ t = duration }, idle))
	return { duration = duration, keys = whole }
end

local function style(
	kind: string,
	guard: string,
	idle: any,
	breath: number,
	acts: { { any } },
	walk: Stride,
	run: Stride,
	strum: number?
)
	local base = fill(long(idle), Swings.guards[guard])
	base.t = 0
	local made = {}
	for _, entry in acts do
		table.insert(made, act(base, entry[1], entry[2]))
	end
	styles[kind] = { idle = base, breath = breath, strum = strum, acts = made, walk = walk, run = run }
end

---------------------------------------------------------------- blade: nothing special, everybody can hold one
style(
	"blade",
	"blade",
	{
		b = { 0, -0.05, 0, 0, -8, 0 },
		c = { -2, 6, 0 },
		r = { { 1.3, -0.65, -0.35 }, { 0.05, -0.35, -0.93 } },
		l = { { -1.35, -0.7, -0.2 }, { 0.2, -0.2, -1 } },
		rf = { 0.5, -0.1, 0, -12 },
		lf = { -0.5, 0.25, 0, 18 },
	},
	1,
	{
		{
			2.6,
			{
				{ t = 0.6, r = { { 0.7, 0.2, -1.3 }, { -0.55, 0.75, -0.35 } }, c = { 2, 14, 0 } },
				{ t = 1.6, r = { { 0.75, 0.25, -1.3 }, { -0.5, 0.8, -0.3 } }, c = { -6, 16, 0 } },
			},
		},
	},
	{
		rate = 1.75,
		stride = 2.1,
		duty = 0.46,
		lift = 0.45,
		width = 0.4,
		sink = -0.12,
		bob = 0.08,
		lean = -6,
		roll = 2,
		twist = 7,
		sway = 0.06,
		chest = { -2, 0, 0 },
		right = { { 1.35, -0.6, -0.2 }, { 0.1, -0.3, -0.95 } },
		left = { { -1.3, -0.5, -0.3 }, { 0, -0.3, -1 } },
		armR = 0.3,
		armL = 0.55,
	},
	{
		rate = 2.4,
		stride = 2.6,
		duty = 0.3,
		lift = 0.9,
		width = 0.3,
		sink = -0.3,
		bob = 0.18,
		lean = -20,
		roll = 3,
		twist = 10,
		sway = 0.05,
		chest = { -4, 0, 0 },
		right = { { 1.35, -0.45, 0.45 }, { 0.2, -0.05, 0.97 } },
		left = { { -1.15, -0.1, -0.5 }, { 0.1, 0.4, -0.9 } },
		armR = 0.2,
		armL = 0.75,
	}
)

---------------------------------------------------------------- greatsword: everything the body does is about that sword
-- it lies across the shoulder and not along the view of the camera behind him, which would hide it
local SHOULDERED = { { 0.95, 0.6, -0.8 }, { 0.58, 0.56, 0.6 } }
style(
	"greatsword",
	"greatsword",
	{
		b = { 0.05, -0.08, 0, 2, -10, 2 },
		c = { 3, 4, -3 },
		r = SHOULDERED,
		l = { { -1.15, -0.75, -0.25 }, { 0.8, -0.5, -0.2 } },
		rf = { 0.65, 0.05, 0, -22 },
		lf = { -0.6, -0.15, 0, 18 },
	},
	1.5,
	{
		{
			-- sets the tip down beside him, where it can be seen, and leans on it until the arm has had enough rest
			6.4,
			{
				{ t = 0.5, b = { 0.1, -0.2, 0.1, 3, -18, 0 }, r = { { 1, 0.75, -0.8 }, { 0.2, 0.75, 0.6 } } },
				{
					t = 0.95,
					e = "in",
					b = { 0, -0.5, 0, -10, -6, 0 },
					c = { -18, 4, 0 },
					r = { { 2, -0.4, -1 }, { 0.42, -0.44, -0.79 } },
					l = { { -1.35, -0.75, -0.55 }, { 0.6, -0.5, -0.6 } },
				},
				{
					t = 1.7,
					b = { 0.1, -0.3, -0.1, -8, 0, -4 },
					c = { -8, 0, 0 },
					r = { { 2.05, -0.4, -1 }, { 0.42, -0.44, -0.79 } },
				},
				{ t = 2.6, b = { 0.12, -0.4, -0.1, -10, 2, -5 }, c = { -14, 0, 0 } },
				{ t = 3.5, b = { 0.15, -0.28, -0.1, -7, -2, -5 }, c = { -6, 0, 0 } },
				{ t = 4.4, b = { 0.15, -0.5, -0.05, -10, -4, -5 }, c = { -16, 0, 0 } },
				{
					t = 5.1,
					e = "out",
					b = { 0.1, 0, 0.2, 8, -22, 3 },
					c = { 12, -10, 0 },
					r = { { 1.1, 0.95, -0.6 }, { 0.2, 0.92, 0.1 } },
					l = { { -1.15, -0.6, -0.25 }, { 0.6, -0.5, -0.4 } },
				},
				{
					t = 5.5,
					e = "in",
					b = { 0.1, -0.35, 0.05, 0, -14, 3 },
					r = SHOULDERED,
					l = { { -1.15, -0.75, -0.25 }, { 0.8, -0.5, -0.2 } },
				},
			},
		},
		{
			-- shrugs it higher up the shoulder and the knees feel it
			2,
			{
				{ t = 0.3, b = { 0.05, -0.35, 0, -3, -10, 3 } },
				{
					t = 0.6,
					e = "out",
					b = { 0, 0.05, 0, 3, -8, 0 },
					r = { { 0.85, 0.95, -0.85 }, { 0.16, 0.5, 0.85 } },
				},
				{ t = 0.85, e = "in", b = { 0.1, -0.4, 0, -2, -12, 5 }, r = SHOULDERED, c = { -4, 2, -5 } },
				{ t = 1.3, b = { 0.05, -0.1, 0, 2, -10, 2 } },
			},
		},
		{
			-- holds it out to check the edge, which takes the whole body leaning the other way
			4.2,
			{
				{ t = 0.6, b = { 0, -0.2, 0.1, 5, -20, 4 }, r = { { 1.2, 0.8, -0.4 }, { 0.3, 0.9, 0.2 } } },
				{
					t = 1.3,
					b = { -0.15, -0.25, 0.25, 9, 4, 6 },
					c = { 8, 8, 6 },
					r = { { 1.4, 0.35, -0.95 }, { 0.2, 0.35, -0.92 } },
					rf = { 0.65, -0.35, 0, -10 },
					lf = { -0.65, 0.55, 0, 30 },
				},
				{ t = 2.6, b = { -0.15, -0.35, 0.25, 8, 8, 6 }, r = { { 1.42, 0.2, -0.97 }, { 0.2, 0.22, -0.95 } } },
				{ t = 3.3, e = "out", b = { 0.1, -0.3, 0.1, 3, -18, 3 }, r = { { 1, 0.95, -0.7 }, { 0.2, 0.8, 0.5 } } },
			},
		},
	},
	{
		rate = 1.5,
		stride = 2.3,
		duty = 0.5,
		lift = 0.45,
		width = 0.55,
		sink = -0.22,
		bob = 0.13,
		lean = -5,
		roll = 5,
		twist = 9,
		sway = 0.16,
		chest = { 1, 4, -3 },
		right = SHOULDERED,
		left = { { -1.4, -0.55, -0.15 }, { 0, -0.3, -1 } },
		armL = 0.6,
		heft = 0.1,
	},
	{
		-- the sword ploughs along behind, the free arm swings
		rate = 2,
		stride = 2.8,
		duty = 0.38,
		lift = 0.8,
		width = 0.45,
		sink = -0.35,
		bob = 0.24,
		lean = -26,
		roll = 5,
		twist = 8,
		sway = 0.14,
		chest = { -8, -30, 0 },
		right = { { 1.4, -0.9, 0 }, { 0.38, -0.35, 0.86 }, { -0.9, -0.4, 0.2 } },
		left = { { -1.55, -0.3, -0.95 }, { 0.2, 0.2, -1 } },
		armL = 0.35,
		heft = 0.12,
		drag = 5.8,
	}
)

---------------------------------------------------------------- daggers: low, quiet and never facing you squarely
-- one blade up beside the shoulder, the other low and turned round: from behind they stand out on both sides
local LOW_R = { { 1.5, 0.15, -0.95 }, { 0.72, 0.65, -0.25 } }
local LOW_L = { { -1.35, -0.6, -0.15 }, { -0.78, -0.3, 0.55 }, { -0.3, -0.5, -0.8 } }
local function spin(from: number, at: { number }): { any }
	local out = {}
	for i = 1, 12 do
		local a = math.rad(i * 90)
		table.insert(
			out,
			{ t = from + i * 0.07, e = "lin", r = { at, { 0.1, -math.sin(a), -math.cos(a) }, { 1, 0, 0 } } }
		)
	end
	return out
end
local twirl = { { t = 0.4, r = { { 1.2, 0.05, -1.35 }, FORWARD, { 1, 0, 0 } }, c = { -8, 8, 0 } } } :: { any }
for _, key in spin(0.45, { 1.2, 0.05, -1.35 }) do
	table.insert(twirl, key)
end
table.insert(twirl, { t = 1.7, r = { { 0.95, 0.2, -1.5 }, { -0.5, 0.8, -0.3 } }, c = { -6, 12, 0 } })
table.insert(twirl, { t = 2.2, r = LOW_R })
style(
	"daggers",
	"daggers",
	{
		b = { 0.12, -0.28, 0, -7, 22, 0 },
		c = { -8, 2, -3 },
		r = LOW_R,
		l = LOW_L,
		rf = { 0.5, -0.35, 0, -5 },
		lf = { -0.4, 0.45, 0, 45 },
	},
	0.6,
	{
		{ 2.6, twirl },
		{
			-- sinks to the floor, listens, looks over both shoulders
			5.2,
			{
				{
					t = 0.6,
					b = { 0, -1.25, 0, -22, 10, 0 },
					c = { -16, 0, 0 },
					r = { { 1.06, -1.65, -1.4 }, { -0.95, -0.05, -0.3 } },
					l = { { -1.95, -1.15, -0.75 }, { -0.6, 0.2, 0.75 } },
					rf = { 0.65, -0.7 },
					lf = { -0.5, 0.95, 0.1, 30 },
				},
				{ t = 1.5, c = { -12, 46, 0 } },
				{ t = 2.3, c = { -12, 50, 0 } },
				{ t = 2.9, c = { -12, -46, 0 } },
				{ t = 4, c = { -14, -50, 0 } },
				{ t = 4.5, b = { 0, -1.15, 0, -20, 10, 0 }, c = { -14, 0, 0 } },
			},
		},
		{
			-- one blade wiped along the other
			2.8,
			{
				{
					t = 0.5,
					c = { -14, 0, 0 },
					r = { { 0.5, 0.1, -1.3 }, { -0.8, 0.1, -0.55 } },
					l = { { -0.62, 0, -1.26 }, { 0.8, 0.5, -0.3 } },
				},
				{
					t = 0.9,
					e = "in",
					r = { { 0.95, -0.15, -1.25 }, { -0.8, 0.3, -0.5 } },
					l = { { -0.95, -0.3, -1.1 }, { 0.8, 0.5, -0.3 } },
				},
				{
					t = 1.4,
					r = { { 0.45, 0.15, -1.3 }, { -0.8, 0.13, -0.5 } },
					l = { { -0.63, 0, -1.22 }, { 0.8, 0.5, -0.3 } },
				},
				{
					t = 1.7,
					e = "in",
					r = { { 1.5, -0.1, -1 }, { 0.2, 0.3, -0.9 } },
					l = { { -1.3, -0.3, -0.8 }, { -0.2, 0.3, -0.9 } },
				},
			},
		},
	},
	{
		-- one foot in front of the other and a head that never moves up or down
		rate = 1.7,
		stride = 2.6,
		duty = 0.5,
		lift = 0.5,
		width = 0.12,
		sink = -0.75,
		bob = 0.015,
		lean = -17,
		roll = 1,
		twist = 13,
		sway = 0.03,
		chest = { -10, 0, 0 },
		right = { { 1.55, -0.75, -0.25 }, { 0.75, -0.05, 0.62 }, { 0.3, -0.5, -0.8 } },
		left = { { -1.55, -0.75, -0.25 }, { -0.75, -0.05, 0.62 }, { -0.3, -0.5, -0.8 } },
		armR = 0.28,
		armL = 0.28,
	},
	{
		-- folded forward, arms left behind, the two blades spread like the wings of a swift
		rate = 2.9,
		stride = 2.8,
		duty = 0.27,
		lift = 0.85,
		width = 0.22,
		sink = -0.6,
		bob = 0.05,
		lean = -44,
		roll = 1,
		twist = 8,
		sway = 0.02,
		chest = { -6, 0, 0 },
		right = { { 1.9, -0.1, -0.35 }, { 0.8, 0.42, 0.43 }, { 0.3, -0.9, 0 } },
		left = { { -1.9, -0.1, -0.35 }, { -0.8, 0.42, 0.43 }, { -0.3, -0.9, 0 } },
		armR = 0.05,
		armL = 0.05,
	}
)

---------------------------------------------------------------- claws: a cat that can stand up when it feels like it
local FLAT = { 0, 0.05, -1 }
local function paw(x: number, y: number, z: number): { any }
	return { { x, y, z }, FLAT, DOWN }
end
local function lick(t: number): { any }
	return {
		{ t = t, r = { { 0.35, 0.1, -1.55 }, { -0.2, 0.9, -0.3 }, { 0, 0, -1 } }, c = { 6, 6, 4 } },
		{ t = t + 0.28, r = { { 0.3, 0.42, -1.45 }, { -0.2, 0.9, -0.1 }, { 0, 0, -1 } }, c = { -2, 6, 4 } },
	}
end
local sit = {
	{
		t = 0.45,
		b = { 0, -1, 0, -44, 0, 0 },
		c = { -8, 0, 0 },
		r = paw(0.45, -2.6, -1.8),
		l = paw(-0.45, -2.6, -1.8),
		rf = { 0.75, -0.1, 0, -20 },
		lf = { -0.75, -0.1, 0, 20 },
	},
	{
		t = 1,
		b = { 0, -1.55, 0.3, -30, 0, 0 },
		c = { 10, 0, 0 },
		r = paw(0.35, -2.6, -1.45),
		l = paw(-0.35, -2.6, -1.45),
		rf = { 0.85, -0.35, 0, -25 },
		lf = { -0.85, -0.35, 0, 25 },
	},
	{ t = 2.4, c = { 12, 22, 0 } },
	{ t = 3.2, c = { 10, -18, 0 } },
} :: { any }
for i = 0, 3 do
	for _, key in lick(3.8 + i * 0.56) do
		table.insert(sit, key)
	end
end
for _, key in
	{
		{ t = 6.5, r = paw(0.35, -2.6, -1.45), c = { 10, 0, 0 } },
		{ t = 8, c = { 12, 16, 0 } },
		{ t = 8.6, b = { 0, -1, 0, -44, 0, 0 }, c = { -8, 0, 0 } },
	} :: { any }
do
	table.insert(sit, key)
end
style(
	"claws",
	"claws",
	{
		b = { 0, -0.55, 0.05, -20, 6, 0 },
		c = { -12, -4, 0 },
		r = { { 1.1, -1.05, -0.95 }, { -0.05, -0.75, -0.65 } },
		l = { { -1.05, -0.95, -1 }, { 0.05, -0.75, -0.65 } },
		rf = { 0.65, -0.15, 0, -18 },
		lf = { -0.65, 0.3, 0, 22 },
	},
	1.3,
	{
		-- sits down on all fours and washes a paw
		{ 9.4, sit },
		{
			-- front paws out, tail end up, then claws dragged back through the dirt
			4.4,
			{
				{
					t = 0.5,
					b = { 0, -1, 0, -60, 0, 0 },
					c = { -10, 0, 0 },
					r = paw(0.5, -2.6, -2.1),
					l = paw(-0.5, -2.6, -2.1),
				},
				{
					t = 1.4,
					b = { 0, -0.75, 0.75, -96, 0, 0 },
					c = { 22, 0, 0 },
					r = paw(0.6, -2.65, -2.5),
					l = paw(-0.6, -2.65, -2.5),
					rf = { 0.7, 0.75 },
					lf = { -0.7, 0.75 },
				},
				{ t = 2.4, b = { 0, -0.7, 0.8, -98, 0, 0 }, c = { 28, 0, 0 } },
				{ t = 2.9, r = paw(0.55, -2.6, -1.8) },
				{ t = 3.3, l = paw(-0.55, -2.6, -1.8) },
				{ t = 3.7, b = { 0, -1, 0.1, -48, 0, 0 }, c = { -6, 0, 0 } },
			},
		},
		{
			-- something moved over there
			2.6,
			{
				{ t = 0.18, e = "out", b = { 0, -0.95, 0, -34, 0, 0 }, c = { -6, 30, 0 } },
				{ t = 0.9, c = { -6, 34, 6 } },
				{ t = 1.1, e = "out", c = { -6, -30, 0 } },
				{ t = 1.9, c = { -6, -34, -6 } },
			},
		},
	},
	{
		-- hunched and rolling from paw to paw
		rate = 1.9,
		stride = 2.5,
		duty = 0.46,
		lift = 0.55,
		width = 0.3,
		sink = -0.75,
		bob = 0.07,
		lean = -32,
		roll = 4,
		twist = 14,
		sway = 0.1,
		chest = { -6, 0, 0 },
		right = { { 1.2, -1.05, -1.05 }, { 0.6, -0.55, -0.6 }, { 0, -0.7, 0.7 } },
		left = { { -1.2, -1.05, -1.05 }, { -0.6, -0.55, -0.6 }, { 0, -0.7, 0.7 } },
		armR = 0.35,
		armL = 0.35,
	},
	{
		-- a real gallop on all fours
		rate = 2.3,
		stride = 2.7,
		duty = 0.3,
		lift = 0.7,
		width = 0.46,
		sink = -0.78,
		bob = 0.17,
		lean = -69,
		roll = 0,
		twist = 0,
		sway = 0,
		chest = { 0, 0, 0 },
		right = paw(1.2, -2.5, 0),
		left = paw(-1.2, -2.5, 0),
		paws = 1.6,
		splay = 0.75,
	}
)
-- anybody else who puts the claws on stays on two legs
style("fists", "claws", {
	b = { 0, -0.2, 0, -5, 14, 0 },
	c = { -6, 0, 0 },
	r = { { 1.2, -0.55, -0.75 }, { -0.1, -0.2, -0.95 } },
	l = { { -1, -0.2, -1.1 }, { 0.1, 0.1, -0.95 } },
	rf = { 0.5, 0.3, 0, -25 },
	lf = { -0.5, -0.35, 0, 10 },
}, 1, {}, styles.blade.walk, styles.blade.run)
for _, name in { "walk", "run" } do
	local copy = table.clone((styles.fists :: any)[name])
	copy.right = { { 1.2, -0.35, -0.5 }, { 0, -0.1, -1 } }
	copy.left = { { -1.2, -0.35, -0.5 }, { 0, -0.1, -1 } }
	copy.armR, copy.armL = 0.5, 0.5
	(styles.fists :: any)[name] = copy
end

---------------------------------------------------------------- rapier: very straight, one hand on the hip. Behind the back it would go through a cloak
local BACK_HAND = { { -1.25, -0.62, 0.02 }, { 0.95, 0.1, 0.1 }, { 0, -0.6, 0.6 } }
style(
	"rapier",
	"rapier",
	{
		b = { 0.1, 0, 0, 2, 18, -2 },
		c = { 4, -6, 2 },
		r = { { 1.3, -0.6, -0.5 }, { -0.1, -0.4, -0.91 } },
		l = BACK_HAND,
		rf = { 0.25, -0.3 },
		lf = { -0.25, 0.3, 0, 55 },
	},
	0.8,
	{
		{
			-- a salute, whether you earned it or not
			2.8,
			{
				{ t = 0.5, r = { { 0.35, 0.45, -1.15 }, { 0, 1, 0.05 }, FORWARD }, c = { 6, 0, 0 } },
				{ t = 1.3, r = { { 0.35, 0.5, -1.1 }, { 0, 1, 0.05 }, FORWARD }, c = { -4, 0, 0 } },
				{ t = 1.55, e = "in", r = { { 1.45, 0, -0.8 }, { 0.75, 0.1, -0.65 } } },
				{ t = 1.9, r = { { 1.45, -0.45, -0.6 }, { 0.4, -0.4, -0.8 } }, c = { 4, -14, 0 } },
			},
		},
		{
			-- bounces on the toes, two little thrusts at nobody
			2.4,
			{
				{
					t = 0.3,
					b = { 0, -0.35, 0, 0, 40, 0 },
					r = { { 0.7, 0.05, -1.2 }, { 0, 0, -1 } },
					rf = { 0.25, -0.7 },
				},
				{ t = 0.45, e = "in", r = { { 0.35, 0.15, -2 }, FORWARD } },
				{ t = 0.75, r = { { 0.7, 0.05, -1.2 }, { 0, 0, -1 } }, b = { 0, -0.15, 0, 0, 40, 0 } },
				{ t = 0.9, e = "in", r = { { 0.35, 0.3, -2 }, FORWARD }, b = { 0, -0.35, 0, 0, 40, 0 } },
				{ t = 1.4, r = { { 0.8, 0.1, -1.1 }, { 0, 0.3, -1 } } },
			},
		},
	},
	{
		rate = 1.75,
		stride = 2.1,
		duty = 0.42,
		lift = 0.35,
		width = 0.16,
		sink = -0.08,
		bob = 0.08,
		lean = -1,
		roll = 1,
		twist = 8,
		sway = 0.03,
		chest = { 4, 0, 0 },
		right = { { 1.72, -0.5, -0.35 }, { 0.74, -0.4, -0.54 } },
		left = BACK_HAND,
		armR = 0.15,
	},
	{
		-- long floating leaps, the ground is only there for pushing off
		rate = 1.85,
		stride = 2.6,
		duty = 0.22,
		lift = 1.05,
		width = 0.18,
		sink = -0.15,
		bob = 0.4,
		lean = -17,
		roll = 1,
		twist = 9,
		sway = 0.02,
		chest = { 2, 0, 0 },
		-- the blade stands up behind the shoulder like a mast
		right = { { 1.4, -0.05, 0.1 }, { 0.36, 0.9, 0.24 } },
		left = { { -1.25, 0, -0.4 }, { -0.1, 0.1, -1 } },
		armR = 0.1,
		armL = 0.6,
	}
)

---------------------------------------------------------------- staff: calm, the staff does the standing
local PLANTED = { { 1.2, -0.5, -0.9 }, UP, FORWARD }
style(
	"staff",
	"staff",
	{
		b = { 0.06, 0, 0, 0, -8, -1 },
		c = { 2, 4, 0 },
		r = PLANTED,
		l = { { -0.65, -0.35, -0.95 }, { 0.85, 0.35, -0.3 } },
		rf = { 0.38, 0, 0, -12 },
		lf = { -0.38, 0.12, 0, 14 },
	},
	1,
	{
		{
			-- lifts the staff and lets the light at the top wake up
			3.6,
			{
				{ t = 0.7, b = { 0, 0.05, 0, 3, -8, 0 }, c = { 12, 0, 0 }, r = { { 0.75, 0.5, -1.2 }, UP, FORWARD } },
				{
					t = 1.2,
					l = { { -0.5, 1.2, -1.2 }, { 0.4, 0.8, -0.3 }, { 0.5, 0, -0.8 } },
					r = { { 0.6, 0.65, -1.2 }, UP, FORWARD },
				},
				{ t = 2.3, l = { { -0.3, 1.35, -1.25 }, { 0.5, 0.8, -0.3 }, { 0.5, 0, -0.8 } } },
				{ t = 3, e = "in", r = PLANTED, l = { { -0.65, -0.2, -1 }, { 0.85, 0.35, -0.3 } }, c = { -4, 2, 0 } },
			},
		},
		{
			-- both hands on the wood, head down for a moment
			5,
			{
				{
					t = 0.9,
					b = { 0, -0.08, 0, -3, 0, 0 },
					c = { -10, 0, 0 },
					r = { { 0.55, -0.5, -1.2 }, UP, { -0.6, 0, -0.8 } },
					l = { { -0.38, 0.04, -1.33 }, { 0.2, 1, 0 }, { 0.6, 0, -0.8 } },
				},
				{ t = 2.4, c = { -16, 0, 0 } },
				{ t = 3.8, c = { -12, 0, 0 } },
			},
		},
	},
	{
		rate = 1.5,
		stride = 2,
		duty = 0.54,
		lift = 0.3,
		width = 0.3,
		sink = -0.08,
		bob = 0.05,
		lean = -2,
		roll = 1,
		twist = 5,
		sway = 0.05,
		chest = { 2, 0, 0 },
		right = PLANTED,
		left = { { -1.2, -0.45, -0.4 }, { 0.2, -0.1, -1 } },
		armL = 0.35,
		stick = true,
	},
	{
		rate = 2.3,
		stride = 2.5,
		duty = 0.32,
		lift = 0.7,
		width = 0.28,
		sink = -0.25,
		bob = 0.14,
		lean = -15,
		roll = 2,
		twist = 8,
		sway = 0.04,
		chest = { 0, 0, 0 },
		-- carried level across the body, the ring end shows far out beside him from behind
		right = { { 1.35, -0.4, -0.85 }, { 0.93, 0.26, 0.24 }, { 0, -0.6, -0.8 } },
		left = { { -1.05, -0.1, -0.7 }, { 0.5, 0.4, -0.7 } },
		armR = 0.25,
		armL = 0.55,
	}
)

---------------------------------------------------------------- scythe: walking is for other people
style(
	"scythe",
	"scythe",
	{
		b = { 0.15, -0.12, 0, -3, -18, -4 },
		c = { -10, 8, -4 },
		r = { { 1.4, -0.7, -0.55 }, { 0.06, 1, 0.04 }, { -0.2, 0, -1 } },
		l = { { -1.2, -0.85, 0.05 }, { 0.1, -0.5, -0.8 } },
		rf = { 0.4, 0.2, 0, -25 },
		lf = { -0.4, -0.15, 0, 10 },
	},
	0.7,
	{
		{
			-- the feet leave the ground for a while
			6,
			{
				{ t = 0.5, b = { 0, -0.3, 0, -4, -10, 0 }, c = { -14, 0, 0 } },
				{
					t = 1.4,
					e = "out",
					b = { 0, 0.75, 0, 4, 0, 0 },
					c = { 10, 0, 0 },
					r = { { 1.4, 0.25, -0.5 }, { 0.2, 0.95, 0.1 }, { -0.2, 0, -1 } },
					l = { { -1.25, 0.15, -0.95 }, { -0.1, 0.8, -0.5 }, { 0, 0.4, -1 } },
					rf = { 0.28, 0.35, 0.95 },
					lf = { -0.28, 0.6, 1.3 },
				},
				{
					t = 2.6,
					b = { 0, 0.6, 0, 2, 8, 2 },
					l = { { -1.15, 0.5, -1.1 }, { 0.1, 0.9, -0.3 }, { 0, 0.4, -1 } },
				},
				{
					t = 3.8,
					b = { 0, 0.8, 0, 4, -6, -2 },
					l = { { -1.2, 0.3, -1 }, { -0.1, 0.8, -0.5 }, { 0, 0.4, -1 } },
				},
				{
					t = 4.9,
					b = { 0, -0.1, 0, -4, -14, 0 },
					c = { -12, 0, 0 },
					rf = { 0.4, 0.2, 0, -25 },
					lf = { -0.4, -0.15, 0, 10 },
				},
			},
		},
		{
			-- a quiet laugh about something
			3,
			{
				{ t = 0.5, c = { -18, 14, -10 }, l = { { -0.15, 0.75, -1.1 }, { 0.6, 0.7, 0 } } },
				{ t = 0.75, c = { -12, 14, -10 }, b = { 0.15, -0.06, 0, -3, -18, -4 } },
				{ t = 1, c = { -20, 14, -10 }, b = { 0.15, -0.16, 0, -3, -18, -4 } },
				{ t = 1.25, c = { -12, 14, -10 }, b = { 0.15, -0.06, 0, -3, -18, -4 } },
				{ t = 1.5, c = { -20, 14, -10 }, b = { 0.15, -0.16, 0, -3, -18, -4 } },
				{ t = 2.1, c = { -14, 12, -8 } },
			},
		},
	},
	{
		rate = 0.55,
		stride = 0,
		duty = 0.5,
		lift = 0,
		width = 0.26,
		sink = 0.3,
		bob = 0.09,
		lean = -10,
		roll = 1.5,
		twist = 2,
		sway = 0.05,
		chest = { -4, 0, 0 },
		right = { { 1.4, -0.1, -0.75 }, { 0.26, 0.96, 0.06 }, { -0.9, 0.25, -0.3 } },
		left = { { -1.3, -0.7, 0.1 }, { -0.2, -0.5, -0.8 } },
		heft = 0.06,
		hover = 0.42,
	},
	{
		rate = 0.8,
		stride = 0,
		duty = 0.5,
		lift = 0,
		width = 0.2,
		sink = 0.25,
		bob = 0.12,
		lean = -40,
		roll = 3,
		twist = 2,
		sway = 0.06,
		chest = { 6, 0, 0 },
		right = { { 1.35, -0.2, 0.1 }, { 0.3, 0.4, 0.87 }, { 0.2, -0.9, 0.3 } },
		left = { { -1.4, -0.35, 0.3 }, { -0.2, -0.1, 0.97 } },
		heft = 0.08,
		hover = 0.75,
	}
)

---------------------------------------------------------------- lute: always half way into a song
local NECK = { { -1.55, 0.4, -0.85 }, { 0.93, -0.32, 0.05 }, { 0, 1, 0.1 } }
local PICK = { -0.75, -0.1, -0.4 }
local HUM = { { 1.1, -0.35, -1.25 }, PICK, { -0.5, -0.8, -0.2 } }
style(
	"lute",
	"lute",
	{
		b = { 0.08, -0.04, 0, 0, -12, 2 },
		c = { 3, 6, -4 },
		r = HUM,
		l = NECK,
		rf = { 0.45, 0.1, 0, -20 },
		lf = { -0.4, -0.25, 0, 12 },
	},
	1.2,
	{
		{
			-- a spin on one heel and a big last chord
			2.6,
			{
				{ t = 0.35, b = { 0, -0.3, 0, -2, 26, 0 }, c = { -4, 12, 0 }, lf = { -0.45, 0.2 } },
				{ t = 0.75, e = "out", b = { 0, 0, 0, 2, -34, 4 }, c = { 10, -8, -6 }, lf = { -0.2, -0.7, 0.45, 0 } },
				{ t = 1.1, r = { { 1.5, 1.5, -0.6 }, { -0.4, 0.7, -0.5 } } },
				{
					t = 1.3,
					e = "in",
					r = { { 1, -0.85, -1.2 }, PICK, { -0.4, -0.9, -0.1 } },
					c = { -8, 4, 4 },
					lf = { -0.5, -0.4 },
				},
				{ t = 1.8, r = { { 1.5, -0.4, -0.9 }, { 0.1, 0.1, -1 } } },
			},
		},
		{
			-- one ear on the strings while tuning
			3.4,
			{
				{ t = 0.6, c = { -10, 26, 14 }, b = { 0.05, -0.1, 0, -2, 0, 4 } },
				{ t = 1.2, r = { { 1, -0.1, -1.3 }, PICK, { -0.5, -0.8, -0.2 } } },
				{ t = 1.4, e = "in", r = { { 1, -0.6, -1.25 }, PICK, { -0.5, -0.8, -0.2 } } },
				{ t = 2.1, r = { { 1, -0.1, -1.3 }, PICK, { -0.5, -0.8, -0.2 } } },
				{ t = 2.3, e = "in", r = { { 1, -0.6, -1.25 }, PICK, { -0.5, -0.8, -0.2 } } },
			},
		},
	},
	{
		-- more skipping than walking
		rate = 1.45,
		stride = 2,
		duty = 0.4,
		lift = 0.6,
		width = 0.3,
		sink = -0.06,
		bob = 0.2,
		lean = -2,
		roll = 6,
		twist = 15,
		sway = 0.14,
		chest = { 4, 4, -2 },
		right = HUM,
		left = NECK,
		strum = 0.16,
	},
	{
		rate = 2.1,
		stride = 2.6,
		duty = 0.28,
		lift = 0.95,
		width = 0.24,
		sink = -0.15,
		bob = 0.32,
		lean = -11,
		roll = 4,
		twist = 10,
		sway = 0.08,
		chest = { 2, 0, 0 },
		right = { { 1.25, -0.15, -0.6 }, { -0.3, 0.4, -0.8 } },
		left = NECK,
		armR = 0.6,
	},
	0.12
)

---------------------------------------------------------------- sword and shield: a wall that walks
style(
	"sword_shield",
	"sword_shield",
	{
		b = { 0, -0.12, 0, 0, -12, 0 },
		c = { 2, 6, 0 },
		r = { { 1.4, -0.65, -0.35 }, { 0.1, -0.4, -0.9 } },
		l = { { -1.1, -0.2, -0.85 }, ACROSS, DOWN },
		rf = { 0.65, 0.2, 0, -24 },
		lf = { -0.65, -0.1, 0, 20 },
	},
	1.1,
	{
		{
			-- knocks on the shield, anybody home
			2.6,
			{
				{
					t = 0.45,
					l = { { -0.45, 0.1, -1.35 }, ACROSS, DOWN },
					r = { { 1.4, 0.3, -0.7 }, { -0.2, 0.8, -0.4 } },
				},
				{
					t = 0.62,
					e = "in",
					r = { { 0.85, 0.15, -1.5 }, { -0.75, 0.45, -0.45 } },
					b = { 0, -0.2, 0, -3, -6, 0 },
				},
				{ t = 0.9, r = { { 1.4, 0.3, -0.7 }, { -0.2, 0.8, -0.4 } } },
				{ t = 1.07, e = "in", r = { { 0.85, 0.15, -1.5 }, { -0.75, 0.45, -0.45 } } },
				{ t = 1.5, r = { { 1.4, 0, -0.6 }, { 0, 0.4, -0.9 } } },
			},
		},
		{
			-- rolls the shoulders and settles lower
			3.4,
			{
				{ t = 0.6, c = { 10, 10, 8 }, b = { 0, 0, 0, 2, -10, 0 } },
				{ t = 1.2, c = { 10, 0, -8 } },
				{ t = 1.7, e = "in", c = { -8, 4, 0 }, b = { 0, -0.4, 0, -4, -14, 0 } },
				{ t = 2.6, b = { 0, -0.34, 0, -4, -14, 0 } },
			},
		},
	},
	{
		-- knees up, in step with an army nobody else can hear
		rate = 1.6,
		stride = 2.1,
		duty = 0.5,
		lift = 0.75,
		width = 0.45,
		sink = -0.08,
		bob = 0.1,
		lean = -1,
		roll = 2,
		twist = 5,
		sway = 0.07,
		chest = { 3, 0, 0 },
		right = { { 1.45, -0.6, -0.2 }, { 0.5, 0.45, -0.74 } },
		left = { { -1.1, -0.15, -0.85 }, ACROSS, DOWN },
		armR = 0.45,
	},
	{
		-- shield first
		rate = 2.3,
		stride = 2.6,
		duty = 0.35,
		lift = 0.75,
		width = 0.4,
		sink = -0.35,
		bob = 0.16,
		lean = -24,
		roll = 3,
		twist = 6,
		sway = 0.1,
		chest = { -4, -18, 0 },
		right = { { 1.4, -0.45, 0.35 }, { 0.25, 0.1, 0.96 } },
		left = { { -0.8, 0.15, -1.55 }, ACROSS, DOWN },
		armR = 0.2,
		heft = 0.05,
	}
)

---------------------------------------------------------------- hammer: short steps, wide hips, heavy head
local LEANING = { { 0.6, -0.05, -1.15 }, { 0.02, -0.58, -0.81 } }
local HAULED = { { 1, 0.6, -0.8 }, { 0.58, 0.56, 0.6 } }
style(
	"hammer",
	"hammer",
	{
		b = { 0, -0.2, -0.05, -7, -4, 0 },
		c = { -6, 0, 0 },
		r = LEANING,
		l = { { -0.1, 0.3, -0.75 }, { 0, -0.6, -0.8 } },
		g = 1,
		rf = { 0.75, 0.15, 0, -28 },
		lf = { -0.75, 0.1, 0, 28 },
	},
	1.4,
	{
		{
			-- up on the shoulder, wipes the brow, and down again with a thud
			5,
			{
				{ t = 0.4, b = { 0, -0.5, 0, -10, -8, 0 }, c = { -14, 0, 0 } },
				{
					t = 0.9,
					e = "out",
					b = { 0.1, 0, 0.15, 6, -12, 4 },
					c = { 8, -6, 0 },
					r = { { 0.95, 0.9, -0.8 }, { 0.15, 0.9, 0.3 } },
				},
				{
					t = 1.3,
					e = "in",
					b = { 0.1, -0.35, 0, -2, -8, 4 },
					r = HAULED,
					g = 0,
					l = { { -1.1, 0.3, -0.9 }, UP },
				},
				{
					t = 1.8,
					l = { { -0.5, 1.45, -0.95 }, { 0.8, 0.5, 0 } },
					c = { 8, 4, 0 },
					b = { 0.1, -0.15, 0, 2, -8, 3 },
				},
				{ t = 2.4, l = { { 0.15, 1.45, -0.95 }, { 0.9, 0.3, 0 } } },
				{ t = 2.9, l = { { -1.3, -0.3, -0.7 }, { 0, -0.2, -1 } } },
				{ t = 3.5, r = { { 0.85, 0.8, -0.9 }, { 0.1, 0.9, -0.1 } }, g = 1 },
				{ t = 3.85, e = "in", r = LEANING, b = { 0, -0.6, 0, -12, -4, 0 }, c = { -16, 0, 0 } },
			},
		},
		{
			-- taps the ground to hear what it is made of
			2.6,
			{
				{ t = 0.4, r = { { 0.6, 0.3, -1.15 }, { 0.02, -0.4, -0.92 } } },
				{ t = 0.6, e = "in", r = LEANING, b = { 0, -0.3, -0.05, -8, -4, 0 } },
				{ t = 1, r = { { 0.6, 0.3, -1.15 }, { 0.02, -0.4, -0.92 } }, b = { 0, -0.2, -0.05, -7, -4, 0 } },
				{ t = 1.2, e = "in", r = LEANING, b = { 0, -0.3, -0.05, -8, -4, 0 } },
				{ t = 1.8, c = { -12, 18, 8 } },
			},
		},
	},
	{
		rate = 1.8,
		stride = 2,
		duty = 0.5,
		lift = 0.4,
		width = 0.7,
		sink = -0.28,
		bob = 0.13,
		lean = -5,
		roll = 9,
		twist = 12,
		sway = 0.28,
		chest = { 0, 0, 0 },
		right = HAULED,
		left = { { -1.45, -0.5, -0.25 }, { 0, -0.2, -1 } },
		armL = 0.55,
		heft = 0.12,
	},
	{
		rate = 2.7,
		stride = 2.4,
		duty = 0.38,
		lift = 0.65,
		width = 0.62,
		sink = -0.42,
		bob = 0.2,
		lean = -15,
		roll = 8,
		twist = 9,
		sway = 0.2,
		chest = { -4, -8, 0 },
		right = { { 0.66, -0.05, -1.13 }, { 0.62, 0.72, 0.3 } },
		left = { { -0.04, -0.6, -1.22 }, { 0.6, 0.7, 0.3 } },
		grip = 1,
		heft = 0.16,
	}
)

for new, old in require("./WeaponStandIns").moves do
	styles[new] = styles[new] or styles[old]
end

-- the style of a weapon with the standing around of one race: idle, breath and acts of a kit's stance, see Data/Kits.
-- Walking and running stay those of the weapon
function Gaits.variant(from: Style, guard: any, stance: any): Style
	local out = table.clone(from)
	if stance.idle then
		local base = fill(long(stance.idle), guard)
		base.t = 0
		out.idle = base
		-- the acts of the weapon begin and end in the weapon's own idle
		out.acts = {}
	end
	out.breath = stance.breath or out.breath
	if stance.acts then
		out.acts = {}
		for _, entry in stance.acts do
			table.insert(out.acts, act(out.idle, entry[1], entry[2]))
		end
	end
	return out
end

-- the weapon decides, because its weight does; only a Felyn drops to all fours
function Gaits.of(weaponType: string?, race: string?): Style
	if weaponType == "claws" and race ~= "felyn" then
		return styles.fists
	end
	return styles[weaponType or "blade"] or styles.blade
end

return Gaits
