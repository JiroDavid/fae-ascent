--!strict
-- counters that take coins, one keeper each. Coins are earned in play only, nothing here costs Robux
-- to move a counter to somebody else, change npc to another key of Npcs
export type Ware = { item: string, price: number }
-- daily: only so many of the wares lie out on one day, the same on every server
-- bench: this keeper makes things first of all, so the talk opens there. making: what is said over the workbench
export type Shop = {
	npc: string,
	name: string,
	line: string,
	wares: { Ware },
	bench: boolean?,
	making: string?,
	daily: number?,
}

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
			{ item = "street_wanderer", price = 30 },
			{ item = "stirrup_cup", price = 25 },
			{ item = "belt_lantern", price = 40 },
			{ item = "belt_tome", price = 150 },
		},
	},
	nimwe = {
		npc = "elf_weaver",
		name = "Nimwe's Basket",
		line = "Lyra makes the salve, I only carry it over the bridges. That is the hard part.",
		making = "World tree dust in the grain, antler for the spine, a knot to hold them. No fire. Sylvareth would mind.",
		wares = {
			{ item = "mint_salve", price = 14 },
			{ item = "briar_tonic", price = 16 },
			{ item = "iron_bar", price = 12 },
			{ item = "copper_ore", price = 9 },
			{ item = "mirror_tea", price = 25 },
			{ item = "belt_pouches", price = 60 },
			{ item = "outfit_bridge", price = 320 },
		},
	},
	dunmar = {
		npc = "blacksmith",
		name = "Dunmar's Rack",
		line = "Pick a light and I put it in the blade. It stays yours, whatever you hold after this one.",
		bench = true,
		wares = {
			{ item = "temper_dew", price = 120 },
			{ item = "temper_lantern", price = 260 },
			{ item = "temper_lake", price = 420 },
			{ item = "outfit_quarter", price = 450 },
			{ item = "temper_crucible", price = 520 },
			{ item = "temper_thorn", price = 800 },
		},
	},
	tamsin = {
		npc = "tamsin",
		name = "Tamsin's Peg Board",
		line = "Everything on the board has been near a fire. That is how you know it lasts.",
		wares = {
			{ item = "stirrup_cup", price = 22 },
			{ item = "outfit_emberhand", price = 380 },
		},
	},
	selune = {
		npc = "selune",
		name = "Selune's Tea Shelf",
		line = "Tea for the road, and a mantle for the shore. The orb chooses its own shoulder.",
		wares = {
			{ item = "mirror_tea", price = 22 },
			{ item = "belt_orb", price = 260 },
			{ item = "outfit_mirror", price = 380 },
		},
	},
	-- a counter without a sign. It opens for a known name only (Rules/Fame), and knows no discount
	market = {
		npc = "broker",
		name = "No Sign",
		line = "What climbers carry down and nobody asks about. Other things tomorrow. No names, yours I know already.",
		daily = 4,
		wares = {
			{ item = "fae_dust", price = 30 },
			{ item = "belt_cold_lantern", price = 450 },
			{ item = "belt_black_tome", price = 450 },
			{ item = "outfit_night_guard", price = 900 },
			{ item = "outfit_night_bridge", price = 900 },
			{ item = "outfit_night_harness", price = 900 },
			{ item = "temper_bone", price = 1200 },
			{ item = "temper_dusk", price = 1200 },
		},
	},
}

return Shops
