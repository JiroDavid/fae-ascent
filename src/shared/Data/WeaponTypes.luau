--!strict
-- the swings of a type are in Moves and Swings under its own name, so greatsword has greatsword1, greatsword2 and so on
-- reach is a fraction, 0.1 is 10% further
export type WeaponType = {
	name: string,
	group: "physical" | "magic",
	-- the race this is the signature weapon of, left out for shared weapons
	race: string?,
	reach: number,
	weight: string,
}

local WeaponTypes: { [string]: WeaponType } = {
	blade = { name = "Blade", group = "physical", reach = 0, weight = "Medium" },
	greatsword = {
		name = "Greatsword",
		group = "physical",
		race = "cindren",
		reach = 0.05,
		weight = "Heavy",
	},
	hammer = {
		name = "War hammer",
		group = "physical",
		race = "forgekin",
		reach = -0.1,
		weight = "Very heavy",
	},
	scythe = {
		name = "Scythe",
		group = "magic",
		race = "noxling",
		reach = 0.1,
		weight = "Heavy",
	},
	sword_shield = {
		name = "Sword and shield",
		group = "physical",
		race = "terran",
		reach = 0,
		weight = "Medium",
	},
	staff = {
		name = "Tide staff",
		group = "magic",
		race = "undra",
		reach = 0.15,
		weight = "Medium",
	},
	lute = {
		name = "Lute",
		group = "magic",
		race = "melodin",
		reach = -0.05,
		weight = "Medium",
	},
	rapier = {
		name = "Rapier",
		group = "physical",
		race = "zephyrin",
		reach = 0,
		weight = "Light",
	},
	claws = {
		name = "Claws",
		group = "physical",
		race = "felyn",
		reach = 0,
		weight = "Light",
	},
	daggers = {
		name = "Twin daggers",
		group = "physical",
		race = "umbral",
		reach = 0,
		weight = "Very light",
	},
}

return WeaponTypes
