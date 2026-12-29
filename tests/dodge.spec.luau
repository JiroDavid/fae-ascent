local BodyOwner = require("../src/shared/Rules/BodyOwner")
local Dodge = require("../src/shared/Rules/Dodge")

return {
	["a roll goes 11 to 13 studs, fast first, and never backwards"] = function()
		assert(Dodge.LENGTH >= 0.33 and Dodge.LENGTH <= 0.4)
		assert(Dodge.travelled(0) == 0 and Dodge.travelled(Dodge.LENGTH) == Dodge.DISTANCE)
		assert(Dodge.DISTANCE >= 11 and Dodge.DISTANCE <= 13 and Dodge.travelled(9) == Dodge.DISTANCE)
		local before, step = 0, math.huge
		for i = 1, 36 do
			local now = Dodge.travelled(i / 100)
			assert(now > before and now - before < step + 1e-9)
			before, step = now, now - before
		end
	end,
	["nothing hits between 0.04 and 0.26 seconds, everything does outside"] = function()
		local state = Dodge.new()
		assert(not Dodge.protects(state, 100))
		assert(Dodge.begin(state, 100))
		for _, case in { { 0, false }, { 0.03, false }, { 0.05, true }, { 0.25, true }, { 0.27, false }, { 5, false } } do
			assert(Dodge.protects(state, 100 + case[1]) == case[2], case[1])
		end
	end,
	["a body that has gone too far is not protected"] = function()
		local state = Dodge.new()
		Dodge.begin(state, 100)
		assert(Dodge.protects(state, 100.1, 12) and not Dodge.protects(state, 100.1, 30))
	end,
	["an attack ends the protection and leaves the cooldown"] = function()
		local state = Dodge.new()
		Dodge.begin(state, 100)
		Dodge.cancel(state)
		assert(not Dodge.protects(state, 100.1) and not Dodge.begin(state, 100.2))
	end,
	["being early is forgiven but never adds up"] = function()
		local state, now, rolls = Dodge.new(), 100, 0
		while now < 160 do
			if Dodge.begin(state, now, 0.1) then
				rolls += 1
			end
			now += 0.01
		end
		assert(rolls <= 60 / Dodge.COOLDOWN + 1 and rolls >= 60 / Dodge.COOLDOWN - 1, rolls)
	end,
	["the protected part of all rolls together leaves gaps"] = function()
		assert((Dodge.TO - Dodge.FROM) / Dodge.COOLDOWN < 0.4)
	end,
	["the body turns to where it goes, pulling back rolls backwards"] = function()
		local function near(clip, turn, wantClip, wantTurn)
			assert(clip == wantClip and math.abs(turn - wantTurn) < 1e-6, `{clip} {turn}`)
		end
		local clip, turn = Dodge.pick(0, -1)
		near(clip, turn, "roll_f", 0)
		clip, turn = Dodge.pick(1, 0)
		near(clip, turn, "roll_f", -math.pi / 2)
		clip, turn = Dodge.pick(-1, -1)
		near(clip, turn, "roll_f", math.pi / 4)
		clip, turn = Dodge.pick(0, 1)
		near(clip, math.abs(turn), "roll_b", 0)
		clip, turn = Dodge.pick(0.2, 1)
		assert(clip == "roll_b" and turn > 0 and turn < 0.3)
		clip, turn = Dodge.pick(0, 0)
		near(clip, turn, "roll_b", 0)
	end,
	["held by the camera it goes over a shoulder and hardly turns"] = function()
		for degrees = -180, 180, 5 do
			local a = math.rad(degrees)
			local clip, turn = Dodge.pick(-math.sin(a), -math.cos(a), true)
			assert(math.abs(turn) <= math.rad(46), degrees)
			local along = ({ roll_f = 0, roll_l = 90, roll_r = -90, roll_b = 180 })[clip]
			local off = (math.deg(turn) + along - degrees + 180) % 360 - 180
			assert(math.abs(off) < 1e-3 or math.abs(off) > 359.9, `{degrees} {clip}`)
		end
		assert(Dodge.pick(-1, 0, true) == "roll_l" and Dodge.pick(1, 0, true) == "roll_r")
	end,
	["a roll moves like its clip"] = function()
		local clips = require("../src/shared/Data/Clips/movement") :: any
		local more = require("../src/shared/Data/Clips/movement_more") :: any
		for name, column in { roll_f = 4, roll_b = 4, roll_l = 2, roll_r = 2 } do
			local raw = clips[name] or more[name]
			assert(math.abs(raw.length - Dodge.LENGTH) < 1e-3, name)
			for _, key in raw.travel do
				assert(math.abs(math.abs(key[column]) - Dodge.travelled(key[1], name)) < 0.05, `{name} {key[1]}`)
			end
			assert(math.abs(raw.marks.open - Dodge.EXIT) < 1e-3, name)
		end
	end,
	["the body has one owner, in this order"] = function()
		local claims = {}
		assert(BodyOwner.pick(claims) == "ground")
		for i = #BodyOwner.ORDER, 1, -1 do
			claims[BodyOwner.ORDER[i]] = true
			assert(BodyOwner.pick(claims) == BodyOwner.ORDER[i])
		end
		for _, name in BodyOwner.ORDER do
			assert(BodyOwner.blend(name) > 0 and BodyOwner.blend(name) <= 0.12, name)
		end
	end,
	["a roll cuts the recovery of an attack, not its blow"] = function()
		assert(BodyOwner.fight(false, 0.35) == nil and BodyOwner.fight(nil, nil) == nil)
		assert(BodyOwner.fight(true, 0.35) == "attack" and BodyOwner.fight(true, nil) == "recover")
		assert(not BodyOwner.allows({ attack = true }, "roll") and not BodyOwner.allows({ hurt = true }, "roll"))
		assert(BodyOwner.allows({ recover = true }, "roll") and BodyOwner.allows({ recover = true }, "traversal"))
		assert(BodyOwner.allows({ traversal = true }, "roll") and not BodyOwner.allows({ roll = true }, "traversal"))
	end,
}
