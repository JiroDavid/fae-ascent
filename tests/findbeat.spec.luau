local fs = require("@lune/fs")
local FindBeat = require("../src/shared/Rules/FindBeat")

local FULL, SMALL = FindBeat.FULL, FindBeat.SMALL

return {
	["it holds, rises and only then may leave"] = function()
		assert(FindBeat.rise(FULL, 0) == 0 and FindBeat.rise(FULL, FULL.hold) == 0)
		assert(FindBeat.rise(FULL, FULL.hold + FULL.rise) == 1)
		assert(not FindBeat.flies(FULL, 1, true, true, false), "not before it has been seen")
		local ready = FULL.hold + FULL.rise + FULL.settle
		assert(FindBeat.flies(FULL, ready, true, false, false), "walked up to")
		assert(FindBeat.flies(FULL, ready, false, true, false), "the card is up")
		assert(not FindBeat.flies(FULL, ready, false, false, false))
		assert(FindBeat.flies(FULL, FULL.auto, false, false, false), "by itself")
	end,
	["a fight keeps it floating until the card, twenty seconds at most"] = function()
		assert(not FindBeat.flies(FULL, FULL.auto + 5, false, false, true))
		assert(FindBeat.flies(FULL, FULL.auto + 5, false, true, false))
		assert(FindBeat.flies(FULL, 20, false, false, true) and FULL.most == 20 and SMALL.most == 20)
	end,
	["a rank up is shorter and smaller, and every card comes after the weapon is up"] = function()
		for _, key in { "rise", "settle", "card", "auto", "fly", "column", "wide", "dust" } do
			assert((SMALL :: any)[key] < (FULL :: any)[key], key)
		end
		for _, beat in { FULL, SMALL } do
			assert(beat.card >= beat.hold + beat.rise and beat.card < beat.auto)
		end
	end,
	["it rises out from behind the finder, on the free side"] = function()
		local function apart(x, z)
			return math.sqrt(x * x + z * z)
		end
		-- the body right in front of him, the camera's right is +x
		for _, body in { { 0, -1 }, { 0.5, -2 }, { -2, -2 }, { 0, 0 }, { 0, -12 } } do
			local x, z = FindBeat.spot(0, 0, body[1], body[2], 1, 0)
			assert(apart(x, z) >= 3.5, `{x}, {z}`)
			assert(z < 0.01, "not behind him")
			assert((x >= 0) == (body[1] >= 0) and math.abs(x) >= 2, "aside, the way it already leaned")
		end
	end,
	["the flight goes from the body to the hand in an arc"] = function()
		local share, lift = FindBeat.arc(0)
		assert(share == 0 and lift == 0)
		local early = FindBeat.arc(0.5)
		assert(early < 0.3 and FindBeat.arc(0.9) - FindBeat.arc(0.8) > FindBeat.arc(0.2) - FindBeat.arc(0.1), "faster")
		share, lift = FindBeat.arc(0.5)
		assert(lift == 1 and FindBeat.FULL.fly == 0.45)
		share, lift = FindBeat.arc(1)
		assert(share == 1 and lift == 0)
		assert(FindBeat.arc(2) == 1)
	end,
	["the Tally and the trophy show their finds with it, and it gives nothing"] = function()
		local book = fs.readFile("src/client/Book.client.luau")
		local reveal = fs.readFile("src/client/FindReveal.luau")
		assert(string.find(book, "FindReveal.show(", 1, true) and string.find(book, "began = shown", 1, true))
		assert(string.find(fs.readFile("src/client/GearFind.client.luau"), "FindReveal.show(", 1, true))
		assert(not string.find(reveal, "FireServer", 1, true), "show only")
	end,
}
