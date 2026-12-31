local Clip = require("../src/shared/Rules/Clip")
local Impact = require("../src/shared/Rules/Impact")

local function near(a: number, b: number, why: string?)
	assert(math.abs(a - b) < 1e-6, `{why or ""} {a} is not {b}`)
end

return {
	["a blow comes in within three frames unless he was walking"] = function()
		assert(Clip.entry(false) <= 3 / 60 + 1e-6)
		near(Clip.entry(true), 0.13)
		assert(Clip.CHAIN <= 0.3)
	end,
	["the legs are the clip's round every blow, also while he walks"] = function()
		local hits = { 0.5, 1.2 }
		for _, hit in hits do
			near(Clip.legs(0, hit - 8 / 60, hits), 1)
			near(Clip.legs(0, hit, hits), 1)
			near(Clip.legs(0, hit + 10 / 60, hits), 1)
		end
		near(Clip.legs(0, 0.1, hits), 0)
		near(Clip.legs(0, 0.95, hits), 0)
		near(Clip.legs(1, 0.1, hits), 1, "standing")
		local half = Clip.legs(0, 0.5 - 11 / 60, hits)
		assert(half > 0 and half < 1)
	end,
	["root travel is read between its keys and holds at the ends"] = function()
		local flat = { 0, 0, 0, 6, 0, 0, 12, 500, -2000 }
		local x, z = Clip.travel(flat, 0)
		near(x, 0)
		near(z, 0)
		x, z = Clip.travel(flat, 9 / 60)
		near(x, 0.25)
		near(z, -1)
		x, z = Clip.travel(flat, 5)
		near(x, 0.5)
		near(z, -2)
		x, z = Clip.travel({}, 1)
		near(x + z, 0)
		x, z = Clip.travel({ 3, 100, -100 }, 1)
		near(x, 0.1)
		near(z, -0.1)
	end,
	["an umbrella is as its last mark says"] = function()
		local marks = { spread = 0.2, shut = 0.5, spread2 = 0.8, hit1 = 0.1, open = 0 }
		assert(Clip.shape(marks, 0.1, "closed") == "closed")
		assert(Clip.shape(marks, 0.2, "closed") == "open")
		assert(Clip.shape(marks, 0.6, "open") == "closed")
		assert(Clip.shape(marks, 0.9, "closed") == "open")
		assert(Clip.shape({}, 1, "open") == "open")
	end,
	["the last blow is carried four frames and gone at ten"] = function()
		near(Clip.drift(0), 0)
		near(Clip.drift(4 / 60), 1)
		assert(Clip.drift(1 / 60) > 0.3 and Clip.drift(7 / 60) < 1)
		near(Clip.drift(10 / 60), 0)
		near(Clip.drift(1), 0)
	end,
	["a square arm is turned to the quarter it was last seen in"] = function()
		-- the block is goal turned by k quarters about its own Y: the dots of last X and Z with the new X and Z
		for k = 0, 3 do
			for _, roll in { 0, 0.6, -0.6 } do
				local a = -(k * math.pi / 2) + roll
				local xx, xz, zx, zz = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
				assert(Clip.quarter(xx, xz, zx, zz) == k, `{k} {roll}: {Clip.quarter(xx, xz, zx, zz)}`)
			end
		end
	end,
	["the camera is knocked at once and it is over in eight frames"] = function()
		near(Impact.jolt(0), 0)
		near(Impact.jolt(1 / 60), 1)
		assert(Impact.jolt(3 / 60) < 1 and Impact.jolt(3 / 60) > Impact.jolt(6 / 60))
		near(Impact.jolt(8 / 60), 0)
	end,
	["a light hit stands four frames, the end of a combo ten"] = function()
		near(Impact.stop("light", 0.05) * 60, 4)
		near(Impact.stop("finisher") * 60, 10)
		assert(Impact.stop("heavy") * 60 >= 8 and Impact.stop("finisher", 9) * 60 <= 12 + 1e-6)
	end,
}
