--!strict
-- the creatures drawn after docs/combat/CREATURE_HOWTO.md: the uploaded model and its maps (0: not uploaded yet). The
-- meshes live as templates in ReplicatedStorage.Meshes.Mobs, made by tools/creature_studio.luau and saved in the place
export type Maps = {
	color: number,
	normal: number,
	roughness: number,
	metalness: number,
	-- the grey mask of art/mobs/glow.py. Its colour map is then the one that glow.py made
	glow: number?,
	strength: number?,
}

export type Creature = {
	name: string,
	-- the line under its name when it wakes and when it falls
	epithet: string?,
	-- height of the root over the floor
	stand: number,
	model: number,
	maps: Maps,
	-- parts that wear a second set of maps, by their names in the rig
	second: { parts: { string }, maps: Maps }?,
}

local Creatures: { [string]: Creature } = {
	vaelith = {
		name = "Vaelith",
		epithet = "the Fallen Warden",
		stand = 4.1,
		model = 114740174830361,
		maps = {
			color = 105572892742127,
			normal = 106564172432288,
			roughness = 74119221533101,
			metalness = 135655247462519,
			glow = 72158804518778,
		},
	},
	antler_king = {
		name = "Antler King",
		epithet = "the Broken Crown",
		stand = 7.0,
		model = 124170872663230,
		maps = {
			color = 116322281087013,
			normal = 128969211730988,
			roughness = 133397932957823,
			metalness = 127856285869078,
		},
	},
	dust_heir = {
		name = "Dust Heir",
		epithet = "the Last of His Line",
		stand = 5.45,
		model = 98310333182524,
		maps = {
			color = 128252528068829,
			normal = 78452592363036,
			roughness = 138970433667889,
			metalness = 119393917386883,
			glow = 101252529623279,
		},
	},
	drowned_toll = {
		name = "Drowned Toll",
		epithet = "the Unanswered Bell",
		stand = 6.0,
		model = 138200682576100,
		maps = {
			color = 118473647863313,
			normal = 90826635233807,
			roughness = 96592932409539,
			metalness = 86471742669070,
			glow = 90574785050122,
		},
	},
	hesta = {
		name = "Hesta Koll",
		epithet = "the Last Bellows",
		stand = 3.0666,
		model = 129094688345441,
		maps = {
			color = 125552485525231,
			normal = 83626424541314,
			roughness = 83246544280901,
			metalness = 139665889737788,
			glow = 138959128746317,
		},
	},
	red_cradle = {
		name = "Red Cradle",
		epithet = "What the Roots Kept",
		stand = 5.5,
		model = 81046016926494,
		maps = {
			color = 80553114778663,
			normal = 114567296516040,
			roughness = 123875738911475,
			metalness = 72700903786932,
			glow = 105936415660549,
		},
	},
	bristle_boar = {
		name = "Bristle Boar",
		stand = 2.508,
		model = 138809387389549,
		maps = {
			color = 78013932795165,
			normal = 100692167501198,
			roughness = 130477305648628,
			metalness = 138735397427975,
		},
	},
	slagback = {
		name = "Slagback",
		epithet = "the Waking Heap",
		stand = 3.2,
		model = 135430714337238,
		maps = {
			color = 116998044017347,
			normal = 109416722582439,
			roughness = 86544213047408,
			metalness = 125679118412049,
			glow = 109961338049033,
		},
	},
	swallowed_bandit = {
		name = "Swallowed Bandit",
		stand = 3.0,
		model = 73688861833487,
		maps = {
			color = 138028625317429,
			normal = 90941969383599,
			roughness = 127094401715819,
			metalness = 88225562750279,
			glow = 130997073307236,
		},
	},
	silk_matron = {
		name = "Silk Matron",
		epithet = "Mother of the Bound Orchard",
		stand = 5.0,
		model = 123923061011568,
		maps = {
			color = 136765288797375,
			normal = 94939509450772,
			roughness = 93403461541736,
			metalness = 83410843555780,
		},
		second = {
			parts = {
				"Body1",
				"Body2",
				"Body3",
				"Body4",
				"Sac",
				"Orchard",
				"Anchor1",
				"Anchor2",
				"Anchor3",
				"MidUpperL",
				"MidShinL",
				"MidFootL",
				"HindUpperL",
				"HindShinL",
				"HindFootL",
				"MidUpperR",
				"MidShinR",
				"MidFootR",
				"HindUpperR",
				"HindShinR",
				"HindFootR",
			},
			maps = {
				color = 135089406521846,
				normal = 126414875045859,
				roughness = 110081901472796,
				metalness = 93272199838204,
				glow = 110999044724479,
			},
		},
	},
	road_cutter = {
		name = "Road Cutter",
		stand = 3.0,
		model = 92186455485088,
		maps = {
			color = 72564526298280,
			normal = 128862240045762,
			roughness = 83118347001465,
			metalness = 120060406452274,
		},
	},
	road_bowman = {
		name = "Road Bowman",
		stand = 3.0,
		model = 92186455485088,
		maps = {
			color = 72564526298280,
			normal = 128862240045762,
			roughness = 83118347001465,
			metalness = 120060406452274,
		},
	},
	band_captain = {
		name = "Band Captain",
		stand = 3.36,
		model = 92186455485088,
		maps = {
			color = 72564526298280,
			normal = 128862240045762,
			roughness = 83118347001465,
			metalness = 120060406452274,
		},
	},
	needle_drone = {
		name = "Needle Drone",
		stand = 3.15,
		model = 95264040269345,
		maps = {
			color = 98777357499347,
			normal = 91264169674320,
			roughness = 112556532771759,
			metalness = 85660823555723,
		},
	},
	silk_grub = {
		name = "Silk Grub",
		stand = 1.12,
		model = 95264040269345,
		maps = {
			color = 98777357499347,
			normal = 91264169674320,
			roughness = 112556532771759,
			metalness = 85660823555723,
		},
	},
	redroot_boar = {
		name = "Redroot Boar",
		stand = 2.508,
		model = 128250234179463,
		maps = {
			color = 78013932795165,
			normal = 100692167501198,
			roughness = 130477305648628,
			metalness = 138735397427975,
		},
	},
	assayer = {
		name = "The Assayer",
		epithet = "the Last Honest Weight",
		stand = 7.5,
		model = 80955289079907,
		maps = {
			color = 98867898687149,
			normal = 104422748011734,
			roughness = 136348120366136,
			metalness = 132302840195026,
		},
		second = {
			parts = { "Plinth", "Beam", "PanR", "PanL" },
			maps = {
				color = 107960380361810,
				normal = 128787402293219,
				roughness = 102101732632549,
				metalness = 85560770758189,
			},
		},
	},
	assayer_witness = {
		name = "Witness",
		stand = 3.5,
		model = 132405284829234,
		maps = {
			color = 72574150618215,
			normal = 115961799742429,
			roughness = 101299697317571,
			metalness = 125652743084092,
			glow = 97815728377603,
		},
	},
	assayer_witness_cracked = {
		name = "Cracked Witness",
		stand = 3.5,
		model = 111715617010671,
		maps = {
			color = 80839659112198,
			normal = 72316294440504,
			roughness = 74768987207163,
			metalness = 83814137881219,
			glow = 77279541260051,
		},
	},
	aurel = {
		name = "Aurel",
		epithet = "the Tide Steward",
		stand = 5.06,
		model = 109284598306371,
		maps = {
			color = 76055090037501,
			normal = 138281895378049,
			roughness = 133044546792822,
			metalness = 99981122125165,
			glow = 121354802998167,
		},
	},
}

return Creatures
