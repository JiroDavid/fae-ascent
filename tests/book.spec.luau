local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local Features = require("../src/shared/Features")
local Items = require("../src/shared/Data/Items")
local Imbue = require("../src/shared/Rules/Imbue")
local Loot = require("../src/shared/Data/Loot")
local Mobs = require("../src/shared/Data/Mobs")
local Relics = require("../src/shared/Data/Relics")
local Races = require("../src/shared/Data/Races")
local Book = require("../src/shared/Rules/Book")
local Progression = require("../src/shared/Rules/Progression")
local Relic = require("../src/shared/Rules/Relic")

local function hunter(race: string?)
	local p = Progression.newProfile()
	Progression.setRace(p, race or "cindren")
	return p
end

local function never(): number
	return 0.999999
end

local function flags(names: { string })
	local folder = roblox.Instance.new("Folder")
	for _, name in names do
		local flag = roblox.Instance.new("BoolValue")
		flag.Name, flag.Value = name, true
		flag.Parent = folder
	end
	return Features.read(folder :: any)
end

return {
	["the tally is on in the lab, off in the main game, and needs combat there"] = function()
		assert(flags({ "LabMode" }).Book)
		assert(not flags({}).Book and not flags({ "CombatMode" }).Book and not flags({ "BookMode" }).Book)
		assert(flags({ "CombatMode", "BookMode" }).Book)
	end,
	["every enemy has one relic of its own, with one trait nobody else has"] = function()
		local names, traits, count = {}, {}, 0
		for kind in Mobs do
			-- its own relic and material come with its place on the map
			if (Mobs[kind] :: any).fight then
				continue
			end
			if not Loot[kind] or Loot[kind].shares then
				continue
			end
			local own = Relics[kind]
			assert(own, `{kind} has no relic`)
			assert(own.name ~= "" and own.story ~= "" and not names[own.name], kind)
			assert(not traits[own.trait], `{own.trait} twice`)
			names[own.name], traits[own.trait] = true, true
			count += 1
		end
		assert(count == 9, count)
		for _, item in Items do
			assert(not names[item.name], `{item.name} can be had another way`)
		end
	end,
	["a fae relic carries an element and an iron one hits plain"] = function()
		for kind, own in Relics do
			local make = Imbue.make(own.side, own.glow ~= nil)
			assert((make == "element") == (own.side == "fae"), kind)
			assert((own.glow ~= nil) == (own.side == "fae"), kind)
		end
	end,
	["a trait grows with the rank and never past its cap"] = function()
		local CAP = {
			mend = 0.04,
			push = 4,
			slow = 0.3,
			bleed = 0.24,
			weaken = 0.1,
			quicken = 0.16,
			expose = 0.08,
			root = 0.8,
			bark = 0.16,
		}
		for kind, own in Relics do
			assert(#own.values == Relic.RANKS, kind)
			for rank = 2, Relic.RANKS do
				assert(own.values[rank] > own.values[rank - 1], `{kind} rank {rank}`)
			end
			assert(own.values[Relic.RANKS] <= CAP[own.trait], kind)
			assert(Relic.value(kind, 99) == own.values[Relic.RANKS], kind)
			assert(not string.find(Relic.words(kind, 1), "%s", 1, true), kind)
		end
		assert(Relic.words("boar", 2) == "Closing and charged blows push the enemy 2.5 studs further")
		assert(string.find(Relic.words("wolf", 1), "12%", 1, true))
	end,
	["a trait answers only to its own moment"] = function()
		local plain = { count = 1, ender = false, heavy = false, unhurt = false }
		for kind in Relics do
			assert(next(Relic.blow(kind, 5, plain)) == nil, kind)
		end
		assert(Relic.blow("wolf", 1, { count = 3, ender = false, heavy = false, unhurt = false }).bleed == 0.12)
		assert(Relic.blow("boar", 1, { count = 1, ender = false, heavy = true, unhurt = false }).push == 2)
		assert(Relic.blow("oni", 1, { count = 1, ender = false, heavy = true, unhurt = false }).weaken == 0.06)
		assert(Relic.blow("wendigo", 1, { count = 1, ender = true, heavy = true, unhurt = false }).expose == 0.04)
		assert(Relic.blow("spitter", 1, { count = 1, ender = false, heavy = false, unhurt = true }).slow == 0.15)
		assert(Relic.parried("bramble_witch", 1).root == 0.5 and Relic.parried("thorn_golem", 5).armor == 0.16)
		assert(Relic.killed("slime", 1).heal == 0.02 and Relic.killed("bandit", 1).speed == 0.08)
		assert(next(Relic.parried("wolf", 5)) == nil and next(Relic.killed("wolf", 5)) == nil)
	end,
	["blows are in a row only while they keep coming"] = function()
		local chain = { count = 0, last = -math.huge }
		assert(Relic.chain(chain, 10) == 1 and Relic.chain(chain, 11) == 2 and Relic.chain(chain, 13.5) == 3)
		assert(Relic.chain(chain, 13.6 + Relic.CHAIN) == 1)
	end,
	["the chance stands, then grows with bad luck, and the last try is certain"] = function()
		for kind, own in Relics do
			assert(Book.chance(own, 0) == own.chance, `{kind} starts wrong`)
			local last = 0
			for misses = 0, own.sure - 1 do
				local now = Book.chance(own, misses)
				assert(now >= last and now <= 1, `{kind} at {misses}`)
				last = now
			end
			assert(Book.chance(own, own.sure - 1) == 1, `{kind} is never certain`)
		end
		local boar = Relics.boar
		assert(Book.chance(boar, 0) == 0.04 and Book.chance(boar, boar.after) == 0.04)
		assert(math.abs(Book.chance(boar, boar.after + 1) - 0.06) < 1e-9)
		-- a boss: 20% and 20% more for every miss
		for misses = 0, 4 do
			assert(math.abs(Book.chance(Relics.thorn_golem, misses) - 0.2 * (misses + 1)) < 1e-9)
		end
	end,
	["an unlucky streak ends at the stated try, and the count starts again"] = function()
		local p = hunter()
		for i = 1, Relics.wolf.sure - 1 do
			assert(Book.kill(p, "wolf", {}, never) == nil, `came early, at {i}`)
		end
		assert(p.book.misses.wolf == Relics.wolf.sure - 1)
		local find = Book.kill(p, "wolf", {}, never)
		assert(find and find.relic == "wolf" and find.rank == 1 and find.tries == 40 and find.chance == 1)
		assert(p.book.relics.wolf == 1 and p.book.misses.wolf == nil)
	end,
	["every further find raises the rank, and the fifth is the last"] = function()
		local p = hunter()
		for rank = 1, Relic.RANKS do
			local find = Book.kill(p, "boar", {}, never, true)
			assert(find and find.rank == rank and Relic.rank(p, "boar") == rank)
		end
		assert(Book.kill(p, "boar", {}, never, true) == nil and p.book.misses.boar == nil)
		assert(Book.rareDrop(p, "boar") == "Rare drop: Tuskwall, found. Rank 5 of 5")
	end,
	["the drop is told plainly, and unnamed until it was found"] = function()
		local p = hunter()
		for _ = 1, 12 do
			Book.kill(p, "wolf", {}, never)
		end
		assert(Book.rareDrop(p, "wolf") == "Rare drop: ???, 4% each time, certain after 40 (12 so far)")
		Book.kill(p, "wolf", {}, never, true)
		assert(
			Book.rareDrop(p, "wolf") == "Rare drop: Ridgefang, rank 1 of 5. 4% each time, certain after 40 (0 so far)"
		)
		p.book.misses.wolf = 25
		assert(string.find(Book.rareDrop(p, "wolf"), "next time", 1, true))
	end,
	["only a relic he has can be carried"] = function()
		local p = hunter()
		assert(not Relic.wear(p, "wolf") and not Relic.wear(p, "nothing") and not Relic.wear(p, 3))
		assert(Relic.worn(p) == "")
		Book.kill(p, "wolf", {}, never, true)
		assert(Relic.wear(p, "wolf") and Relic.worn(p) == "wolf")
		assert(not Relic.wear(p, "wolf") and Relic.wear(p, "") and Relic.worn(p) == "")
		p.book.worn = "boar"
		assert(Relic.worn(p) == "")
	end,
	["a page opens with the first defeat only"] = function()
		local p = hunter()
		assert(not Book.known(p, "slime") and not Book.known(p, "slime_gel"))
		local _, new = Book.kill(p, "slime", { slime_gel = 1 }, never)
		assert(new and Book.known(p, "slime") and Book.known(p, "slime_gel"))
		local _, again = Book.kill(p, "slime", {}, never)
		assert(not again and p.book.felled.slime == 2)
	end,
	["an enemy never defeated gives away only where it lives"] = function()
		local p = hunter()
		local hidden = table.concat(Book.sources(p, "wolf_pelt"), " ") .. table.concat(Book.carries(p, "wolf"), " ")
		assert(string.find(hidden, "Wolf Ridge", 1, true), hidden)
		assert(not string.find(hidden, "%", 1, true) and not string.find(hidden, "Ridge Wolf", 1, true), hidden)
		assert(not string.find(hidden, "Rare", 1, true), hidden)
		Book.kill(p, "wolf", {}, never)
		local told = table.concat(Book.carries(p, "wolf"), " ")
		assert(string.find(told, "certain after 40 (1 so far)", 1, true), told)
	end,
	["only a real page that is not done can be pinned"] = function()
		local p = hunter()
		for _, bad in { "nothing", "wolf", "pip_letter", "iron_blade", "relic:wolf", "relic:nothing", 7 :: any } do
			assert(not Book.pin(p, bad), tostring(bad))
		end
		Book.kill(p, "wolf", {}, never)
		assert(Book.pin(p, "relic:wolf") and p.book.pin == "relic:wolf")
		assert(Book.pin(p, "") and p.book.pin == "")
		p.book.relics.wolf = Relic.RANKS
		assert(not Book.pin(p, "relic:wolf"))
	end,
	["a relic hunt shows its progress and is done at the highest rank"] = function()
		local p = hunter()
		assert(Book.track(p) == nil)
		for _ = 1, 10 do
			Book.kill(p, "wolf", {}, never)
		end
		assert(Book.pin(p, "relic:wolf"))
		local track = Book.track(p)
		assert(track.name == "Relic of the Ridge Wolf", track.name)
		assert(track.lines[2] == "Certain after 40 (10 so far)" and track.share == 0.25, track.lines[2])
		Book.kill(p, "wolf", {}, never, true)
		assert(Book.sync(p) == nil and Book.track(p).name == "Ridgefang")
		for _ = 2, Relic.RANKS do
			Book.kill(p, "wolf", {}, never, true)
		end
		assert(Book.sync(p) == "relic:wolf" and p.book.pin == "" and Book.sync(p) == nil)
	end,
	["a material is hunted until the largest recipe has enough"] = function()
		local p = hunter()
		assert(Book.goal("wolf_pelt") == 4 and Book.pin(p, "wolf_pelt"))
		p.inventory.wolf_pelt = 3
		assert(Book.sync(p) == nil and Book.track(p).lines[1] == "3 of 4 in your bag")
		p.inventory.wolf_pelt = 4
		assert(Book.sync(p) == "wolf_pelt")
	end,
	["what he bought or made before counts as found"] = function()
		local p = hunter()
		p.weapon = { id = "training_greatsword", upgrade = 0 }
		p.weapons.iron_greatsword = 0
		p.inventory.belt_tome = 1
		p.skills.felled.oni = 41
		Book.sync(p)
		assert(Book.known(p, "training_greatsword") and Book.known(p, "iron_greatsword"))
		assert(Book.known(p, "belt_tome") and p.book.felled.oni == 41)
	end,
	["a save from before the tally opens with an empty one and loses nothing"] = function()
		local account: any = Progression.newAccount()
		local slot = account.slots[1]
		slot.book = nil
		slot.coins, slot.level, slot.race = 415, 6, "cindren"
		slot.inventory = { slime_gel = 7 }
		account = serde.decode("json", serde.encode("json", account))
		assert(Progression.prepare(account, function() end))
		local p = account.slots[1]
		assert(p.coins == 415 and p.level == 6 and p.inventory.slime_gel == 7)
		assert(p.book.pin == "" and next(p.book.found) == nil and next(p.book.misses) == nil)
		assert(next(p.book.relics) == nil and p.book.worn == "")
		p.book.found.slime_gel, p.book.misses.wolf = true, 3
		p.book.relics.boar, p.book.worn = 2, "boar"
		local again = serde.decode("json", serde.encode("json", account))
		assert(Progression.prepare(again, function() end))
		local kept = again.slots[1].book
		assert(kept.misses.wolf == 3 and kept.found.slime_gel and kept.relics.boar == 2 and kept.worn == "boar")
	end,
	["the server judges: the client only asks to pin and to carry"] = function()
		local client = fs.readFile("src/client/Book.client.luau")
		assert(not string.find(client, "Book%.kill") and not string.find(client, "Book%.pin%("))
		local _, sent = string.gsub(client, "FireServer", "")
		assert(sent == 3, "only BookPin, BookWear and Ready are sent")
		local mobs = fs.readFile("src/server/Services/MobService.luau")
		assert(string.find(mobs, "BookService).kill(", 1, true))
	end,
}
