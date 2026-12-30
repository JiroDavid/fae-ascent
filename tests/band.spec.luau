-- the road band together (Rules/Band) and its camp in the lab
local Band = require("../src/shared/Rules/Band")
local Enemy = require("../src/shared/Rules/Enemy")
local HomeLife = require("../src/shared/Data/HomeLife")
local MobClip = require("../src/shared/Rules/MobClip")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local Turns = require("../src/shared/Rules/Turns")

local function half(): number
	return 0.5
end

local function camp()
	local book: Band.Book = {}
	local men = {}
	for i, kind in { "road_cutter", "road_cutter", "road_bowman", "band_captain" } do
		local brain = Enemy.new(kind, i, i * 4, 0, 0)
		brain.state = "chase"
		men[i] = Band.join(book, brain) :: Band.Member
	end
	return book, men, {} :: Turns.Book
end

local function ask(man, turns, id: string, now: number): boolean
	local attack = man.brain.data.attacks[id]
	local first, last = attack.hits[1] or 0, attack.hits[#attack.hits] or 0
	local class = Turns.class(attack :: any)
	return Band.ask(man, turns, "player", man, id, class, now + first, now + last, now, half)
end

local function see(man, x: number, z: number, now: number, behind: boolean?, reeling: boolean?): (number, number)
	return Band.think(man, "player", x, z, behind == true, reeling == true, 1, now, half)
end

return {
	["men whose homes lie together are one band, others are not"] = function()
		local book, men = camp()
		assert(#book == 1 and men[1].camp == men[4].camp)
		assert(Band.join(book, Enemy.new("road_cutter", 9, 300, 0, 0)).camp ~= men[1].camp)
		assert(not Band.join(book, Enemy.new("wolf", 10, 0, 0, 0)))
		for _, man in table.clone(men) do
			Band.leave(book, man, man, 0, true)
		end
		assert(#book == 1)
	end,
	["one blade and one arrow at a time, and a pause between two men"] = function()
		local _, men, turns = camp()
		assert(ask(men[1], turns, "string", 0))
		assert(not ask(men[2], turns, "string", 1), "two blades at once")
		assert(ask(men[3], turns, "aimed", 4), "an arrow beside a blade")
		assert(not ask(men[3], turns, "aimed", 4.1))
		local recover = 2.1 + 0.3
		assert(not ask(men[2], turns, "string", recover + 0.5), "no pause")
		assert(ask(men[2], turns, "string", recover + 3.6))
	end,
	["no held blow while an arrow flies, no arrow while a blow is held"] = function()
		local _, men, turns = camp()
		assert(ask(men[3], turns, "aimed", 0))
		assert(not ask(men[1], turns, "late", 0.1) and ask(men[1], turns, "shove", 1.2))
		local _, others, book = camp()
		assert(ask(others[1], book, "late", 0))
		assert(not ask(others[3], book, "aimed", 0.2) and ask(others[3], book, "aimed", 3))
	end,
	["behind your back only what is quick to read, and nothing heavy while you reel"] = function()
		local _, men, turns = camp()
		see(men[1], 0, -5, 0, true)
		assert(not ask(men[1], turns, "late", 0) and not ask(men[1], turns, "lunge", 0))
		assert(ask(men[1], turns, "shove", 0))
		see(men[4], 0, -5, 3, false, true)
		assert(not ask(men[4], turns, "cleave", 3) and ask(men[4], turns, "kick", 3))
	end,
	["cutters keep apart and do not stand on the same side"] = function()
		local _, men = camp()
		men[1].brain.x, men[1].brain.z = 0, 0
		men[2].brain.x, men[2].brain.z = 1.5, 0
		local x = see(men[1], 0, -10, 0)
		local y = see(men[2], 0, -10, 0)
		assert(x < -1 and y > 1, `{x} and {y}`)
	end,
	["the bowman steps out from behind a friend, and hops and runs when somebody is close"] = function()
		local _, men = camp()
		local bowman = men[3]
		bowman.brain.x, bowman.brain.z = 0, 30
		men[1].brain.x, men[1].brain.z = 0.5, 12
		men[2].brain.x, men[2].brain.z = 40, 40
		men[4].brain.x, men[4].brain.z = -40, 40
		local x = see(bowman, 0, 0, 0)
		assert(math.abs(x) > 1, "he shoots through his friend")
		bowman.brain.x, bowman.brain.z, bowman.brain.yaw = 0, 5, 0
		Band.blow(bowman, "swipe", 1)
		assert((bowman.brain.slide :: any).z > 5, "no hop back from where he looks")
		local _, z = see(bowman, 0, 0, 1.2)
		assert(z > 3, "he does not run")
		assert(not ask(bowman, {}, "aimed", 2) and ask(bowman, {}, "aimed", 5))
	end,
	["the captain whistles, and two cutters and the bowman come together"] = function()
		local _, men, turns = camp()
		local captain = men[4]
		for i, man in men do
			man.brain.x, man.brain.z = i * 5, 0
		end
		men[3].brain.x, men[3].brain.z = 0, 30
		for _, man in men do
			see(man, 5, 14, 0)
		end
		assert(captain.brain.next == nil)
		see(captain, 5, 14, Band.FIRST + 0.1)
		assert(captain.brain.next == "whistle" and ask(captain, turns, "whistle", 1.2))
		Band.blow(captain, "whistle", 2)
		assert(men[1].brain.next and men[2].brain.next and men[3].brain.next == "aimed")
		assert(men[2].brain.rest - men[1].brain.rest == 0.25)
		assert(ask(men[1], turns, "string", 2) and ask(men[2], turns, "string", 2.25), "not together")
		assert(ask(men[3], turns, "aimed", 2.4))
		-- then one man at a time
		assert(not ask(men[1], turns, "shove", 4.6))
		captain.brain.next = nil
		see(captain, 5, 14, 5)
		assert(captain.brain.next == nil, "he whistles again at once")
		see(captain, 5, 14, 20)
		assert(captain.brain.next == "whistle")
	end,
	["he does not whistle with a player in his face or with one man left"] = function()
		local book, men = camp()
		local captain = men[4]
		see(captain, captain.brain.x, 4, 0)
		see(captain, captain.brain.x, 4, 3)
		assert(captain.brain.next == nil)
		Band.leave(book, men[1], men[1], 3, true)
		Band.leave(book, men[2], men[2], 3, true)
		see(captain, captain.brain.x, 30, 4)
		assert(captain.brain.next == nil)
	end,
	["when he falls they falter and fight on weaker"] = function()
		local book, men, turns = camp()
		Band.leave(book, men[4], men[4], 10, true)
		for i = 1, 3 do
			local brain = men[i].brain
			assert(brain.state == "stagger" and brain.react == "falter" and brain.till == 10 + Band.FALTER)
			local name = MobClip.names({ state = brain.state, react = brain.react })[1]
			assert(name == "falter" and MobClipIndex.has(brain.kind, name))
		end
		assert(not ask(men[1], turns, "late", 13))
		assert(ask(men[1], turns, "string", 13) and not ask(men[2], turns, "string", 16), "no longer wait")
		local _, z = Band.think(men[1], "player", men[1].brain.x, -5, false, false, 1, 20, half)
		assert(z == 0)
		Band.leave(book, men[2], men[2], 20, true)
		local _, back = Band.think(men[1], "player", men[1].brain.x, -5, false, false, 0.2, 21, half)
		assert(back > 3, "the last one does not give way")
	end,
	["a captain who only leaves breaks nobody"] = function()
		local book, men = camp()
		Band.leave(book, men[4], men[4], 10, false)
		assert(men[1].brain.state == "chase" and not men[1].camp.broken)
	end,
	["everything they do at their fire has its clip"] = function()
		for _, kind in { "road_cutter", "road_bowman", "band_captain" } do
			local home = HomeLife.homes[kind]
			assert(#home.slots >= #home.rest)
			for _, slot in home.slots do
				local name = MobClip.names({ state = "busy", react = slot.act })[1]
				assert(MobClipIndex.has(kind, name), `{kind} has no {name}`)
				local up = MobClipIndex.get(kind, "up") :: any
				-- the captain is slower to his feet than the slot says, which only cuts his start-up short
				assert(math.abs(up.length - slot.up) < 0.3, `{kind} {slot.act}: up is {up.length} s`)
			end
		end
	end,
}
