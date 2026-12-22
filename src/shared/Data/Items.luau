--!strict
export type Kind = "weapon" | "material" | "food" | "quest"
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

	slime_gel = {
		name = "Slime Gel",
		kind = "material",
		description = "Sticky and springy. Smiths use it to harden a blade.",
	},
	copper_ore = {
		name = "Copper Ore",
		kind = "material",
		description = "Warm coloured rock with metal running through it.",
	},
	carrot = { name = "Carrot", kind = "food", description = "Crisp and sweet. The cook always wants more." },
	river_fish = { name = "River Fish", kind = "food", description = "Fresh from the river and not happy about it." },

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
}

return Items
