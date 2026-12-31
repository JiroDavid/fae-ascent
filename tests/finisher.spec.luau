local fs = require("@lune/fs")

local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local Finisher = require("../src/shared/Rules/Finisher")
local Mobs = require("../src/shared/Data/Mobs")

local function near(a, b)
	return math.abs(a - b) < 1e-6
end
local function each(check)
	for race, sizes in FinisherMoves.races do
		for class, entry in sizes do
			check(entry, `{race} {class}`, class)
		end
	end
end

return {
	["the beats of every finisher come in order and keep to the budget"] = function()
		each(function(entry, name, class)
			local b = entry.beats
			local order = { 0, b.meet, b.contact, b.hold, b.cut, b.free, b.length }
			for i = 2, #order do
				assert(order[i] > order[i - 1], `{name} {i}`)
			end
			assert(b.meet <= 0.2, name)
			assert(b.hold - b.contact >= 0.45 and b.hold - b.contact <= 0.6, name)
			assert(b.length >= 1.3 and b.length <= (if class == "boss" or class == "giant" then 2.6 else 1.9), name)
			assert(Mobs[entry.made], name)
		end)
	end,
	["the damage is dealt once, the first part at the contact and the last at the exit cut"] = function()
		each(function(entry, name)
			local blows, whole = entry.beats.blows, 0
			for _, blow in blows do
				whole += blow.part
			end
			assert(near(whole, 1), name)
			assert(blows[1].at == entry.beats.contact and blows[#blows].at == entry.beats.cut, name)
		end)
	end,
	["both bodies have keys for the whole time"] = function()
		each(function(entry, name)
			for _, keys in { entry.attacker.keys, entry.victim } do
				assert(keys[1].t == 0 and near(keys[#keys].t, entry.beats.length), name)
				for i = 2, #keys do
					assert(keys[i].t > keys[i - 1].t, `{name} {i}`)
				end
			end
		end)
	end,
	["the short version leaves out the hold and stays under a second"] = function()
		each(function(entry, name, class)
			local b = entry.beats
			assert(class == "boss" or class == "giant" or Finisher.length(b, true) <= 1, name)
			for _, mark in { b.meet, b.contact, b.hold, b.cut, b.free } do
				assert(near(Finisher.clock(b, Finisher.when(b, mark, true), true), mark), `{name} {mark}`)
				assert(near(Finisher.clock(b, Finisher.when(b, mark, false), false), mark), `{name} {mark}`)
			end
		end)
	end,
	["a hold that is a still picture is over in a moment, that of a boss is seen in full"] = function()
		each(function(entry, name, class)
			local b = entry.beats
			local seen = Finisher.when(b, b.hold, false) - Finisher.when(b, b.contact, false)
			local quick = Finisher.QUICK[string.match(name, "^%a+")]
			if quick and (class == "small" or class == "big") then
				assert(near(seen, quick) and quick <= 0.3, `{name} {seen}`)
			else
				assert(near(seen, b.hold - b.contact), name)
			end
		end)
	end,
	["the clock never runs back"] = function()
		each(function(entry, name)
			for _, short in { true, false } do
				local before = -1
				for i = 0, 200 do
					local t = Finisher.clock(entry.beats, i / 100, short)
					assert(t > before, name)
					before = t
				end
			end
		end)
	end,
	["the stop at the cut holds, catches up and is over"] = function()
		assert(Finisher.stop(0.5, 0.76, 0.1) == 0.5 and Finisher.stop(0.8, 0.76, 0.1) == 0.76)
		assert(near(Finisher.stop(1.16, 0.76, 0.1), 1.16))
		local before = 0
		for i = 0, 150 do
			local t = Finisher.stop(i / 100, 0.76, 0.1)
			assert(t >= before and t <= i / 100 + 1e-9)
			before = t
		end
	end,
	["a weak enemy dies at the last blow and never before"] = function()
		assert(Finisher.damage(false, 0.4, 5, 220, true) <= 4)
		assert(Finisher.damage(false, 0.4, 1, 220, true) == 0)
		assert(Finisher.damage(true, 0.6, 5, 220, true) == 5)
	end,
	["a kneeling one that is not weak loses half, a boss a part of that"] = function()
		local first = Finisher.damage(false, 0.4, 220, 220, false)
		assert(first == 44 and Finisher.damage(true, 0.6, 176, 220, false) == 66)
		assert(Finisher.damage(true, 0.5, 900, 1000, true, true) == 60)
	end,
	["the fourth in twenty seconds is short"] = function()
		assert(not Finisher.short({ 1, 5 }, 10) and Finisher.short({ 1, 5, 9 }, 10))
		assert(not Finisher.short({ 1, 5, 9 }, 22))
	end,
	["a victim is turned little and the attacker goes round it"] = function()
		local function off(a, b)
			return math.abs(math.deg((a - b + math.pi) % (2 * math.pi) - math.pi))
		end
		for facing = -180, 180, 15 do
			for line = -180, 180, 15 do
				local f, l = math.rad(facing), math.rad(line)
				local way = Finisher.ways(f, l)[1]
				assert(off(way, l) <= 60.01, `{facing} {line}`)
				if off(f, l) <= 120 then
					assert(off(way, f) <= 60.01, `{facing} {line}`)
				end
			end
		end
	end,
	["sizes"] = function()
		assert(Finisher.class(Mobs.slime.height) == "small" and Finisher.class(Mobs.oni.height) == "big")
		assert(Finisher.class(Mobs.bramble_witch.height, true) == "boss")
		assert(Finisher.class(Mobs.thorn_golem.height, true) == "giant" and Finisher.class(20) == "big")
		assert(Finisher.class(Mobs.wendigo.height) == "big")
	end,
	["cindren has all four, a race without an entry has none"] = function()
		assert(FinisherMoves.get("cindren", 3) and FinisherMoves.get("cindren", 8))
		assert(
			FinisherMoves.get("cindren", 17, true)
				and FinisherMoves.get("cindren", 10, true)
				and not FinisherMoves.get("nobody", 3)
		)
	end,
	["a way along keys starts and ends on them"] = function()
		local keys = { { 0, 1 }, { 1, 3 }, { 2, 5 } }
		assert(Finisher.along(keys, -1)[2] == 1 and Finisher.along(keys, 0.5)[2] == 2)
		assert(Finisher.along(keys, 9)[2] == 5)
	end,
	["in a crowd the view goes round far enough and to the side that is free"] = function()
		local function open()
			return 9
		end
		for _, height in { 3, 8, 17 } do
			local far = 3 + height * 0.3
			local from, look = Finisher.view(far, height, 1, open)
			local x, z = from[1] - look[1], from[3] - look[3]
			local degrees = math.deg(math.atan2(x, z))
			assert(degrees >= 35 and degrees <= 60, height)
			assert(from[3] > 2, "behind him, what comes is in view")
			local left = Finisher.view(far, height, 1, function(a)
				return if a[1] > 0 then -1 else 2
			end)
			assert(left[1] < 0, "somebody stands on the right")
			assert(Finisher.view(far, height, -1, open)[1] < 0, "no needless way across")
		end
	end,
	["one that was broken off protects nobody again and again"] = function()
		assert(Finisher.rested(nil, 5))
		assert(not Finisher.rested(10, 10) and not Finisher.rested(10, 10 + Finisher.REST - 0.1))
		assert(Finisher.rested(10, 10 + Finisher.REST) and Finisher.REST >= 3)
		local source = fs.readFile("src/server/Services/FinisherService.luau")
		local stop = string.match(source, "local function stop%(.-\nend\n") :: string
		assert(string.find(stop, "broke[run.player] = now()", 1, true), "stop does not write it down")
		local ask = string.match(source, "local function ask%(.-\nend\n") :: string
		local rested = string.find(ask, "Finisher.rested(broke[player], now())", 1, true)
		local reserve = string.find(ask, "mobs.reserve(", 1, true)
		assert(rested and reserve and rested < reserve, "ask does not look at it first")
		local leaving = string.match(source, "PlayerRemoving:Connect(.-)\n\tend%)") :: string
		local stopped, cleared = string.find(leaving, "stop(run)", 1, true), string.find(leaving, "broke[player] = nil")
		cleared = cleared or string.find(leaving, "broke[player] = nil, nil, nil", 1, true)
		assert(stopped and cleared and stopped < cleared, "somebody who left stays in the list")
	end,
	["letting go of an enemy late does not take it from a newer finisher"] = function()
		local source = fs.readFile("src/server/Services/FinisherService.luau")
		local stop = string.match(source, "local function stop%(.-\nend\n") :: string
		assert(string.find(stop, "if not held%(run.model%) then%s+mobs.release%("))
	end,
}
