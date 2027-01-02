--!strict
-- the named weapon sets of the bosses. Data only: Items, Recipes and Loot build their rows from it, Rules/Gear says
-- what a set does. A boss leaves its material on every defeat and, rarely, its trophy; the two make the weapon of the
-- smith's customer's race. A set is in the game when live is true: only then has it items, recipes and a trophy
export type Effect = {
	-- a key of Rules/Relic.Effects
	trait: "root" | "bleed" | "push" | "expose" | "slow" | "weaken",
	value: number,
	-- every third blow in a row, a charged or closing blow, a closing blow, the first blow on an unhurt enemy
	on: "third" | "heavy" | "ender" | "unhurt",
	words: string,
}
export type Set = {
	-- also the key of the models in Data/SetWeapons and the start of its item ids
	id: string,
	boss: string,
	material: string,
	name: string,
	trophy: string,
	lore: string,
	effect: Effect,
	attack: number,
	level: number,
	-- has its items, recipes and trophy. Off until it has models
	live: boolean,
	-- weapon type to name, the rest are named after the set
	names: { [string]: string }?,
	word: string,
}

local Gear = {}

Gear.TYPES = {
	greatsword = "Greatsword",
	light_greatsword = "Light Greatsword",
	katana = "Katana",
	dual_blades = "Twin Blades",
	spear = "Spear",
	rapier = "Rapier",
	claws = "Claws",
	umbrella = "Umbrella",
	scythe = "Scythe",
	fan = "Fan",
	sword_shield = "Sword and Shield",
	hammer = "Hammer",
} :: { [string]: string }

-- the trophy: one defeat in six, more likely after three without, certain on the ninth
Gear.CHANCE, Gear.AFTER, Gear.STEP, Gear.SURE = 1 / 6, 3, 1 / 12, 9

Gear.COST = { material = 4, fae_dust = 6, iron_bar = 4, coins = 200 }

local function set(row: Set): Set
	return row
end

Gear.sets = {
	set({
		id = "warden",
		boss = "vaelith",
		material = "warden_bark",
		name = "Warden's Oath",
		trophy = "Vaelith's Sworn Seal",
		lore = "He swore to hold the red back until somebody relieved him. Nobody came.",
		effect = {
			trait = "root",
			value = 0.5,
			on = "third",
			words = "Every third blow in a row roots for half a second",
		},
		attack = 36,
		level = 10,
		live = true,
		word = "Warden's",
		names = {
			greatsword = "The Last Watch",
			katana = "Gate Thorn",
			dual_blades = "Gate Thorns",
			rapier = "Wardspine",
			claws = "Rootbound Grasp",
			umbrella = "Warden's Bough",
			scythe = "Bramble Vigil",
			fan = "Nightwatch Lament",
			sword_shield = "The Sworn Gate",
			hammer = "Heartwood Maul",
		},
	}),
	set({
		id = "bellows",
		boss = "hesta",
		material = "bellows_ember",
		name = "Last Bellows",
		trophy = "Hesta's Tuyere Key",
		lore = "She kept one fire alive for a mine that was never opening again.",
		effect = { trait = "bleed", value = 0.12, on = "heavy", words = "Charged and closing blows leave a burn" },
		attack = 36,
		level = 10,
		live = false,
		word = "Bellows",
	}),
	set({
		id = "tine",
		boss = "antler_king",
		material = "crown_tine",
		name = "Broken Crown",
		trophy = "The King's Last Point",
		lore = "What is left of a crown still wants to charge.",
		effect = { trait = "push", value = 3, on = "ender", words = "Closing blows throw the enemy 3 studs back" },
		attack = 36,
		level = 10,
		live = false,
		word = "Tine",
	}),
	set({
		id = "heir",
		boss = "dust_heir",
		material = "heir_glass",
		name = "Heir of Dust",
		trophy = "Heir's Unblinking Eye",
		lore = "Hold it to the light and something looks through from the other side.",
		effect = { trait = "expose", value = 0.1, on = "ender", words = "Closing blows make the enemy take 10% more" },
		attack = 36,
		level = 10,
		live = false,
		word = "Heirglass",
	}),
	set({
		id = "matron",
		boss = "silk_matron",
		material = "matron_silk",
		name = "Matron's Weave",
		trophy = "Matron's Spinneret",
		lore = "Every strand remembers something that stopped moving.",
		effect = { trait = "slow", value = 0.2, on = "heavy", words = "Charged and closing blows slow by 20%" },
		attack = 36,
		level = 10,
		live = false,
		word = "Silkbound",
	}),
	set({
		id = "toll",
		boss = "drowned_toll",
		material = "toll_bronze",
		name = "Drowned Toll",
		trophy = "The Silent Clapper",
		lore = "It rang once under the water. The village still will not say what answered.",
		effect = { trait = "weaken", value = 0.1, on = "third", words = "Every third blow in a row weakens by 10%" },
		attack = 36,
		level = 10,
		live = false,
		word = "Tollbronze",
	}),
	set({
		id = "cradle",
		boss = "red_cradle",
		material = "cradle_cord",
		name = "Red Cradle",
		trophy = "Cradle's First Knot",
		lore = "Nobody tied it. It grew like that, and it has never once come undone.",
		effect = { trait = "bleed", value = 0.15, on = "unhurt", words = "The first blow on an unhurt enemy bleeds it" },
		attack = 36,
		level = 10,
		live = false,
		word = "Cradle",
	}),
	set({
		id = "gilt",
		boss = "aurel",
		material = "aurel_gilt",
		name = "Aurel's Gilt",
		trophy = "Aurel's Signet",
		lore = "Gold leaf over something that was never gold.",
		effect = {
			trait = "push",
			value = 1.5,
			on = "third",
			words = "Every third blow in a row pushes the enemy back",
		},
		attack = 36,
		level = 10,
		live = false,
		word = "Gilded",
	}),
	set({
		id = "slag",
		boss = "slagback",
		material = "slag_essence",
		name = "Slagheart",
		trophy = "Slagback's Cold Core",
		lore = "The one part of it that ever cooled.",
		effect = { trait = "bleed", value = 0.15, on = "heavy", words = "Charged and closing blows leave a burn" },
		attack = 36,
		level = 10,
		live = false,
		word = "Slag",
	}),
	set({
		id = "assayer",
		boss = "assayer",
		material = "assayer_essence",
		name = "True Weight",
		trophy = "The Honest Scale",
		lore = "It tips toward whoever is lying.",
		effect = {
			trait = "expose",
			value = 0.08,
			on = "unhurt",
			words = "The first blow on an unhurt enemy makes it take 8% more",
		},
		attack = 36,
		level = 10,
		live = false,
		word = "Assayed",
	}),
}

Gear.byId = {} :: { [string]: Set }
for _, one in Gear.sets do
	Gear.byId[one.id] = one
end

function Gear.weapon(one: Set, weaponType: string): string
	return `{one.id}_{weaponType}`
end

function Gear.trophy(one: Set): string
	return `{one.id}_trophy`
end

return Gear
