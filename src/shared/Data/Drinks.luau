--!strict
-- Consumables sold at inn, tavern, tea room, bakery and kitchen counters: drinks and small food. A counter's Menu
-- attribute names what it sells; names not listed here (charms, whetstones) are not sold at the counter. heal is a
-- small top-up of health on the spot, nothing more. kind only changes the wording of the prompt and the toast.
export type Kind = "drink" | "food"
export type Drink = {
	name: string,
	price: number,
	heal: number,
	homeland: "Forge" | "Elder" | "Moon",
	text: string,
	kind: Kind,
}

local function d(name: string, price: number, heal: number, homeland: "Forge" | "Elder" | "Moon", text: string): Drink
	return { name = name, price = price, heal = heal, homeland = homeland, text = text, kind = "drink" }
end

local function f(name: string, price: number, heal: number, homeland: "Forge" | "Elder" | "Moon", text: string): Drink
	return { name = name, price = price, heal = heal, homeland = homeland, text = text, kind = "food" }
end

local Drinks: { [string]: Drink } = {
	ember_ale = d("Ember Ale", 4, 8, "Forge", "Warm as a banked forge, with a bite of smoke."),
	coal_stout = d("Coal-stout", 5, 10, "Forge", "Black, thick and bitter. Dwarves swear it hardens the beard."),
	ironroot_mead = d("Ironroot Mead", 6, 10, "Forge", "Honey and root, aged in iron-banded casks."),
	harbour_grog = d("Harbour Grog", 3, 6, "Forge", "Rum cut with lime. It tastes of the docks."),
	crater_stout = d("Crater Stout", 5, 10, "Forge", "Brewed on the crater rim, dark as cooled slag."),
	smoked_mead = d("Smoked Mead", 6, 10, "Forge", "Mead smoked over forge coals. Sweet, then ash."),
	guild_stout = d("Guild Stout", 5, 10, "Forge", "Poured for sworn members first, everyone else second."),
	runewine = d("Runewine", 8, 12, "Forge", "A faint rune glows on the cup and fades as you drink."),
	ember_tea = d("Ember Tea", 3, 6, "Forge", "Roasted leaf steeped in water from the hot springs."),
	black_mead = d("Black Mead", 6, 10, "Forge", "Dark honey from the ash hives."),
	slag_porter = d("Slag Porter", 5, 10, "Forge", "Heavy and smooth. Named for the colour, not the taste."),
	rimfire_ale = d("Rimfire Ale", 4, 8, "Forge", "A bright ale with a peppery finish."),
	quayside_porter = d("Quayside Porter", 4, 8, "Forge", "What the dockers drink after a long shift."),
	lava_rum = d("Lava Rum", 7, 10, "Forge", "Spiced so hot it glows going down."),
	highvent_mead = d("Highvent Mead", 6, 10, "Forge", "Honey from hives by the high vents, faintly sulphur."),
	forgefire_whisky = d("Forgefire Whisky", 9, 12, "Forge", "Aged beside the great hearth for seven winters."),
	dockers_stout = d("Dockers' Stout", 4, 8, "Forge", "Cheap, filling and nobody complains."),
	copperhead_ale = d("Copperhead Ale", 5, 8, "Forge", "Red-gold ale brewed in the copper vats."),
	garrison_ale = d("Garrison Ale", 3, 6, "Forge", "Watered for the watch. Still welcome."),
	ash_porter = d("Ash Porter", 5, 10, "Forge", "Roasted dark, with a dry ashen edge."),
	anvil_bitter = d("Anvil Bitter", 4, 8, "Forge", "Hard and clean, like a good strike."),
	dewleaf_tea = d("Dewleaf Tea", 3, 8, "Elder", "Leaves picked at dawn, still wet with dew."),
	honeybark_cider = d("Honeybark Cider", 4, 8, "Elder", "Pressed apples sweetened with honeybark sap."),
	moonpetal_brew = d("Moonpetal Brew", 5, 10, "Elder", "Pale blue, and it smells of night flowers."),
	elderflower_wine = d("Elderflower Wine", 6, 10, "Elder", "Light and floral, the elves' festival wine."),
	sunleaf_tea = d("Sunleaf Tea", 3, 8, "Elder", "Golden tea that tastes of a warm afternoon."),
	honey_mead = d("Honey Mead", 5, 10, "Elder", "Wildflower honey, fermented slow under the roots."),
	healing_draught = d("Healing Draught", 8, 15, "Elder", "Bitter herbs that knit small cuts closed."),
	spirit_tonic = d("Spirit Tonic", 7, 12, "Elder", "A green glow lingers on the tongue."),
	mist_tea = d("Mist Tea", 3, 8, "Moon", "Grown on the misty slopes above the lake."),
	plum_wine = d("Plum Wine", 5, 10, "Moon", "Sweet and tart, served cool in a small cup."),
	moonpetal_tea = d("Moonpetal Tea", 4, 8, "Moon", "Petals that only open under the full moon."),
	moon_sake = d("Moon Sake", 6, 10, "Moon", "Clear and dry. Poured warm on cold nights."),
	lake_sake = d("Lake Sake", 5, 10, "Moon", "Brewed with water drawn from the lake's heart."),
	nightbloom_tea = d("Night-bloom Tea", 4, 8, "Moon", "Dark tea with a scent of jasmine."),
	barley_tea = d("Barley Tea", 2, 6, "Moon", "Roasted barley, nutty and calming."),
	hot_broth = f("Hot Broth", 3, 8, "Forge", "Bone broth kept simmering on the hearth all day."),
	ironbread = f("Ironbread", 2, 6, "Forge", "A dense dark loaf. It keeps for a month on the march."),
	smoked_sausage = f("Smoked Sausage", 4, 10, "Forge", "Hung over the forge chimney until it snaps."),
	miners_pie = f("Miner's Pie", 6, 12, "Forge", "Mutton and root under a thick crust, still steaming."),
	acorn_bread = f("Acorn Bread", 3, 8, "Elder", "Nutty and soft, baked in the root ovens at dawn."),
	mossberry_tart = f("Mossberry Tart", 4, 10, "Elder", "Tart green berries on a honey crust."),
	honeycake = f("Honeycake", 3, 8, "Elder", "A small round cake glazed with wildflower honey."),
	forest_stew = f("Forest Stew", 5, 12, "Elder", "Mushroom, leek and barley, served in a wooden bowl."),
	rice_cakes = f("Rice Cakes", 3, 8, "Moon", "Pounded rice, toasted over charcoal until it puffs."),
	sweet_bean_bun = f("Sweet Bean Bun", 3, 8, "Moon", "A soft steamed bun with red bean paste inside."),
	miso_soup = f("Miso Soup", 3, 8, "Moon", "Lake kelp and tofu in a warm miso broth."),
	grilled_lake_fish = f("Grilled Lake Fish", 6, 12, "Moon", "Salted and grilled whole on a bamboo skewer."),
}

return Drinks
