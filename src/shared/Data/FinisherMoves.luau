--!strict
-- the finishers of every race: one entry for each size of enemy. A race without one simply has no finisher yet.
-- The clips are looked up in Data/FinisherClips/<race>.luau, as long as they are missing the stand-ins below are played.
-- What a clip has to be like: docs/combat/FINISHERS.md
--
-- the space of a pair: the ground under the middle of the victim, which looks along -z at the attacker
local Finisher = require("../Rules/Finisher")

-- a key of a victim's stand-in: at in studs, turn in degrees about its middle (pitch back, yaw, roll), squash of all
-- parts, joints in degrees. What a key leaves out carries on from the one before
export type VictimKey = {
	t: number,
	at: { number }?,
	turn: { number }?,
	squash: { number }?,
	joints: { [string]: { number } }?,
}
export type Entry = {
	beats: Finisher.Beats,
	-- studs between the edge of the victim and the middle of the attacker
	gap: number,
	-- the enemy the clips are drawn with. Others of the same size stand further off or closer by the difference in radius
	made: string,
	-- both hands stay on the handle when the blade is led to the chest
	both: boolean?,
	-- the way of the attacker's middle in the space of the pair { t, x, y, z }, y above standing. Left out: he stays
	travel: { { number } }?,
	attacker: any,
	victim: { VictimKey },
}

-- the terms of Data/Swings, a key only names what is new
local function stand(duration: number, keys: { any }): any
	local out = {}
	local before: any = {
		body = { 0, 0, 0, 0, 0, 0 },
		chest = { 0, 0, 0 },
		right = { { 0.6, -0.2, -1.1 }, { 0.1, 0.35, -0.95 } },
		left = { { -1.4, -0.7, -0.2 }, { 0, -0.2, -1 } },
		grip = 1,
		rightFoot = { 0.6, 0.7, 0, -20, 0 },
		leftFoot = { -0.5, -0.5, 0, 0, 0 },
	}
	for _, key in keys do
		local full = table.clone(before)
		full.ease = nil
		for name, value in key do
			full[name] = value
		end
		table.insert(out, full)
		before = full
	end
	return { duration = duration, keys = out }
end

local function carried(keys: { VictimKey }): { VictimKey }
	local before: any =
		{ at = { 0, 0, 0 }, turn = { 0, 0, 0 }, squash = { 1, 1, 1 }, joints = {} :: { [string]: { number } } }
	local out = {}
	for _, key in keys do
		local full = table.clone(before)
		for name, value in key :: any do
			full[name] = value
		end
		if key.joints then
			full.joints = table.clone(before.joints)
			for name, value in key.joints do
				full.joints[name] = value
			end
		end
		table.insert(out, full)
		before = full
	end
	return out
end

local FinisherMoves = {}

FinisherMoves.races = {
	cindren = {
		-- the greatsword pins it to the ground, then tears it up and away
		small = {
			beats = {
				meet = 0.16,
				contact = 0.2,
				hold = 0.7,
				cut = 0.76,
				free = 0.95,
				length = 1.4,
				blows = { { at = 0.2, part = 0.4 }, { at = 0.76, part = 0.6 } },
			},
			gap = 1.6,
			made = "slime",
			both = true,
			attacker = stand(1.4, {
				{ t = 0 },
				{
					t = 0.12,
					ease = "out",
					body = { 0, 0.15, 0.2, 10, -18, 0 },
					chest = { 8, -10, 0 },
					right = { { 0.5, 2.1, -0.5 }, { 0, 0.35, -0.94 } },
					leftFoot = { -0.5, -0.9, 0.3, 0, 0 },
				},
				{
					t = 0.2,
					ease = "in",
					body = { 0, -0.7, -0.5, -22, 8, 0 },
					chest = { -10, 6, 0 },
					right = { { 0.15, 0.4, -1.6 }, { 0, -0.78, -0.63 } },
					rightFoot = { 0.6, 1, 0, -20, 20 },
					leftFoot = { -0.5, -1.3, 0, 0, 0 },
				},
				{
					t = 0.45,
					ease = "heavy",
					body = { 0, -0.95, -0.6, -28, 4, 0 },
					right = { { 0.15, 0.15, -1.65 }, { 0, -0.8, -0.6 } },
				},
				{
					t = 0.7,
					body = { 0, -0.9, -0.5, -24, -14, 0 },
					chest = { -12, -12, 0 },
					right = { { 0.35, 0.2, -1.55 }, { -0.08, -0.8, -0.6 } },
				},
				{
					t = 0.76,
					ease = "lin",
					body = { 0, -0.2, -0.4, 4, 26, 0 },
					chest = { 6, 24, 0 },
					right = { { -0.7, 1.7, -1.3 }, { -0.5, 0.75, -0.43 } },
				},
				{
					t = 0.92,
					ease = "heavy",
					body = { 0, -0.15, -0.3, 6, 40, 0 },
					chest = { 8, 32, 0 },
					right = { { -1.3, 1.9, -0.5 }, { -0.75, 0.3, 0.6 } },
				},
				{ t = 1.1, body = { 0, -0.3, -0.2, 2, 30, 0 }, chest = { 2, 18, 0 } },
				{
					t = 1.4,
					body = { 0, 0, 0, 0, 0, 0 },
					chest = { 0, 0, 0 },
					right = { { 0.6, -0.2, -1.1 }, { 0.1, 0.35, -0.95 } },
					rightFoot = { 0.6, 0.7, 0, -20, 0 },
					leftFoot = { -0.5, -0.5, 0, 0, 0 },
				},
			}),
			victim = carried({
				{ t = 0 },
				{ t = 0.2, squash = { 1.05, 0.92, 1.05 } },
				{ t = 0.24, squash = { 1.28, 0.6, 1.28 } },
				{ t = 0.34, squash = { 1.08, 0.84, 1.08 } },
				{ t = 0.46, squash = { 1.18, 0.7, 1.18 }, turn = { 0, 0, 4 } },
				{ t = 0.58, squash = { 1.1, 0.8, 1.1 }, turn = { 0, 0, -4 } },
				{ t = 0.7, squash = { 1.2, 0.68, 1.2 }, turn = { 0, 0, 0 } },
				{ t = 0.77, at = { 0, 0.5, 0.4 }, squash = { 0.8, 1.35, 0.8 }, turn = { 15, 0, 0 } },
				{ t = 0.95, at = { 0.8, 2.2, 3 }, squash = { 0.9, 1.15, 0.9 }, turn = { 150, 30, 40 } },
				{ t = 1.16, at = { 1.3, 0.2, 5 }, squash = { 1, 1, 1 }, turn = { 350, 60, 10 } },
				{ t = 1.22, at = { 1.4, 0, 5.3 }, squash = { 1.35, 0.5, 1.35 }, turn = { 360, 60, 0 } },
				{ t = 1.4, squash = { 1.15, 0.72, 1.15 } },
			}),
		},
		-- run through from below, held on the blade while it sags, then thrown off it
		big = {
			beats = {
				meet = 0.18,
				contact = 0.24,
				hold = 0.8,
				cut = 0.88,
				free = 1.15,
				length = 1.7,
				blows = { { at = 0.24, part = 0.4 }, { at = 0.88, part = 0.6 } },
			},
			gap = 2.2,
			made = "oni",
			both = true,
			attacker = stand(1.7, {
				{ t = 0 },
				{
					t = 0.14,
					ease = "out",
					body = { 0, -0.7, 0.4, -10, -36, 0 },
					chest = { -4, -22, 0 },
					right = { { 1.2, -0.5, 0.1 }, { 0.05, 0.2, -0.98 } },
					leftFoot = { -0.5, -1, 0.2, 0, 0 },
				},
				{
					t = 0.24,
					ease = "in",
					body = { 0, -0.4, -0.9, -12, 14, 0 },
					chest = { -4, 14, 0 },
					right = { { 0.2, 0.45, -2 }, { 0, 0.59, -0.81 } },
					rightFoot = { 0.6, 1.1, 0, -25, 25 },
					leftFoot = { -0.5, -2, 0, 0, 0 },
				},
				{
					t = 0.5,
					ease = "heavy",
					body = { 0, -0.25, -1.15, -8, 20, 0 },
					right = { { 0.15, 0.75, -2.05 }, { 0, 0.12, -0.99 } },
				},
				{
					t = 0.8,
					body = { 0, -0.4, -1, -12, 8, 0 },
					chest = { -6, 4, 0 },
					right = { { 0.25, 0.5, -1.85 }, { 0.04, 0.12, -0.99 } },
				},
				{
					t = 0.88,
					ease = "lin",
					body = { 0, -0.3, -0.6, 0, -34, 0 },
					chest = { 0, -32, 0 },
					right = { { 1.5, 1.1, -1 }, { 0.8, 0.35, -0.48 } },
				},
				{
					t = 1.08,
					ease = "heavy",
					body = { 0, -0.45, -0.5, 2, -46, 0 },
					chest = { 2, -40, 0 },
					right = { { 1.8, 0.7, 0 }, { 0.85, 0.1, 0.5 } },
				},
				{ t = 1.3, body = { 0, -0.35, -0.3, 0, -30, 0 }, chest = { 0, -20, 0 } },
				{
					t = 1.7,
					body = { 0, 0, 0, 0, 0, 0 },
					chest = { 0, 0, 0 },
					right = { { 0.6, -0.2, -1.1 }, { 0.1, 0.35, -0.95 } },
					rightFoot = { 0.6, 0.7, 0, -20, 0 },
					leftFoot = { -0.5, -0.5, 0, 0, 0 },
				},
			}),
			victim = carried({
				{ t = 0 },
				{ t = 0.24 },
				{
					t = 0.29,
					at = { 0, -0.2, 0.5 },
					turn = { 6, 0, 0 },
					joints = {
						Waist = { -28, 0, 0 },
						Neck = { 22, 0, 0 },
						RightShoulder = { 50, 0, 20 },
						LeftShoulder = { 50, 0, -20 },
						RightElbow = { 30, 0, 0 },
						LeftElbow = { 30, 0, 0 },
					},
				},
				{
					t = 0.5,
					at = { 0, -0.7, 0.4 },
					turn = { 0, 0, 0 },
					joints = {
						Waist = { -18, 0, 0 },
						Neck = { -14, 0, 0 },
						RightShoulder = { 30, 0, 10 },
						LeftShoulder = { 38, 0, -10 },
						RightHip = { 34, 0, 0 },
						LeftHip = { 30, 0, 0 },
						RightKnee = { -58, 0, 0 },
						LeftKnee = { -52, 0, 0 },
						RightAnkle = { 24, 0, 0 },
						LeftAnkle = { 22, 0, 0 },
					},
				},
				{ t = 0.62, joints = { Waist = { -22, 5, 0 }, Neck = { -6, 8, 0 } } },
				{ t = 0.74, joints = { Waist = { -17, -4, 0 }, Neck = { -16, -4, 0 } } },
				{ t = 0.82 },
				{
					t = 0.9,
					at = { 0, -0.3, 1 },
					turn = { 14, 25, 0 },
					joints = { Waist = { 18, 20, 0 }, Neck = { 24, 0, 0 }, RightShoulder = { 80, 0, 60 } },
				},
				{
					t = 1.12,
					at = { 0, 0, 2.6 },
					turn = { 48, 40, 0 },
					joints = {
						LeftShoulder = { 90, 0, -50 },
						RightHip = { 40, 0, 0 },
						LeftHip = { 20, 0, 0 },
						RightKnee = { -30, 0, 0 },
						LeftKnee = { -40, 0, 0 },
					},
				},
				{
					t = 1.36,
					at = { 0, -2.6, 4 },
					turn = { 90, 45, 0 },
					joints = {
						Waist = { 0, 0, 0 },
						Neck = { 0, 0, 0 },
						RightShoulder = { 30, 0, 60 },
						LeftShoulder = { 20, 0, -50 },
						RightHip = { 5, 0, 0 },
						LeftHip = { 12, 0, 0 },
						RightKnee = { -12, 0, 0 },
						LeftKnee = { -20, 0, 0 },
						RightAnkle = { 0, 0, 0 },
						LeftAnkle = { 0, 0, 0 },
					},
				},
				{ t = 1.42, at = { 0, -2.4, 4.1 } },
				{ t = 1.5, at = { 0, -2.6, 4.1 } },
				{ t = 1.7 },
			}),
		},
		-- a boss on one knee: up onto its chest, the blade from above, off again with a kick. It stays where it is
		boss = {
			beats = {
				meet = 0.2,
				contact = 0.8,
				hold = 1.38,
				cut = 1.5,
				free = 1.95,
				length = 2.4,
				blows = { { at = 0.8, part = 0.5 }, { at = 1.5, part = 0.5 } },
			},
			gap = 3,
			made = "wendigo",
			both = true,
			travel = {
				{ 0, 0, 0, -5.2 },
				{ 0.3, 0, -0.1, -5 },
				{ 0.62, 0, 5.6, -3.6 },
				{ 0.8, 0, 3.6, -2.6 },
				{ 1.42, 0, 3.4, -2.6 },
				{ 1.62, 0, 4.4, -4.2 },
				{ 1.92, 0, 0, -6.4 },
				{ 2.4, 0, 0, -6.4 },
			},
			attacker = stand(2.4, {
				{ t = 0 },
				{ t = 0.28, body = { 0, -0.8, 0, -18, 0, 0 }, right = { { 0.7, -0.6, -0.6 }, { 0.1, 0.2, -0.97 } } },
				{
					t = 0.6,
					ease = "out",
					body = { 0, 0, 0, 16, 0, 0 },
					chest = { 14, 0, 0 },
					right = { { 0.4, 2.3, -0.2 }, { 0, 0.1, -1 } },
					rightFoot = { 0.5, 0.8, 1, 0, 0 },
					leftFoot = { -0.5, 0.3, 1.4, 0, 0 },
				},
				{
					t = 0.8,
					ease = "in",
					body = { 0, -0.6, 0, -24, 0, 0 },
					chest = { -12, 0, 0 },
					right = { { 0.2, 0.3, -1.5 }, { 0, -0.75, -0.66 } },
					rightFoot = { 0.7, -0.4, 0.4, 0, 0 },
					leftFoot = { -0.7, -0.4, 0.4, 0, 0 },
				},
				{ t = 1.1, ease = "heavy", body = { 0, -0.9, 0, -30, 6, 0 } },
				{ t = 1.38, body = { 0, -0.7, 0, -24, -8, 0 } },
				{
					t = 1.5,
					ease = "lin",
					body = { 0, 0, 0.3, 14, 16, 0 },
					chest = { 10, 18, 0 },
					right = { { -0.4, 2, -1 }, { -0.4, 0.8, -0.45 } },
				},
				{ t = 1.7, body = { 0, 0.2, 0, 26, 10, 0 }, rightFoot = { 0.5, -0.6, 1, 0, 0 } },
				{
					t = 1.95,
					ease = "out",
					body = { 0, -0.9, 0, -20, 0, 0 },
					chest = { 0, 0, 0 },
					right = { { 1.2, -0.6, -0.4 }, { 0.6, -0.1, -0.8 } },
					rightFoot = { 0.6, 0.9, 0, -20, 0 },
					leftFoot = { -0.6, -0.8, 0, 0, 0 },
				},
				{
					t = 2.4,
					body = { 0, 0, 0, 0, 0, 0 },
					right = { { 0.6, -0.2, -1.1 }, { 0.1, 0.35, -0.95 } },
					rightFoot = { 0.6, 0.7, 0, -20, 0 },
					leftFoot = { -0.5, -0.5, 0, 0, 0 },
				},
			}),
			victim = carried({
				{ t = 0 },
				{ t = 0.8 },
				{
					t = 0.88,
					at = { 0, -0.2, 0.2 },
					turn = { 7, 0, 0 },
					joints = { Waist = { 14, 0, 0 }, Neck = { 20, 0, 0 } },
				},
				{ t = 1.1, turn = { 3, 0, 0 }, joints = { Waist = { 6, 0, 0 }, Neck = { 4, 8, 0 } } },
				{ t = 1.38, turn = { 5, 0, 0 }, joints = { Waist = { 9, 0, 0 }, Neck = { 10, -8, 0 } } },
				{ t = 1.56, turn = { -6, 0, 0 }, joints = { Waist = { -16, 0, 0 }, Neck = { 18, 0, 0 } } },
				{ t = 1.95, turn = { 0, 0, 0 }, joints = { Waist = { -10, 0, 0 }, Neck = { -12, 0, 0 } } },
				{ t = 2.4, at = { 0, 0, 0 }, joints = { Waist = { 0, 0, 0 }, Neck = { 0, 0, 0 } } },
			}),
		},
	},
} :: { [string]: { [string]: Entry } }

function FinisherMoves.get(race: string?, height: number, boss: boolean?): (Entry?, string)
	local class = Finisher.class(height, boss)
	local own = FinisherMoves.races[race or ""]
	return own and own[class], class
end

return FinisherMoves
