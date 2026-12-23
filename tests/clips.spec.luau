local fs = require("@lune/fs")
local ClipIndex = require("../src/shared/Data/ClipIndex")
local Clip = require("../src/shared/Rules/Clip")
local Swings = require("../src/shared/Data/Swings")

local function near(a, b)
	return math.abs(a - b) < 1e-6
end

return {
	["clips drive the same joints as the swings"] = function()
		assert(table.concat(Clip.JOINTS, " ") == table.concat(Swings.JOINTS, " "))
	end,
	["decoding gives times in seconds, whole quaternions and studs"] = function()
		local clip = Clip.decode({
			length = 1,
			fps = 60,
			marks = { hit1 = 0.5 },
			joints = { Waist = { 0, 0, 0, 0, 10000, 30, 0, 7071, 0, 7071 } },
			root = { 0, 0, -150, 0, 60, 500, 0, -1000 },
		})
		local waist = clip.joints.Waist
		assert(waist.times[2] == 0.5 and math.abs(waist.values[2][2] - math.sqrt(0.5)) < 1e-6)
		assert(near(clip.root.values[1][2], -0.15) and near(clip.root.values[2][3], -1) and clip.root.times[2] == 1)
		assert(#clip.joints.Neck.times == 1 and clip.joints.Neck.values[1][4] == 1)
	end,
	["a track written as text reads back as the same numbers"] = function()
		-- art/combat/clip.py: text([0, 0, 0, 0, 10000, 30, 0, 7071, 0, -7071, 200, -5000, 5000, -5000, 5000], 4)
		local flat = Clip.numbers("#&P#P#P#$BP#P##$+t03pm03", 4)
		local want = { 0, 0, 0, 0, 10000, 30, 0, 7071, 0, -7071, 200, -5000, 5000, -5000, 5000 }
		assert(#flat == #want)
		for i = 1, #want, 5 do
			local same = 0
			for j = 1, 4 do
				same += flat[i + j] * want[i + j] / 1e8
			end
			assert(flat[i] == want[i] and math.abs(math.abs(same) - 1) < 1e-4, `key at {want[i]}`)
		end
		-- text([0, 0, -150, 0, 60, 2500, 6000, -2500], 3)
		local root = Clip.numbers("##P##OmAP###`S*jWG`Lv7", 3)
		for i, n in { 0, 0, -150, 0, 60, 2500, 6000, -2500 } do
			assert(near(root[i], n), `root {i}`)
		end
	end,
	["the keys around a moment are found, before the first and after the last too"] = function()
		local times = { 0, 0.1, 0.4, 1 }
		local a, b, x = Clip.span(times, 0.25)
		assert(a == 2 and b == 3 and near(x, 0.5))
		a, b, x = Clip.span(times, -1)
		assert(a == 1 and b == 1 and x == 0)
		a, b, x = Clip.span(times, 5)
		assert(a == 4 and b == 4 and x == 0)
		a, b, x = Clip.span(times, 0.1)
		assert(a == 2 and near(x, 0))
	end,
	["hits on a timeline follow the server's times, other names the clip's marks"] = function()
		local move = { duration = 1, open = 0.7 }
		assert(Clip.moment("hit2", { 0.3, 0.5 }, { hit2 = 0.51 }, move) == 0.5)
		assert(Clip.moment("hit3", { 0.3, 0.5 }, nil, move) == nil)
		assert(Clip.moment("sparkle", { 0.3 }, { sparkle = 0.2 }, move) == 0.2)
		assert(Clip.moment("sparkle", { 0.3 }, {}, move) == nil)
		assert(Clip.moment("open", { 0.3 }, {}, move) == 0.7 and Clip.moment(0.12, {}, nil, move) == 0.12)
		assert(Clip.moment("windup", { 0.3 }, nil, move) and not Clip.moment("windup", { 0.3 }, {}, move))
	end,
	["every exported clip is whole"] = function()
		local known = {}
		for _, name in Clip.JOINTS do
			known[name] = true
		end
		for race, clips in ClipIndex.raw do
			local size = #fs.readFile(`src/shared/Data/Clips/{race}.luau`)
			assert(size < 180000, `{race}.luau is {size} characters, a script holds about 200000`)
			for name, raw in clips do
				local id = `{race} {name}`
				assert(raw.marks.hit1 and raw.marks.recover, `{id} needs the marks hit1 and recover`)
				for mark, moment in raw.marks do
					assert(moment >= 0 and moment <= raw.length, `{id} {mark}`)
				end
				for joint, track in raw.joints do
					local flat = Clip.numbers(track, 4)
					assert(known[joint] and #flat % 5 == 0, `{id} {joint}`)
					for i = 1, #flat, 5 do
						assert(i == 1 or flat[i] > flat[i - 5], `{id} {joint}`)
						local q = math.sqrt(flat[i + 1] ^ 2 + flat[i + 2] ^ 2 + flat[i + 3] ^ 2 + flat[i + 4] ^ 2)
						assert(math.abs(q - 10000) < 3, `{id} {joint}: a quaternion of {q}`)
					end
				end
				local root = Clip.numbers(raw.root, 3)
				assert(#root % 4 == 0, id)
				-- a jump inside the clip is fine, travelling is the kit's job
				for i = 1, #root, 4 do
					local x, y, z = root[i + 1], root[i + 2], root[i + 3]
					assert(math.abs(x) <= 2500 and math.abs(z) <= 2500 and math.abs(y) <= 6000, `{id} leaves the spot`)
				end
			end
		end
	end,
}
