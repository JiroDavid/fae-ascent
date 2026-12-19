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
	-- only on the quests of a race master
	rankXp: number?,
	gives: string?,
	-- story items: one handed over on completion, one used up by it
	reward: string?,
	takes: string?,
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
		offer = "Put that weapon to use. Clear three slimes in the meadow.",
		reward = "pip_letter",
		complete = "Not bad at all. Here, for your trouble. Show this letter to the blacksmith.",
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
		takes = "pip_letter",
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
		reward = "gate_shard",
		complete = "So you saw the Golem too. Grow stronger.",
	},
}

return Quests
