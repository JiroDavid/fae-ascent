--!strict
-- the two boss places of the main map and the homes of the ordinary enemies: what is uploaded for them, which way their boss lies when he sleeps, and what
-- grew there before. Shapes and places are generated: server/Map/ArenaData (art/arenas). server/Map/ArenaBuild builds
export type Kit = {
	-- the uploaded <name>.fbx
	model: number,
	-- the uploaded <name>.png. 0 keeps the picture that came with the model
	map: number,
}
export type Arena = {
	-- MapLayout.areas
	area: string,
	-- which way the boss looks while he sleeps: towards whoever comes in (yaw as in Rules/Enemy)
	yaw: number,
	kits: { [string]: Kit },
	-- models of workspace.ElderVibe that would stand in the fight: folder, name, x, z. Out of the world while the
	-- arenas are on, nothing in the place is changed
	hidden: { { any } },
}

-- the place an ordinary enemy lives in, at the edge of its field. One kit, at the point ArenaData.middles has for it
export type Home = {
	kits: { [string]: Kit },
	-- the light it has, red green blue; none for the warm one
	glow: { number }?,
	hidden: { { any } },
}

local Arenas = {}

Arenas.list = {
	thorn_golem = {
		area = "court",
		-- north, where the gate is that he came out of
		yaw = 0,
		kits = {
			CourtGate = { model = 83865040989490, map = 136735198982033 },
			CourtWalls = { model = 140300970928890, map = 135660482467106 },
			CourtFloor = { model = 86088576933604, map = 116179748018901 },
			CourtGrowth = { model = 97437679112439, map = 79201770001292 },
		},
		hidden = {
			-- these two hung over the hole in the gate
			{ "Trees", "ETreeB", -5852.46, 891.93 },
			{ "Trees", "ETreeD", -5855.09, 915.12 },
			{ "Flora", "EMossRockB", -5775.72, 982.16 },
			{ "Flora", "EFern", -5834.19, 961.23 },
			{ "Flora", "EFern", -5782.58, 1002.43 },
			{ "Flora", "EFern", -5794.8, 959.17 },
			{ "Flora", "EFern", -5793, 1024.58 },
			{ "Flora", "EGrass", -5871.15, 977.47 },
			{ "Flora", "EGrass", -5849.84, 1035.75 },
			{ "Flora", "EGrass", -5803.72, 1001.65 },
			{ "Flora", "EGlowFlower", -5826.46, 940.93 },
			{ "Flora", "EGlowFlower", -5766.24, 1009.95 },
			{ "Flora", "EBushE", -5873.97, 995.82 },
			{ "Flora", "EBushE", -5839.92, 1044.99 },
			{ "Flora", "EBushE", -5795.93, 1051.23 },
		},
	},
	bramble_witch = {
		area = "hollow",
		-- east, where the road comes in under the two briars
		yaw = math.rad(-82),
		kits = {
			HollowNorth = { model = 112774786415599, map = 118700608535574 },
			HollowSouth = { model = 118741319291724, map = 113815337162131 },
			HollowHedge = { model = 108670280555621, map = 112655588864233 },
			HollowCanopy = { model = 76381543661378, map = 82276825847344 },
			HollowThrone = { model = 128465139068105, map = 120482457439624 },
			HollowFloor = { model = 74446342604407, map = 80796616910557 },
		},
		hidden = {
			{ "Trees", "ETreeB", -6215.1, 435.5 },
			{ "Trees", "ETreeD", -6144.6, 335.6 },
			{ "Trees", "ETreeB", -6276.0, 375.9 },
			{ "Trees", "ETreeD", -6262.5, 344.1 },
			{ "Trees", "ETreeA", -6146.7, 387.9 },
			{ "Trees", "ETreeB", -6195.2, 433.9 },
			{ "Trees", "EFir", -6219.5, 314.2 },
			{ "Trees", "ETreeD", -6203.9, 422.5 },
			{ "Trees", "ETreeB", -6229.4, 361.6 },
			{ "Trees", "ETreeB", -6153.7, 346.3 },
			{ "Trees", "EFir", -6228.8, 301.9 },
			{ "Trees", "ETreeB", -6208.1, 343.6 },
			{ "Trees", "ETreeB", -6250.2, 319.9 },
			{ "Trees", "ETreeB", -6165.2, 399.9 },
			{ "Flora", "EFernB", -6232.41, 351.45 },
			{ "Flora", "EFern", -6249.88, 397.51 },
			{ "Flora", "EBushE", -6231.58, 370.76 },
			{ "Flora", "EStump", -6262.21, 360.8 },
		},
	},
} :: { [string]: Arena }

Arenas.homes = {
	-- a spring at the brink that jelly has filled, with every blade thrown in for luck
	slime = {
		kits = { HomeSlime = { model = 120440990970107, map = 102377924486232 } },
		glow = { 104, 226, 190 },
		hidden = {},
	},
	-- a wallow under an uprooted tree, trunks rubbed bare, shields it ran down
	boar = { kits = { HomeBoar = { model = 133377419565312, map = 111350873793515 } }, hidden = {} },
	-- a den under fallen waystones, blades carried home
	wolf = {
		kits = { HomeWolf = { model = 130697431218639, map = 112112339430584 } },
		glow = { 95, 224, 220 },
		hidden = {
			{ "Flora", "EBushE", -5973.8, -684.2 },
			{ "Flora", "EBushE", -5963.9, -680.2 },
		},
	},
	-- a sunken cart of helmets, each a flowerpot by now, among pitcher plants
	spitter = { kits = { HomeSpitter = { model = 110406943752302, map = 74612778166300 } }, hidden = {} },
	-- dead birches hung with blades, and somebody who waits
	wendigo = { kits = { HomeWendigo = { model = 137195265335850, map = 81434460667848 } }, hidden = {} },
	-- a camp behind stakes: drum, banner, a rack of clubs
	oni = {
		kits = { HomeOni = { model = 86027157003504, map = 79804566520426 } },
		hidden = { { "Flora", "EGrass", -6687.2, 138.8 } },
	},
} :: { [string]: Home }

return Arenas
