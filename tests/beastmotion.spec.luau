local BossFight = require("../src/shared/Rules/BossFight")
local BossFights = require("../src/shared/Data/BossFights")
local Enemy = require("../src/shared/Rules/Enemy")
local MobPose = require("../src/shared/Rules/MobPose")
local Mobs = require("../src/shared/Data/Mobs")

local FRAME = 1 / 60

local function sense(x: number, z: number, roll: (() -> number)?): any
	return {
		target = { x = x, z = z, seen = true },
		ask = function()
			return false
		end,
		room = function(_, _, distance)
			return distance
		end,
		roll = roll or function()
			return 0.5
		end,
		slow = 0,
		pushX = 0,
		pushZ = 0,
	}
end

-- the longest it stands on one spot, waiting for its turn with the player in reach
local function planted(kind: string, far: number): number
	local b = Enemy.new(kind, 1, 0, 0, 0)
	b.state, b.hurt = "chase", true
	local s, now, still, longest = sense(0, -far), 0, 0, 0
	for _ = 1, 600 do
		now += FRAME
		local x, z = b.x, b.z
		Enemy.step(b, s, now, FRAME)
		still = if math.sqrt((b.x - x) ^ 2 + (b.z - z) ^ 2) < 0.2 * FRAME then still + FRAME else 0
		longest = math.max(longest, still)
	end
	return longest
end

return {
	["nothing that can walk stands about in reach"] = function()
		for _, kind in
			{ "antler_king", "silk_matron", "slagback", "dust_heir", "hesta", "ridge_wolf", "boar", "thorn_golem" }
		do
			local longest = planted(kind, (Mobs[kind] :: any).hold)
			assert(longest <= 0.6, `{kind} stands {longest} s`)
		end
	end,
	["a rooted one stays where it is"] = function()
		assert(planted("red_cradle", 7) > 5, "the Red Cradle walks off")
	end,
	["a pause is a breath, and a true rest comes every 12 to 18 s"] = function()
		local row = BossFights.antler_king
		local memory = BossFight.memory()
		local rests, now, last = 0, 0, 0
		for _ = 1, 200 do
			local pause = BossFight.breathe(row, memory, 1, now, function()
				return 0.5
			end)
			if pause > 1 then
				rests += 1
				assert(now - last >= 12, "two rests close together")
				last = now
			else
				assert(math.abs(pause - BossFight.PACE) < 1e-6, "the row's own breath")
			end
			now += 3 + pause
		end
		assert(rests > 20, `only {rests} rests`)
	end,
	["a pack comes at its target from several sides"] = function()
		local pack = {}
		for id = 1, 4 do
			local b = Enemy.new("ridge_wolf", id, id, 30, 0)
			b.state, b.hurt = "chase", true
			pack[id] = b
		end
		local s, now = sense(0, 0), 0
		for _ = 1, 900 do
			now += FRAME
			for _, b in pack do
				Enemy.step(b, s, now, FRAME)
			end
		end
		local angles = {}
		for _, b in pack do
			table.insert(angles, math.atan2(b.z, b.x))
		end
		table.sort(angles)
		local gap = angles[1] + 2 * math.pi - angles[#angles]
		for i = 2, #angles do
			gap = math.max(gap, angles[i] - angles[i - 1])
		end
		assert(gap < math.rad(200), `all on one side, {math.deg(gap)} degrees empty`)
	end,
	["gaits stay between three quarters and 1.3 of their drawn speed, the wolf gallops"] = function()
		assert(MobPose.rate(1, 19) == 0.75 and MobPose.rate(40, 19) == 1.3 and MobPose.rate(19, 19) == 1)
		assert(MobPose.gait(19, 5.5, 19.2) == "run" and MobPose.gait(6, 5.5, 19.2) == "walk")
	end,
	["a spring gathers speed, arrives and does not swing past"] = function()
		local x, v, first = 0, 0, nil
		for _ = 1, 120 do
			x, v = MobPose.spring(x, v, 10, 14, FRAME)
			first = first or x
			assert(x <= 10.001, "it swings past")
		end
		assert(first < 1 and x > 9.99, "it neither gathers speed nor arrives")
	end,
	["it leans into a turn and dips as it brakes"] = function()
		local roll, pitch = MobPose.lean(10, 1, -20, 2)
		assert(roll > 0 and pitch < 0)
		local long = MobPose.lean(10, 1, -20, 9)
		assert(long < roll, "a long body tips less")
	end,
	["the Briar Lurker never plants herself, spits often and gets away from whoever is close"] = function()
		for _, at in { 30, 8 } do
			local b = Enemy.new("briar_lurker", 1, 0, at, 0)
			local x, z, still, longest, last, gaps = b.x, b.z, 0, 0, nil, {}
			local nearest, far = math.huge, 0
			for frame = 1, 60 * 30 do
				local now = frame / 60
				local events = Enemy.step(
					b,
					{
						target = { x = 0, z = 0, seen = true },
						ask = function()
							return true
						end,
						room = function(_, _, d)
							return d
						end,
						roll = function()
							return 0.5
						end,
						slow = 0,
						pushX = 0,
						pushZ = 0,
					} :: any,
					now,
					1 / 60
				)
				if b.attack and b.fired == 0 and b.last == 0 then
					if last then
						table.insert(gaps, now - last)
					end
					last = now
				end
				local moved = math.sqrt((b.x - x) ^ 2 + (b.z - z) ^ 2)
				still = if moved < 0.01 and not b.attack then still + 1 / 60 else 0
				longest, x, z = math.max(longest, still), b.x, b.z
				nearest = math.min(nearest, math.sqrt(b.x ^ 2 + b.z ^ 2))
				far = math.sqrt(b.x ^ 2 + b.z ^ 2)
			end
			local sum = 0
			for _, gap in gaps do
				sum += gap
			end
			assert(longest <= 0.8, `still for {longest}`)
			assert(#gaps > 8 and sum / #gaps <= 2.4, `{#gaps} attacks, {sum / math.max(#gaps, 1)} apart`)
			assert(far > 12, `ends {far} from him`)
		end
	end,
}
