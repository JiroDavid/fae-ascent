--!strict
-- where the weapon of a finisher meets the body, so that flash, number and sound sit on the wound and not on a fixed
-- point of the chest. Plain numbers: client/Finishers asks with the drawn parts, tests/finishermeet.spec with the clips.
local FinisherMeet = {}

export type Piece = { which: string, from: { number }, to: { number }, r: number }

-- what strikes, in the space of the fist that holds it (-z is where the weapon points), from the grip outwards. The sizes are
-- those of art/combat/r6/draw6.py
local function long(which: string, from: number, to: number, r: number): Piece
	return { which = which, from = { 0, 0, -from }, to = { 0, 0, -to }, r = r }
end
FinisherMeet.WEAPON = {
	cindren = { long("RW", 1, 5.9, 0.15) },
	forgekin = { { which = "RW", from = { 0, 1.2, -3.7 }, to = { 0, -1.3, -3.7 }, r = 0.6 } },
	umbral = { long("RW", 0.4, 2.15, 0.1), long("LW", 0.4, 2.15, 0.1) },
	zephyrin = { long("RW", 0.7, 5, 0.1) },
	felyn = { long("RW", 0.4, 2.25, 0.3), long("LW", 0.4, 2.25, 0.3) },
	undra = { long("RW", 1.5, 5, 0.4) },
	noxling = {
		{ which = "RW", from = { 0, 0.3, -4.2 }, to = { 0, -3, -4.2 }, r = 0.3 },
		long("RW", 1.5, 4.2, 0.15),
	},
	melodin = { long("LW", 1.4, 4, 0.5) },
	terran = {
		{ which = "LW", from = { 0, 1.3, -0.35 }, to = { 0, -1.3, -0.35 }, r = 0.45 },
		long("RW", 0.9, 4.3, 0.15),
	},
} :: { [string]: { Piece } }

-- what an enemy carries or wears is not the enemy
FinisherMeet.CARRIED = {
	Sword = true,
	SwordHilt = true,
	Bow = true,
	StringTop = true,
	StringBottom = true,
	Arrow = true,
	Cleaver = true,
	Lance = true,
	Club = true,
	Weapon = true,
	Scabbard = true,
	Banner = true,
	Mantle = true,
	Quiver = true,
	HoodTip = true,
} :: { [string]: boolean }
-- of these, what somebody lets go of at the first blow
FinisherMeet.DROPPED = { "Sword", "SwordHilt", "Bow", "StringTop", "StringBottom", "Arrow", "Cleaver", "Lance" }
-- a blow on one of these is preferred to one on an arm that is about as near
FinisherMeet.TRUNK = {
	Heart = true,
	UpperTorso = true,
	LowerTorso = true,
	Torso = true,
	Head = true,
	Top = true,
	Body = true,
	Chest = true,
	Spine = true,
	Stem2 = true,
} :: { [string]: boolean }
FinisherMeet.LIMB = 0.4

-- the blow falls so many frames of 60 beside the beat, where the drawing is already out of the body at the beat itself:
-- { first blow, last blow }
FinisherMeet.BESIDE = {
	undra = { big = { 0, -2 }, boss = { 0, -1 }, giant = { 0, -1 } },
	forgekin = { small = { 0, -1 } },
	melodin = { big = { -1, 0 } },
} :: { [string]: { [string]: { number } } }

function FinisherMeet.when(race: string, class: string, contact: number, cut: number): (number, number)
	local own = FinisherMeet.BESIDE[race] and FinisherMeet.BESIDE[race][class]
	return contact + (if own then own[1] else 0) / 60, cut + (if own then own[2] else 0) / 60
end

local STEPS = 24
-- a stroke from a to b and a box round the middle, half its size, all in the space of the box: how far the stroke stays from it
-- and where the body is met. A blade that goes through is seen where it goes in
function FinisherMeet.box(a: { number }, b: { number }, half: { number }): (number, { number })
	local least, spot = math.huge, a
	for i = 0, STEPS do
		local x = i / STEPS
		local on, out = {}, 0
		for k = 1, 3 do
			local p = a[k] + (b[k] - a[k]) * x
			on[k] = math.clamp(p, -half[k], half[k])
			out += (p - on[k]) ^ 2
		end
		out = math.sqrt(out)
		if out < least - 1e-3 then
			least, spot = out, on
		end
		if out < 1e-3 then
			break
		end
	end
	return least, spot
end

return FinisherMeet
