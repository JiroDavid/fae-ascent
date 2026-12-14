--!strict
export type Mob = {
	name: string,
	health: number,
	damage: number,
	xp: number,
	coins: number,
	drop: string,
	respawn: number,
}

local Mobs: { [string]: Mob } = {
	slime = { name = "Slime", health = 60, damage = 6, xp = 20, coins = 5, drop = "slime_gel", respawn = 12 },
}

return Mobs
