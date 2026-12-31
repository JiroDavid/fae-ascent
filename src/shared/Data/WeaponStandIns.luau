--!strict
-- what a new weapon type borrows until it has its own, see docs/combat/WEAPON_TYPES.md. Every borrowing is in one of
-- these three tables: take the row out when the real thing is drawn
return {
	-- the plain combo, the charged swing, the guard, the gait and the body swings are those of this weapon. The old names
	-- daggers, staff and lute are only donors now: no item and no weapon type has them
	moves = {
		katana = "blade",
		light_greatsword = "blade",
		umbrella = "staff",
		fan = "lute",
		dual_blades = "daggers",
		spear = "staff",
	} :: { [string]: string },
	-- the model in the hand. Umbrella, fan and spear have none that would do and are built of parts (Data/Looks)
	meshes = {
		katana = "blade",
		light_greatsword = "greatsword",
		dual_blades = "blade",
	} :: { [string]: string },
	-- these strike with their point or shaft and send nothing through the air
	noBolt = { spear = true } :: { [string]: boolean },
}
