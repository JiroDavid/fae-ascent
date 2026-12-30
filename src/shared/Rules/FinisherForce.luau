--!strict
-- how hard a finisher hits: the size and time of its two blows, the kick of the lens, the impact frame, the numbers that
-- are shown. Plain numbers, client/FinisherFx and client/Finishers draw them, tests/finisherforce.spec holds them.
local Finisher = require("./Finisher")

local FinisherForce = {}

-- the first blow is this much of the last one, so the last one clearly tops it
FinisherForce.FIRST = 0.4
-- the player's Effects setting is off
FinisherForce.LOW = 0.6

-- across: how far the shape of the last blow reaches, in heights of the enemy. hang: seconds it stands before it goes.
-- number: the colours of DamageNumbers
export type Kind = { across: number, hang: number, number: string }
FinisherForce.RACES = {
	cindren = { across = 1.05, hang = 0.14, number = "fire" },
	umbral = { across = 1.6, hang = 0.25, number = "shadow" },
	zephyrin = { across = 1.2, hang = 0.18, number = "wind" },
	felyn = { across = 1.3, hang = 0.04, number = "wild" },
	undra = { across = 1.15, hang = 0.16, number = "water" },
	noxling = { across = 1.25, hang = 0.2, number = "dark" },
	melodin = { across = 1.15, hang = 0.16, number = "sound" },
	terran = { across = 1.1, hang = 0.24, number = "earth" },
	forgekin = { across = 1.25, hang = 0.14, number = "spark" },
} :: { [string]: Kind }

-- studs the shape of a blow reaches across
function FinisherForce.across(race: string, height: number, heavy: boolean, low: boolean): number
	local kind = FinisherForce.RACES[race]
	return (if kind then kind.across else 1)
		* math.clamp(height, 3.6, 10)
		* (if heavy then 1 else FinisherForce.FIRST)
		* (if low then FinisherForce.LOW else 1)
end

-- the lens: closes in by so many degrees and is shoved so many studs along the blow, in and out within PUNCH seconds
FinisherForce.PUNCH = 0.15
FinisherForce.FOV, FinisherForce.SHOVE = -9, 0.7
-- 0 to 1 and back: there in a fifth of the time, the rest is the way back
function FinisherForce.punch(age: number): number
	local x = age / FinisherForce.PUNCH
	if x <= 0 or x >= 1 then
		return 0
	elseif x < 0.2 then
		return x / 0.2
	end
	return ((1 - x) / 0.8) ^ 2
end

-- the impact frame, at the last blow only: the picture goes hard and pale for FRAME seconds and comes back in BACK. It never
-- gets brighter, and two of them are at least APART seconds from each other, so it is no flicker for anybody
FinisherForce.FRAME, FinisherForce.BACK, FinisherForce.APART = 0.05, 0.09, 0.5
FinisherForce.CONTRAST, FinisherForce.SATURATION, FinisherForce.BRIGHTNESS = 0.45, -0.55, -0.02

-- what a blow says it did. The sums stay with Finisher.damage, which gives away no more than the health that is left; shown is
-- the blow itself: the finisher is as strong as the enemy's whole health and the last blow is its larger part
function FinisherForce.number(last: boolean, part: number, most: number, weak: boolean, boss: boolean?): number
	if weak and not boss then
		return math.max(1, math.floor(most * part * (if last then 1 else 0.2)))
	end
	return math.max(1, math.floor(most * (if boss then Finisher.BOSS else Finisher.HURTS) * part))
end

-- the body comes down at least so long after the last blow to have a beat of its own
FinisherForce.BEAT = 0.12
-- when the body lands after the last blow: height is where its trunk is at a moment. Nothing when it does not fall, or so
-- soon after the blow that both would be one
function FinisherForce.lands(cut: number, length: number, height: (t: number) -> number): number?
	local STEP = 1 / 60
	local before, falling = height(cut), false
	for i = 1, math.floor((length - cut) / STEP) do
		local t = cut + i * STEP
		local now = height(t)
		local speed = (now - before) / STEP
		if speed < -6 then
			falling = true
		elseif falling and speed > -2 then
			if t - cut >= FinisherForce.BEAT then
				return t
			end
			falling = false
		end
		before = now
	end
	return nil
end

return FinisherForce
