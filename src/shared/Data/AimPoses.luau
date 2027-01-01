--!strict
-- how a body stands in aim mode, in the terms of Data/Swings. The camera is right over the shoulder, so the weapon hangs
-- low and trails behind the back: nothing that is held lies in the middle of the picture (tests/aimpose.spec.luau). The
-- free hand points, throws and is the one that strikes through
local AimPoses = {}

local KEYS: { [string]: any } = {
	hold = {
		body = { 0, -0.35, 0.1, 2, -38, 0 },
		chest = { 2, 14, 0 },
		right = { { 1.45, -0.85, 0.3 }, { -0.4, 0.1, 1 }, { 0, -1, -0.3 } },
		left = { { -0.35, 0.55, -1.65 }, { 0, 0.1, -1 } },
		grip = 0,
		rightFoot = { 0.75, 0.85, 0, -35, 0 },
		leftFoot = { -0.45, -0.85, 0, 0, 0 },
	},
	shot = {
		body = { 0, -0.45, -0.3, -6, 14, 0 },
		chest = { -8, 26, 0 },
		right = { { 1.4, -0.75, 0.45 }, { -0.4, 0.15, 1 }, { 0, -1, -0.3 } },
		left = { { -0.1, 0.35, -1.85 }, { 0.1, -0.1, -1 } },
		grip = 0,
		rightFoot = { 0.7, 1, 0, -25, 20 },
		leftFoot = { -0.45, -1.1, 0, 0, 0 },
	},
	strike = {
		body = { 0, -0.7, -0.45, -14, 26, 0 },
		chest = { -8, 22, 0 },
		right = { { 0.15, 0.25, -1.9 }, { 0, 0.05, -1 } },
		left = { { -1.35, 0.1, 0.55 }, { -0.5, 0.1, 0.8 } },
		grip = 0,
		rightFoot = { 0.45, -1.45, 0, 0, 0 },
		leftFoot = { -0.45, 1.25, 0, 20, 35 },
	},
}
-- the blade of a scythe hangs from the knuckles and would go through the floor, so it is turned to lie flat
local FLAT = { 0.8, -0.5, 0.3 }
-- who has something in the free hand as well keeps it low at the side, and only reaches out a little for the throw
local FULL = {
	hold = { { -1.25, -0.7, -0.7 }, { -1, -0.2, 0 } },
	shot = { { -1.35, -0.6, -1 }, { -1, -0.2, 0 } },
}
-- a shield is broad, it goes further to the side
local SHIELD = {
	hold = { { -1.5, -0.6, -0.1 }, { -0.6, -0.3, -0.8 } },
	shot = { { -1.5, -0.4, -0.1 }, { -0.7, -0.6, -0.2 } },
}
local BOTH = { claws = true, dual_blades = true, sword_shield = true }

local function mirrored(key: any): any
	local function hand(h: any): any
		local push = h[3] and { -h[3][1], h[3][2], h[3][3] } or nil
		return { { -h[1][1], h[1][2], h[1][3] }, { -h[2][1], h[2][2], h[2][3] }, push }
	end
	local function foot(f: any): any
		return { -f[1], f[2], f[3], -f[4], f[5] }
	end
	local b, c = key.body, key.chest
	return {
		body = { -b[1], b[2], b[3], b[4], -b[5], -b[6] },
		chest = { c[1], -c[2], -c[3] },
		right = hand(key.left),
		left = hand(key.right),
		grip = 0,
		rightFoot = foot(key.leftFoot),
		leftFoot = foot(key.rightFoot),
	}
end

-- name: hold, shot or strike. weapon: a name of Data/WeaponTypes. up: degrees the view looks up, down is less than zero
function AimPoses.key(name: string, weapon: string, up: number): any
	local key = table.clone(KEYS[name])
	if name ~= "strike" then
		local at, aim, push = key.right[1], key.right[2], key.right[3]
		-- the great head is tall: it trails rolled on to its long side, off the floor and out of the picture
		if weapon == "hammer" then
			at, aim, push = { at[1] - 0.1, at[2], math.min(at[3] + 0.1, 0.45) }, { -0.3, 0.15, 0.5 }, { 1, 0, 0 }
		end
		-- seen from above a long one would come up from below, so it lies across the back
		local steep = math.clamp((-up - 5) / 15, 0, 1)
		-- and seen from below its end would stand up into the picture
		local low = math.clamp((up - 5) / 15, 0, 1)
		key.right = {
			{ at[1], (if weapon == "scythe" then at[2] + 0.15 else at[2]) - 0.15 * low, at[3] + 0.2 * steep },
			{ aim[1] - 0.6 * steep - 0.4 * low, aim[2] - 0.05 * steep, aim[3] - 0.4 * steep },
			if weapon == "scythe" then FLAT else push,
		}
		if BOTH[weapon] then
			local left = if weapon == "sword_shield" then SHIELD[name] else FULL[name]
			key.left = { { left[1][1], left[1][2], left[1][3] + 0.8 * steep }, left[2] }
		end
	end
	key.chest = table.clone(key.chest)
	key.chest[1] += math.clamp(up * 0.5, -20, 25)
	return key
end

return AimPoses
