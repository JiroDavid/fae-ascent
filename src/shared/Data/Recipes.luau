--!strict
export type Recipe = {
	npc: string,
	cost: { [string]: number },
	coins: number,
	upgradeFrom: number,
	attackPerUpgrade: number,
}

local Recipes: { [string]: Recipe } = {
	sword_upgrade_1 = {
		npc = "blacksmith",
		cost = { slime_gel = 3 },
		coins = 10,
		upgradeFrom = 0,
		attackPerUpgrade = 2,
	},
}

return Recipes
