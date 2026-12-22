local Progression = require("../src/shared/Rules/Progression")

return {
	["new account: one character, two slots, ten spins"] = function()
		local a = Progression.newAccount()
		assert(#a.slots == 1 and a.active == 1 and a.slotLimit == 2 and a.spins == 10 and a.gems == 0)
	end,
	["three slimes reach level 2"] = function()
		local p = Progression.newProfile()
		assert(Progression.addXp(p, 60) == 1 and p.level == 2 and p.xp == 0)
	end,
	["big xp crosses several levels"] = function()
		local p = Progression.newProfile()
		assert(Progression.addXp(p, 60 + 169) == 2 and p.level == 3)
	end,
	["level never passes 150"] = function()
		local p = Progression.newProfile()
		p.level = 150
		assert(Progression.addXp(p, 1e9) == 0 and p.level == 150)
	end,
	["negative and broken xp ignored"] = function()
		local p = Progression.newProfile()
		assert(Progression.addXp(p, -5) == 0 and Progression.addXp(p, 0 / 0) == 0 and p.xp == 0)
	end,
	["an old save gains its race's tree and keeps its progress"] = function()
		local p = Progression.newProfile()
		p.version, p.skills, p.race, p.level, p.coins = 1, nil, "cindren", 12, 80
		Progression.migrate(p)
		assert(p.version == 6 and p.level == 12 and p.coins == 80)
		assert(p.skills.unlocked.cindren_emberblood and p.skills.rank == 1)
	end,
	["a save from before weapons and skills existed still loads"] = function()
		local p = Progression.newProfile() :: any
		p.version, p.weapons, p.skills, p.race, p.coins = 1, nil, nil, "cindren", 40
		Progression.migrate(p)
		assert(p.version == 6 and p.coins == 40 and next(p.weapons) == nil)
		assert(p.skills.unlocked.cindren_emberblood)
	end,
	["weapons that were taken out leave the bag and the hand"] = function()
		local p = Progression.newProfile()
		Progression.setRace(p, "cindren")
		p.version, p.skills.rankXp = 4, nil
		p.weapon = { id = "iron_greatsword", upgrade = 2 }
		p.weapons = { training_greatsword = 0, iron_daggers = 0, training_hammer = 1 }
		Progression.migrate(p)
		assert(p.weapon.id == "training_greatsword" and p.skills.rankXp == 0)
		assert(p.weapons.training_hammer == 1 and not p.weapons.iron_daggers and not p.weapons.training_greatsword)
	end,
	["migrating twice does not wipe skills"] = function()
		local p = Progression.newProfile()
		Progression.setRace(p, "cindren")
		p.skills.unlocked.cindren_ember_cleave = true
		Progression.migrate(p)
		assert(p.skills.unlocked.cindren_ember_cleave)
	end,
	["a save from before the race skill sets keeps its rank and gets its points back"] = function()
		local p = Progression.newProfile()
		Progression.setRace(p, "cindren")
		p.version, p.skills.rank, p.skills.rankXp = 5, 4, 30
		p.skills.unlocked.cindren_hearthguard = true
		p.skills.equipped.Q = "cindren_hearthguard"
		Progression.migrate(p)
		assert(p.version == 6 and p.skills.rank == 4 and p.skills.rankXp == 30)
		assert(not p.skills.unlocked.cindren_hearthguard and p.skills.equipped.Q == nil)
		assert(p.skills.unlocked.cindren_emberblood)
	end,
	["changing race starts a new tree"] = function()
		local p = Progression.newProfile()
		Progression.setRace(p, "cindren")
		Progression.setRace(p, "undra")
		assert(p.race == "undra" and not p.skills.unlocked.cindren_emberblood)
	end,
	["stats grow with level"] = function()
		local s = Progression.stats(3)
		assert(s.maxHealth == 120 and s.power == 14)
	end,
	["a new account starts on High graphics"] = function()
		local a = Progression.newAccount()
		assert(a.version == 2 and a.settings.graphics == "High")
	end,
	["an account from before settings gets High and keeps everything else"] = function()
		local a = Progression.newAccount() :: any
		a.version, a.settings, a.gems, a.spins, a.active = 1, nil, 37, 4, 2
		a.codes.LAUNCH = true
		a.slots[2] = Progression.newProfile()
		a.slots[1].coins = 90
		Progression.migrateAccount(a)
		assert(a.version == 2 and a.settings.graphics == "High")
		assert(a.gems == 37 and a.spins == 4 and a.active == 2 and a.codes.LAUNCH and #a.slots == 2)
		assert(a.slots[1].coins == 90)
	end,
	["a saved graphics level survives migration, a broken one becomes High"] = function()
		local a = Progression.newAccount() :: any
		a.settings.graphics = "Low"
		Progression.migrateAccount(a)
		assert(a.settings.graphics == "Low")
		a.settings.graphics = "Potato"
		Progression.migrateAccount(a)
		assert(a.settings.graphics == "High")
		a.settings = "junk"
		Progression.migrateAccount(a)
		assert(a.settings.graphics == "High")
	end,
}
