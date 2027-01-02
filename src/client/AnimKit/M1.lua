--!nonstrict
--[[
	M1: left click chains. One click, one short attack. Each starts from the pose the
	last one ended in. Combo.lua handles clicks, buffering and the reset.

	Each step:  cancel = frame the next click can take over
	            step   = studs forward         hits = { frames }
	            marks  = { { frame, formation, scale, mirror, turn } }
	            impact = { { frame, kind, scale } } for blunt hits
	            recover = frames to drift back to guard if nobody clicks
	Frames are at 60 fps with the weapon's speed stat at 1. V(right, up, forward).
]]
return function(PoseKit)
	local V = PoseKit.V
	local M1 = {}

	local function with(base, more)
		local out = table.clone(base)
		for k, v in more or {} do
			out[k] = v
		end
		return out
	end

	-- Foot positions. lead = "R" or "L" is the foot in front.
	local function stance(lead, long)
		long = long or 1
		if lead == "R" then
			return V(0.6, -3, 1.5 * long), V(-0.6, -3, -1.1 * long)
		end
		return V(0.6, -3, -1.1 * long), V(-0.6, -3, 1.5 * long)
	end

	---------------------------------------------------------------- building blocks
	-- o = { w = wind-up end, h = hit, c = cancel, two = two hands, from/to = blade height
	--       at the start and end of the cut (-1 low, 1 high), deep = how low the body sits }
	-- Every block returns keys without a starting pose.

	-- the two flat cuts coil and follow through about 12 degrees further than in the kit as it came (owner: wider)
	-- right to left
	local function forehand(o)
		local a, b, d = o.from or 0.2, o.to or -0.1, o.deep or 0.5
		local rf, lf = stance(o.lead or "R", o.long)
		local two = o.two
		return {
			{ f = o.w, ease = "out", root = V(0.1, -d, -0.3), lean = 4, twist = -68, tilt = 0, arm = if two then V(0.35, -0.55 + a * 0.6, 0.2) else V(0.95, -0.15 + a * 0.6, -0.15), blade = V(0.7, a, -0.9), edge = V(0.6, 0, 0.8) },
			{ f = o.h, ease = o.ease or "in", root = V(0, -d - 0.1, 0.5), lean = 14, twist = 2, arm = if two then V(-0.15, -0.35 + (a + b) * 0.2, 1) else V(0.15, -0.05 + (a + b) * 0.2, 1), blade = V(0.2, (a + b) * 0.35, 1), edge = V(-1, (b - a) * 0.6, 0), rf = rf, lf = lf },
			{ f = o.h + 2, ease = "linear", twist = 38, arm = if two then V(-0.78, -0.3 + b * 0.4, 0.6) else V(-0.55, -0.15 + b * 0.5, 0.8), blade = V(-0.85, b, 0.5), edge = V(-0.5, 0, -0.85) },
			{ f = o.h + 5, ease = "out", root = V(-0.15, -d, 0.4), lean = 10, twist = 70, arm = if two then V(-0.93, -0.3 + b * 0.5, 0.05) else V(-0.85, -0.2 + b * 0.6, 0.4), blade = V(-0.9, b * 1.1, -0.65), edge = V(0.55, 0, -0.8) },
			{ f = o.c, ease = "out", twist = 73, lean = 8 },
		}
	end

	-- left to right, the return swing
	local function backhand(o)
		local a, b, d = o.from or -0.1, o.to or 0.2, o.deep or 0.5
		local rf, lf = stance(o.lead or "L", o.long)
		local two = o.two
		return {
			{ f = o.w, ease = "out", root = V(-0.1, -d, -0.25), lean = 6, twist = 74, tilt = 0, arm = if two then V(-0.9, -0.35 + a * 0.4, 0.05) else V(-0.85, -0.2 + a * 0.5, 0.35), blade = V(-0.85, a, -0.7), edge = V(-0.65, 0, 0.8) },
			{ f = o.h, ease = o.ease or "in", root = V(0, -d - 0.1, 0.5), lean = 14, twist = 12, arm = if two then V(-0.3, -0.35 + (a + b) * 0.2, 1) else V(0, -0.05 + (a + b) * 0.2, 1), blade = V(-0.15, (a + b) * 0.35, 1), edge = V(1, (b - a) * 0.6, 0), rf = rf, lf = lf },
			{ f = o.h + 2, ease = "linear", twist = -28, arm = if two then V(0.2, -0.4 + b * 0.4, 0.9) else V(0.6, -0.1 + b * 0.5, 0.75), blade = V(0.85, b, 0.5), edge = V(0.5, 0, -0.85) },
			{ f = o.h + 5, ease = "out", root = V(0.15, -d, 0.35), lean = 8, twist = -64, arm = if two then V(0.3, -0.5 + b * 0.6, 0.45) else V(0.95, -0.15 + b * 0.6, 0.1), blade = V(0.9, b * 1.1, -0.65), edge = V(-0.55, 0, -0.8) },
			{ f = o.c, ease = "out", twist = -67, lean = 6 },
		}
	end

	local function overhead(o)
		local d = o.deep or 0.9
		local rf, lf = stance(o.lead or "L", o.long)
		local arm = if o.two then V(-0.28, 0.95, 0.12) else V(0.15, 1, -0.1)
		return {
			{ f = o.w, ease = "out", root = V(0, o.rise or 0.15, -0.4), lean = -18, twist = -10, tilt = 0, arm = arm, blade = V(0.05, 0.25, -1), edge = V(0, 1, 0.25) },
			{ f = o.h - 2, ease = o.ease or "in", root = V(0, -0.3, 0.4), lean = 10, twist = 0, arm = if o.two then V(-0.28, 0.35, 1) else V(0.05, 0.4, 1), blade = V(0, 0.8, 0.7), edge = V(0, -0.7, 0.8), rf = rf, lf = lf },
			{ f = o.h, ease = "linear", root = V(0, -d, 0.8), lean = 30, twist = 8, arm = if o.two then V(-0.3, -0.45, 0.95) else V(-0.05, -0.4, 1), blade = V(0, -0.15, 1), edge = V(0, -1, -0.15) },
			{ f = o.h + 4, ease = "out", root = V(0, -d - 0.15, 0.85), lean = 34, blade = V(0, -0.35, 1) },
			{ f = o.c, ease = "out", lean = 30 },
		}
	end

	-- low to high
	local function rising(o)
		local d = o.deep or 1
		local rf, lf = stance(o.lead or "R", o.long)
		return {
			{ f = o.w, ease = "out", root = V(0.15, -d, -0.2), lean = 24, twist = -50, tilt = 0, arm = if o.two then V(0.3, -0.85, 0.15) else V(0.6, -0.85, -0.1), blade = V(0.6, -0.45, -0.75), edge = V(0.5, -0.3, 0.8) },
			{ f = o.h, ease = o.ease or "in", root = V(0, -0.6, 0.5), lean = 8, twist = 5, arm = if o.two then V(-0.25, -0.3, 1) else V(0.05, -0.2, 1), blade = V(0.1, -0.05, 1), edge = V(-0.3, 1, 0), rf = rf, lf = lf },
			{ f = o.h + 3, ease = "linear", root = V(0, 0, 0.4), lean = -10, twist = 26, arm = if o.two then V(-0.5, 0.65, 0.65) else V(-0.2, 0.9, 0.6), blade = V(-0.3, 1, 0.1) },
			{ f = o.h + 6, ease = "out", lean = -14, twist = 34, arm = if o.two then V(-0.5, 0.85, 0.35) else V(-0.3, 1, 0.25), blade = V(-0.5, 0.9, -0.5) },
			{ f = o.c, ease = "out", lean = -11, root = V(0, -0.1, 0.35) },
		}
	end

	local function thrust(o)
		local d = o.deep or 0.9
		local rf, lf = stance(o.lead or "R", o.long or 1.3)
		local h = o.height or 0
		return {
			{ f = o.w, ease = "out", root = V(0, -d * 0.5, -0.7), lean = -8, twist = if o.two then -48 else -62, tilt = 0, arm = if o.two then V(-0.2, -0.65, 0.7) else V(0.65, -0.75, -0.1), blade = V(-0.02, 0.06 + h * 0.3, 1), edge = V(0, -1, 0) },
			{ f = o.h, ease = o.ease or "in", root = V(0, -d, 1.1), lean = 26, twist = if o.two then 22 else 46, arm = if o.two then V(-0.38, -0.15 + h, 0.92) else V(0, h, 1), blade = V(-0.02, h * 0.3, 1), rf = rf, lf = lf },
			{ f = o.h + 5, ease = "out", root = V(0, -d - 0.08, 1.2), lean = 29 },
			{ f = o.c, ease = "out", lean = 26 },
		}
	end

	-- full turn to the left, blade out
	local function whirl(o)
		local d = o.deep or 0.7
		local arm = if o.two then V(0.3, -0.35, 0.9) else V(0.95, 0, 0.35)
		local rf, lf = stance(o.lead or "R")
		return {
			{ f = o.w, ease = "out", root = V(0, -d - 0.2, -0.1), lean = 14, twist = -52, tilt = 0, arm = if o.two then V(0.35, -0.7, 0.3) else V(0.95, -0.2, -0.2), blade = V(0.85, o.y or 0, -0.5), edge = V(0.5, 0, 0.85) },
			{ f = o.w + 2, ease = "in", spin = 40, root = V(0, -d, 0.1), lean = 8, twist = -5, arm = arm, blade = V(0.9, o.y or 0, 0.45), edge = V(-0.45, 0, 0.9), rf = V(0.6, -3, 0.5), lf = V(-0.6, -3, -0.5) },
			{ f = o.e, ease = "linear", spin = 340, tilt = o.tilt or 8 },
			{ f = o.e + 4, ease = "out", spin = 360, root = V(-0.1, -d, 0.3), tilt = 0, twist = 45, arm = if o.two then V(-0.85, -0.3, 0.3) else V(-0.6, -0.1, 0.7), blade = V(-1, (o.y or 0) + 0.1, 0.05), edge = V(0, 0, -1), rf = rf, lf = lf },
			{ f = o.c, ease = "out", twist = 50 },
		}
	end

	-- Adds fields to keys by position: tweak(keys, { [2] = { lean = 30 } })
	local function tweak(keys, changes, all)
		for i, k in keys do
			for name, v in all or {} do
				if k[name] == nil then
					k[name] = v
				end
			end
			for name, v in changes and changes[i] or {} do
				k[name] = v
			end
		end
		return keys
	end

	-- Swaps left and right, for weapons held in both hands.
	local function flipX(v)
		return if typeof(v) == "Vector3" then Vector3.new(-v.X, v.Y, v.Z) else v
	end
	local SWAP = { arm = "off", off = "arm", blade = "blade2", blade2 = "blade", edge = "edge2", edge2 = "edge", rf = "lf", lf = "rf" }
	local function mirror(keys)
		local out = {}
		for i, k in keys do
			local m = {}
			for name, v in k do
				if name == "twist" or name == "tilt" or name == "spin" then
					m[name] = -v
				else
					m[SWAP[name] or name] = flipX(v)
				end
			end
			out[i] = m
		end
		return out
	end

	---------------------------------------------------------------- 1. greatsword (Cindren, very heavy)
	do
		M1.greatsword = { weight = "veryHeavy", reset = 1.3,
			ready = { root = V(0, -0.35, 0), lean = 8, twist = -38, tilt = 0, arm = V(0.1, -0.9, 0.3), off = "grip", blade = V(0.45, -0.45, -0.85), edge = V(0.7, 0, 0.5), rf = V(0.8, -3, -0.9), lf = V(-0.7, -3, 0.8) },
			steps = {
				{ cancel = 42, step = 2.2, hits = { 20 }, marks = { { 20, "blade/level", 0.95 } }, land = 32, drag = 6, keys = { -- drags, then whips round
					{ f = 9, ease = "out", root = V(0, -0.8, 0.2), lean = 20, twist = -66, arm = V(0.25, -0.85, 0) },
					{ f = 14, ease = "smooth", root = V(0, -0.75, 0.8), lean = 26, twist = -30, arm = V(0.35, -0.8, 0.2), blade = V(0.75, -0.4, -0.7), edge = V(0.6, 0, 0.75), lf = V(-0.7, -3, 1.4) },
					{ f = 18, ease = "heave", root = V(0, -0.8, 1.0), lean = 22, twist = 2, arm = V(-0.05, -0.45, 1), blade = V(0.85, -0.05, 0.5), edge = V(-0.5, 0, 0.85) },
					{ f = 21, ease = "linear", root = V(-0.2, -0.8, 1.0), lean = 18, twist = 48, arm = V(-0.82, -0.29, 0.5), blade = V(-0.75, 0, 0.7), edge = V(-0.7, 0, -0.75), rf = V(0.5, -3, 1.3) },
					{ f = 25, ease = "linear", root = V(-0.6, -0.75, 0.7), lean = 14, twist = 74, tilt = 8, arm = V(-0.94, -0.28, -0.05), blade = V(-1, -0.12, -0.4), edge = V(0.35, 0, -1), lf = V(-1.3, -3, 0.4) },
					{ f = 32, ease = "in", root = V(-0.5, -1.0, 0.5), lean = 24, twist = 70, arm = V(-0.9, -0.5, 0.05), blade = V(-0.8, -0.65, -0.6) },
					{ f = 42, ease = "out", lean = 21 },
				} },
				{ cancel = 42, step = 1.6, hits = { 19 }, marks = { { 19, "blade/rising", 0.95, false, -12 } }, drag = 5, keys = { -- hauls it back up across the body
					{ f = 10, ease = "out", root = V(-0.3, -1.2, 0.1), lean = 30, twist = 76, tilt = 0, arm = V(-0.88, -0.55, 0.1) },
					{ f = 17, ease = "heave", root = V(0, -0.8, 0.8), lean = 18, twist = 20, arm = V(-0.45, -0.45, 0.9), blade = V(-0.45, -0.15, 0.9), edge = V(0.8, 0.5, 0.4), lf = V(-0.7, -3, 1.6), rf = V(0.7, -3, -1.0) },
					{ f = 20, ease = "linear", root = V(0.2, -0.2, 0.7), lean = 0, twist = -25, arm = V(0.1, 0.25, 0.95), blade = V(0.7, 0.75, 0.5) },
					{ f = 26, ease = "out", root = V(0.3, 0.1, 0.1), lean = -14, twist = -48, arm = V(0.15, 0.6, 0.6), blade = V(0.7, 0.7, -0.7), rf = V(1.1, -3, -0.7) },
					{ f = 42, ease = "out", root = V(0.25, -0.1, 0), lean = -10 },
				} },
				{ cancel = 44, step = 2.6, hits = { 22 }, marks = { { 22, "blade/pierce", 0.9 } }, keys = { -- drops to the hip and rams
					{ f = 14, ease = "smooth", root = V(0, -0.7, -0.7), lean = 2, twist = -56, arm = V(-0.27, -0.61, 0.74), blade = V(-0.03, 0.1, 1), edge = V(0, -1, 0), rf = V(0.8, -3, -1.0), lf = V(-0.7, -3, 0.7) },
					{ f = 22, ease = "heave", root = V(0, -1.05, 1.4), lean = 34, twist = 28, arm = V(-0.37, -0.18, 0.91), blade = V(-0.03, 0.06, 1), rf = V(0.6, -3, 2.0), lf = V(-0.7, -3, -1.1) },
					{ f = 38, ease = "out", root = V(0, -1.2, 1.6), lean = 38, arm = V(-0.37, -0.32, 0.9), blade = V(-0.03, -0.14, 1) },
					{ f = 44, ease = "out", lean = 36 },
				} },
				{ cancel = 74, step = 2.2, recover = 34, hits = { 38 }, slam = 38, marks = { { 38, "blade/split", 1.1 } }, impact = { { 38, "fissure", 0.9 } }, keys = { -- up, over, and buried in the floor
					{ f = 8, ease = "out", root = V(0, -1.2, 0.4), lean = 30, twist = 0, arm = V(-0.3, -0.75, 0.65), blade = V(0.05, -0.3, 1), edge = V(0, -1, -0.3), rf = V(0.9, -3, -0.6), lf = V(-0.8, -3, 0.8) },
					{ f = 20, ease = "heave", root = V(0, -0.2, -0.2), lean = -6, twist = -6, arm = V(-0.3, 0.55, 0.85), blade = V(0.05, 1, 0.1), edge = V(0, 0, 1) },
					{ f = 28, ease = "in", root = V(0, 0.3, -0.7), lean = -26, twist = -8, arm = V(-0.28, 0.95, 0.11), blade = V(0.05, 0.05, -1), edge = V(0, 1, 0.1), lf = V(-0.8, -2.5, 1.0) },
					{ f = 32, ease = "smooth", root = V(0, 0.15, 0.3), lean = 0, twist = -4, arm = V(-0.3, 0.9, 0.45), blade = V(0.05, 0.3, -1), edge = V(0, 1, 0.3), lf = V(-0.8, -3, 1.9) },
					{ f = 36, ease = "heave", root = V(0, -0.5, 0.9), lean = 26, twist = 0, arm = V(-0.3, 0.3, 1), blade = V(0, 0.75, 0.7), edge = V(0, -0.7, 0.75) },
					{ f = 38, ease = "linear", root = V(0, -1.35, 1.2), lean = 46, twist = 4, arm = V(-0.3, -0.6, 0.85), blade = V(0, -0.4, 1), edge = V(0, -1, -0.4), rf = V(0.9, -3, -1.1) },
					{ f = 56, ease = "out", root = V(0, -1.3, 1.1), lean = 42 },
					{ f = 63, ease = "in", root = V(0, -1.0, 0.5), lean = 26 },
					{ f = 67, ease = "out", root = V(0, -1.2, 0.8), lean = 34 },
					{ f = 74, ease = "smooth", root = V(0, -0.8, 0.2), lean = 14, arm = V(-0.28, -0.6, 0.75), blade = V(0.1, -0.1, 1) },
				} },
			} }
	end

	local twoHandReady = { root = V(0, -0.3, 0), lean = 6, twist = -22, tilt = 0, arm = V(-0.2, -0.6, 0.85), off = "grip", blade = V(0.15, 0.65, 0.75), edge = V(0, -0.75, 0.65), rf = V(0.6, -3, -0.8), lf = V(-0.6, -3, 0.9) }

	---------------------------------------------------------------- 2. light greatsword (medium): swagger, big circles
	M1.lightGreatsword = { weight = "medium", reset = 1.0,
		ready = with(twoHandReady, { arm = V(0.1, -0.5, 0.75), blade = V(0.55, 0.75, -0.35), edge = V(0.3, 0, 0.95), twist = -32 }), -- rests on the shoulder
		steps = {
			{ cancel = 26, step = 1.8, hits = { 12 }, marks = { { 12, "blade/level", 0.75, false, 25 } }, keys = forehand({ w = 8, h = 12, c = 26, two = true, from = 0.75, to = -0.45, deep = 0.7 }) },
			{ cancel = 25, step = 1.4, hits = { 11 }, marks = { { 11, "blade/level", 0.75, true, 9 } }, keys = backhand({ w = 7, h = 11, c = 25, two = true, from = -0.1, to = 0.05, deep = 0.9 }) },
			{ cancel = 30, step = 1.8, hits = { 12, 19 }, marks = { { 12, "blade/level", 0.75 }, { 19, "blade/level", 0.75, true } }, keys = whirl({ w = 6, e = 20, c = 30, two = true, y = 0.05, tilt = 12 }) },
			{ cancel = 26, step = 1.5, hits = { 12 }, marks = { { 12, "blade/rising", 0.85, true, 8 } }, keys = rising({ w = 8, h = 12, c = 26, two = true }) },
			{ cancel = 42, step = 2.2, recover = 24, hits = { 18 }, slam = 18, marks = { { 18, "blade/split", 1 } }, keys = tweak(overhead({ w = 11, h = 18, c = 42, two = true, rise = 0.5, deep = 1.2 }), { [1] = { flip = 0, go = V(0, 0.9, 0), lf = V(-0.5, -2.1, 0.6), rf = V(0.6, -2.5, -0.9) }, [2] = { go = V(0, 0.5, 0) }, [3] = { go = V(0, 0, 0) } }) },
		} }

	---------------------------------------------------------------- 3. katana (Umbral, light): tiny wind-ups, clean stops
	M1.katana = { weight = "light", reset = 0.9,
		ready = with(twoHandReady, { twist = -14, blade = V(0.03, 0.55, 0.85), arm = V(-0.26, -0.6, 0.85) }),
		steps = {
			{ cancel = 19, step = 1.6, hits = { 7 }, marks = { { 7, "dagger/slash", 0.95, false, 36 } }, keys = forehand({ w = 4, h = 7, c = 19, two = true, from = 0.8, to = -0.5 }) },
			{ cancel = 18, step = 1.2, hits = { 7 }, marks = { { 7, "dagger/slash", 0.95, true, 30 } }, keys = backhand({ w = 4, h = 7, c = 18, two = true, from = -0.5, to = 0.6 }) },
			{ cancel = 18, step = 1.9, hits = { 7 }, marks = { { 7, "blade/level", 0.75 } }, keys = forehand({ w = 4, h = 7, c = 18, two = true, from = 0.05, to = 0, deep = 0.95, long = 1.3 }) },
			{ cancel = 20, step = 2.0, hits = { 8 }, marks = { { 8, "rapier/pierce", 0.8 } }, keys = thrust({ w = 5, h = 8, c = 20, two = true }) },
			{ cancel = 34, step = 2.6, recover = 20, hits = { 15, 18 }, marks = { { 15, "blade/split", 0.85 }, { 18, "dagger/slash", 1.2, true, 90 } }, keys = tweak(overhead({ w = 10, h = 15, c = 34, two = true, deep = 1.3, lead = "R", long = 1.4 }), { [1] = { root = V(0, 0.05, -0.5) } }) },
		} }

	---------------------------------------------------------------- 4. rapier (Zephyrin, light): formal, mostly thrusts
	do
		local off = V(-0.35, -0.5, -1)
		local ready = { root = V(0, -0.25, 0), lean = 2, twist = 58, tilt = 0, arm = V(0.15, -0.3, 1), off = off, blade = V(0, 0.08, 1), edge = V(0, -1, 0), rf = V(0.2, -3, 1.0), lf = V(-0.3, -3, -1.0) }
		local function stab(w, h, c, up, more)
			return {
				{ f = w, ease = "out", root = V(0, -0.45, -0.6), lean = -6, twist = 88, tilt = 0, arm = V(0.7, -0.65 + up * 0.3, 0.1), blade = V(0, 0.05 + up * 0.2, 1), off = off },
				with({ f = h, ease = "in", root = V(0, -0.9, 1.1), lean = 24, twist = 50, arm = V(0, up, 1), blade = V(0, up * 0.35, 1), off = V(-0.4, 0.1, -1), rf = V(0.2, -3, 2.5), lf = V(-0.5, -3, -1.5) }, more),
				{ f = h + 4, ease = "out", lean = 26 },
				{ f = c, ease = "smooth", root = V(0, -0.7, 0.6), lean = 15, twist = 60, arm = V(0.15, -0.1 + up, 1) },
			}
		end
		local triple = {}
		for i, p in { { 0.12, 0.18 }, { -0.12, -0.1 }, { 0.04, 0.05 } } do
			table.insert(triple, { f = i * 6 - 3, ease = "out", root = V(0, -0.55, 0), lean = 4, twist = 84, tilt = 0, arm = V(0.6, -0.55, 0.3), blade = V(p[1] * 0.4, p[2] * 0.4, 1), off = off })
			table.insert(triple, { f = i * 6 - 1, ease = "linear", root = V(p[1], -0.75, 1.0), lean = 20, twist = 50, arm = V(p[1], p[2], 1), rf = V(0.2, -3, 1.9), lf = V(-0.4, -3, -1.3) })
		end
		table.insert(triple, { f = 25, ease = "out", lean = 16, twist = 58 })
		M1.rapier = { weight = "light", reset = 0.9, ready = ready, steps = {
			{ cancel = 17, step = 1.8, hits = { 6 }, marks = { { 6, "rapier/pierce", 0.8 } }, keys = stab(4, 6, 17, 0) },
			{ cancel = 16, step = 1.0, hits = { 6 }, marks = { { 6, "rapier/high", 0.9 } }, keys = stab(4, 6, 16, 0.28) },
			{ cancel = 18, step = 0.8, hits = { 7 }, marks = { { 7, "dagger/slash", 0.7, true, -24 } }, keys = { -- wrist cut, the only slash
				{ f = 4, ease = "out", root = V(0, -0.4, 0), lean = 4, twist = 66, tilt = 0, arm = V(-0.35, 0, 0.9), blade = V(-0.9, 0.35, 0.3), off = off },
				{ f = 7, ease = "in", root = V(0, -0.5, 0.5), lean = 10, twist = 44, arm = V(0.15, 0, 1), blade = V(0.1, 0, 1), edge = V(1, 0, 0) },
				{ f = 9, ease = "linear", twist = 32, arm = V(0.55, -0.05, 0.85), blade = V(0.8, -0.1, 0.6) },
				{ f = 18, ease = "out", twist = 40, arm = V(0.5, -0.1, 0.85), blade = V(0.55, 0.15, 0.85) },
			} },
			{ cancel = 25, step = 1.0, hits = { 5, 11, 17 }, marks = { { 5, "rapier/cluster", 0.9 }, { 11, "rapier/cluster", 0.9, true }, { 17, "rapier/cluster", 1 } }, keys = triple },
			{ cancel = 36, step = 3.0, recover = 20, hits = { 13 }, marks = { { 13, "rapier/finisher", 0.9 } }, keys = { -- flèche
				{ f = 9, ease = "out", root = V(0, -0.9, -1.0), lean = -12, twist = 102, tilt = -6, arm = V(0.8, -0.3, -0.45), blade = V(0, 0, 1), off = off, rf = V(0.2, -3, 0.5), lf = V(-0.3, -3, -1.7) },
				{ f = 13, ease = "in", root = V(0, -1.2, 1.5), lean = 40, twist = 42, tilt = 0, arm = V(0, 0, 1), off = V(-0.5, 0.25, -1), rf = V(0.2, -3, 3.0), lf = V(-0.6, -3, -1.3) },
				{ f = 36, ease = "out", root = V(0, -1.3, 1.6), lean = 42 },
			} },
		} }
	end

	---------------------------------------------------------------- 5. claws (Felyn, light): feral, on all fours, no pauses
	do
		local ready = { root = V(0, -1.0, 0), lean = 42, twist = 10, tilt = 0, arm = V(0.55, -0.55, 0.8), off = V(-0.6, -0.75, 0.55), blade = V(0.25, -0.2, 1), edge = V(0, -1, 0), blade2 = V(-0.25, -0.4, 1), edge2 = V(0, -1, 0), rf = V(1.0, -3, -1.0), lf = V(-1.0, -3, 0.9) }
		local function swipe(h, c, from, to) -- right paw, across and down
			return {
				{ f = h - 3, ease = "out", root = V(0.2, -0.9, -0.2), lean = 28, twist = -56, tilt = -8, arm = V(0.9, from, 0), blade = V(0.8, from + 0.3, 0.2), off = V(-0.5, -0.7, 0.7), blade2 = V(-0.2, -0.4, 1) },
				{ f = h, ease = "in", root = V(0, -1.0, 0.8), lean = 36, twist = 8, tilt = 0, arm = V(0.05, (from + to) / 2, 1), blade = V(-0.3, (from + to) / 2, 1), edge = V(-1, 0, 0), rf = V(0.8, -3, 1.5), lf = V(-0.9, -3, -1.1) },
				{ f = h + 2, ease = "linear", twist = 46, arm = V(-0.7, to, 0.6), blade = V(-1, to, 0.2) },
				{ f = c, ease = "out", root = V(-0.1, -1.1, 0.5), lean = 38, twist = 56, arm = V(-0.75, to - 0.15, 0.3), blade = V(-0.9, to - 0.2, -0.2) },
			}
		end
		M1.claws = { weight = "light", reset = 0.8, ready = ready, steps = {
			{ cancel = 14, step = 1.4, hits = { 6 }, marks = { { 6, "claw/rake", 0.8, false, 28 } }, keys = swipe(6, 14, 0.4, -0.4) },
			{ cancel = 14, step = 1.2, hits = { 6 }, marks = { { 6, "claw/rake", 0.8, true, -28 } }, keys = mirror(swipe(6, 14, 0.4, -0.4)) },
			{ cancel = 18, step = 1.4, hits = { 7 }, marks = { { 7, "claw/gouge", 0.9 } }, keys = { -- both paws up from the floor
				{ f = 4, ease = "out", root = V(0, -1.5, 0), lean = 56, twist = 0, tilt = 0, arm = V(0.5, -0.9, -0.1), blade = V(0.3, -0.9, 0.2), off = V(-0.5, -0.9, -0.1), blade2 = V(-0.3, -0.9, 0.2), rf = V(0.9, -3, 0.9), lf = V(-0.9, -3, -0.9) },
				{ f = 7, ease = "in", root = V(0, -0.7, 0.7), lean = 20, arm = V(0.25, 0, 1), blade = V(0.1, 0.3, 1), edge = V(0, 1, 0), off = V(-0.25, 0, 1), blade2 = V(-0.1, 0.3, 1), edge2 = V(0, 1, 0) },
				{ f = 10, ease = "linear", root = V(0, 0.05, 0.5), lean = -14, arm = V(0.45, 0.95, 0.4), blade = V(0.4, 1, -0.1), off = V(-0.45, 0.95, 0.4), blade2 = V(-0.4, 1, -0.1) },
				{ f = 18, ease = "out", lean = -18 },
			} },
			{ cancel = 20, step = 1.6, hits = { 7, 12 }, marks = { { 7, "claw/rake", 0.8 }, { 12, "claw/rake", 0.8, true, 14 } }, keys = { -- rolls through, both arms out
				{ f = 4, ease = "out", root = V(0, -1.1, 0), lean = 24, twist = -40, arm = V(0.95, -0.1, 0), blade = V(1, 0, 0.1), off = V(-0.3, -0.3, 1), blade2 = V(0.2, 0, 1) },
				{ f = 6, ease = "in", spin = 60, root = V(0, -0.9, 0.3), lean = 12, twist = 0, tilt = 14, arm = V(1, 0, 0.2), blade = V(1, 0, 0.5), edge = V(0, 0, 1), off = V(-1, 0, -0.1), blade2 = V(-1, 0, -0.4), edge2 = V(0, 0, -1), rf = V(0.7, -3, 0.4), lf = V(-0.7, -3, -0.4) },
				{ f = 15, ease = "linear", spin = 350 },
				{ f = 20, ease = "out", spin = 360, root = V(0, -1.3, 0.1), lean = 40, tilt = 0, twist = 0, arm = V(0.8, -0.6, 0.3), blade = V(0.6, -0.5, 0.7), off = V(-0.8, -0.6, 0.3), blade2 = V(-0.6, -0.5, 0.7) },
			} },
			{ cancel = 34, step = 3.0, recover = 16, hits = { 13 }, slam = 13, marks = { { 13, "claw/shred", 1.05 } }, keys = { -- pounce
				{ f = 5, ease = "out", root = V(0, -1.6, -0.5), lean = 58, arm = V(0.5, -0.8, 0.5), off = V(-0.5, -0.8, 0.5), rf = V(0.9, -3, -1.2), lf = V(-0.9, -3, -0.6) },
				{ f = 9, ease = "out", go = V(0, 2.2, 0), root = V(0, 0, 0), lean = 10, arm = V(0.6, 1, 0.1), blade = V(0.3, 1, 0), off = V(-0.6, 1, 0.1), blade2 = V(-0.3, 1, 0), rf = V(0.6, -2.0, -1.4), lf = V(-0.6, -1.8, -0.8) },
				{ f = 13, ease = "in", go = V(0, 0, 0), root = V(0, -1.4, 1.0), lean = 56, arm = V(-0.2, -0.55, 1), blade = V(-0.5, -0.5, 0.8), edge = V(0, -1, 0), off = V(0.2, -0.55, 1), blade2 = V(0.5, -0.5, 0.8), edge2 = V(0, -1, 0), rf = V(1.0, -3, -1.0), lf = V(-1.0, -3, 1.6) },
				{ f = 34, ease = "out", root = V(0, -1.45, 0.8), lean = 52, arm = V(-0.6, -0.7, 0.6), off = V(0.6, -0.7, 0.6) },
			} },
		} }
	end

	---------------------------------------------------------------- 6. umbrella (Undra, medium): opens and shuts as it fights
	do
		local off = V(-0.7, -0.5, -0.1)
		local ready = { root = V(0, -0.2, 0), lean = 2, twist = 28, tilt = 0, arm = V(0.3, -0.65, 0.7), off = off, blade = V(0.25, -0.55, 0.8), edge = V(0, -1, 0), rf = V(0.4, -3, 0.8), lf = V(-0.5, -3, -0.8) }
		M1.umbrella = { weight = "medium", reset = 1.0, ready = ready, steps = {
			{ cancel = 22, step = 1.9, events = { [0] = "close" }, hits = { 9 }, marks = { { 9, "rapier/twin", 0.8 } }, keys = tweak(thrust({ w = 6, h = 9, c = 22 }), { [1] = { off = V(-0.4, 0.1, 1) }, [2] = { off = V(-0.6, 0.1, -0.9) } }) },
			{ cancel = 22, step = 1.3, events = { [0] = "close" }, hits = { 9 }, marks = { { 9, "umbrella/rising", 0.65, false, -14 } }, keys = tweak(forehand({ w = 6, h = 9, c = 22, from = -0.3, to = 0.35 }), { [1] = { off = V(-0.3, -0.2, 1) }, [3] = { off = V(-0.9, 0, -0.4) } }) },
			{ cancel = 26, step = 1.5, events = { [0] = "close", [8] = "open" }, hits = { 11 }, marks = { { 11, "umbrella/pinwheel", 0.95 } }, keys = { -- snaps open in their face, shoulder behind it
				{ f = 7, ease = "out", root = V(0, -0.7, -0.4), lean = 4, twist = -45, tilt = 0, arm = V(0.2, -0.3, 0.9), blade = V(0, 0.15, 1), off = V(0.5, -0.3, 0.9), rf = V(0.6, -3, -0.9), lf = V(-0.5, -3, 0.9) },
				{ f = 11, ease = "in", root = V(0, -0.8, 1.0), lean = 24, twist = 20, arm = V(-0.1, 0, 1), blade = V(0, 0.1, 1), off = V(0.1, -0.1, 1), rf = V(0.5, -3, 2.0), lf = V(-0.5, -3, -1.3) },
				{ f = 26, ease = "out", lean = 20 },
			} },
			{ cancel = 28, step = 1.4, events = { [0] = "open" }, hits = { 11, 17 }, marks = { { 11, "umbrella/petals", 0.7 }, { 17, "umbrella/rising", 0.7, true } }, keys = tweak(whirl({ w = 5, e = 19, c = 28, y = 0.25, tilt = 14 }), { [2] = { off = V(-1, 0.15, -0.2) }, [4] = { off = V(-0.9, 0.2, 0.2) } }) },
			{ cancel = 40, step = 2.2, recover = 22, events = { [0] = "open", [13] = "close" }, hits = { 20 }, slam = 20, marks = { { 20, "umbrella/drop", 1.05 } }, keys = { -- little float, then shut and down
				{ f = 6, ease = "out", go = V(0, 1.9, 0), root = V(0, 0, 0), lean = -4, twist = 10, tilt = 0, arm = V(0.15, 1, 0.1), blade = V(0, 1, 0.1), off = V(-0.9, -0.1, 0.2), rf = V(0.4, -2.8, -0.3), lf = V(-0.4, -2.1, 0.4) },
				{ f = 14, ease = "out", go = V(0, 2.1, 0), lean = -14, arm = V(0.2, 1, -0.15), blade = V(0, 0.3, -1) },
				{ f = 20, ease = "in", go = V(0, 0, 0), root = V(0, -1.2, 0.8), lean = 36, twist = 24, arm = V(0, -0.4, 1), blade = V(0, -0.2, 1), edge = V(0, -1, -0.2), off = V(-0.8, 0.3, -0.7), rf = V(0.5, -3, 1.9), lf = V(-0.6, -3, -1.3) },
				{ f = 40, ease = "out", root = V(0, -1.25, 0.8), lean = 33 },
			} },
		} }
	end

	---------------------------------------------------------------- 7. scythe (Noxling, heavy): one long figure of eight
	M1.scythe = { weight = "heavy", reset = 1.1,
		ready = { root = V(0, -0.4, 0), lean = 8, twist = -35, tilt = 0, arm = V(0.3, -0.75, 0.55), off = "grip", slide = -1, blade = V(0.8, 0.5, -0.1), edge = V(0, 0, 1), rf = V(0.7, -3, -0.8), lf = V(-0.6, -3, 0.9) },
		steps = {
			{ cancel = 24, step = 1.8, hits = { 11 }, marks = { { 11, "scythe/reap", 0.7 } }, keys = tweak(forehand({ w = 7, h = 11, c = 24, two = true, from = 0.1, to = 0.1, deep = 0.7 }), { [4] = { slide = 0.6 } }, { slide = -1 }) },
			{ cancel = 24, step = 1.3, hits = { 11 }, marks = { { 11, "scythe/reap", 0.7, true, 13 } }, keys = tweak(backhand({ w = 6, h = 11, c = 24, two = true, from = -0.15, to = 0.1, deep = 1.0 }), { [1] = { slide = 0.4 } }, { slide = -1 }) },
			{ cancel = 25, step = 1.5, hits = { 11 }, marks = { { 11, "scythe/hook", 0.75, true } }, keys = tweak(rising({ w = 7, h = 11, c = 25, two = true, deep = 1.1 }), nil, { slide = -1 }) },
			{ cancel = 30, step = 1.8, hits = { 11, 20 }, marks = { { 11, "scythe/reap", 0.75 }, { 20, "scythe/reap", 0.8, true } }, keys = tweak(whirl({ w = 6, e = 21, c = 30, two = true, tilt = -12 }), { [4] = { slide = 0.5 } }, { slide = -1 }) },
			{ cancel = 48, step = 2.2, recover = 26, hits = { 20 }, slam = 20, marks = { { 20, "scythe/fall", 0.95 } }, keys = tweak(overhead({ w = 13, h = 20, c = 48, two = true, rise = 0.45, deep = 1.25 }), nil, { slide = -1 }) },
		} }

	---------------------------------------------------------------- 8. war fan (Melodin, light): a dance, always on the beat
	do
		local ready = { root = V(0, -0.1, 0), lean = -4, twist = 24, tilt = 4, arm = V(0.35, 0.1, 0.9), off = V(-0.6, -0.9, -0.3), blade = V(-0.1, 0.9, 0.4), edge = V(1, 0, 0), rf = V(0.25, -3, 0.8), lf = V(-0.3, -3, -0.6) }
		M1.fan = { weight = "light", reset = 0.9, ready = ready, steps = {
			{ cancel = 18, step = 1.3, events = { [0] = "open" }, hits = { 8 }, marks = { { 8, "fan/gust", 0.8, false, 12 } }, keys = tweak(forehand({ w = 5, h = 8, c = 18, from = 0.4, to = 0.1, deep = 0.25 }), { [1] = { tilt = -10, off = V(-0.8, 0.1, 0.5) }, [4] = { tilt = 12, off = V(-0.5, -0.8, -0.5), lean = -2 } }) },
			{ cancel = 18, step = 1.0, hits = { 8 }, marks = { { 8, "fan/gust", 0.8, true, 30 } }, keys = tweak(backhand({ w = 5, h = 8, c = 18, from = -0.2, to = 0.7, deep = 0.35 }), { [1] = { tilt = 12 }, [4] = { tilt = -12, lean = -10, off = V(-0.9, 0.5, 0) } }) },
			{ cancel = 18, step = 1.5, events = { [0] = "shut" }, hits = { 7 }, marks = { { 7, "rapier/pierce", 0.65 } }, keys = tweak(thrust({ w = 4, h = 7, c = 18, deep = 0.6, height = 0.15 }), { [1] = { off = V(-0.5, 0.3, 0.9) }, [2] = { off = V(-0.7, 0.6, -0.7) } }) },
			{ cancel = 24, step = 1.0, events = { [0] = "open" }, hits = { 9, 16 }, marks = { { 9, "fan/bloom", 0.9 }, { 16, "fan/gust", 0.8, true, -10 } }, keys = tweak(whirl({ w = 4, e = 18, c = 24, y = 0.3, tilt = 10, deep = 0.2 }), { [2] = { off = V(-0.8, 0.8, 0), lf = V(-0.3, -2.2, -1.0) }, [4] = { off = V(-0.6, 0.6, 0.4) } }) },
			{ cancel = 36, step = 1.8, recover = 20, events = { [0] = "open" }, hits = { 15 }, marks = { { 15, "fan/gale", 1, false, 40 } }, keys = { -- bows back, then throws the wind
				{ f = 10, ease = "out", root = V(0, 0, -0.5), lean = -26, twist = -50, tilt = -8, arm = V(0.7, 0.8, -0.4), blade = V(0.5, 0.9, -0.5), edge = V(0, 0.5, 1), off = V(-0.3, 0.5, 1), rf = V(0.4, -3, -0.9), lf = V(-0.4, -2.3, 1.1) },
				{ f = 15, ease = "in", root = V(0, -0.8, 1.0), lean = 30, twist = 40, tilt = 0, arm = V(0, -0.1, 1), blade = V(-0.2, 0.3, 1), edge = V(-0.6, -0.8, 0), off = V(-0.8, 0.4, -0.7), rf = V(0.5, -3, -1.2), lf = V(-0.5, -3, 1.9) },
				{ f = 18, ease = "linear", twist = 58, arm = V(-0.6, -0.3, 0.8), blade = V(-0.9, 0, 0.4) },
				{ f = 36, ease = "out", root = V(0, -0.7, 0.8), lean = 24 },
			} },
		} }
	end

	---------------------------------------------------------------- 9. sword and shield (Terran, medium): shield first
	do
		local guard, up = V(0.1, -0.15, 1), V(0, 0, 1)
		local ready = { root = V(0, -0.4, 0), lean = 10, twist = -28, tilt = 0, arm = V(0.65, -0.55, 0.3), off = V(-0.15, -0.3, 1), blade = V(0.35, 0.85, 0.35), edge = V(0, 0, 1), blade2 = V(0.05, 0, 1), edge2 = V(0, 1, 0), rf = V(0.7, -3, -0.9), lf = V(-0.5, -3, 1.1) }
		local cover = { off = V(-0.35, -0.35, 0.9), blade2 = V(-0.3, 0, 1), edge2 = V(0, 1, 0) }
		M1.swordShield = { weight = "medium", reset = 1.0, ready = ready, steps = {
			{ cancel = 22, step = 1.5, hits = { 9 }, marks = { { 9, "blade/level", 0.65, false, 24 } }, keys = tweak(forehand({ w = 6, h = 9, c = 22, from = 0.7, to = -0.35 }), nil, cover) },
			{ cancel = 21, step = 1.1, hits = { 9 }, marks = { { 9, "blade/level", 0.65, true, 8 } }, keys = tweak(backhand({ w = 6, h = 9, c = 21, from = -0.1, to = 0.15 }), nil, { off = V(-0.7, -0.5, 0.5), blade2 = V(-0.7, 0, 0.7), edge2 = V(0, 1, 0) }) },
			{ cancel = 26, step = 2.0, hits = { 11 }, blunt = true, impact = { { 11, "swing", 0.6 } }, keys = { -- the shield is a weapon too
				{ f = 7, ease = "out", root = V(0, -0.8, -0.4), lean = 14, twist = 42, tilt = 0, arm = V(0.7, -0.7, -0.3), blade = V(0.5, 0.5, -0.7), off = V(-0.7, -0.3, 0.3), blade2 = V(-0.3, 0, 0.9), edge2 = V(0, 1, 0), rf = V(0.7, -3, 0.8), lf = V(-0.6, -3, -0.8) },
				{ f = 11, ease = "in", root = V(0, -0.75, 1.2), lean = 20, twist = -42, off = V(0, 0, 1), blade2 = V(0.05, 0.05, 1), arm = V(0.8, -0.5, -0.5), rf = V(0.7, -3, -1.3), lf = V(-0.5, -3, 2.0) },
				{ f = 26, ease = "out", lean = 17 },
			} },
			{ cancel = 42, step = 2.0, recover = 22, hits = { 18 }, slam = 18, marks = { { 18, "blade/split", 0.9 } }, keys = tweak(overhead({ w = 11, h = 18, c = 42, rise = 0.5, deep = 1.1, lead = "R" }), { [1] = { off = V(-0.1, 0, 1), blade2 = V(0, 0.1, 1) }, [3] = { off = V(-0.8, -0.4, -0.2), blade2 = V(-1, 0, 0) } }, { edge2 = V(0, 1, 0) }) },
		} }
	end

	---------------------------------------------------------------- 10. war hammer (Forgekin, very heavy): blunt, no slashes
	M1.hammer = { weight = "veryHeavy", reset = 1.3, blunt = true,
		ready = { root = V(0, -0.35, 0), lean = 10, twist = -30, tilt = 0, arm = V(0.1, -0.9, 0.45), off = "grip", slide = -1, blade = V(0.75, -0.25, 0.4), edge = V(0, 0, 1), rf = V(0.9, -3, -0.6), lf = V(-0.8, -3, 0.8) },
		steps = {
			{ cancel = 44, step = 1.8, hits = { 21 }, impact = { { 21, "swing", 0.9 } }, drag = 8, keys = {
				{ f = 15, ease = "out", root = V(0.25, -0.6, -0.4), lean = 10, twist = -80, arm = V(0.5, -0.75, -0.1), blade = V(0.8, -0.3, -0.75), edge = V(0.6, 0, 0.8) },
				{ f = 19, ease = "heave", root = V(0.1, -0.7, 0.1), lean = 14, twist = -25, arm = V(0.1, -0.5, 0.9), blade = V(0.85, -0.15, 0.6), edge = V(-0.6, 0, 0.8) },
				{ f = 21, ease = "linear", root = V(-0.1, -0.7, 0.4), lean = 14, twist = 30, arm = V(-0.42, -0.41, 0.81), blade = V(-0.3, -0.05, 1), edge = V(-1, 0, -0.2), rf = V(0.5, -3, 1.3), lf = V(-0.9, -3, -0.5) },
				{ f = 27, ease = "out", root = V(-0.4, -0.75, 0.4), lean = 18, twist = 57, tilt = 8, slide = 0.2, arm = V(-0.93, -0.36, 0.1), blade = V(-1, -0.1, -0.3), edge = V(0.3, 0, -1) },
				{ f = 44, ease = "out", root = V(-0.45, -0.8, 0.4), twist = 64 },
			} },
			{ cancel = 42, step = 1.5, hits = { 19 }, impact = { { 19, "swing", 0.95 } }, keys = { -- the weight comes straight back
				{ f = 11, ease = "out", root = V(-0.5, -0.9, 0), lean = 16, twist = 78, tilt = 4, slide = -0.1, arm = V(-0.9, -0.45, 0), blade = V(-0.85, -0.2, -0.65), edge = V(-0.6, 0, 0.8) },
				{ f = 17, ease = "heave", root = V(0, -0.8, 0.5), lean = 16, twist = 30, tilt = 0, slide = -1, arm = V(-0.55, -0.35, 0.8), blade = V(-0.75, 0, 0.7), edge = V(0.7, 0, 0.75), lf = V(-0.8, -3, 1.5), rf = V(0.8, -3, -0.8) },
				{ f = 19, ease = "linear", twist = -8, arm = V(-0.15, -0.35, 1), blade = V(0.2, 0.05, 1), edge = V(1, 0, -0.2) },
				{ f = 25, ease = "out", root = V(0.4, -0.7, 0.3), lean = 12, twist = -58, tilt = -8, arm = V(0.3, -0.5, 0.5), blade = V(1, 0.05, -0.3), edge = V(-0.3, 0, -1) },
				{ f = 42, ease = "out", twist = -62, root = V(0.4, -0.8, 0.2) },
			} },
			{ cancel = 42, step = 1.5, hits = { 19 }, impact = { { 19, "swing", 0.95 } }, drag = 5, keys = { -- uppercut from the floor
				{ f = 11, ease = "out", root = V(0.2, -1.2, -0.1), lean = 30, twist = -50, tilt = 0, arm = V(0.3, -0.85, 0.1), blade = V(0.4, -0.5, -0.8), edge = V(0.3, -0.5, 0.8), lf = V(-0.8, -3, 1.0) },
				{ f = 17, ease = "heave", root = V(0, -1.0, 0.6), lean = 22, twist = -6, arm = V(-0.2, -0.55, 0.9), blade = V(0.05, -0.35, 1), edge = V(0, 1, 0.3), rf = V(0.6, -3, 1.2), lf = V(-0.8, -3, -0.9) },
				{ f = 20, ease = "linear", root = V(0, 0, 0.5), lean = -6, twist = 12, arm = V(-0.3, 0.5, 0.9), blade = V(-0.05, 0.9, 0.5) },
				{ f = 27, ease = "out", root = V(0, 0.25, -0.2), lean = -22, twist = 4, arm = V(-0.28, 0.95, 0.12), blade = V(0, 0.75, -0.7) },
				{ f = 42, ease = "out", lean = -20, blade = V(0, 0.55, -0.9) },
			} },
			{ cancel = 62, step = 2.0, recover = 32, hits = { 20 }, slam = 20, impact = { { 20, "slam", 0.85 } }, keys = { -- already overhead, so it just falls
				{ f = 11, ease = "out", root = V(0, 0.4, -0.3), lean = -26, twist = -8, slide = -0.7, arm = V(-0.28, 0.95, 0.11), blade = V(0.05, 0.3, -1), edge = V(0, 1, 0.3), lf = V(-0.8, -2.4, 1.0) },
				{ f = 18, ease = "heave", root = V(0, -0.2, 0.3), lean = 10, twist = 0, slide = -1, arm = V(-0.3, 0.4, 1), blade = V(0, 0.75, 0.9), edge = V(0, -0.8, 0.8), lf = V(-0.8, -3, 1.9), rf = V(0.9, -3, -1.0) },
				{ f = 20, ease = "linear", root = V(0, -1.0, 0.8), lean = 34, twist = 8, arm = V(-0.3, -0.5, 0.9), blade = V(0, -0.08, 1), edge = V(0, -1, -0.08) },
				{ f = 50, ease = "out", root = V(0, -1.05, 0.8) },
				{ f = 62, ease = "smooth", root = V(0, -0.8, 0.4), lean = 24 },
			} },
		} }

	---------------------------------------------------------------- 11. dual blades (light): left, right, both
	do
		-- changed: both fists in front of the chest and the blades backhanded, out of the bottom of the fists
		local ready = { root = V(0, -0.6, 0), lean = 20, twist = 14, tilt = 0, arm = V(-0.3, -0.5, 0.85), off = V(0.2, -0.15, 1), blade = V(0.85, -0.3, 0.45), edge = V(0.45, 0, 0.9), blade2 = V(-0.85, -0.2, 0.5), edge2 = V(-0.45, 0, 0.9), rf = V(0.8, -3, -1.0), lf = V(-0.7, -3, 1.1) }
		local restL = { off = V(-0.6, -0.55, 0.45), blade2 = V(-0.6, 0.2, 0.8) }
		local one = tweak(forehand({ w = 3, h = 6, c = 15, from = 0.55, to = -0.35, deep = 0.7 }), nil, restL)
		local two = mirror(tweak(forehand({ w = 4, h = 7, c = 16, from = 0.1, to = 0.3, deep = 0.7 }), nil, restL))
		M1.dualBlades = { weight = "light", reset = 0.8, ready = ready, steps = {
			{ cancel = 15, step = 1.3, hits = { 6 }, marks = { { 6, "dagger/slash", 0.8, false, 38 } }, keys = one },
			{ cancel = 16, step = 1.2, hits = { 7 }, marks = { { 7, "dagger/slash", 0.8, true, -10 } }, keys = two },
			{ cancel = 18, step = 1.3, hits = { 7, 9 }, marks = { { 7, "dagger/fan", 0.7 } }, keys = { -- both rip upward
				{ f = 4, ease = "out", root = V(0, -1.2, 0), lean = 36, twist = -10, tilt = 0, arm = V(0.6, -0.8, -0.3), blade = V(0.5, -0.5, -0.7), off = V(-0.6, -0.8, -0.3), blade2 = V(-0.5, -0.5, -0.7), rf = V(0.7, -3, 1.0), lf = V(-0.7, -3, -0.8) },
				{ f = 7, ease = "in", root = V(0, -0.7, 0.7), lean = 14, arm = V(0.2, 0, 1), blade = V(0.1, 0.1, 1), edge = V(0, 1, 0), off = V(-0.2, 0, 1), blade2 = V(-0.1, 0.1, 1), edge2 = V(0, 1, 0) },
				{ f = 10, ease = "linear", root = V(0, -0.1, 0.5), lean = -8, arm = V(0.4, 0.95, 0.4), blade = V(0.4, 1, -0.2), off = V(-0.4, 0.95, 0.4), blade2 = V(-0.4, 1, -0.2) },
				{ f = 18, ease = "out", lean = -12 },
			} },
			{ cancel = 20, step = 1.4, hits = { 7, 12 }, marks = { { 7, "dagger/slash", 0.8 }, { 12, "dagger/whirl", 0.75 } }, keys = { -- turn with both out
				{ f = 4, ease = "out", root = V(0, -0.9, 0), lean = 16, twist = -45, arm = V(0.95, -0.1, -0.1), blade = V(0.9, 0, -0.4), edge = V(0.4, 0, 0.9), off = V(0, -0.2, 1), blade2 = V(0.7, 0, 0.6), edge2 = V(-0.6, 0, 0.7) },
				{ f = 6, ease = "in", spin = 50, root = V(0, -0.8, 0.3), lean = 8, twist = 0, tilt = 8, arm = V(1, 0, 0.2), blade = V(1, 0, 0.4), edge = V(-0.4, 0, 1), off = V(-1, 0.1, -0.1), blade2 = V(-1, 0, -0.3), edge2 = V(0.3, 0, -1), rf = V(0.6, -3, 0.4), lf = V(-0.6, -3, -0.4) },
				{ f = 15, ease = "linear", spin = 350 },
				{ f = 20, ease = "out", spin = 360, root = V(0, -0.9, 0), lean = 20, tilt = 0, arm = V(0.9, 0.1, -0.2), blade = V(0.8, 0.5, -0.5), off = V(-0.9, 0.1, -0.2), blade2 = V(-0.8, 0.5, -0.5) },
			} },
			{ cancel = 32, step = 2.4, recover = 18, hits = { 11 }, marks = { { 11, "dagger/cross", 0.95 } }, keys = { -- X
				{ f = 7, ease = "out", root = V(0, -0.2, -0.5), lean = -16, twist = 0, arm = V(0.5, 0.95, -0.2), blade = V(0.3, 0.6, -0.9), edge = V(0, 1, 0.5), off = V(-0.5, 0.95, -0.2), blade2 = V(-0.3, 0.6, -0.9), edge2 = V(0, 1, 0.5) },
				{ f = 11, ease = "in", root = V(0, -1.1, 1.0), lean = 34, arm = V(-0.1, -0.1, 1), blade = V(-0.5, 0, 0.9), edge = V(-0.8, -0.6, 0), off = V(0.1, -0.1, 1), blade2 = V(0.5, 0, 0.9), edge2 = V(0.8, -0.6, 0), rf = V(0.7, -3, 2.0), lf = V(-0.7, -3, -1.3) },
				{ f = 14, ease = "linear", arm = V(-0.5, -0.7, 0.6), blade = V(-0.9, -0.5, 0), off = V(0.5, -0.7, 0.6), blade2 = V(0.9, -0.5, 0) },
				{ f = 32, ease = "out", root = V(0, -1.15, 0.8), lean = 30 },
			} },
		} }
	end

	-- 12. spear: already done in the game, and the best one there. Left alone on purpose.

	---------------------------------------------------------------- 13. blade (medium): the honest starter sword
	do
		local off = V(-0.7, -0.7, 0.1)
		local ready = { root = V(0, -0.25, 0), lean = 4, twist = 12, tilt = 0, arm = V(0.35, -0.5, 0.85), off = off, blade = V(0.05, 0.6, 0.8), edge = V(0, -0.8, 0.6), rf = V(0.5, -3, 0.8), lf = V(-0.5, -3, -0.8) }
		local free = { off = off }
		M1.blade = { weight = "medium", reset = 1.0, ready = ready, steps = {
			{ cancel = 21, step = 1.4, hits = { 8 }, marks = { { 8, "blade/level", 0.6, false, 26 } }, keys = tweak(forehand({ w = 5, h = 8, c = 21, from = 0.75, to = -0.4 }), { [4] = { off = V(-0.5, -0.5, -0.8) } }, free) },
			{ cancel = 20, step = 1.2, hits = { 8 }, marks = { { 8, "blade/level", 0.6, true, 14 } }, keys = tweak(backhand({ w = 5, h = 8, c = 20, from = -0.15, to = 0.1 }), { [3] = { off = V(-0.9, -0.2, 0) } }, free) },
			{ cancel = 21, step = 1.8, hits = { 9 }, marks = { { 9, "rapier/pierce", 0.75 } }, keys = tweak(thrust({ w = 6, h = 9, c = 21 }), { [1] = { off = V(-0.3, 0, 1) }, [2] = { off = V(-0.7, -0.1, -0.8) } }, free) },
			{ cancel = 38, step = 2.0, recover = 20, hits = { 16 }, marks = { { 16, "blade/split", 0.85 } }, keys = tweak(overhead({ w = 10, h = 16, c = 38, rise = 0.3, deep = 1.1, lead = "R" }), { [1] = { off = V(-0.5, 0.2, 0.9) }, [3] = { off = V(-0.8, 0, -0.7) } }, free) },
		} }
	end

	---------------------------------------------------------------- turning a step into a playable attack
	local function endPose(set, i)
		if i < 1 then
			return set.ready
		end
		local keys = { with(endPose(set, i - 1), { f = 0 }) }
		for _, k in set.steps[i].keys do
			table.insert(keys, k)
		end
		local filled = PoseKit.keys({ keys = keys })
		local last = table.clone(filled[#filled])
		last.go, last.spin, last.flip = nil, nil, nil -- a finished turn starts again from zero
		last.f, last.ease = nil, nil
		return last
	end

	-- The attack for click i. Cached, so call it as often as you like.
	function M1.attack(weapon, i)
		local set = assert(M1[weapon], "M1: no weapon called " .. tostring(weapon))
		local step = set.steps[i]
		if step._attack then
			return step._attack
		end
		local keys = { with(endPose(set, i - 1), { f = 0 }) }
		for _, k in step.keys do
			table.insert(keys, k)
		end
		local travel = V(0, 0, step.step or 0)
		for n, k in keys do
			if n > 1 then
				-- step in with the hit, not before it
				local t = math.clamp(k.f / step.hits[1], 0, 1)
				k = table.clone(k)
				k.go = (k.go or Vector3.new()) + travel * (t * t)
				keys[n] = k
			end
		end
		local done = keys[#keys]
		local turned = 0
		for _, k in keys do
			turned = k.spin or turned
		end
		table.insert(keys, with(set.ready, { f = step.cancel + (step.recover or 16), ease = "smooth", go = travel, spin = turned }))
		done.f = math.min(done.f, step.cancel)
		local events = table.clone(step.events or {})
		for _, f in step.hits do
			events[f] = "hit"
		end
		if step.drag then
			events[step.drag] = "drag"
		end
		if step.land then
			events[step.land] = "land"
		end
		local before = if i > 1 then M1.attack(weapon, i - 1) else nil
		step._attack = { before = before, weight = set.weight, keys = keys, events = events, cancel = step.cancel, step = step }
		return step._attack
	end

	return M1
end
