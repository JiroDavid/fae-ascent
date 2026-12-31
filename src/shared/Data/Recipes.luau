--!strict
-- what can be made and by whom. An upgrade raises the weapon in hand by one step, everything else makes an item
-- nothing is ever used up besides the cost: an upgrade cannot fail and never destroys the weapon
local Gear = require("./Gear")
local Items = require("./Items")

export type Recipe = {
	npc: string,
	cost: { [string]: number },
	coins: number,
	-- the row it is shown in, lowest first
	order: number,
	-- upgrades: the step the weapon must be on, and what each step adds
	upgradeFrom: number?,
	attackPerUpgrade: number,
	-- everything else: the item that comes out
	makes: string?,
}

local PER_UPGRADE = 2

local Recipes: { [string]: Recipe } = {}

type Step = { cost: { [string]: number }, coins: number }

local function ladder(prefix: string, npc: string, steps: { Step })
	for step, row in steps do
		Recipes[`{prefix}_{step}`] = {
			npc = npc,
			cost = row.cost,
			coins = row.coins,
			order = step,
			upgradeFrom = step - 1,
			attackPerUpgrade = PER_UPGRADE,
		}
	end
end

ladder("sword_upgrade", "blacksmith", {
	{ cost = { slime_gel = 3 }, coins = 10 },
	{ cost = { boar_tusk = 2, copper_ore = 1 }, coins = 30 },
	{ cost = { wolf_pelt = 3, iron_bar = 2 }, coins = 60 },
	{ cost = { oni_horn = 3, wendigo_antler = 1 }, coins = 120 },
	{ cost = { golem_heart = 1, fae_dust = 3 }, coins = 250 },
})
-- the same steps for the same coins, from what falls in Elderwood: a blade can grow without a crossing to Aster
ladder("bound_upgrade", "elf_weaver", {
	{ cost = { briar_seed = 3 }, coins = 10 },
	{ cost = { wolf_pelt = 1 }, coins = 30 },
	{ cost = { wolf_pelt = 2, oni_horn = 1 }, coins = 60 },
	{ cost = { oni_horn = 3, wendigo_antler = 1 }, coins = 120 },
	{ cost = { golem_heart = 1, fae_dust = 3 }, coins = 250 },
})

local function make(id: string, npc: string, order: number, coins: number, cost: { [string]: number })
	Recipes["make_" .. id] =
		{ npc = npc, cost = cost, coins = coins, order = order, attackPerUpgrade = PER_UPGRADE, makes = id }
end

for id, item in Items do
	-- iron can be paid for without leaving Aster. Fae is never near a fire: Nimwe binds it where the dust falls
	if item.kind == "weapon" and item.tier == "iron" and not item.set then
		make(id, "blacksmith", 10, 30, { iron_bar = 4, slime_gel = 5 })
	elseif item.kind == "weapon" and item.tier == "fae" and not item.set then
		make(id, "elf_weaver", 20, 150, { fae_dust = 4, wendigo_antler = 2, iron_bar = 4 })
	end
end

-- no race is handed these, so Dunmar cuts them for whoever asks
for _, id in { "training_dual_blades", "training_spear", "training_light_greatsword" } do
	make(id, "blacksmith", 9, 10, { slime_gel = 2 })
end

-- a boss's named weapon: its material, its trophy, and what every fine weapon wants
for _, set in Gear.sets do
	for weaponType in Gear.TYPES do
		local id = Gear.weapon(set, weaponType)
		if Items[id] then
			make(id, "blacksmith", 25, Gear.COST.coins, {
				[set.material] = Gear.COST.material,
				[Gear.trophy(set)] = 1,
				fae_dust = Gear.COST.fae_dust,
				iron_bar = Gear.COST.iron_bar,
			})
		end
	end
end

make("shadow_rogue", "elf_weaver", 30, 60, { wolf_pelt = 4, boar_tusk = 2, briar_seed = 3 })
make("astral_knight", "blacksmith", 31, 140, { oni_horn = 3, iron_bar = 5 })
make("celestial_coat", "elf_weaver", 32, 300, { bramble_thorn = 2, golem_heart = 1, fae_dust = 6 })

make("pier_stew", "cook", 40, 2, { carrot = 1, river_fish = 1 })
make("briar_tonic", "elf_weaver", 41, 4, { briar_seed = 3 })

return Recipes
