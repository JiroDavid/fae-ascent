--!strict
export type Item = { name: string, attack: number?, weaponType: string? }

local Items: { [string]: Item } = {
	starter_sword = { name = "Training Blade", attack = 10, weaponType = "blade" },
	slime_gel = { name = "Slime Gel" },
	copper_ore = { name = "Copper Ore" },
	carrot = { name = "Carrot" },
	river_fish = { name = "River Fish" },
}

return Items
