--!strict
local Gear = require("./Gear")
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
	-- a named set of a boss, a key of Data/Gear: on its weapons and its trophy
	set: string?,
	-- lies in the world as this other item, until it has a model of its own
	look: string?,
}

-- plain steel, what everybody starts with. The tier keeps its old name "wood", the saves and the numbers know it by that
local function steel(name: string, weaponType: string, description: string): Item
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

-- what each tier hits for and from which level it can be held. A steel blade raised to +5 matches fresh iron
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
	starter_sword = steel("Steel Blade", "blade", "Plain, honest and a little dull. Everybody starts here."),
	training_greatsword = steel("Steel Greatsword", "greatsword", "Slow, but every swing hits very hard."),
	training_katana = steel("Steel Katana", "katana", "Draw, cut, put it away. Do not let them see which came first."),
	training_dual_blades = steel("Steel Twin Blades", "dual_blades", "One in each hand, and neither of them waits."),
	training_spear = steel("Steel Spear", "spear", "Long enough to argue from across the yard."),
	training_light_greatsword = steel(
		"Steel Light Greatsword",
		"light_greatsword",
		"A greatsword cut down until one arm can carry it."
	),
	training_rapier = steel("Steel Rapier", "rapier", "All point and no edge. Keeps trouble at arm's length."),
	training_claws = steel("Steel Claws", "claws", "Strapped to both fists for hunters who like to get close."),
	training_umbrella = steel("Steel Umbrella", "umbrella", "Keeps off the rain, and most other things."),
	training_scythe = steel("Steel Scythe", "scythe", "A long slow arc that reaps a whole row at once."),
	training_fan = steel("Steel War Fan", "fan", "Open it to greet somebody. Shut it to disagree."),
	training_sword_shield = steel(
		"Steel Sword and Shield",
		"sword_shield",
		"A steady blade and a shield to stand behind."
	),
	training_hammer = steel("Steel Hammer", "hammer", "The heaviest thing in the yard. Aim first."),

	iron_blade = forged("iron", "Aster Guard Blade", "blade", "The plain iron sword of the city guards."),
	iron_greatsword = forged(
		"iron",
		"Emberhand Greatsword",
		"greatsword",
		"A heavy iron sword that still smells of the forge."
	),
	iron_katana = forged(
		"iron",
		"Lantern Street Katana",
		"katana",
		"An iron katana, its blade painted black so that it never shines."
	),
	iron_dual_blades = forged(
		"iron",
		"Night Market Twins",
		"dual_blades",
		"Two iron swords of one weight. The seller would not part them."
	),
	iron_spear = forged("iron", "Gate Watch Spear", "spear", "The long iron spear of the night watch."),
	iron_light_greatsword = forged(
		"iron",
		"Emberhand Cleaver",
		"light_greatsword",
		"Forge iron, broad and short, for a smith with one hand busy."
	),
	iron_rapier = forged("iron", "Dockwind Rapier", "rapier", "A light iron rapier, made for the windy docks."),
	iron_claws = forged("iron", "Bracken's Claws", "claws", "Iron claws of a forest hunter. Mind your thumbs."),
	iron_umbrella = forged("iron", "Silverfin Parasol", "umbrella", "Iron ribs under oiled silk. Water still follows it."),
	iron_scythe = forged("iron", "Archive Scythe", "scythe", "An iron scythe with old runes cut into the blade."),
	iron_fan = forged("iron", "Silver Stag Fan", "fan", "Iron ribs. It hung in Aster's tavern for nine winters."),
	iron_sword_shield = forged(
		"iron",
		"Gatewarden's Sword and Shield",
		"sword_shield",
		"An iron sword and the dented shield of a gate guard."
	),
	iron_hammer = forged(
		"iron",
		"Tamsin's Second Hammer",
		"hammer",
		"An iron hammer. The first one wore out, and so did three anvils."
	),

	fae_blade = forged(
		"fae",
		"Sylvareth Blade",
		"blade",
		"Cut from a leaf of the great tree in Elderwood. It never rusts."
	),
	fae_greatsword = forged(
		"fae",
		"Caldera Greatsword",
		"greatsword",
		"Cooled in a lake of lava. It glows before rain."
	),
	fae_katana = forged("fae", "Moonmere Katana", "katana", "Folded out of pale moonstone."),
	fae_dual_blades = forged("fae", "Twin Moon Blades", "dual_blades", "A dark one and a pale one. They hum together."),
	fae_spear = forged("fae", "Heartwood Lance", "spear", "A branch of the great tree that grew straight and stayed sharp."),
	fae_light_greatsword = forged(
		"fae",
		"Cinderwing Sword",
		"light_greatsword",
		"Lava cooled thin. It weighs less than it looks."
	),
	fae_rapier = forged("fae", "High Bough Rapier", "rapier", "Light as air. It whistles in the wind."),
	fae_claws = forged("fae", "Rootwalker Claws", "claws", "Grown from the roots of the great tree in Elderwood."),
	fae_umbrella = forged("fae", "Deep Lake Canopy", "umbrella", "Open it and you hear rain on a deep lake."),
	fae_scythe = forged(
		"fae",
		"Third Shelf Scythe",
		"scythe",
		"So full of magic that three books were written about it."
	),
	fae_fan = forged("fae", "Leaf Shrine Fan", "fan", "Made in a forest shrine. The leaves kept time."),
	fae_sword_shield = forged("fae", "Caldera Rampart", "sword_shield", "A sword and a shield of volcanic stone."),
	fae_hammer = forged(
		"fae",
		"Ember Gate Hammer",
		"hammer",
		"It has rung against a fortress gate, and the gate is still standing."
	),

	street_wanderer = {
		name = "Street Wanderer",
		kind = "armour",
		description = "A long coat from the city. Every second student owns one.",
		level = 1,
		health = 0.06,
		guard = 0.03,
	},
	shadow_rogue = {
		name = "Shadow Rogue",
		kind = "armour",
		description = "Dark wolf pelts, sewn to last longer than you.",
		level = 5,
		health = 0.12,
		guard = 0.06,
	},
	astral_knight = {
		name = "Astral Knight",
		kind = "armour",
		description = "Gold and white plate of the castle guard.",
		level = 8,
		health = 0.18,
		guard = 0.1,
	},
	celestial_coat = {
		name = "Celestial Coat",
		kind = "armour",
		description = "Silk around a splinter of the Thorn Golem's heart. It is warm on the left side.",
		level = 10,
		health = 0.24,
		guard = 0.13,
	},

	slime_gel = {
		name = "Slime Gel",
		kind = "material",
		description = "Sticky and springy. Dropped by Slimes in the Slime Meadow.",
		value = 2,
	},
	copper_ore = {
		name = "Copper Ore",
		kind = "material",
		description = "Gathered from copper rocks. The Old Quarry has many.",
		value = 3,
	},
	iron_bar = {
		name = "Forge Iron",
		kind = "material",
		description = "A good iron bar for weapons and armour. Mira the Cook sells it.",
		value = 4,
	},
	boar_tusk = {
		name = "Bristle Tusk",
		kind = "material",
		description = "A smooth, sharp tusk. Dropped by Bristle Boars in Boar Woods.",
		value = 4,
	},
	briar_seed = {
		name = "Briar Seed",
		kind = "material",
		description = "The hard seed a Briar Spitter shoots at you. Dropped in Boar Woods.",
		value = 3,
	},
	wolf_pelt = {
		name = "Ridge Pelt",
		kind = "material",
		description = "Thick grey fur. Dropped by Ridge Wolves on Wolf Ridge.",
		value = 5,
	},
	oni_horn = {
		name = "Cloister Horn",
		kind = "material",
		description = "Dropped by Oni Warriors in the Ruined Cloister. It hums near bells.",
		value = 7,
	},
	wendigo_antler = {
		name = "Wendigo Antler",
		kind = "material",
		description = "Always cold. Dropped by Wendigos in the Ruined Cloister.",
		value = 9,
	},
	fae_dust = {
		name = "World Tree Dust",
		kind = "material",
		description = "Magic dust from the great tree in Elderwood. Strong enemies there drop it.",
		value = 8,
	},
	bramble_thorn = {
		name = "Witch's Thorn",
		kind = "material",
		description = "As long as a hand. Dropped by the Bramble Witch in Bramble Hollow.",
		value = 25,
	},
	golem_heart = {
		name = "Golem Heart",
		kind = "material",
		description = "A knot of root and stone that still beats. Dropped by the Thorn Golem in Thorn Court.",
		value = 60,
	},
	matron_silk = {
		name = "Matron Silk",
		kind = "material",
		description = "A hank of silk that will not cut. Dropped by the Silk Matron.",
		look = "bramble_thorn",
		value = 200,
	},
	toll_bronze = {
		name = "Drowned Bronze",
		kind = "material",
		description = "A piece of the bell, still humming. Dropped by the Drowned Toll.",
		look = "golem_heart",
		value = 80,
	},
	cradle_cord = {
		name = "Cradle Cord",
		kind = "material",
		description = "A length of red cord, warm to the hand. Dropped by the Red Cradle.",
		look = "bramble_thorn",
		value = 110,
	},
	aurel_gilt = {
		name = "Aurel's Gilt",
		kind = "material",
		description = "A leaf of old gold, wet as if from the sea. Dropped by Aurel.",
		look = "golem_heart",
		value = 160,
	},
	warden_bark = {
		name = "Warden's Heartwood",
		kind = "material",
		description = "Pale wood that grew through old armour. Dropped by Vaelith, the Fallen Warden.",
		look = "bramble_thorn",
		value = 120,
	},
	crown_tine = {
		name = "Crown Tine",
		kind = "material",
		description = "A point of the broken crown, still warm. Dropped by the Antler King.",
		look = "bramble_thorn",
		value = 90,
	},
	assayer_essence = {
		name = "Assayer Essence",
		kind = "material",
		description = "A grain of gold that will not lie about its weight. Dropped by The Assayer.",
		look = "fae_dust",
		value = 90,
	},
	bellows_ember = {
		name = "Bellows Ember",
		kind = "material",
		description = "A coal that has not gone out since her mine closed. Dropped by Hesta Koll.",
		look = "golem_heart",
		value = 70,
	},
	heir_glass = {
		name = "Heir Wing Glass",
		kind = "material",
		description = "A pane of the wing, thin as a leaf. Dropped by the Dust Heir.",
		look = "fae_dust",
		value = 220,
	},

	carrot = {
		name = "Carrot",
		kind = "food",
		description = "Sweet and fresh. It grows in the Orchard Fields.",
		heal = 0.08,
		value = 1,
	},
	river_fish = {
		name = "River Fish",
		kind = "food",
		description = "Caught at the city docks, and not happy about it.",
		heal = 0.08,
		value = 2,
	},
	pier_stew = {
		name = "Mira's Pier Stew",
		kind = "food",
		description = "One fish and one carrot, stirred slowly by Mira the Cook.",
		heal = 0.45,
	},
	mint_salve = {
		name = "Lyra's Mint Salve",
		kind = "food",
		description = "It stings, and then you smell of mint for a day.",
		heal = 0.3,
	},
	briar_tonic = {
		name = "Briar Tonic",
		kind = "food",
		description = "A strong drink made from Briar Seeds.",
		mana = 0.5,
	},

	stirrup_cup = {
		name = "Gatewarden's Cup",
		kind = "food",
		description = "What the gate guards drink before a long night.",
		boon = "stirrup",
	},
	mirror_tea = {
		name = "Mirror Lake Tea",
		kind = "food",
		description = "A calm tea for brave people. Your hands stop shaking.",
		boon = "calm",
	},

	belt_lantern = keepsake("belt", "Lantern Street Lamp", "A small lamp for your belt."),
	belt_tome = keepsake("belt", "Mirelle's Pocket Index", "A small book for your belt, full of tiny notes."),
	belt_pouches = keepsake("belt", "Lyra's Herb Pouches", "Mint on the left. Nobody says what is on the right."),
	belt_orb = keepsake("belt", "Moonmere Orb", "A glowing orb that floats at your shoulder."),

	outfit_quarter = keepsake(
		"outfit",
		"High Quarter Guard",
		"The parade armour of the gate guards, with one last dent."
	),
	outfit_bridge = keepsake("outfit", "Bridgeweaver's Cloak", "The cloak of the people who weave the forest bridges."),
	outfit_emberhand = keepsake("outfit", "Emberhand Harness", "Smith's leather with a red scarf."),
	outfit_mirror = keepsake("outfit", "Mirror Lake Mantle", "Night blue with a silver collar."),

	belt_cold_lantern = keepsake("belt", "Cold Lantern", "It burns blue and gives no warmth. Somebody carried it far up."),
	belt_black_tome = keepsake("belt", "Tome with No Title", "Nine chapters. The tenth has been cut out with care."),
	outfit_night_guard = keepsake("outfit", "Night Guard", "Gate armour dyed black. No dent, and no name inside."),
	outfit_night_bridge = keepsake("outfit", "Cloak of the Still Road", "A weaver's cloak in the colour of no wind."),
	outfit_night_harness = keepsake("outfit", "Cold Forge Harness", "Smith's leather that never stood by a fire."),
	temper_bone = keepsake("temper", "Pale Shore", "Your blade shines like a bone under the moon."),
	temper_dusk = keepsake("temper", "Last Light Down", "The colour of the sky behind the Tower."),
	temper_dew = keepsake("temper", "Meadowlight", "Cooled in morning dew. Your blade shines green."),
	temper_lantern = keepsake(
		"temper",
		"Lantern's Oath",
		"Held over street lamps for a whole night. Your blade shines gold."
	),
	temper_lake = keepsake(
		"temper",
		"Mirror Lake's Edge",
		"Left in a lake for a night. Something down there polished it."
	),
	temper_crucible = keepsake(
		"temper",
		"Crucible's Tongue",
		"One breath in molten metal. Your blade glows like fire."
	),
	temper_thorn = keepsake("temper", "Last Light of Thorn Court", "A light for those who beat the Thorn Golem."),

	pip_letter = {
		name = "Pip's Letter",
		kind = "quest",
		description = "A note for Dunmar the Smith. It says you can be trusted with something sharp.",
	},
	gate_shard = {
		name = "Gate Shard",
		kind = "quest",
		description = "A sliver of stone from the tower gate. It is still warm, as if something breathes behind it.",
	},
	golem_seal = {
		name = "Olwen's Seal",
		kind = "quest",
		description = "Proof that you beat the Thorn Golem. It opens the tower gate.",
	},
}

-- the named sets of the bosses whose material is in the game
for _, set in Gear.sets do
	if not (set.live and Items[set.material]) then
		continue
	end
	Items[Gear.trophy(set)] = {
		name = set.trophy,
		kind = "material",
		description = `The rare trophy of the {set.name} set. {set.lore}`,
		set = set.id,
		look = Items[set.material].look or set.material,
		value = 200,
	}
	for weaponType, noun in Gear.TYPES do
		Items[Gear.weapon(set, weaponType)] = {
			name = set.names and set.names[weaponType] or `{set.word} {noun}`,
			kind = "weapon",
			description = `{set.lore} {set.effect.words}.`,
			attack = set.attack,
			level = set.level,
			weaponType = weaponType,
			-- it carries the element of the race, and lies in the hand as fae does until it has a model
			tier = "fae",
			set = set.id,
		}
	end
end

return Items
