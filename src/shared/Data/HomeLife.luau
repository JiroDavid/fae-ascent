--!strict
-- what the ordinary enemies do at home while nobody is near: a list of slots for each home (Data/Arenas), every slot a
-- place, a way in and something to do there, for one enemy at a time. Places are studs from the middle of the home, x
-- east and z south, as in art/arenas/homes.py. How it runs: Rules/Den. The clips: home_<act>, and up_<act> or up for the
-- moment it notices somebody
export type Slot = {
	act: string,
	x: number,
	z: number,
	-- where it looks, in degrees: 0 east, 90 south
	face: number,
	-- the corners on the way from the resting places, the last one in front of the slot
	way: { { number } },
	-- how long it stays, least and most
	secs: { number },
	-- times its sight while it is busy
	sight: number,
	-- seconds from the moment it notices somebody until it hunts
	up: number,
	-- how high it is over the ground there: on straw, in the jelly
	rise: number?,
	-- it jumps the last piece of the way
	leap: boolean?,
	-- it leans on something or sits on it: closer to what is solid than it would walk
	touch: boolean?,
	-- only by night
	night: boolean?,
	-- its clip keeps the beat of the world: how long it is, and how far into it this one is behind the clock
	beat: { number }?,
}
export type Home = {
	-- one enemy for every place to rest in the open between two things to do
	rest: { { number } },
	slots: { Slot },
}

local HomeLife = {}

HomeLife.homes = {
	slime = {
		rest = { { 1, 13 }, { -5, 12 }, { 6, 15 }, { -1, 17 } },
		slots = {
			{
				act = "bathe",
				x = -1.3,
				z = 1.35,
				face = 70,
				way = { { -1.6, 8.4 } },
				secs = { 25, 45 },
				sight = 0.9,
				up = 0,
				rise = 0.8,
				leap = true,
			},
			{
				act = "play",
				x = 5.6,
				z = 9,
				face = 30,
				way = {},
				secs = { 24, 40 },
				sight = 0.8,
				up = 0.55,
				beat = { 2.4, 0 },
			},
			{
				act = "play",
				x = 9.4,
				z = 11.2,
				face = 210,
				way = { { 9.4, 13.5 } },
				secs = { 24, 40 },
				sight = 0.8,
				up = 0.55,
				beat = { 2.4, 1.2 },
			},
			{ act = "doze", x = -7.4, z = 8.4, face = 60, way = {}, secs = { 30, 50 }, sight = 0.55, up = 0.7 },
		},
	},
	boar = {
		rest = { { -1, 15 }, { -7, 14 }, { 7, 17 } },
		slots = {
			{
				act = "roll",
				x = -1.9,
				z = -0.4,
				face = 80,
				way = { { -1, 13 } },
				secs = { 22, 36 },
				sight = 0.5,
				up = 0.9,
			},
			{
				act = "rub",
				touch = true,
				x = -8.3,
				z = -2.3,
				face = 90,
				way = { { -1, 14 }, { -6.8, 8 } },
				secs = { 20, 34 },
				sight = 0.7,
				up = 0.5,
			},
			{ act = "dig", x = 10, z = 9, face = 216, way = { { 8, 14.5 } }, secs = { 24, 40 }, sight = 0.6, up = 0.5 },
			{ act = "dig", x = -7, z = 6, face = 226, way = {}, secs = { 24, 40 }, sight = 0.6, up = 0.5 },
		},
	},
	wolf = {
		rest = { { 0, 15 }, { -5, 15.5 }, { 5, 17 } },
		slots = {
			{
				act = "sleep",
				x = 0,
				z = 2.5,
				face = 180,
				way = { { 0, 9 } },
				secs = { 50, 90 },
				sight = 0.25,
				up = 1.1,
				rise = 0.2,
			},
			{ act = "sleep", x = -6, z = 11, face = 20, way = {}, secs = { 40, 70 }, sight = 0.25, up = 1.1 },
			{ act = "gnaw", x = 3.7, z = 11.9, face = 225, way = {}, secs = { 30, 50 }, sight = 0.6, up = 0.7 },
			{
				act = "howl",
				x = 9,
				z = 16,
				face = 50,
				way = {},
				secs = { 28, 42 },
				sight = 0.8,
				up = 0.5,
				night = true,
			},
			{
				act = "howl",
				x = -10,
				z = 14,
				face = 130,
				way = {},
				secs = { 28, 42 },
				sight = 0.8,
				up = 0.5,
				night = true,
			},
		},
	},
	spitter = {
		rest = { { 14, -4 }, { 14.5, 0.5 }, { 13, -9 } },
		slots = {
			{
				act = "plant",
				x = 2.4,
				z = 12.8,
				face = 70,
				way = { { 13.5, 3 }, { 12, 11 } },
				secs = { 50, 90 },
				sight = 0.4,
				up = 0.8,
			},
			{ act = "plant", x = 10.6, z = -10.8, face = -20, way = {}, secs = { 50, 90 }, sight = 0.4, up = 0.8 },
			{
				act = "plant",
				x = 4.4,
				z = -14.6,
				face = -60,
				way = { { 12.5, -13.5 } },
				secs = { 50, 90 },
				sight = 0.4,
				up = 0.8,
			},
			{ act = "drink", x = 10.4, z = 0.8, face = 180, way = {}, secs = { 24, 40 }, sight = 0.6, up = 0.5 },
		},
	},
	wendigo = {
		rest = { { 13, -0.6 }, { 13, 5.2 } },
		slots = {
			{ act = "stare", x = 6, z = -1, face = 180, way = {}, secs = { 45, 80 }, sight = 0.6, up = 0.7 },
			{
				act = "hang",
				x = -1.1,
				z = 4.5,
				face = 90,
				way = { { 7.4, 1.4 }, { 4, 4 } },
				secs = { 30, 55 },
				sight = 0.6,
				up = 0.6,
			},
		},
	},
	oni = {
		rest = { { -16, 6.5 }, { -17.5, 0.5 }, { -17.5, -6 } },
		slots = {
			{
				act = "sit",
				x = -7.6,
				z = -2.6,
				face = 75,
				touch = true,
				way = { { -13, 3.4 }, { -9.8, 2.1 }, { -7.4, -1.1 } },
				secs = { 40, 70 },
				sight = 0.7,
				up = 0.8,
			},
			{
				act = "drum",
				x = -1.7,
				z = -1.7,
				face = -70,
				way = { { -13, 3.4 }, { -9.8, 2.1 }, { -7.4, -1.1 } },
				secs = { 26, 40 },
				sight = 0.7,
				up = 0.5,
			},
			{
				act = "sharpen",
				x = -10.2,
				z = 3.6,
				face = -5,
				way = { { -13, 3.4 } },
				secs = { 26, 44 },
				sight = 0.7,
				up = 0.5,
			},
		},
	},
	-- the camp of the road band, a fire in the middle. Only the lab has one so far
	road_cutter = {
		rest = { { -9, 6 }, { 9, 6 } },
		slots = {
			{ act = "fire", x = -3.2, z = 0, face = 0, way = {}, secs = { 30, 50 }, sight = 0.6, up = 0.9333 },
			{ act = "talk", x = -7, z = 8, face = 0, way = {}, secs = { 30, 50 }, sight = 0.8, up = 0.9333 },
			{ act = "watch", x = -2, z = -12, face = 270, way = {}, secs = { 20, 35 }, sight = 1, up = 0.9333 },
			{ act = "watch", x = -13, z = -2, face = 180, way = {}, secs = { 20, 35 }, sight = 1, up = 0.9333 },
		},
	},
	road_bowman = {
		rest = { { 0, 12 } },
		slots = {
			{ act = "watch", x = 11, z = -7, face = 315, way = {}, secs = { 35, 60 }, sight = 1, up = 0.9333 },
			{ act = "fire", x = 0, z = 3.2, face = 270, way = {}, secs = { 30, 50 }, sight = 0.6, up = 0.9333 },
		},
	},
	band_captain = {
		rest = { { 9, -1 } },
		slots = {
			{ act = "fire", x = 3.2, z = 0, face = 180, way = {}, secs = { 30, 50 }, sight = 0.6, up = 0.9333 },
			{ act = "talk", x = -2.5, z = 8, face = 180, way = {}, secs = { 30, 50 }, sight = 0.8, up = 0.9333 },
			{ act = "watch", x = 4, z = -13, face = 270, way = {}, secs = { 20, 35 }, sight = 1, up = 0.9333 },
		},
	},
} :: { [string]: Home }
-- takes the place of the old boar, on the same clips
HomeLife.homes.bristle_boar = HomeLife.homes.boar
HomeLife.homes.mire_slime = HomeLife.homes.slime
HomeLife.homes.cloister_oni = HomeLife.homes.oni
HomeLife.homes.ridge_wolf = HomeLife.homes.wolf
HomeLife.homes.briar_lurker = HomeLife.homes.spitter
-- no blade to take down: the cord hangs at the old one's reach
HomeLife.homes.wendigo_new = { rest = HomeLife.homes.wendigo.rest, slots = { HomeLife.homes.wendigo.slots[1] } }

-- in these it lies on the ground or has its nose in it, so the body leans with the slope
HomeLife.slope = {
	sleep = true,
	gnaw = true,
	roll = true,
	rub = true,
	dig = true,
	howl = true,
	doze = true,
	play = true,
} :: { [string]: boolean }

return HomeLife
