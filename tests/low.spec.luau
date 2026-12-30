local Clips = require("../src/shared/Data/Clips6MoveLow")
local Low = require("../src/shared/Rules/Low")
local MoveCheck = require("../src/shared/Rules/MoveCheck")
local MoveWire = require("../src/shared/Rules/MoveWire")
local Stamina = require("../src/shared/Rules/Stamina")

return {
	["a tap crouches until the next one"] = function()
		local keys = Low.keys()
		Low.press(keys, 0)
		assert(Low.wants(keys, 0) == "crouch", "at once, not when the key comes up")
		Low.release(keys, 0.1)
		assert(Low.wants(keys, 5) == "crouch")
		Low.press(keys, 6)
		Low.release(keys, 6.1)
		assert(Low.wants(keys, 7) == nil)
	end,
	["held it crawls, and after that he does what he did before"] = function()
		for _, crouched in { false, true } do
			local keys = Low.keys()
			keys.latched = crouched
			Low.press(keys, 0)
			assert(Low.wants(keys, 1) == "crawl")
			Low.release(keys, 1)
			assert(Low.wants(keys, 1) == if crouched then "crouch" else nil)
		end
	end,
	["a key that was let go after everything was cleared does nothing"] = function()
		local keys = Low.keys()
		Low.press(keys, 0)
		Low.clear(keys)
		Low.release(keys, 0.1)
		assert(Low.wants(keys, 0.1) == nil)
		keys.kept = true
		assert(Low.wants(keys, 0.1) == "crouch")
	end,
	["he gets up only as far as there is room"] = function()
		local function under(height)
			return function(top)
				return top <= height
			end
		end
		assert(Low.settle("crawl", nil, under(9)) == nil and Low.settle("crouch", nil, under(9)) == nil)
		assert(Low.settle("crawl", nil, under(4)) == "crouch" and Low.settle("crouch", nil, under(4)) == "crouch")
		assert(Low.settle("crawl", nil, under(2.5)) == "crawl" and Low.settle("crawl", "crouch", under(2.5)) == "crawl")
		assert(Low.settle(nil, "crawl", under(0)) == "crawl" and Low.settle("crouch", "crawl", under(0)) == "crawl")
	end,
	["down and up take a moment and end where they should"] = function()
		local drop, t = 0, 0
		while drop < Low.SPECS.crawl.drop do
			drop = Low.drop(drop, "crawl", 1 / 60)
			t += 1 / 60
		end
		assert(drop == Low.SPECS.crawl.drop and t > 0.1 and t < 0.25)
		t = 0
		while drop > 0 do
			drop = Low.drop(drop, nil, 1 / 60)
			t += 1 / 60
		end
		assert(drop == 0 and t < 0.15, "a blow must not wait for it")
	end,
	["he turns into the way he crawls and backs out of it"] = function()
		local ahead, back = Low.heading(0, -1, false)
		assert(math.abs(ahead) < 1e-6 and not back)
		local left = Low.heading(-1, 0, false)
		assert(math.abs(left - math.pi / 2) < 1e-6)
		local behind, backs = Low.heading(0, 1, false)
		assert(math.abs(behind) < 1e-6 and backs)
		for i = 0, 40 do
			local a = i / 40 * 2 * math.pi
			assert(math.abs((Low.heading(math.sin(a), math.cos(a), false))) <= math.rad(101))
		end
	end,
	["every clip is there, and only the ones that go on are loops"] = function()
		for _, name in { "crouch_idle", "crouch_walk", "crawl_idle", "crawl_walk" } do
			assert(Clips["move_" .. name].loop, name)
		end
		for _, name in { "low_down", "low_up", "crawl_down", "crawl_up" } do
			local clip = Clips["move_" .. name]
			assert(not clip.loop and clip.length <= 0.3, name)
		end
		for name, clip in Clips do
			assert(not clip.tracks.RW and not clip.tracks.LW, name)
		end
	end,
	["the server passes it on and does not mind it"] = function()
		for stance in Low.SPECS do
			assert(MoveWire.check(stance, nil, { 0, 3, 0 }, nil) and MoveWire.MOVES[stance].hold)
			assert(not MoveWire.check(stance, nil, { 0, 3, 0 }, 1))
		end
		local state = MoveCheck.new()
		MoveCheck.step(state, 0, 3, 0, 1, true, 0, 0)
		local x, y = 0, 3
		for i = 1, 400 do
			local low = i % 80 < 40
			if i % 40 == 0 then
				MoveCheck.move(state, if low then "crawl" else "stop", i / 20)
			end
			x += (if low then 6 else 18) / 20
			y = if low then 1.2 else 3
			assert(MoveCheck.step(state, x, y, 0, 1, true, 0, i / 20), state.why)
		end
	end,
	["stamina comes back faster while he is low, and only then"] = function()
		local slow, quick = Stamina.new(), Stamina.new()
		Stamina.spend(slow, 100, 0)
		Stamina.spend(quick, 100, 0)
		Stamina.hurry(quick, Low.REFILL, 0.3)
		assert(Stamina.value(quick, Stamina.REST) == 0, "the rest is not cut short")
		local at = Stamina.REST + 1
		assert(math.abs(Stamina.value(quick, at) - Stamina.value(slow, at) * Low.REFILL) < 1e-6)
		Stamina.hurry(quick, 1, at)
		assert(math.abs(Stamina.value(quick, at) - Stamina.RATE * Low.REFILL) < 1e-6, "what he has stays")
		assert(math.abs(Stamina.value(quick, at + 0.5) - Stamina.RATE * (Low.REFILL + 0.5)) < 1e-6)
	end,
}
