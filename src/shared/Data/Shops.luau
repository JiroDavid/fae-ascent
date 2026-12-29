--!strict
-- counters that take coins, one keeper each. Coins are earned in play only, nothing here costs Robux
-- to move a counter to somebody else, change npc to another key of Npcs
export type Ware = { item: string, price: number }
export type Shop = { npc: string, name: string, line: string, wares: { Ware } }

local Shops: { [string]: Shop } = {
	mira = {
		npc = "cook",
		name = "Mira's Counter",
		line = "Mage or swordsman, same ladle, same price. The iron is Dunmar's, he hates counting change.",
		wares = {
			{ item = "carrot", price = 4 },
			{ item = "mint_salve", price = 14 },
			{ item = "iron_bar", price = 10 },
			{ item = "copper_ore", price = 8 },
			{ item = "slime_gel", price = 6 },
			{ item = "street_wanderer", price = 45 },
		},
	},
	nimwe = {
		npc = "elf_weaver",
		name = "Nimwe's Basket",
		line = "Lyra makes the salve, I only carry it over the bridges. That is the hard part.",
		wares = {
			{ item = "mint_salve", price = 14 },
			{ item = "briar_tonic", price = 16 },
			{ item = "iron_bar", price = 12 },
			{ item = "copper_ore", price = 9 },
		},
	},
}

return Shops
