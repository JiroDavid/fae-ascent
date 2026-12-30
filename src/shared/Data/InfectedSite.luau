--!strict
-- where the infected forest and Vaelith's court stand on Elderwood. Picked from the chart of the built place: flat,
-- dry, no house or street, behind Boar Woods on the far side of the village. Top view: art/out/review/redroot/main_map.png
-- A scene keeps the coordinates of its data (RedrootSample, WardenSample): yaw turns it, x and z move it
export type Scene = { x: number, z: number, yaw: number }
-- x, z and half are in forest coordinates. count: for one, two and three players
export type Field = { kind: string, x: number, z: number, half: number, count: { number } }

local Site = {}

Site.levels = "6-9"

-- the walk-in of the scene (its -z end) faces the path from the east
Site.forest = { x = -5610, z = 716, yaw = -2.265 } :: Scene
-- no old tree inside, sick ones for this much further out
Site.radius = 100
Site.fade = 60

-- its stair faces the forest. 40 studs and more lie between it and Thorn Court, so the two bosses never pull at once.
-- The drum of the court drops 14 below its floor, so the floor stands that far over the ground
Site.court = { x = -5876, z = 788, yaw = -1.307 } :: Scene
Site.courtGround = 54
Site.courtFloor = 68
-- the forest floor: the terrain is levelled to it
Site.floor = 47
-- old trees go inside this, and outer scenery of the court further out than courtOuter is left away
Site.courtClear = 96
Site.courtOuter = 96
-- in court coordinates, over the floor
Site.landing = { 0, 9.6, -82 }
Site.vaelith = { x = 0, z = 16, half = 48 }

-- the foot of the stair, in the world
Site.stairFoot = { -5703, 745 }

-- from the edge of Boar Woods to the walk-in, round the south of the village so no newcomer passes it
Site.path = {
	{ -4930, 900 },
	{ -5010, 965 },
	{ -5120, 995 },
	{ -5250, 985 },
	{ -5370, 940 },
	{ -5460, 870 },
	{ -5480, 800 },
	{ -5490, 740 },
}
-- the last studs of the path where single red roots come up, thicker towards the forest
Site.creep = 150

-- the tent of the scene: nothing that lives here sees this far
Site.rest = { x = -14, z = -11, r = 12 }

Site.fields = {
	-- the first grub, alone at the walk-in
	{ kind = "silk_grub", x = -8, z = -57, half = 1, count = { 1, 1, 1 } },
	{ kind = "silk_grub", x = 27, z = -44, half = 9, count = { 3, 4, 5 } },
	{ kind = "swallowed_bandit", x = 46, z = -6, half = 9, count = { 1, 2, 2 } },
	{ kind = "needle_drone", x = 12, z = 34, half = 8, count = { 1, 2, 3 } },
	{ kind = "redroot_boar", x = -49, z = 14, half = 9, count = { 2, 2, 3 } },
} :: { Field }

return Site
