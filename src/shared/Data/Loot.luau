--!strict
local Gear = require("./Gear")
-- what each kind of enemy leaves behind and how much race rank xp it is worth. Everything is rolled on its own
-- kinds are the keys of Mobs; the two bosses wait here until they are in it
-- pity: the trophy of a set (Data/Gear), rolled by Rules/Gear with rising odds, chance is its first
export type Drop = { item: string, chance: number, count: number, pity: string? }
-- shares: no relic of the Tally and no material of its own (the road band leaves what the bandit leaves)
export type Loot = { rankXp: number, boss: boolean?, shares: boolean?, drops: { Drop } }

local function drop(item: string, chance: number, count: number?): Drop
	return { item = item, chance = chance, count = count or 1 }
end

local Loot: { [string]: Loot } = {
	slime = { rankXp = 1, drops = { drop("slime_gel", 1) } },
	mire_slime = { rankXp = 1, shares = true, drops = { drop("slime_gel", 1) } },
	mire_slime_big = { rankXp = 1, shares = true, drops = { drop("slime_gel", 1) } },
	boar = { rankXp = 2, drops = { drop("boar_tusk", 0.7) } },
	bristle_boar = { rankXp = 2, shares = true, drops = { drop("boar_tusk", 0.7) } },
	redroot_boar = { rankXp = 4, shares = true, drops = { drop("boar_tusk", 0.9), drop("fae_dust", 0.15) } },
	spitter = { rankXp = 2, drops = { drop("briar_seed", 0.8), drop("fae_dust", 0.1) } },
	wolf = { rankXp = 2, drops = { drop("wolf_pelt", 0.7) } },
	ridge_wolf = { rankXp = 2, shares = true, drops = { drop("wolf_pelt", 0.7) } },
	briar_lurker = { rankXp = 2, shares = true, drops = { drop("briar_seed", 0.8), drop("fae_dust", 0.1) } },
	cloister_oni = {
		rankXp = 4,
		shares = true,
		drops = { drop("oni_horn", 0.6), drop("iron_bar", 0.35), drop("fae_dust", 0.2) },
	},
	oni = { rankXp = 4, drops = { drop("oni_horn", 0.6), drop("iron_bar", 0.35), drop("fae_dust", 0.2) } },
	bandit = { rankXp = 3, drops = { drop("iron_bar", 0.4) } },
	road_cutter = { rankXp = 3, shares = true, drops = { drop("iron_bar", 0.4) } },
	road_bowman = { rankXp = 3, shares = true, drops = { drop("iron_bar", 0.3) } },
	band_captain = { rankXp = 10, shares = true, drops = { drop("iron_bar", 1), drop("fae_dust", 0.25) } },
	swallowed_bandit = { rankXp = 4, shares = true, drops = { drop("iron_bar", 0.5), drop("fae_dust", 0.15) } },
	needle_drone = { rankXp = 3, shares = true, drops = { drop("fae_dust", 0.15) } },
	silk_grub = { rankXp = 1, shares = true, drops = { drop("fae_dust", 0.05) } },
	redroot_growth = { rankXp = 1, shares = true, drops = { drop("fae_dust", 0.05) } },
	wendigo_new = { rankXp = 6, shares = true, drops = { drop("wendigo_antler", 0.7), drop("fae_dust", 0.5) } },
	slag_oni = {
		rankXp = 5,
		shares = true,
		drops = { drop("oni_horn", 0.6), drop("iron_bar", 0.35), drop("fae_dust", 0.25) },
	},
	ore_thief = { rankXp = 4, shares = true, drops = { drop("iron_bar", 0.4), drop("fae_dust", 0.1) } },
	moon_wolf = { rankXp = 3, shares = true, drops = { drop("wolf_pelt", 0.7), drop("fae_dust", 0.1) } },
	pale_wendigo = { rankXp = 7, shares = true, drops = { drop("wendigo_antler", 0.7), drop("fae_dust", 0.5) } },
	wendigo = { rankXp = 6, drops = { drop("wendigo_antler", 0.7), drop("fae_dust", 0.5) } },
	bramble_witch = { rankXp = 40, boss = true, drops = { drop("bramble_thorn", 1), drop("fae_dust", 1, 2) } },
	bramble_witch_new = {
		rankXp = 40,
		boss = true,
		shares = true,
		drops = { drop("bramble_thorn", 1), drop("fae_dust", 1, 2) },
	},
	thorn_golem = { rankXp = 80, boss = true, drops = { drop("golem_heart", 1), drop("fae_dust", 1, 4) } },
	thorn_golem_new = {
		rankXp = 80,
		boss = true,
		shares = true,
		drops = { drop("golem_heart", 1), drop("fae_dust", 1, 4) },
	},
	antler_king = { rankXp = 90, boss = true, drops = { drop("crown_tine", 1, 2), drop("fae_dust", 1, 5) } },
	hesta = { rankXp = 60, boss = true, drops = { drop("bellows_ember", 1, 2), drop("fae_dust", 1, 3) } },
	dust_heir = { rankXp = 200, boss = true, drops = { drop("heir_glass", 1, 2), drop("fae_dust", 1, 12) } },
	silk_matron = { rankXp = 180, boss = true, drops = { drop("matron_silk", 1, 2), drop("fae_dust", 1, 10) } },
	drowned_toll = { rankXp = 80, boss = true, drops = { drop("toll_bronze", 1, 2), drop("fae_dust", 1, 5) } },
	red_cradle = { rankXp = 110, boss = true, drops = { drop("cradle_cord", 1, 2), drop("fae_dust", 1, 7) } },
	aurel = { rankXp = 140, boss = true, drops = { drop("aurel_gilt", 1, 2), drop("fae_dust", 1, 9) } },
	vaelith = { rankXp = 120, boss = true, drops = { drop("warden_bark", 1, 2), drop("fae_dust", 1, 8) } },
	assayer = { rankXp = 100, boss = true, drops = { drop("assayer_essence", 1, 2), drop("fae_dust", 1, 5) } },
	assayer_witness = { rankXp = 4, shares = true, drops = { drop("fae_dust", 0.1) } },
	assayer_witness_cracked = { rankXp = 4, shares = true, drops = { drop("fae_dust", 0.1) } },
	slagback = { rankXp = 90, boss = true, shares = true, drops = { drop("iron_bar", 1, 4), drop("fae_dust", 1, 3) } },
}

for _, set in Gear.sets do
	local row = Loot[set.boss]
	if set.live and row and row.drops[1].item == set.material then
		table.insert(row.drops, { item = Gear.trophy(set), chance = Gear.CHANCE, count = 1, pity = set.id })
	end
end

return Loot
