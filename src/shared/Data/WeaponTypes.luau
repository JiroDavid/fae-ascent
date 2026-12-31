--!strict
-- the swings of a type are in Moves and Swings under its own name, so greatsword has greatsword1, greatsword2 and so on
-- reach is a fraction, 0.1 is 10% further
export type WeaponType = {
	name: string,
	-- "any" is for the shared weapons every race may hold
	group: "physical" | "magic" | "any",
	-- the race this is the signature weapon of, left out for shared weapons
	race: string?,
	reach: number,
	weight: string,
	-- held in the left hand
	lefty: boolean?,
	-- how much bigger than its model it is seen on a body, and the trail with it
	scale: number?,
	-- where it hangs while running, for what is worn at the hip in a scabbard: the place of the fist on it, the way the
	-- blade points and the way its edge looks, all as seen by the torso
	sheath: { at: { number }, points: { number }, edge: { number }, long: number }?,
}

local WeaponTypes: { [string]: WeaponType } = {
	blade = { name = "Blade", group = "physical", reach = 0, weight = "Medium" },
	greatsword = {
		name = "Greatsword",
		group = "physical",
		race = "cindren",
		reach = 0.15,
		weight = "Very heavy",
		scale = 1.3,
	},
	light_greatsword = {
		name = "Light greatsword",
		group = "physical",
		race = "cindren",
		reach = 0.05,
		weight = "Medium",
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
	umbrella = {
		name = "Umbrella",
		group = "magic",
		race = "undra",
		reach = 0.1,
		weight = "Medium",
	},
	fan = {
		name = "War fan",
		group = "magic",
		race = "melodin",
		reach = -0.05,
		weight = "Light",
		-- the clips that stand in were drawn for the lute, in the left hand. Off once Melodin's are redrawn
		lefty = true,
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
	katana = {
		name = "Katana",
		group = "physical",
		race = "umbral",
		reach = 0,
		weight = "Light",
		sheath = { at = { -1.15, -0.65, -0.55 }, points = { 0, -0.3, 0.95 }, edge = { 0, 1, 0 }, long = 4 },
	},
	dual_blades = { name = "Dual blades", group = "any", reach = 0, weight = "Light" },
	spear = { name = "Spear", group = "any", reach = 0.2, weight = "Medium" },
}

return WeaponTypes
