--!strict
export type Kind = "kill" | "craft" | "gather" | "talk"
export type Quest = {
	title: string,
	npc: string,
	requires: string?,
	kind: Kind,
	targets: { [string]: boolean },
	count: number,
	coins: number,
	xp: number,
	gives: string?,
	offer: string,
	complete: string,
}

local Quests: { [string]: Quest } = {
	first_blade = {
		title = "First Blade",
		npc = "guide",
		kind = "kill",
		targets = { slime = true },
		count = 3,
		coins = 20,
		xp = 0,
		gives = "starter_sword",
		offer = "Take this blade and clear three slimes in the meadow.",
		complete = "Not bad at all. Here, for your trouble.",
	},
	sharper_edge = {
		title = "A Sharper Edge",
		npc = "blacksmith",
		requires = "first_blade",
		kind = "craft",
		targets = { sword_upgrade_1 = true },
		count = 1,
		coins = 10,
		xp = 40,
		offer = "That gel can harden your blade. Let me upgrade it.",
		complete = "Now it has a proper edge.",
	},
	earn_supper = {
		title = "Earn Your Supper",
		npc = "cook",
		requires = "sharper_edge",
		kind = "gather",
		targets = { carrot = true, copper_ore = true, river_fish = true },
		count = 1,
		coins = 25,
		xp = 60,
		offer = "Fetch me a carrot, a fish or some copper for the pot. Your pick.",
		complete = "Lovely. Sit, eat.",
	},
	shadow_at_gate = {
		title = "The Shadow at the Gate",
		npc = "tower_keeper",
		requires = "earn_supper",
		kind = "talk",
		targets = { tower_keeper = true },
		count = 1,
		coins = 0,
		xp = 40,
		offer = "Something stirs behind the gate. Look, and tell me what you see.",
		complete = "So you saw the Golem too. Grow stronger.",
	},
}

return Quests
