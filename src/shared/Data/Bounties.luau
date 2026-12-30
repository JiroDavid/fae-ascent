--!strict
-- small jobs that come back: three a day and one a week, picked by Rules/Bounty from the ones that fit the level
-- the same shape as Quests, with the levels they are offered at
local Quests = require("./Quests")
local Features = require("../Features")

export type Bounty = Quests.Quest & { from: number, to: number, weekly: boolean? }

local LAST = 150

local TASKS: { [string]: string } = {
	slime = "Defeat Slimes in the Slime Meadow",
	boar = "Defeat Bristle Boars in Boar Woods",
	spitter = "Defeat Briar Spitters in Boar Woods",
	wolf = "Defeat Ridge Wolves on Wolf Ridge",
	oni = "Defeat Oni Warriors in the Ruined Cloister",
	wendigo = "Defeat Wendigos in the Ruined Cloister",
	carrot = "Gather carrots in the Orchard Fields",
	river_fish = "Catch fish at the city docks",
}

local function hunt(
	npc: string,
	title: string,
	mob: string,
	count: number,
	levels: { number },
	pay: { number },
	offer: string,
	complete: string
): Bounty
	return {
		title = title,
		npc = npc,
		-- work in Elderwood waits until somebody has been there
		requires = if npc == "guide" then nil else "first_crossing",
		task = TASKS[mob],
		kind = "kill",
		targets = { [mob] = true },
		count = count,
		coins = pay[1],
		xp = pay[2],
		rankXp = 15,
		offer = offer,
		complete = complete,
		from = levels[1],
		to = levels[2],
	} :: any
end

local function errand(
	npc: string,
	title: string,
	item: string,
	count: number,
	pay: { number },
	offer: string,
	complete: string
): Bounty
	return {
		title = title,
		npc = npc,
		task = TASKS[item],
		kind = "gather",
		targets = { [item] = true },
		count = count,
		coins = pay[1],
		xp = pay[2],
		rankXp = 5,
		offer = offer,
		complete = complete,
		from = 1,
		to = LAST,
	} :: any
end

local Bounties: { [string]: Bounty } = {
	daily_meadow = hunt(
		"guide",
		"Meadow Round",
		"slime",
		8,
		{ 1, 4 },
		{ 25, 40 },
		"The road to the Slime Meadow is slippery again. Eight of them, please, before the harbour carts come through.",
		"Eight! Jory will be shouting about it in the square by noon."
	),
	daily_carrots = errand(
		"cook",
		"Soup for the Stag",
		"carrot",
		3,
		{ 22, 30 },
		"The Silver Stag wants soup for forty. Three carrots from the Orchard Fields and I can lie about the rest.",
		"The Stag thanks you. I thank you more, I was about to hum to an empty pot."
	),
	daily_pier = errand(
		"cook",
		"Off the Middle Pier",
		"river_fish",
		3,
		{ 25, 30 },
		"Bessa bet me I cannot cook fish three ways. Three fish off the middle pier, one for each way.",
		"Grilled, stewed, and we do not speak of the third. Bessa owes me rune-rolls."
	),
	daily_boars = hunt(
		"flight_master",
		"Fennick's Mint",
		"boar",
		6,
		{ 3, 8 },
		{ 35, 80 },
		"Fennick replanted. The boars noticed. Six from Boar Woods, and tell him to try nettles.",
		"He says nettles hurt his feelings. The mint stands, though."
	),
	daily_spitters = hunt(
		"elf_weaver",
		"Bridge Watch",
		"spitter",
		5,
		{ 4, 9 },
		{ 35, 80 },
		"I hang a new line over Elderwood today. Five Briar Spitters fewer and it might even stay up.",
		"Up, and only a little sway. A bridge should sway a little."
	),
	daily_wolves = hunt(
		"flight_master",
		"Clear Air on the Ridge",
		"wolf",
		6,
		{ 5, 12 },
		{ 45, 100 },
		"My pupils jump from Wolf Ridge at dusk. I would like nothing with teeth waiting at the bottom. Six will do.",
		"Everybody landed. Two of them even on their feet."
	),
	daily_oni = hunt(
		"elf_elder",
		"Quiet for the Cloister",
		"oni",
		4,
		{ 7, LAST },
		{ 60, 120 },
		"I sweep the cloister steps, and the Oni come back with muddy boots. Four, and I can finish the stairs.",
		"One whole stair, clean. Sylvareth dropped a leaf on it at once."
	),
	daily_wendigo = hunt(
		"elf_elder",
		"What the Deer Were",
		"wendigo",
		3,
		{ 8, LAST },
		{ 70, 130 },
		"Three more have wandered down to the Ruined Cloister, still hungry. Let them rest.",
		"I said their old names over them. The deer had names, you know."
	),
	weekly_wilds = {
		title = "The Long Walk Round",
		task = "Defeat enemies anywhere",
		npc = "guide",
		kind = "kill",
		targets = { slime = true, boar = true, spitter = true, wolf = true, oni = true, wendigo = true },
		count = 60,
		coins = 220,
		xp = 300,
		rankXp = 60,
		items = { mint_salve = 3 },
		offer = "Osric keeps a list on the high quarter gate: sixty beasts a week, from the meadow to the cloister. Fill it in?",
		complete = "Sixty! Osric gave me the nod to pass on to you. He gives everyone the nod, but this one was slower.",
		from = 1,
		to = LAST,
		weekly = true,
	} :: any,
}

-- the road band is part of "anywhere"
if Features.NewMobs then
	Bounties.weekly_wilds.targets.bandit = true
end

return Bounties
