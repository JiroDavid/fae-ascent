--!strict
-- what each kind of enemy leaves behind and how much race rank xp it is worth. Everything is rolled on its own
-- kinds are the keys of Mobs; the two bosses wait here until they are in it
export type Drop = { item: string, chance: number, count: number }
-- shares: no relic of the Tally and no material of its own (the road band leaves what the bandit leaves)
export type Loot = { rankXp: number, boss: boolean?, shares: boolean?, drops: { Drop } }

local function drop(item: string, chance: number, count: number?): Drop
	return { item = item, chance = chance, count = count or 1 }
end

local Loot: { [string]: Loot } = {
	slime = { rankXp = 1, drops = { drop("slime_gel", 1) } },
	boar = { rankXp = 2, drops = { drop("boar_tusk", 0.7) } },
	bristle_boar = { rankXp = 2, shares = true, drops = { drop("boar_tusk", 0.7) } },
	redroot_boar = { rankXp = 4, shares = true, drops = { drop("boar_tusk", 0.9), drop("fae_dust", 0.15) } },
	spitter = { rankXp = 2, drops = { drop("briar_seed", 0.8), drop("fae_dust", 0.1) } },
	wolf = { rankXp = 2, drops = { drop("wolf_pelt", 0.7) } },
	oni = { rankXp = 4, drops = { drop("oni_horn", 0.6), drop("iron_bar", 0.35), drop("fae_dust", 0.2) } },
	bandit = { rankXp = 3, drops = { drop("iron_bar", 0.4) } },
	road_cutter = { rankXp = 3, shares = true, drops = { drop("iron_bar", 0.4) } },
	road_bowman = { rankXp = 3, shares = true, drops = { drop("iron_bar", 0.3) } },
	band_captain = { rankXp = 10, shares = true, drops = { drop("iron_bar", 1), drop("fae_dust", 0.25) } },
	swallowed_bandit = { rankXp = 4, shares = true, drops = { drop("iron_bar", 0.5), drop("fae_dust", 0.15) } },
	needle_drone = { rankXp = 3, shares = true, drops = { drop("fae_dust", 0.15) } },
	silk_grub = { rankXp = 1, shares = true, drops = { drop("fae_dust", 0.05) } },
	wendigo = { rankXp = 6, drops = { drop("wendigo_antler", 0.7), drop("fae_dust", 0.5) } },
	bramble_witch = { rankXp = 40, boss = true, drops = { drop("bramble_thorn", 1), drop("fae_dust", 1, 2) } },
	thorn_golem = { rankXp = 80, boss = true, drops = { drop("golem_heart", 1), drop("fae_dust", 1, 4) } },
	vaelith = { rankXp = 120, boss = true, drops = { drop("fae_dust", 1, 8), drop("bramble_thorn", 1, 3) } },
}

return Loot
