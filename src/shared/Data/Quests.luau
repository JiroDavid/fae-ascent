--!strict
-- the story, one quest after the other: the first five happen in Aster, then the ferry takes it to Elderwood. Quests
-- with a line of their own stand beside it (Data/SideQuests)
-- visit: a place of Data/Sights. sail: a dock. buy: an item. parry: a perfect block against a kind of enemy
export type Kind = "kill" | "craft" | "gather" | "talk" | "visit" | "sail" | "buy" | "parry"
export type Quest = {
	title: string,
	-- what to do and where, in words that need no story
	task: string,
	npc: string,
	-- who takes the finished job when it is somebody else
	receiver: string?,
	requires: string?,
	kind: Kind,
	targets: { [string]: boolean },
	count: number,
	coins: number,
	xp: number,
	-- towards the rank of the race
	rankXp: number?,
	gives: string?,
	-- story items: one handed over on completion, one used up by it
	reward: string?,
	takes: string?,
	-- anything else handed over, item to count
	items: { [string]: number }?,
	offer: string,
	complete: string,
	-- with Features.OpeningMode: only offered then, what it follows then, and whether it is beside the main line
	opening: boolean?,
	openingRequires: string?,
	openingSide: boolean?,
	-- where the arrow leads for it, instead of where the kind lives (an area of MapLayout)
	hunt: string?,
	-- it only counts in this field (an area of MapLayout)
	within: string?,
	-- beside the story: a job of an island or a step in the line of one race. Nothing in the story waits for either
	line: ("side" | "race")?,
	race: string?,
	-- not offered below this level
	level: number?,
}

local function anyWeapon(tier: string): { [string]: boolean }
	local out = {}
	for id, item in require("./Items") do
		if item.kind == "weapon" and item.tier == tier then
			out["make_" .. id] = true
		end
	end
	return out
end

local Quests: { [string]: Quest } = {
	first_blade = {
		title = "First Blade",
		task = "Defeat Slimes in the Slime Meadow",
		npc = "guide",
		kind = "kill",
		targets = { slime = true },
		count = 3,
		coins = 20,
		xp = 0,
		rankXp = 5,
		offer = "Ever since the Tower fell, things come out of the grass. Main Gate, Slime Meadow, three slimes. Every climber starts there. Follow the road.",
		reward = "pip_letter",
		complete = "All three? You have the look, you know. Take Dunmar this letter. He only works for climbers I write about.",
	},
	road_trouble = {
		title = "Trouble on the Road",
		task = "Beat the road cutters by the Slime Meadow",
		npc = "guide",
		requires = "first_blade",
		opening = true,
		hunt = "meadow",
		kind = "kill",
		targets = { road_cutter = true },
		count = 2,
		coins = 0,
		xp = 60,
		rankXp = 5,
		items = { slime_gel = 2 },
		offer = "That one at the gate came here to climb, and lost his nerve. Two more like him wait by the meadow. You know their tricks now.",
		complete = "The road is ours again. Keep this gel, Dunmar can do something with it.",
	},
	sharper_edge = {
		title = "A Sharper Edge",
		task = "Upgrade your weapon at Dunmar the Smith",
		npc = "blacksmith",
		requires = "first_blade",
		openingRequires = "road_trouble",
		kind = "craft",
		targets = { sword_upgrade_1 = true },
		count = 1,
		coins = 10,
		xp = 40,
		rankXp = 5,
		offer = "Pip's writing. Terrible. Three lumps of that slime gel and I can quench your weapon properly.",
		takes = "pip_letter",
		complete = "Hear that ring? That's a good edge. City coal, meadow gel, my beard only caught fire once.",
	},
	earn_supper = {
		title = "Earn Your Supper",
		task = "Gather a carrot, a fish or copper ore",
		npc = "cook",
		requires = "sharper_edge",
		openingSide = true,
		kind = "gather",
		targets = { carrot = true, copper_ore = true, river_fish = true },
		count = 1,
		coins = 25,
		xp = 60,
		rankXp = 5,
		items = { pier_stew = 1 },
		offer = "A carrot from the Orchard Fields, or a fish off the middle pier. Copper will do too, the pot has a hole.",
		complete = "Lovely, right on the beat. Here, first bowl of pier stew is yours. Keep it for a bad day.",
	},
	shadow_at_gate = {
		title = "The Shadow at the Gate",
		task = "Look at the tower gate with Keeper Olwen",
		npc = "tower_keeper",
		requires = "earn_supper",
		openingRequires = "sharper_edge",
		openingSide = true,
		kind = "talk",
		targets = { tower_keeper = true },
		count = 1,
		coins = 0,
		xp = 40,
		rankXp = 5,
		offer = "Thirty years I watched this gate for nobody. Then the Tower fell behind it, and something leans on the lock. Look through. Tell me its shape.",
		reward = "gate_shard",
		complete = "Stone and roots, then. A Thorn Golem came down with the Tower. That shard fell when it breathed. Keep it.",
	},
	iron_over_wood = {
		title = "An Edge from the Forge",
		task = "Make an iron weapon at Dunmar the Smith",
		npc = "blacksmith",
		requires = "shadow_at_gate",
		openingRequires = "sharper_edge",
		kind = "craft",
		targets = anyWeapon("iron"),
		count = 1,
		coins = 45,
		xp = 120,
		rankXp = 10,
		items = { slime_gel = 3 },
		offer = "Olwen told me what you saw. Nobody climbs past a Golem holding a practice blade. Bring Forge iron and gel. Mira sells the bars.",
		complete = "Ember Gate iron, that. Gel left over, the next edge wants it. Pip has a letter from Elderwood for you, and he keeps losing it.",
	},
	first_crossing = {
		title = "The First Crossing",
		task = "Take the ferry to Elderwood and talk to Aeris",
		npc = "guide",
		receiver = "flight_master",
		requires = "iron_over_wood",
		kind = "talk",
		targets = { flight_master = true },
		count = 1,
		coins = 30,
		xp = 60,
		rankXp = 5,
		offer = "The Tower shook Elderwood worst of all. Aeris needs a blade there. Aster Docks, hold the ferry post, pick Elderwood Dock. It is free.",
		complete = "You came by water! Slow, but dry. I am Aeris, I keep the wind here. Pip wrote that you listen. Good. Listen to this.",
	},
	tusks_on_the_path = {
		title = "Tusks on the Path",
		task = "Defeat Bristle Boars in Boar Woods",
		npc = "flight_master",
		requires = "first_crossing",
		kind = "kill",
		targets = { boar = true },
		count = 6,
		coins = 40,
		xp = 320,
		rankXp = 15,
		offer = "Fennick sowed Boar Woods with mint. The Bristle Boars approve. Wait for the charge, step aside, then strike.",
		complete = "You practised falling, I see. Most people do, with boars. Fennick sends mint. So much mint.",
	},
	frayed_ropes = {
		title = "Frayed Ropes",
		task = "Defeat Briar Spitters in Boar Woods",
		npc = "elf_weaver",
		requires = "tusks_on_the_path",
		kind = "kill",
		targets = { spitter = true },
		count = 6,
		coins = 45,
		xp = 720,
		rankXp = 15,
		offer = "Three strands to a rope, and the Briar Spitters shoot through all three. Get close to them. They hate close.",
		complete = "Not one new hole since morning. My grandmother's knots thank you, and so do my fingers.",
	},
	howl_on_the_ridge = {
		title = "A Howl on the Ridge",
		task = "Defeat Ridge Wolves on Wolf Ridge",
		npc = "flight_master",
		requires = "frayed_ropes",
		kind = "kill",
		targets = { wolf = true },
		count = 9,
		coins = 60,
		xp = 900,
		rankXp = 20,
		offer = "The wolves never came down off Wolf Ridge before the Tower fell. Now the howling is near the dock. They hunt in threes. Do not stand still.",
		complete = "Quiet wind tonight. Sylvan heard you from the dock, and he pretends not to be impressed.",
	},
	horns_in_the_cloister = {
		title = "Horns in the Cloister",
		task = "Defeat Oni Warriors in the Ruined Cloister",
		npc = "elf_elder",
		requires = "howl_on_the_ridge",
		kind = "kill",
		targets = { oni = true },
		count = 6,
		coins = 80,
		xp = 1050,
		rankXp = 25,
		items = { oni_horn = 1 },
		offer = "Oni took the Ruined Cloister the week the Tower fell. We used to sing to Sylvareth there. I would like to sing there again.",
		complete = "A leaf fell while you were gone. A green one. I have not swept one of those in a hundred years.",
	},
	the_hungry_antlers = {
		title = "The Hungry Antlers",
		task = "Defeat Wendigos in the Ruined Cloister",
		npc = "elf_elder",
		requires = "horns_in_the_cloister",
		kind = "kill",
		targets = { wendigo = true },
		count = 5,
		coins = 100,
		xp = 950,
		rankXp = 30,
		items = { fae_dust = 3, wendigo_antler = 2 },
		offer = "Sylvareth shook, and her dust came down like snow. The deer ate it and never felt full again. Let one reach for you, then answer. Be quick.",
		complete = "They were deer, before. Take this dust and these antlers over to Nimwe, she binds fae weapons with them. The one who fed them lives in the brambles.",
	},
	the_bramble_witch = {
		title = "The Bramble Witch",
		task = "Defeat the Bramble Witch in Bramble Hollow",
		npc = "elf_elder",
		requires = "the_hungry_antlers",
		kind = "kill",
		targets = { bramble_witch = true },
		count = 1,
		coins = 150,
		xp = 450,
		rankXp = 40,
		items = { bramble_thorn = 1 },
		offer = "She kept our garden before Fennick. Then she heard what the throne up there promises. She feeds the Golem to buy her way in. Mind the whip.",
		complete = "Then the Golem goes hungry tonight. Sit by the square a moment. When you can stand again, I will tell you where it went.",
	},
	the_thorn_golem = {
		title = "The Thorn Golem",
		task = "Defeat the Thorn Golem in Thorn Court",
		npc = "elf_elder",
		receiver = "tower_keeper",
		requires = "the_bramble_witch",
		kind = "kill",
		targets = { thorn_golem = true },
		count = 1,
		coins = 300,
		xp = 50,
		rankXp = 80,
		items = { golem_heart = 1 },
		offer = "Olwen's gate went quiet. The Golem went down the Tower's roots and came up in Thorn Court, west of my square. End it, then tell Olwen.",
		takes = "gate_shard",
		reward = "golem_seal",
		complete = "Listen. Nothing leans on the other side, and your shard fits the crack. Take my seal. That makes you a climber, and people will know it by supper.",
	},
}

-- after the seal the climber is sent round the other two islands, which also reach for the Tower, and back to Elderwood
local function chapter(id: string, after: string, row: any)
	row.requires = after
	local targets = {}
	for _, target in row.targets do
		targets[target] = true
	end
	row.targets, row.count = targets, row.count or 1
	Quests[id] = row
end

chapter("the_promise", "the_thorn_golem", {
	title = "What Is Promised",
	task = "Take the ferry to the Forge and talk to Captain Brannoc",
	npc = "tower_keeper",
	receiver = "brannoc",
	kind = "talk",
	targets = { "brannoc" },
	coins = 40,
	xp = 150,
	rankXp = 10,
	offer = "A throne at the top, and one wish for the first who sits on it. That is why they all run. Most come back on a board. Get steel first: ask Brannoc.",
	complete = "Olwen sent you? Then you have a seal. I have buried climbers with better boots than yours. Let us see that you are not the next.",
})
chapter("slag_and_horns", "the_promise", {
	title = "Slag and Horns",
	task = "Defeat Slag Oni on the Slag Flats",
	npc = "brannoc",
	kind = "kill",
	targets = { "slag_oni" },
	count = 6,
	coins = 90,
	xp = 950,
	rankXp = 30,
	offer = "The gate has never fallen, and it will not fall this week. Oni on the Slag Flats, past the quarry. They swing slow and they swing once.",
	complete = "Six. My wardens had a bet on it. I won, so I am in a good mood. Do not get used to it.",
})
chapter("who_pays", "slag_and_horns", {
	title = "Who Pays for the Climb",
	task = "Defeat Ore Thieves on the Slag Flats",
	npc = "tamsin",
	kind = "kill",
	targets = { "ore_thief" },
	count = 6,
	coins = 110,
	xp = 950,
	rankXp = 30,
	items = { iron_bar = 2 },
	offer = "Every guild wants ore for the climb, and thieves get it from my miners. Six of them, on the flats. They were miners too, before the price went up.",
	complete = "Thank you, dear. A throne nobody has seen, and already people rob each other for it. Keep that in mind up there.",
})
chapter("cold_furnaces", "who_pays", {
	title = "Cold Furnaces",
	task = "Visit Foundry Square, Bell Square and the Ember Shrine",
	npc = "hilda",
	kind = "visit",
	targets = { "foundry", "bell_square", "ember_shrine" },
	count = 3,
	coins = 90,
	xp = 800,
	rankXp = 20,
	offer = "The fires lean. All of them, a finger's width, north. I thought my eyes were going. Look at three places and tell me I am old.",
	complete = "All three. So it pulls on fire too. Then ask the lake. Selune hears what water says, and she is too polite to shout it across the sea.",
})
chapter("the_quiet_lake", "cold_furnaces", {
	title = "The Quiet Lake",
	task = "Take the ferry to Moonmere and talk to Selune",
	npc = "hilda",
	receiver = "selune",
	kind = "talk",
	targets = { "selune" },
	coins = 40,
	xp = 200,
	rankXp = 10,
	offer = "Moonmere Harbour, the teahouse. Wipe your feet or she will look at you. I would rather fight an oni.",
	complete = "You wiped your feet. Hilda warned you, then. Yes, the lake leans as well. Sit. This will take one cup, and then Nerin needs you at Mirror Lake.",
})
chapter("howls_over_the_lake", "the_quiet_lake", {
	title = "Howls over the Lake",
	task = "Defeat Moon Wolves on the Moonlit Shore",
	npc = "nerin",
	kind = "kill",
	targets = { "moon_wolf" },
	count = 8,
	coins = 120,
	xp = 1200,
	rankXp = 35,
	offer = "Wolves on the north shore, since the fall. Frogs stopped singing. I cannot sleep without frogs. Follow the shore from this pier. Eight will do.",
	complete = "Listen. One frog. That is a start. You have a name in the harbour now, you know. They asked me how tall you are. I lied.",
})
chapter("the_pale_shore", "howls_over_the_lake", {
	title = "The Pale Shore",
	task = "Defeat Pale Wendigos on the Moonlit Shore",
	npc = "nerin",
	kind = "kill",
	targets = { "pale_wendigo" },
	count = 6,
	coins = 140,
	xp = 1300,
	rankXp = 35,
	offer = "The pale ones drink from the lake at night and it never fills them. They look at the Tower while they drink. Six. Before they start to swim.",
	complete = "One of them wore a climber's belt. I did not want to tell you that. Shiori should hear it. She keeps the names.",
})
chapter("names_on_the_water", "the_pale_shore", {
	title = "Names on the Water",
	task = "Visit Causeway Gate and Academy Isle from Mirror Lake",
	npc = "shiori",
	kind = "visit",
	targets = { "causeway", "academy_isle" },
	count = 2,
	coins = 120,
	xp = 1100,
	rankXp = 25,
	offer = "A belt with no name is a door with no house. The scholars mark every climber who goes up. Ask at the causeway, then on Academy Isle.",
	complete = "Forty went up alone. None came down. One is still standing, they say, and does not know it is over. Thessaly will know who it is.",
})
chapter("the_last_warden", "names_on_the_water", {
	title = "The Last Warden",
	task = "Defeat Vaelith in the Red Forest of Elderwood",
	npc = "elf_elder",
	receiver = "tower_keeper",
	kind = "kill",
	targets = { "vaelith" },
	level = 14,
	coins = 400,
	xp = 900,
	rankXp = 100,
	offer = "Vaelith drove a sword into the Tower's root to save us, and stood there alone. The root grew into the arm that held it. Let my friend rest.",
	complete = "A nod, at the end? Then some of the old Vaelith was still there. Nobody climbs alone from now on. The Tower has noticed you. Rest before the stairs.",
})

for id, quest in require("./SideQuests") :: any do
	assert(quest.line and not Quests[id], `{id} is no quest beside the story`)
	Quests[id] = quest
end

return Quests
