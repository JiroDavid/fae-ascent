--!strict
-- duration and hit are seconds into the animation
export type Move = { multiplier: number, cooldown: number, range: number, duration: number, hit: number, mana: number? }

local Moves: { [string]: Move } = {
	slash1 = { multiplier = 1.0, cooldown = 0.35, range = 9, duration = 0.55, hit = 0.22 },
	slash2 = { multiplier = 1.1, cooldown = 0.35, range = 9, duration = 0.55, hit = 0.2 },
	slash3 = { multiplier = 1.4, cooldown = 0.7, range = 11, duration = 0.85, hit = 0.38 },
	crescent = { multiplier = 2.0, cooldown = 3, range = 40, duration = 0.8, hit = 0.34, mana = 15 },
	voidStep = { multiplier = 1.5, cooldown = 4, range = 14, duration = 0.6, hit = 0.2, mana = 20 },
	starfall = { multiplier = 3.0, cooldown = 8, range = 18, duration = 1.35, hit = 0.78, mana = 40 },
}

return Moves
