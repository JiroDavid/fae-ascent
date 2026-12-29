--!strict
-- what each kind of enemy leaves behind and how much race rank xp it is worth. Everything is rolled on its own
-- kinds are the keys of Mobs; the two bosses wait here until they are in it
export type Drop = { item: string, chance: number, count: number }
export type Loot = { rankXp: number, boss: boolean?, drops: { Drop } }

local function drop(item: string, chance: number, count: number?): Drop
	return { item = item, chance = chance, count = count or 1 }
end

local Loot: { [string]: Loot } = {
	slime = { rankXp = 1, drops = { drop("slime_gel", 1) } },
	boar = { rankXp = 2, drops = { drop("boar_tusk", 0.7) } },
	spitter = { rankXp = 2, drops = { drop("briar_seed", 0.8), drop("fae_dust", 0.1) } },
	wolf = { rankXp = 2, drops = { drop("wolf_pelt", 0.7) } },
	oni = { rankXp = 4, drops = { drop("oni_horn", 0.6), drop("iron_bar", 0.35), drop("fae_dust", 0.2) } },
	bandit = { rankXp = 3, drops = { drop("iron_bar", 0.4) } },
	wendigo = { rankXp = 6, drops = { drop("wendigo_antler", 0.7), drop("fae_dust", 0.5) } },
	bramble_witch = { rankXp = 40, boss = true, drops = { drop("bramble_thorn", 1), drop("fae_dust", 1, 2) } },
	thorn_golem = { rankXp = 80, boss = true, drops = { drop("golem_heart", 1), drop("fae_dust", 1, 4) } },
}

return Loot
