--!strict
-- outfit, belt and temper are keepsakes: bought once and only for the eye, see Keepsakes
export type Kind = "weapon" | "armour" | "material" | "food" | "quest" | "outfit" | "belt" | "temper"
-- training weapons are free, so picking a race may swap one for another
export type Item = {
	name: string,
	kind: Kind,
	description: string,
	attack: number?,
	weaponType: string?,
	training: boolean?,
	-- what a weapon is made of, picks its model and colours (art/held_weapons.py has wood, iron and fae)
	tier: ("wood" | "iron" | "fae")?,
	-- the level it can be worn or held from
	level: number?,
	-- armour: shares, 0.1 is 10% more health and 10% less damage taken
	health: number?,
	guard: number?,
	-- food and draughts: the share of health and mana they give back
	heal: number?,
	mana: number?,
	-- a drink that works until the hunt is over, a key of Boons
	boon: string?,
	-- coins a shop pays for one, left out for what nobody buys
	value: number?,
}

local function wooden(name: string, weaponType: string, description: string): Item
	return {
		name = name,
		kind = "weapon",
		description = description,
		attack = 10,
		weaponType = weaponType,
		training = true,
		tier = "wood",
	}
end

-- what each tier hits for and from which level it can be held. A wooden blade raised to +5 matches fresh iron
local TIERS = { iron = { attack = 20, level = 3 }, fae = { attack = 32, level = 8 } }

local function forged(tier: "iron" | "fae", name: string, weaponType: string, description: string): Item
	return {
		name = name,
		kind = "weapon",
		description = description,
		attack = TIERS[tier].attack,
		level = TIERS[tier].level,
		weaponType = weaponType,
		tier = tier,
	}
end

local function keepsake(kind: Kind, name: string, description: string): Item
	return { name = name, kind = kind, description = description }
end

local Items: { [string]: Item } = {
	starter_sword = wooden("Training Blade", "blade", "Plain, honest and a little dull. Everybody starts here."),
	training_greatsword = wooden(
		"Wooden Greatsword",
		"greatsword",
		"Slow to lift and hard to stop. One swing is worth two of anybody else's."
	),
	training_daggers = wooden("Wooden Daggers", "daggers", "A pair for quick hands. Strike often, then be gone."),
	training_rapier = wooden("Wooden Rapier", "rapier", "All point and no edge. Keeps trouble at arm's length."),
	training_claws = wooden("Wooden Claws", "claws", "Strapped to both fists for hunters who like to get close."),
	training_staff = wooden("Wooden Tide Staff", "staff", "The bead at the top hums when the rain is near."),
	training_scythe = wooden("Wooden Scythe", "scythe", "A long slow arc that reaps a whole row at once."),
	training_lute = wooden("Wooden Lute", "lute", "Sounds sweet. Also makes a fair club."),
	training_sword_shield = wooden(
		"Wooden Sword and Shield",
		"sword_shield",
		"A steady blade and a board to stand behind."
	),
	training_hammer = wooden("Wooden Hammer", "hammer", "The heaviest thing in the yard. Aim first."),

	iron_blade = forged("iron", "Aster Guard Blade", "blade", "Dunmar makes these by the dozen for the wall watch."),
	iron_greatsword = forged(
		"iron",
		"Emberhand Greatsword",
		"greatsword",
		"Drawn to Hilda Emberhand's pattern. The spine still smells of her forge."
	),
	iron_daggers = forged(
		"iron",
		"Lantern Street Daggers",
		"daggers",
		"Blackened twice, because Kaida sends back anything that shines."
	),
	iron_rapier = forged("iron", "Dockwind Rapier", "rapier", "Warden Sylvan carries its twin on the Elderwood dock."),
	iron_claws = forged(
		"iron",
		"Bracken's Claws",
		"claws",
		"Bracken hunts Elderwood in a pair like this. Mind the thumbs."
	),
	iron_staff = forged(
		"iron",
		"Silverfin Staff",
		"staff",
		"Ondo's old boat hook, straightened. Moonmere's water still follows it."
	),
	iron_scythe = forged(
		"iron",
		"Archive Scythe",
		"scythe",
		"Mirelle had runes cut in the blade. She will not say which."
	),
	iron_lute = forged("iron", "Silver Stag Lute", "lute", "It hung over the bar of the Silver Stag for nine winters."),
	iron_sword_shield = forged(
		"iron",
		"Gatewarden's Sword and Shield",
		"sword_shield",
		"The shield Osric leans on at the high quarter gate, dents and all."
	),
	iron_hammer = forged(
		"iron",
		"Tamsin's Second Hammer",
		"hammer",
		"Old Tamsin wore out the first one, and three anvils."
	),

	fae_blade = forged(
		"fae",
		"Sylvareth Blade",
		"blade",
		"Ground from a leaf the world tree dropped. It never took rust."
	),
	fae_greatsword = forged(
		"fae",
		"Caldera Greatsword",
		"greatsword",
		"Quenched in the lava lake below the Ember Gate. It glows before rain."
	),
	fae_daggers = forged(
		"fae",
		"Moonmere Daggers",
		"daggers",
		"Cut from the same stone as the moon-blade that has not chosen anyone."
	),
	fae_rapier = forged(
		"fae",
		"High Bough Rapier",
		"rapier",
		"Aeris tunes each one until it whistles in the right wind."
	),
	fae_claws = forged(
		"fae",
		"Rootwalker Claws",
		"claws",
		"Sylvareth's roots made room for the hunter who first wore these."
	),
	fae_staff = forged("fae", "Deep Lake Staff", "staff", "Its bead glows like the thing Ondo will not fish for."),
	fae_scythe = forged(
		"fae",
		"Third Shelf Scythe",
		"scythe",
		"Mirelle keeps three shelves on what this can do to a rune."
	),
	fae_lute = forged("fae", "Leaf Shrine Lute", "lute", "Liri strung it at the leaf shrine. The leaves kept time."),
	fae_sword_shield = forged(
		"fae",
		"Caldera Rampart",
		"sword_shield",
		"Grenmar lifted this stone himself. A promise to whoever stands behind it."
	),
	fae_hammer = forged(
		"fae",
		"Ember Gate Hammer",
		"hammer",
		"Brannoc's gate rings with it once a year, and never falls."
	),

	street_wanderer = {
		name = "Street Wanderer",
		kind = "armour",
		description = "A long coat from Aster's Main Street. Every second student at the academies owns one.",
		level = 1,
		health = 0.06,
		guard = 0.03,
	},
	shadow_rogue = {
		name = "Shadow Rogue",
		kind = "armour",
		description = "Wolf Ridge pelts sewn with bridge thread. Nimwe swears the stitches outlive the wearer.",
		level = 5,
		health = 0.12,
		guard = 0.06,
	},
	astral_knight = {
		name = "Astral Knight",
		kind = "armour",
		description = "Plate for the castle's gold and white guard, with cloister horn under the shoulders.",
		level = 8,
		health = 0.18,
		guard = 0.1,
	},
	celestial_coat = {
		name = "Celestial Coat",
		kind = "armour",
		description = "Briar silk around a splinter of the Golem's heart. It is warm on the left side.",
		level = 10,
		health = 0.24,
		guard = 0.13,
	},

	slime_gel = {
		name = "Slime Gel",
		kind = "material",
		description = "Sticky and springy, straight from the Slime Meadow. Dunmar quenches blades in it.",
		value = 2,
	},
	copper_ore = {
		name = "Copper Ore",
		kind = "material",
		description = "From the Old Quarry on the Forge's coast. Bram says the rock was chatty that day.",
		value = 3,
	},
	iron_bar = {
		name = "Forge Iron",
		kind = "material",
		description = "Stamped with the Ember Gate, so Dunmar knows it is honest weight.",
		value = 4,
	},
	boar_tusk = {
		name = "Bristle Tusk",
		kind = "material",
		description = "Worn smooth on the oaks of Boar Woods. Takes an edge better than bone should.",
		value = 4,
	},
	briar_seed = {
		name = "Briar Seed",
		kind = "material",
		description = "A Briar Spitter's ammunition. Keep it away from Fennick's beds.",
		value = 3,
	},
	wolf_pelt = {
		name = "Ridge Pelt",
		kind = "material",
		description = "Thick grey fur from Wolf Ridge. It still points into the wind.",
		value = 5,
	},
	oni_horn = {
		name = "Cloister Horn",
		kind = "material",
		description = "Broken off an Oni Warrior in the Ruined Cloister. Rings when a bell is near.",
		value = 7,
	},
	wendigo_antler = {
		name = "Wendigo Antler",
		kind = "material",
		description = "Cold even beside Hilda's crucible. Moss from the cloister grows in the forks.",
		value = 9,
	},
	fae_dust = {
		name = "Sylvareth Dust",
		kind = "material",
		description = "Falls from the world tree. Whatever eats it in the wilds grows strong, and hungry.",
		value = 8,
	},
	bramble_thorn = {
		name = "Witch's Thorn",
		kind = "material",
		description = "As long as a hand, from the whip of the Bramble Witch in Bramble Hollow. It curls toward warm things.",
		value = 25,
	},
	golem_heart = {
		name = "Golem Heart",
		kind = "material",
		description = "A knot of root and gate stone. It kept time in Thorn Court for longer than Olwen has kept her gate.",
		value = 60,
	},

	carrot = {
		name = "Carrot",
		kind = "food",
		description = "Pulled in the Orchard Fields. Mira hums to hers, and says it shows.",
		heal = 0.08,
		value = 1,
	},
	river_fish = {
		name = "River Fish",
		kind = "food",
		description = "Off Aster's middle pier and not happy about it. Better in Mira's stew.",
		heal = 0.08,
		value = 2,
	},
	pier_stew = {
		name = "Mira's Pier Stew",
		kind = "food",
		description = "One fish, one carrot, stirred in time. Lose the beat and it sticks.",
		heal = 0.45,
	},
	mint_salve = {
		name = "Lyra's Mint Salve",
		kind = "food",
		description = "Lyra Thistledown's own. It stings, and then you smell of mint for a day.",
		heal = 0.3,
	},
	briar_tonic = {
		name = "Briar Tonic",
		kind = "food",
		description = "Seeds a Briar Spitter was saving for you, steeped until they gave up. Mages swear by it.",
		mana = 0.5,
	},

	stirrup_cup = {
		name = "Gatewarden's Cup",
		kind = "food",
		description = "What Osric drinks before he opens the high quarter gate. For the arm, not for the head.",
		boon = "stirrup",
	},
	mirror_tea = {
		name = "Mirror Lake Tea",
		kind = "food",
		description = "Selune pours it when somebody is about to be brave. Your hands stop shaking.",
		boon = "calm",
	},

	belt_lantern = keepsake(
		"belt",
		"Lantern Street Lamp",
		"Small enough for a belt. Mira lights hers at the first bell."
	),
	belt_tome = keepsake(
		"belt",
		"Mirelle's Pocket Index",
		"Lists every shelf of the archive but one. Mirelle paid for soup with it."
	),
	belt_pouches = keepsake("belt", "Lyra's Herb Pouches", "Mint on the left, and on the right she will not say."),
	belt_orb = keepsake("belt", "Moonmere Orb", "It floats at the shoulder and faces the lake, wherever the lake is."),

	outfit_quarter = keepsake(
		"outfit",
		"High Quarter Guard",
		"Parade steel from Osric's gate. Dunmar took the dents out, all but one."
	),
	outfit_bridge = keepsake(
		"outfit",
		"Bridgeweaver's Cloak",
		"Nimwe's grandmother crossed Elderwood in this cut, in wind and without a rail."
	),
	outfit_emberhand = keepsake(
		"outfit",
		"Emberhand Harness",
		"Forge leather with Hilda's red scarf. Tamsin sews the studs on herself."
	),
	outfit_mirror = keepsake(
		"outfit",
		"Mirror Lake Mantle",
		"Moonmere blue with a silver collar. Selune's guests wear it to watch the moon."
	),

	temper_dew = keepsake(
		"temper",
		"Meadowlight",
		"Cooled in dew from the Slime Meadow. The edge stays green as spring."
	),
	temper_lantern = keepsake("temper", "Lantern's Oath", "Held over the lamps of Lantern Street for one whole night."),
	temper_lake = keepsake(
		"temper",
		"Mirror Lake's Edge",
		"Ondo sank it for a night. Something down there polished it."
	),
	temper_crucible = keepsake(
		"temper",
		"Crucible's Tongue",
		"One breath in Hilda's crucible. It has not stopped talking."
	),
	temper_thorn = keepsake(
		"temper",
		"Last Light of Thorn Court",
		"Dunmar found the colour in a root of the old court. He makes it for those who went and came back."
	),

	pip_letter = {
		name = "Pip's Letter",
		kind = "quest",
		description = "A folded note for the blacksmith. It says you can be trusted with something sharp.",
	},
	gate_shard = {
		name = "Gate Shard",
		kind = "quest",
		description = "A sliver of stone from the tower gate. It is still warm, as if something breathes behind it.",
	},
	golem_seal = {
		name = "Olwen's Seal",
		kind = "quest",
		description = "Keeper Olwen's own mark, given once. The lock of the tower gate stops sulking when it is near.",
	},
}

return Items
