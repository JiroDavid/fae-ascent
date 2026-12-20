--!strict
-- holding the attack button: how every weapon winds up, and the one big blow it lets go
-- same terms as Swings; hold is reached quickly, deep slowly while the charge fills
-- tip is how far from the hand the power gathers
local ACROSS, DOWN = { 1, 0, 0.12 }, { 0, -1, 0 }
local FORWARD = { 0, 0, -1 }
local PICK = { -0.75, -0.1, -0.4 }
local FLAT = { 0.05, 0.1, -1 }
local ARMS_OUT_R, ARMS_OUT_L = { { 1.85, 0.3, -0.5 }, { 0.85, 0, -0.5 } }, { { -1.85, 0.3, -0.5 }, { -0.85, 0, -0.5 } }

type Hold = { tip: number, keys: { any } }

return function(swing: (string, any, { [string]: any }, { any }) -> (), guards: { [string]: any }): { [string]: Hold }
	local holds: { [string]: Hold } = {}
	local function charge(kind: string, tip: number, hold: any, deep: any, props: { [string]: any }, keys: { any })
		holds[kind] = { tip = tip, keys = { hold, deep } }
		-- the blow starts where the wind up ended
		local from = table.clone(guards[kind])
		for _, key in { hold, deep } do
			for name, value in key do
				from[name] = value
			end
		end
		local first = table.clone(from)
		for name, value in keys[1] do
			first[name] = value
		end
		first.ease = keys[1].ease
		keys[1] = first
		swing(kind .. "_charge", guards[kind], props, keys)
	end

	-- drawn from the hip and gone
	charge("blade", 3, {
		body = { 0, -0.65, 0.1, -10, 34, 0 },
		chest = { -10, 18, 0 },
		right = { { -0.45, -0.45, -0.95 }, { -0.6, -0.1, 0.8 } },
		left = { { -0.95, -0.5, -0.6 }, { 0.3, 0, -1 } },
		rightFoot = { 0.5, -0.9 },
		leftFoot = { -0.6, 0.9, 0, 40 },
	}, { body = { 0, -0.9, 0.2, -16, 42, 0 }, chest = { -14, 26, 0 } }, {
		fx = "arc",
		radius = 8,
		thick = 2.4,
		tilt = 6,
		shake = 0.8,
		stop = 0.12,
		pitch = 0.95,
		burden = 0.4,
		push = { { 0.06, 70 } },
	}, {
		{
			t = 0.14,
			ease = "in",
			body = { 0, -0.8, -0.6, -16, 20, 0 },
			right = { { 0.1, 0.1, -1.6 }, { -0.75, 0, -0.65 } },
			rightFoot = { 0.5, -1.6 },
		},
		{
			t = 0.24,
			ease = "lin",
			body = { 0, -0.7, -0.6, -8, -34, 0 },
			chest = { -4, -30, 0 },
			right = { { 1.9, 0.3, -0.5 }, { 0.85, 0.1, -0.5 } },
			left = { { -1.4, -0.2, 0.3 }, { -0.3, 0, 0.9 } },
		},
		{ t = 0.5, ease = "out", body = { 0, -0.75, -0.6, -8, -38, 0 } },
	})

	-- straight up over the head until the whole body bends back, then the ground opens
	charge("greatsword", 4.5, {
		body = { 0, -0.3, 0.25, 8, -8, 0 },
		chest = { 14, -4, 0 },
		right = { { 0.35, 1.65, -0.65 }, { 0.05, 0.92, 0.35 } },
		grip = 1,
		rightFoot = { 0.75, 0.75, 0, -30 },
		leftFoot = { -0.65, -0.7 },
	}, {
		body = { 0, -0.6, 0.45, 13, -10, 0 },
		chest = { 20, -4, 0 },
		right = { { 0.35, 1.7, -0.3 }, { 0.05, 0.45, 0.9 } },
	}, {
		fx = "rift",
		radius = 12,
		thick = 4.4,
		tilt = 90,
		shake = 2,
		stop = 0.22,
		trail = 0.16,
		pitch = 0.45,
		burden = 0.15,
		push = { { 0.16, 34 } },
	}, {
		{
			t = 0.18,
			body = { 0, 0.15, 0, 6, -4, 0 },
			right = { { 0.3, 1.75, -0.5 }, { 0.05, 0.8, 0.6 } },
			leftFoot = { -0.6, -1.1, 0.7 },
		},
		{ t = 0.27, ease = "in", chest = { 4, 0, 0 }, right = { { 0.25, 1.3, -1.2 }, { 0.03, 0.9, -0.4 } } },
		{
			t = 0.34,
			ease = "lin",
			body = { 0, -1.15, -0.9, -18, 0, 0 },
			chest = { -34, 0, 0 },
			right = { { 0.12, -0.75, -1.45 }, { 0, -0.3, -0.95 } },
			leftFoot = { -0.7, -1.7, 0 },
		},
		{ t = 0.95, ease = "heavy", body = { 0, -1.3, -0.9, -18, 0, 0 } },
	})

	-- low behind the body, then round twice like a hammer thrower
	charge("hammer", 4.5, {
		body = { 0.1, -0.8, 0.1, -6, -46, 0 },
		chest = { -14, -28, 0 },
		right = { { 1.25, -0.8, -0.2 }, { 0.6, -0.2, 0.75 } },
		rightFoot = { 0.95, 0.6, 0, -30 },
		leftFoot = { -0.9, -0.5 },
	}, { body = { 0.15, -1.1, 0.2, -8, -60, 0 }, chest = { -18, -36, 0 } }, {
		fx = "whirl",
		radius = 12,
		thick = 4.4,
		tilt = 4,
		shake = 1.5,
		stop = 0.16,
		trail = 0.2,
		pitch = 0.45,
		burden = 0.2,
		rides = true,
		push = { { 0.3, 20 }, { 0.62, 20 } },
	}, {
		{
			t = 0.4,
			ease = "in",
			body = { 0, -0.5, 0, -2, 130, -6 },
			chest = { 0, 10, 0 },
			right = { { 0.4, 0, -1.4 }, { 0.3, 0.05, -0.95 } },
		},
		{ t = 0.75, ease = "lin", body = { 0, -0.35, -0.1, -2, 490, -6 }, leftFoot = { -0.5, -0.2, 0.7 } },
		{
			t = 1.1,
			ease = "out",
			body = { 0, -0.9, -0.3, -8, 750, 0 },
			chest = { -18, 26, 0 },
			right = { { -0.2, -0.5, -1.35 }, { -0.7, -0.35, -0.6 } },
			leftFoot = { -0.9, -0.8, 0 },
		},
	})

	-- the free hand calls, the blade waits behind the shoulder
	charge("scythe", 4.4, {
		body = { 0, -0.35, 0.1, -4, -30, 0 },
		chest = { -4, -18, 0 },
		right = { { 1.45, 0.35, 0.1 }, { 0.3, 0.75, 0.6 }, { 0, -0.6, 0.75 } },
		left = { { -0.65, 0.5, -1.5 }, { 0, 0.5, -0.85 }, { 0, -0.85, -0.5 } },
		rightFoot = { 0.5, 0.7, 0, -30 },
		leftFoot = { -0.5, -0.6 },
	}, { body = { 0, 0.15, 0.1, 2, -40, 0 }, rightFoot = { 0.35, 0.6, 0.5 }, leftFoot = { -0.35, 0.2, 0.75 } }, {
		fx = "whirl",
		radius = 10,
		thick = 2.6,
		tilt = 8,
		shake = 0.9,
		stop = 0.06,
		trail = 0.24,
		pitch = 0.8,
		burden = 0.4,
		rides = true,
	}, {
		{
			t = 0.18,
			ease = "in",
			body = { 0, -0.2, 0, -2, 20, 0 },
			right = { { 1.2, 0.2, -1 }, { 0.65, 0.1, -0.75 } },
			left = { { -1.4, 0.2, 0.1 }, { -0.4, 0, 0.9 } },
		},
		{
			t = 0.38,
			ease = "lin",
			body = { 0, -0.3, -0.2, -4, 250, -6 },
			right = { { 0.4, 0.15, -1.5 }, { 0.1, 0, -1 } },
			rightFoot = { 0.5, 0.4, 0 },
			leftFoot = { -0.5, -0.4, 0.4 },
		},
		{
			t = 0.65,
			ease = "out",
			body = { 0, -0.55, -0.2, -6, 374, 0 },
			chest = { -8, 16, 0 },
			right = { { -0.4, 0.1, -1.35 }, { -0.7, 0.05, -0.7 } },
			leftFoot = { -0.5, -0.6, 0 },
		},
	})

	-- everything behind the shield, then through
	charge("sword_shield", 0.5, {
		body = { 0, -0.75, 0.3, -10, -26, 0 },
		chest = { -10, 2, 0 },
		right = { { 1.5, -0.25, 0.45 }, { 0.15, 0.2, 0.96 } },
		left = { { -0.35, 0.35, -1.45 }, ACROSS, DOWN },
		rightFoot = { 0.65, 1.1, 0, -30 },
		leftFoot = { -0.5, -0.8 },
	}, { body = { 0, -1.05, 0.5, -16, -34, 0 }, rightFoot = { 0.65, 1.3, 0.1, -30 } }, {
		fx = "bash",
		radius = 6.5,
		tilt = 0,
		shake = 1.2,
		stop = 0.16,
		pitch = 0.7,
		burden = 0.3,
		push = { { 0.05, 88 } },
	}, {
		{
			t = 0.2,
			ease = "in",
			body = { 0, -0.75, -0.8, -24, -26, 0 },
			chest = { -8, -10, 0 },
			left = { { -0.2, 0.45, -1.85 }, ACROSS, DOWN },
			rightFoot = { 0.6, 1.2, 0.3 },
			leftFoot = { -0.5, -1.6 },
		},
		{ t = 0.7, ease = "out", body = { 0, -0.65, -0.8, -18, -24, 0 }, rightFoot = { 0.6, 0.8, 0 } },
	})

	-- up on the toes with the staff held to the sky
	charge("staff", 4.6, {
		body = { 0, 0, 0.1, 4, 0, 0 },
		chest = { 10, 0, 0 },
		right = { { 0.5, 1.4, -0.95 }, { 0, 1, -0.05 }, FORWARD },
		left = { { -0.55, 1.5, -1 }, { 0.3, 0.9, -0.3 }, { 0, 0.3, -1 } },
		rightFoot = { 0.45, 0.2 },
		leftFoot = { -0.45, -0.1 },
	}, {
		body = { 0, 0.22, 0.1, 7, 0, 0 },
		chest = { 16, 0, 0 },
		rightFoot = { 0.4, 0.2, 0.28 },
		leftFoot = { -0.4, 0, 0.28 },
	}, {
		fx = "cast",
		radius = 11,
		tilt = 0,
		shake = 0.9,
		stop = 0.05,
		pitch = 0.75,
		burden = 0.4,
	}, {
		{
			t = 0.16,
			body = { 0, 0.1, 0.2, 10, -8, 0 },
			right = { { 0.55, 1.5, -0.6 }, { 0.02, 0.9, 0.4 }, { 0, 0.4, -0.9 } },
		},
		{
			t = 0.34,
			ease = "in",
			body = { 0, -0.5, -0.6, -12, 12, 0 },
			chest = { -18, 8, 0 },
			right = { { 0.4, 0.15, -1.75 }, { 0, 0.2, -1 }, DOWN },
			left = { { -0.8, 0, -1.2 }, { 0.2, 0.2, -1 }, DOWN },
			rightFoot = { 0.5, 0.6, 0.2 },
			leftFoot = { -0.5, -1.2, 0 },
		},
		{ t = 0.75, ease = "out", body = { 0, -0.6, -0.6, -12, 14, 0 } },
	})

	-- the arm goes all the way up before the last chord
	charge("lute", 0.3, {
		body = { 0, -0.2, 0.2, 5, -22, 5 },
		chest = { 10, -8, -5 },
		right = { { 1.35, 1.45, -0.45 }, { -0.2, 0.9, -0.35 }, { -0.5, 0, -0.8 } },
		rightFoot = { 0.5, 0.4, 0, -20 },
		leftFoot = { -0.45, -0.45, 0, 10 },
	}, {
		body = { 0, -0.35, 0.35, 10, -30, 8 },
		chest = { 16, -12, -8 },
		leftFoot = { -0.4, -0.7, 0.5, 10 },
	}, {
		fx = "chord",
		radius = 15,
		tilt = 0,
		shake = 1.1,
		stop = 0.06,
		pitch = 0.65,
		note = 4,
		burden = 0.4,
	}, {
		{
			t = 0.3,
			ease = "in",
			body = { 0, -0.55, -0.3, -10, 14, -4 },
			chest = { -14, 10, 2 },
			right = { { 0.9, -0.9, -1.1 }, PICK, { -0.4, -0.9, -0.1 } },
			leftFoot = { -0.5, -0.8, 0 },
		},
		{
			t = 0.6,
			ease = "out",
			body = { 0, -0.4, -0.2, -2, 4, 0 },
			chest = { 2, 6, 0 },
			right = { { 1.65, -0.3, -0.5 }, { 0.3, 0, -0.9 } },
		},
	})

	-- drawn back like an arrow
	charge("rapier", 4.2, {
		body = { 0, -0.6, 0.3, -2, -36, 0 },
		chest = { 0, -18, 0 },
		right = { { 1.05, 0.5, -0.35 }, { -0.08, 0.02, -1 }, DOWN },
		left = { { -0.55, 0.45, -1.5 }, FORWARD, DOWN },
		rightFoot = { 0.45, 0.95, 0, -55 },
		leftFoot = { -0.35, -0.75 },
	}, {
		body = { 0, -0.9, 0.5, -4, -46, 0 },
		chest = { 0, -24, 0 },
		right = { { 1.1, 0.5, -0.05 }, { -0.08, 0.02, -1 }, DOWN },
	}, {
		fx = "pierce",
		tilt = 0,
		shake = 0.8,
		stop = 0.12,
		pitch = 1.05,
		burden = 0.35,
		push = { { 0.04, 105 } },
	}, {
		{
			t = 0.16,
			ease = "in",
			body = { 0, -0.95, -1, -14, 40, 0 },
			chest = { -4, 16, 0 },
			right = { { 0.15, 0.3, -2.5 }, FORWARD, DOWN },
			left = { { -1.3, 0.45, 0.8 }, { -0.2, 0.2, 0.95 } },
			rightFoot = { 0.3, -2 },
			leftFoot = { -0.45, 1.1, 0.2, 60 },
		},
		{ t = 0.48, ease = "out", body = { 0, -1, -1, -14, 42, 0 } },
	})

	-- belly to the ground, tail end up, pounce
	charge("claws", 1.2, {
		body = { 0, -1.3, 0.45, -64, 0, 0 },
		chest = { 10, 0, 0 },
		right = { { 0.7, -2.65, -1.75 }, FLAT, DOWN },
		left = { { -0.7, -2.65, -1.75 }, { -0.05, 0.1, -1 }, DOWN },
		rightFoot = { 0.75, 0.65, 0, -15 },
		leftFoot = { -0.75, 0.75, 0, 15 },
	}, { body = { 0, -1.15, 0.7, -80, 0, 0 }, chest = { 18, 0, 0 } }, {
		fx = "maul",
		radius = 7.5,
		thick = 1.2,
		tilt = 40,
		shake = 0.9,
		stop = 0.08,
		trail = 0.14,
		pitch = 1.05,
		burden = 0.3,
		push = { { 0.05, 82 } },
	}, {
		{
			t = 0.18,
			ease = "out",
			body = { 0, 0.5, -0.4, -26, 0, 0 },
			chest = { 10, 0, 0 },
			right = { { 1.2, 1.35, -1.05 }, { 0.1, 0.5, -0.85 }, { 0, -0.85, -0.5 } },
			left = { { -1.2, 1.35, -1.05 }, { -0.1, 0.5, -0.85 }, { 0, -0.85, -0.5 } },
			rightFoot = { 0.5, 1, 1.2 },
			leftFoot = { -0.5, 1.3, 1.4 },
		},
		{
			t = 0.3,
			ease = "in",
			body = { 0, -0.7, -0.8, -36, 14, 0 },
			chest = { -12, 18, 0 },
			right = { { 0, -1, -1.95 }, { -0.2, -0.7, -0.7 }, { 0, -0.7, 0.7 } },
			rightFoot = { 0.7, -0.4, 0 },
			leftFoot = { -0.7, 0.8, 0.2 },
		},
		{
			t = 0.42,
			ease = "lin",
			body = { 0, -1, -0.8, -40, -14, 0 },
			chest = { -12, -18, 0 },
			left = { { 0, -1.1, -1.95 }, { 0.2, -0.7, -0.7 }, { 0, -0.7, 0.7 } },
		},
		{ t = 0.65, ease = "out", body = { 0, -1.05, -0.8, -40, -10, 0 } },
	})

	-- folded up behind both blades, then through them in one spin
	charge("daggers", 1.6, {
		body = { 0, -0.95, 0.15, -22, 10, 0 },
		chest = { -12, 6, 0 },
		right = { { -0.4, 0.05, -1.1 }, { -0.85, 0.1, 0.35 } },
		left = { { 0.4, -0.2, -1.05 }, { 0.85, 0.1, 0.35 } },
		rightFoot = { 0.55, -0.7 },
		leftFoot = { -0.5, 1.1, 0.2, 30 },
	}, { body = { 0, -1.25, 0.25, -30, 16, 0 }, chest = { -16, 10, 0 } }, {
		fx = "cross",
		radius = 6.5,
		thick = 1.1,
		tilt = 30,
		shake = 0.5,
		stop = 0.04,
		trail = 0.24,
		pitch = 1.2,
		burden = 0.4,
		rides = true,
		push = { { 0.04, 92 } },
	}, {
		{
			t = 0.14,
			ease = "in",
			body = { 0, -0.6, -0.3, -10, -110, 0 },
			chest = { 0, -8, 0 },
			right = ARMS_OUT_R,
			left = ARMS_OUT_L,
			rightFoot = { 0.4, 0.2, 0.3 },
			leftFoot = { -0.4, 0.4, 0.6 },
		},
		{ t = 0.38, ease = "lin", body = { 0, -0.5, -0.3, -10, -620, 0 } },
		{
			t = 0.58,
			ease = "out",
			body = { 0, -0.95, -0.2, -20, -712, 0 },
			right = { { 1.3, -0.3, -0.9 }, { 0.5, -0.2, -0.85 } },
			left = { { -1.3, -0.3, -0.7 }, { -0.5, -0.1, 0.85 } },
			rightFoot = { 0.55, -0.7, 0 },
			leftFoot = { -0.55, 0.8, 0 },
		},
	})

	return holds
end
