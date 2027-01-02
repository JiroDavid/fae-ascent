--!nonstrict
-- Anime showpieces for the fast weapons. Examples of how far PoseKit can go.
-- Written with the enemy standing 6 studs in front of where the attack begins.
--   marks  = { { frame, formation, scale, mirror } } slashes on the enemy. They do not
--            have to line up with a hit: late marks are the "already dead" trick
--   ghosts = { { from, to } } leave afterimages     blink = { { from, to } } vanish
--   impact = { frame }  black and white impact frame, once per move at most
return function(PoseKit)
	local V = PoseKit.V
	local A = {}

	------------------------------------------------------------------ dual daggers
	local function crouch(f, ease, more)
		local k = { f = f, ease = ease, root = V(0, -0.7, 0), lean = 24, twist = 25, tilt = 0,
			arm = V(0.75, -0.55, 0.5), off = V(-0.7, -0.35, 0.7), blade = V(0.35, 0.25, 1), edge = V(0, -1, 0),
			blade2 = V(-0.7, 0.1, -0.7), edge2 = V(-0.7, 0, 0.7), rf = V(0.9, -3, -1.1), lf = V(-0.8, -3, 1.2) }
		for name, v in more or {} do
			k[name] = v
		end
		return k
	end

	-- rush in, two cuts, whirl, backflip off the enemy, then gone: the cuts land late
	A.daggerDance = { weapon = "dagger", weight = "light",
		events = { [8] = "hit", [13] = "hit", [19] = "hit", [23] = "hit", [31] = "hit", [70] = "hit", [74] = "hit", [78] = "hit" },
		marks = { { 8, "dagger/cross", 0.8 }, { 13, "dagger/rake", 0.8, true }, { 19, "dagger/whirl", 1 }, { 31, "dagger/fan", 1 },
			{ 70, "dagger/star", 1.7 }, { 74, "dagger/cross", 1.5, true }, { 78, "dagger/rake", 1.6 } },
		ghosts = { { 5, 9 }, { 17, 25 }, { 30, 42 } }, blink = { { 53, 55 } }, impact = { 70 }, launch = { { 31, 62, 1.6 } },
		keys = {
			crouch(0),
			{ f = 5, ease = "out", root = V(0, -1.3, -0.4), lean = 42, twist = 62, arm = V(0.8, -0.4, -0.6), blade = V(0.7, -0.2, -0.8), off = V(-0.3, -0.2, 1) },
			{ f = 8, ease = "in", go = V(-0.3, 0, 3.1), root = V(0, -0.7, 0.3), lean = 16, twist = -5, arm = V(-0.1, 0.05, 1), blade = V(0.3, 0.2, 1), edge = V(-0.8, 0.5, 0.2), rf = V(0.6, -3, 1.6), lf = V(-0.7, -3, -1.2) },
			{ f = 10, ease = "linear", twist = 48, arm = V(-0.75, 0.5, 0.6), blade = V(-0.9, 0.5, 0.1), off = V(-0.7, -0.6, -0.5), blade2 = V(-0.8, -0.2, -0.8) },
			{ f = 13, ease = "in", go = V(0.1, 0, 3.4), root = V(0, -0.9, 0.5), lean = 22, twist = -30, off = V(0.35, 0.05, 1), blade2 = V(0.6, 0, 0.8), edge2 = V(0.8, 0, -0.6), arm = V(0.7, -0.5, -0.4), blade = V(0.9, 0, -0.6), lf = V(-0.5, -3, 1.6), rf = V(0.8, -3, -1.0) },
			{ f = 16, ease = "out", root = V(0, -1.1, 0.2), lean = 20, twist = -62, off = V(0.8, -0.1, 0.2), blade2 = V(0.9, 0, -0.5) },
			-- two turns, arms wide
			{ f = 18, ease = "in", go = V(0.2, 0, 3.4), spin = 90, root = V(0, -0.9, 0), lean = 10, twist = 0, arm = V(1, 0.05, 0.1), blade = V(1, 0, 0.3), edge = V(0, 0, 1), off = V(-1, 0.1, -0.1), blade2 = V(-1, 0, -0.3), edge2 = V(0, 0, -1), rf = V(0.7, -3, 0.5), lf = V(-0.7, -3, -0.5) },
			{ f = 25, ease = "linear", go = V(0, 0, 3.7), spin = 720, root = V(0, -0.5, 0), tilt = 10 },
			{ f = 28, ease = "out", root = V(0, -1.3, 0.1), lean = 30, tilt = 0, arm = V(0.5, -0.8, -0.3), blade = V(0.5, -0.5, -0.6), off = V(-0.5, -0.8, -0.3), blade2 = V(-0.5, -0.5, -0.6), rf = V(0.6, -3, 0.9), lf = V(-0.7, -3, -0.9) },
			-- backflip kick off their chest, both blades ripping upward
			{ f = 31, ease = "in", go = V(0, 1.0, 3.4), flip = -50, root = V(0, 0.1, 0.2), lean = -12, arm = V(0.35, 0.9, 0.6), blade = V(0.2, 1, 0.5), off = V(-0.35, 0.9, 0.6), blade2 = V(-0.2, 1, 0.5), rf = V(0.5, -1.6, 2.2), lf = V(-0.6, -2.6, 0.9) },
			{ f = 37, ease = "linear", go = V(0, 3.2, 1.8), flip = -205, root = V(0, 0, 0), lean = 24, arm = V(0.9, 0.2, 0.3), blade = V(0.9, 0.1, -0.5), off = V(-0.9, 0.2, 0.3), blade2 = V(-0.9, 0.1, -0.5), rf = V(0.5, -1.9, 0.9), lf = V(-0.5, -1.7, 1.1) },
			{ f = 43, ease = "linear", go = V(0, 0, 0.4), flip = -360, root = V(0, -1.3, 0), lean = 36, twist = 30, arm = V(0.8, -0.5, -0.2), blade = V(0.8, -0.1, -0.7), off = V(-0.6, -0.6, 0.6), blade2 = V(-0.8, 0.1, -0.5), rf = V(1.0, -3, -1.4), lf = V(-0.8, -3, 1.3) },
			-- one breath of stillness
			{ f = 52, ease = "out", root = V(0, -1.55, -0.3), lean = 48, twist = 52, arm = V(0.7, -0.4, -0.7), blade = V(0.5, 0, -1), off = V(0.1, -0.5, 1), blade2 = V(-1, 0, 0.1) },
			{ f = 55, ease = "in", go = V(0, 0, 11.5), root = V(0, -1.4, 0.5), lean = 30, twist = -12, arm = V(1, -0.25, 0.1), blade = V(1, -0.1, -0.3), off = V(-1, -0.25, 0.1), blade2 = V(-1, -0.1, -0.3), rf = V(0.9, -3, 1.9), lf = V(-0.8, -3, -1.6) },
			{ f = 68, ease = "out", go = V(0, 0, 12.6), root = V(0, -1.5, 0.4), lean = 24, twist = -16 },
			-- stands up as it all goes off behind
			{ f = 86, ease = "smooth", root = V(0, -0.1, 0), lean = -2, twist = 8, arm = V(0.45, -1, 0.1), blade = V(0.4, -0.7, 0.7), off = V(-0.45, -1, 0.1), blade2 = V(-0.3, -0.5, -0.9), rf = V(0.5, -3, 0.4), lf = V(-0.5, -3, -0.4) },
			{ f = 104, ease = "smooth", lean = 0, twist = 4 },
		} }

	-- vanishes between every strike and hits from a new side each time
	A.daggerPhantom = { weapon = "dagger", weight = "light",
		events = { [11] = "hit", [20] = "hit", [29] = "hit", [38] = "hit", [58] = "slam" },
		marks = { { 11, "dagger/rake", 0.9 }, { 20, "dagger/rake", 0.9, true }, { 29, "dagger/fan", 0.9 }, { 38, "dagger/whirl", 1.2 }, { 58, "dagger/star", 1.6 }, { 62, "dagger/cross", 1.4 } },
		ghosts = { { 9, 13 }, { 18, 22 }, { 27, 31 }, { 52, 58 } }, blink = { { 7, 8 }, { 15, 17 }, { 24, 26 }, { 33, 35 } }, impact = { 58 },
		keys = {
			crouch(0),
			{ f = 6, ease = "out", root = V(0, -1.5, -0.3), lean = 44, twist = 58, arm = V(0.7, -0.5, -0.6), blade = V(0.6, 0, -0.9), off = V(-0.2, -0.4, 1) },
			-- from the left, straight through
			{ f = 8, ease = "linear", go = V(-4.2, 0, 4.8), spin = -65, root = V(0, -0.9, 0), lean = 30, twist = 40 },
			{ f = 11, ease = "linear", go = V(-0.8, 0, 4.6), root = V(0, -0.9, 0.4), lean = 24, twist = -10, arm = V(0.3, 0, 1), blade = V(0.6, 0, 0.9), edge = V(-0.8, 0, 0.5), rf = V(0.7, -3, 1.8), lf = V(-0.7, -3, -1.6) },
			{ f = 14, ease = "out", go = V(3.8, 0, 6.4), twist = 50, arm = V(-0.8, 0.2, 0.4), blade = V(-1, 0.2, -0.1) },
			-- from the right
			{ f = 17, ease = "linear", go = V(4.4, 0, 7.6), spin = 110, root = V(0, -0.7, 0), twist = -40, lean = 26, off = V(-0.9, 0.1, -0.1), blade2 = V(-0.9, 0.1, -0.4) },
			{ f = 20, ease = "linear", go = V(0.9, 0, 7.4), root = V(0, -0.9, 0.4), twist = 10, off = V(-0.1, 0, 1), blade2 = V(-0.3, 0, 1), edge2 = V(0.9, 0, 0.3) },
			{ f = 23, ease = "out", go = V(-3.8, 0, 6.2), twist = -52, off = V(0.8, 0.1, 0.4), blade2 = V(1, 0.1, -0.1) },
			-- from behind
			{ f = 26, ease = "linear", go = V(0.3, 0, 10.6), spin = 180, root = V(0, -0.8, 0), twist = 0, lean = 30, arm = V(0.9, 0.3, 0), blade = V(0.9, 0.5, -0.3), off = V(-0.9, 0.3, 0), blade2 = V(-0.9, 0.5, -0.3) },
			{ f = 29, ease = "linear", go = V(0.5, 0, 7.9), root = V(0, -1.0, 0.5), lean = 32, arm = V(0.1, 0, 1), blade = V(-0.5, 0, 0.9), edge = V(-0.9, 0, -0.4), off = V(-0.1, 0, 1), blade2 = V(0.5, 0, 0.9), edge2 = V(0.9, 0, -0.4) },
			{ f = 32, ease = "out", go = V(1.8, 0, 3.0), arm = V(-0.6, -0.3, 0.7), blade = V(-1, -0.2, 0), off = V(0.6, -0.3, 0.7), blade2 = V(1, -0.2, 0) },
			-- spinning rise from underneath
			{ f = 35, ease = "linear", go = V(0, 0, 3.4), spin = 360, root = V(0, -1.5, 0), lean = 12, arm = V(1, -0.2, 0.1), blade = V(1, 0, 0.2), edge = V(0, 0, 1), off = V(-1, -0.2, -0.1), blade2 = V(-1, 0, -0.2), edge2 = V(0, 0, -1) },
			{ f = 46, ease = "out", go = V(0, 6.2, 3.2), spin = 1080, root = V(0, 0, 0), lean = 0, rf = V(0.4, -2.9, -0.5), lf = V(-0.4, -2.3, 0.5) },
			-- hangs in the air, blades crossed behind the head
			{ f = 53, ease = "out", go = V(0, 6.6, 3.0), lean = -24, arm = V(0.35, 1, -0.25), blade = V(-0.2, 0.2, -1), off = V(-0.35, 1, -0.25), blade2 = V(0.2, 0.2, -1), rf = V(0.5, -2.3, -1.1), lf = V(-0.5, -2.0, -0.8) },
			{ f = 58, ease = "heave", go = V(0, 0, 3.6), root = V(0, -1.5, 0.5), lean = 54, arm = V(0.15, -0.5, 1), blade = V(-0.25, -0.7, 0.8), off = V(-0.15, -0.5, 1), blade2 = V(0.25, -0.7, 0.8), rf = V(1.0, -3, -1.3), lf = V(-0.9, -3, 1.6) },
			{ f = 74, ease = "out", root = V(0, -1.6, 0.4), lean = 50 },
			crouch(92, "smooth", { go = V(0, 0, 1.6), spin = 1080 }),
			crouch(100, "smooth", { go = V(0, 0, 1.6), spin = 1080 }),
		} }

	------------------------------------------------------------------ scythe
	-- advancing whirl, launcher, wheel in the air, guillotine, then throws it
	A.scytheStorm = { weapon = "scythe", weight = "medium",
		events = { [11] = "hit", [17] = "hit", [23] = "hit", [35] = "hit", [46] = "hit", [51] = "hit", [62] = "slam", [95] = "hit", [101] = "hit", [107] = "hit" },
		marks = { { 11, "scythe/reap", 0.8 }, { 17, "scythe/reap", 0.9, true }, { 23, "scythe/hook", 0.9 }, { 35, "scythe/hook", 1.2 }, { 46, "scythe/fall", 0.9 }, { 51, "scythe/hook", 1, true },
			{ 62, "scythe/fall", 1.6 }, { 95, "scythe/reap", 0.8 }, { 101, "scythe/hook", 0.9, true }, { 107, "scythe/reap", 1.2, true } },
		ghosts = { { 8, 26 }, { 40, 62 } }, impact = { 62 }, launch = { { 35, 62, 5.0 } },
		keys = {
			{ f = 0, root = V(0, -0.5, 0), lean = 10, twist = -40, tilt = 0, arm = V(0.3, -0.75, 0.45), off = "grip", slide = -1, blade = V(0.85, 0.3, -0.3), edge = V(0.3, 0, 0.9), rf = V(0.8, -3, -0.9), lf = V(-0.7, -3, 0.9) },
			{ f = 7, ease = "out", root = V(0.1, -0.9, -0.3), lean = 18, twist = -72, blade = V(0.7, 0, -0.8), edge = V(0.8, 0, 0.6) },
			-- three turns, each in a different tilt
			{ f = 10, ease = "in", go = V(0, 0, 0.6), spin = 60, root = V(0, -0.7, 0), lean = 12, twist = -10, arm = V(0.45, -0.3, 0.9), blade = V(0.7, 0.05, 0.75), edge = V(-0.7, 0, 0.7), rf = V(0.7, -3, 0.5), lf = V(-0.7, -3, -0.5) },
			{ f = 16, ease = "linear", go = V(0.2, 0, 1.2), spin = 400, tilt = 14 },
			{ f = 22, ease = "linear", go = V(-0.1, 0, 1.7), spin = 740, tilt = -14, root = V(0, -0.4, 0) },
			{ f = 27, ease = "out", go = V(0, 0, 2.0), spin = 1030, tilt = 0, root = V(0.2, -1.3, 0), lean = 24, twist = -10, arm = V(0.4, -0.85, 0.3), blade = V(0.8, -0.2, -0.5), edge = V(0.5, 0.2, 0.8), rf = V(0.9, -3, -0.8), lf = V(-0.8, -3, 1.0) },
			{ f = 31, ease = "smooth", spin = 1080, twist = -58 },
			-- launcher: everything goes up
			{ f = 35, ease = "in", go = V(0, 0.5, 1.9), root = V(0, -0.1, 0.4), lean = 0, twist = 15, arm = V(-0.3, 0.3, 1), blade = V(-0.05, 0.5, 0.9), rf = V(0.6, -3, -0.6), lf = V(-0.6, -2.7, 1.3) },
			{ f = 41, ease = "out", go = V(0, 5.2, 1.7), root = V(0, 0, 0), lean = -10, twist = 20, arm = V(-0.3, 0.9, 0.5), blade = V(-0.1, 1, -0.2), rf = V(0.5, -2.4, -1.2), lf = V(-0.5, -2.1, 0.7) },
			-- vertical wheel
			{ f = 44, ease = "in", go = V(0, 5.6, 1.7), flip = 40, lean = 14, twist = 0, arm = V(-0.3, 0.35, 1), blade = V(0, 0.45, 1), edge = V(0, -1, 0.45), rf = V(0.5, -2.2, 0.4), lf = V(-0.5, -2.0, 0.8) },
			{ f = 54, ease = "linear", go = V(0, 6.6, 1.3), flip = 720 },
			{ f = 58, ease = "out", go = V(0, 7.0, 1.2), root = V(0, 0, -0.1), lean = -24, arm = V(-0.28, 1, 0), blade = V(0, 0.3, -1), edge = V(0, 1, 0.3), rf = V(0.5, -2.4, -1.3), lf = V(-0.5, -1.9, -0.9) },
			{ f = 62, ease = "in", go = V(0, 0, 1.5), root = V(0, -1.3, 0.8), lean = 46, arm = V(-0.3, -0.5, 0.95), blade = V(0, -0.15, 1), edge = V(0, -1, -0.15), rf = V(0.9, -3, -1.2), lf = V(-0.8, -3, 1.8) },
			{ f = 76, ease = "out", root = V(0, -1.35, 0.7), lean = 42 },
			-- pivots and lets it go
			{ f = 85, ease = "smooth", root = V(0, -0.9, -0.3), lean = 8, twist = -70, arm = V(0.75, -0.3, -0.3), blade = V(0.9, 0, -0.7), edge = V(0.6, 0, 0.8), rf = V(0.9, -3, -1.0), lf = V(-0.8, -3, 1.0), flyAt = V(1.5, -0.3, 2.0), flySpin = 0 },
			{ f = 89, ease = "in", root = V(0, -0.8, 0.5), lean = 20, twist = 30, arm = V(0, 0.1, 1), off = V(-0.8, -0.3, -0.6), blade = V(0, 0.1, 1), fly = 1, flyAt = V(0.5, 0, 4.0), flySpin = 260 },
			{ f = 94, ease = "linear", twist = 40, arm = V(-0.1, 0.15, 1), flyAt = V(0, 0.3, 7.4), flySpin = 800 },
			{ f = 109, ease = "linear", root = V(0, -0.9, 0.4), twist = 34, flyAt = V(0, 0.5, 7.6), flySpin = 2420 },
			-- pulls it back and catches it mid turn
			{ f = 113, ease = "out", root = V(0, -0.7, -0.1), lean = 0, twist = -30, arm = V(0.5, 0.2, 0.8), blade = V(0.8, 0.6, 0) },
			{ f = 119, ease = "in", flyAt = V(1.6, 0.4, 2.4), flySpin = 3240, twist = -30 },
			{ f = 121, ease = "linear", fly = 0, flyAt = V(1.6, 0.2, 1.9), root = V(0, -0.9, -0.3), lean = 10, twist = -50 },
			{ f = 133, ease = "out", spin = 1440, root = V(0, -0.4, 0), lean = 6, twist = -25, arm = V(0.35, -0.4, 0.8), blade = V(0.3, 1, 0.2), edge = V(0, 0, 1) },
			{ f = 150, ease = "smooth", root = V(0, -0.2, 0), lean = 0, twist = -20, arm = V(0.5, -0.8, 0.4), blade = V(0.1, 1, -0.1), off = V(-0.5, -1, 0) },
		} }

	------------------------------------------------------------------ rapier
	A.rapierWaltz = (function()
		local function guard(f, ease, more)
			local k = { f = f, ease = ease, root = V(0, -0.25, 0), lean = 2, twist = 58, tilt = 0,
				arm = V(0.15, -0.3, 1), off = V(-0.35, -0.5, -1), blade = V(0, 0.1, 1), edge = V(0, -1, 0), rf = V(0.2, -3, 1.0), lf = V(-0.3, -3, -1.0) }
			for name, v in more or {} do
				k[name] = v
			end
			return k
		end
		local keys = {
			guard(0),
			{ f = 6, ease = "out", root = V(0, -0.8, -0.9), lean = -10, twist = 92, arm = V(0.75, -0.7, -0.1) },
			{ f = 9, ease = "in", go = V(0, 0, 0.4), root = V(0, -1.1, 1.2), lean = 30, twist = 48, arm = V(0, 0, 1), rf = V(0.2, -3, 2.8), lf = V(-0.5, -3, -1.5) },
			{ f = 13, ease = "out", lean = 32 },
		}
		local events, marks = { [9] = "hit" }, { { 9, "rapier/pierce", 1 } }
		-- a storm of thrusts that slowly pushes forward
		local spots = { { 0.16, 0.22 }, { -0.14, -0.1 }, { 0.05, 0.3 }, { -0.18, 0.12 }, { 0.14, -0.18 }, { -0.05, 0.02 }, { 0.2, 0.05 }, { -0.1, 0.25 } }
		for i, p in spots do
			local f = 13 + i * 4
			table.insert(keys, { f = f - 2, ease = "out", go = V(0, 0, 0.3 + i * 0.07), root = V(-p[1], -0.7, 0.1), lean = 8, twist = 84, arm = V(0.6, -0.5, 0.35), blade = V(p[1] * 0.5, p[2] * 0.5, 1) })
			table.insert(keys, { f = f, ease = "linear", root = V(p[1] * 1.5, -0.8 + p[2], 1.0), lean = 22, twist = 48, arm = V(p[1], p[2], 1) })
			events[f] = "hit"
			table.insert(marks, { f, "rapier/cluster", 1, i % 2 == 0 })
		end
		for _, k in {
			-- pirouette round their side, cape and all
			{ f = 50, ease = "smooth", go = V(2.2, 0, 1.6), spin = 190, root = V(0, -0.1, 0), lean = 0, twist = 20, arm = V(0.7, 0.3, 0.6), blade = V(0.3, 1, 0.2), off = V(-0.9, 0.1, 0), rf = V(0.3, -3, 0.2), lf = V(-0.4, -2.3, 0.5) },
			{ f = 57, ease = "smooth", go = V(3.6, 0, 3.0), spin = 408, root = V(0, -0.5, -0.6), lean = -6, twist = 84, arm = V(0.7, -0.55, 0), blade = V(0, 0.05, 1), off = V(-0.35, -0.3, -1), rf = V(0.2, -3, 0.9), lf = V(-0.3, -3, -1.2) },
			{ f = 60, ease = "in", root = V(0, -0.9, 1.1), lean = 26, twist = 48, arm = V(0, 0.05, 1), rf = V(0.2, -3, 2.5), lf = V(-0.5, -3, -1.5) },
			{ f = 65, ease = "out", lean = 28 },
			-- slides back out and goes perfectly still
			{ f = 74, ease = "out", go = V(0, 0, -1.2), spin = 360, root = V(0, -1.0, -0.8), lean = -8, twist = 96, arm = V(0.85, 0.05, -0.5), blade = V(-0.02, -0.03, 1), rf = V(0.2, -3, 1.2), lf = V(-0.3, -3, -1.7) },
			{ f = 90, ease = "out", root = V(0, -1.15, -0.95), lean = -10 },
			{ f = 93, ease = "in", go = V(0, 0, 11.5), root = V(0, -1.3, 1.5), lean = 44, twist = 42, arm = V(0, 0, 1), blade = V(0, 0, 1), off = V(-0.5, 0.2, -1), rf = V(0.2, -3, 3.0), lf = V(-0.6, -3, -1.4) },
			{ f = 104, ease = "out", go = V(0, 0, 12.6), lean = 46 },
			-- rises and salutes. It bursts behind
			{ f = 122, ease = "smooth", root = V(0, 0, 0), lean = -2, twist = 30, arm = V(-0.15, 0.1, 1), blade = V(-0.05, 1, 0.05), off = V(-0.35, -1, -0.3), rf = V(0.3, -3, 0.3), lf = V(-0.3, -3, -0.3) },
			{ f = 140, ease = "smooth", arm = V(0.45, -0.9, 0.2), blade = V(0.6, -0.5, 0.5) },
		} do
			table.insert(keys, k)
		end
		for f, n in { [60] = "hit", [112] = "hit", [115] = "hit" } do
			events[f] = n
		end
		for _, m in { { 60, "rapier/twin", 1.1 }, { 93, "rapier/pierce", 1.4 }, { 112, "rapier/finisher", 1.8 }, { 115, "dagger/star", 1.3 } } do
			table.insert(marks, m)
		end
		return { weapon = "rapier", weight = "light", events = events, marks = marks, keys = keys,
			ghosts = { { 6, 10 }, { 44, 58 }, { 91, 95 } }, blink = { { 91, 92 } }, impact = { 112 } }
	end)()

	------------------------------------------------------------------ umbrella
	A.umbrellaTempest = (function()
		local keys = {
			{ f = 0, root = V(0, -0.2, 0), lean = 2, twist = 30, tilt = 0, arm = V(0.25, -0.6, 0.8), off = V(-0.6, -0.8, -0.2), blade = V(0.2, 0.85, 0.35), edge = V(0, 0, 1), rf = V(0.4, -3, 0.7), lf = V(-0.5, -3, -0.7) },
			{ f = 7, ease = "out", root = V(0, -0.8, -0.6), lean = -6, twist = 82, arm = V(0.6, -0.7, 0), off = V(-0.5, 0.1, 1), blade = V(0, 0.08, 1) },
			{ f = 10, ease = "in", go = V(0, 0, 1.2), root = V(0, -1.1, 1.2), lean = 30, twist = 48, arm = V(0, 0.05, 1), off = V(-0.5, 0.05, -1), rf = V(0.3, -3, 2.6), lf = V(-0.5, -3, -1.5) },
			{ f = 15, ease = "out", lean = 32 },
			{ f = 20, ease = "smooth", root = V(0, -1.0, -0.2), lean = 20, twist = -40, arm = V(0.9, -0.2, 0.1), off = V(-0.3, 0, 1), blade = V(0.9, 0.3, 0), rf = V(0.7, -3, 0.4), lf = V(-0.6, -3, -0.6), flyAt = V(2.2, 0.4, 1.2) },
		}
		-- lets go: it circles the enemy while the kick drives it round
		for i = 0, 10 do
			local a = math.rad(-60 + i * 72)
			local lifted = math.sin(i / 10 * math.pi)
			table.insert(keys, { f = 23 + i * 3, ease = "linear", fly = 1,
				go = V(0, 0.3 * lifted, 1.6 + i * 0.04), spin = i * 72, root = V(0, -0.5, 0), lean = 34 * lifted, twist = 0, tilt = 0,
				arm = V(1, 0.15, 0.1), off = V(-1, 0.15, -0.1), blade = V(0.3, 1, 0),
				rf = V(0.5, -3 + 2.4 * lifted, -0.4 - 1.8 * lifted), lf = V(-0.2, -3, 0),
				flyAt = V(math.sin(a) * 4.6, 0.9 + lifted * 0.6, 5.6 - math.cos(a) * 4.4), flySpin = i * 250 })
		end
		for _, k in {
			{ f = 58, ease = "smooth", go = V(0, 0, 2.0), spin = 720, fly = 0, flyAt = V(0.9, 1, 2.6), root = V(0, -1.1, 0), lean = 14, twist = 10, arm = V(0.3, 0.8, 0.4), off = V(-0.7, -0.6, 0.2), blade = V(0.05, 1, 0.1), rf = V(0.6, -3, 0.6), lf = V(-0.6, -3, -0.7) },
			-- opens overhead and floats
			{ f = 68, ease = "out", go = V(0, 5.6, 2.0), root = V(0, 0, 0), lean = -4, arm = V(0.15, 1, 0.1), blade = V(0, 1, 0), off = V(-0.8, -0.3, 0.3), rf = V(0.35, -2.9, -0.3), lf = V(-0.4, -2.2, 0.3) },
			{ f = 92, ease = "linear", go = V(0, 4.9, 2.2), spin = 780, lean = 6 },
			{ f = 99, ease = "out", go = V(0, 6.0, 2.0), spin = 720, lean = -14, arm = V(0.4, 1, -0.2), blade = V(0, -0.5, 1), rf = V(0.5, -2.2, -1.0), lf = V(-0.5, -1.9, -0.6) },
			{ f = 104, ease = "heave", go = V(0, 0, 2.6), root = V(0, -1.4, 0.6), lean = 44, twist = 30, arm = V(0, -0.35, 1), off = V(-0.8, 0.5, -0.6), blade = V(0, -0.35, 1), rf = V(0.6, -3, 1.9), lf = V(-0.7, -3, -1.3) },
			{ f = 120, ease = "out", root = V(0, -1.45, 0.6), lean = 42 },
			{ f = 138, ease = "smooth", root = V(0, -0.1, 0), lean = 0, twist = 25, arm = V(0.3, 0.1, 0.7), off = V(-0.5, -0.9, 0), blade = V(-0.5, 1, -0.5), rf = V(0.4, -3, 0.4), lf = V(-0.4, -3, -0.4) },
		} do
			table.insert(keys, k)
		end
		return { weapon = "umbrella", weight = "light", keys = keys,
			events = { [0] = "close", [10] = "hit", [21] = "open", [28] = "hit", [37] = "hit", [46] = "hit", [62] = "hit", [96] = "close", [104] = "slam" },
			marks = { { 10, "umbrella/pinwheel", 1 }, { 28, "umbrella/petals", 0.9 }, { 37, "umbrella/rising", 1, true }, { 46, "umbrella/petals", 1.1, true }, { 62, "umbrella/rising", 1.2 }, { 104, "umbrella/drop", 1.6 }, { 108, "umbrella/pinwheel", 1.9 } },
			ghosts = { { 7, 11 }, { 24, 54 }, { 99, 104 } }, impact = { 104 }, launch = { { 62, 104, 2.2 } } }
	end)()

	------------------------------------------------------------------ katana
	-- almost nothing happens. Then it already has
	A.katanaIaido = { weapon = "katana", weight = "light",
		events = { [74] = "hit", [78] = "hit", [82] = "hit", [88] = "hit" },
		marks = { { 74, "blade/level", 1.4 }, { 76, "blade/rising", 1.3 }, { 78, "blade/rising", 1.4, true }, { 80, "blade/split", 1.3 }, { 82, "dagger/rake", 1.6 }, { 84, "dagger/rake", 1.6, true }, { 88, "blade/level", 2.0, true } },
		ghosts = { { 33, 38 } }, blink = { { 34, 36 } }, impact = { 88 },
		keys = {
			{ f = 0, root = V(0, -0.3, 0), lean = 10, twist = 30, tilt = 0, arm = V(-0.55, -0.75, 0.55), off = V(-0.5, -0.95, 0.3), blade = V(-0.35, -0.35, -1), edge = V(0, 1, -0.3), rf = V(0.4, -3, 0.9), lf = V(-0.5, -3, -0.9) },
			{ f = 20, ease = "out", root = V(0, -1.0, -0.2), lean = 26, twist = 46, rf = V(0.4, -3, 1.4), lf = V(-0.6, -3, -1.4) },
			{ f = 33, ease = "smooth", root = V(0, -1.3, -0.4), lean = 34, twist = 54 },
			{ f = 37, ease = "in", go = V(0, 0, 12.0), root = V(0, -1.3, 0.8), lean = 24, twist = -38, arm = V(1, 0.1, 0.35), off = V(-0.8, -0.6, -0.5), blade = V(1, 0.1, 0.1), edge = V(0.1, 0, -1), rf = V(0.6, -3, 2.3), lf = V(-0.6, -3, -1.5) },
			{ f = 48, ease = "out", go = V(0, 0, 12.8), twist = -42 },
			-- flicks it clean, slides it home. The click sets it off
			{ f = 54, ease = "in", root = V(0, -0.9, 0.3), lean = 14, twist = -20, arm = V(0.8, -0.7, 0.2), blade = V(0.7, -0.7, 0.3) },
			{ f = 62, ease = "smooth", root = V(0, -0.6, 0), lean = 10, twist = 24, arm = V(-0.3, -0.45, 1), blade = V(-0.5, 0.1, -0.9), off = V(-0.5, -0.9, 0.4), rf = V(0.5, -3, 1.1), lf = V(-0.5, -3, -0.9) },
			{ f = 73, ease = "smooth", root = V(0, -0.7, 0), lean = 14, twist = 30, arm = V(-0.55, -0.75, 0.55), blade = V(-0.35, -0.35, -1) },
			{ f = 75, ease = "in", root = V(0, -0.8, 0), lean = 16 },
			{ f = 96, ease = "smooth", root = V(0, -0.1, 0), lean = 0, twist = 15, rf = V(0.4, -3, 0.4), lf = V(-0.4, -3, -0.4) },
			{ f = 116, ease = "smooth", lean = -1 },
		} }

	return A
end
