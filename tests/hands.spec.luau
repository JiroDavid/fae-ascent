local Hands = require("../src/shared/Rules/Hands")
local BossFights = require("../src/shared/Data/BossFights")

local BOSS = { x = 10, z = 20, yaw = 0 }

local function move(more: { [string]: any }?): any
	local out: any = { side = "L", path = "fall", x = 10, z = -10, yaw = 0, off = 0, show = 1, blow = 2.4, open = 1.5 }
	for key, value in more or {} do
		out[key] = value
	end
	return out
end

return {
	["a blow of a hand is on its mark at the moment it lands, and lies there to be struck"] = function()
		local moves = { move() }
		for _, t in { 2.4, 3, 3.8 } do
			local pose = Hands.pose(moves, "L", BOSS, t)
			assert(math.abs(pose.x - 10) < 1e-6 and math.abs(pose.z + 10) < 1e-6, `{pose.x} {pose.z}`)
			assert(Hands.low(pose), `up at {t}`)
		end
		-- it hangs over the mark before, out of reach
		assert(not Hands.low(Hands.pose(moves, "L", BOSS, 2.1)))
		-- and is back beside the bell later
		local rest, after = Hands.rest("L", BOSS, 6), Hands.pose(moves, "L", BOSS, 6)
		assert(after.x == rest.x and after.y == rest.y)
	end,

	["a hand never jumps, also when the next blow takes it while it is still on the way"] = function()
		local moves = { move(), move({ x = 30, z = 5, show = 2.6, blow = 3.6, open = 0.3 }) }
		moves[3] = move({ side = "R", path = "sweep", x = 10, z = 20, show = 4, blow = 5.2 })
		for _, side in { "L", "R" } do
			local last = Hands.pose(moves, side, BOSS, 0)
			for i = 1, 8 * 60 do
				local t = i / 60
				local pose = Hands.pose(moves, side, BOSS, t)
				local breath = Hands.rest(side, BOSS, t)
				local step = math.sqrt((pose.x - last.x) ^ 2 + (pose.y - last.y) ^ 2 + (pose.z - last.z) ^ 2)
				assert(step < 9, `{side} moves {step} studs in one frame at {t}, rest {breath.y}`)
				last = pose
			end
		end
	end,

	["both hands of a clap shut on the mark"] = function()
		local moves = { move({ path = "clap" }), move({ path = "clap", side = "R" }) }
		local left, right = Hands.pose(moves, "L", BOSS, 2.4), Hands.pose(moves, "R", BOSS, 2.4)
		assert(math.abs(left.x - right.x) < 8 and left.x < right.x)
		local before = Hands.pose(moves, "R", BOSS, 2.1)
		assert(before.x - 10 > 18, `{before.x}`)
	end,

	["the sweep crosses the middle as its blow lands"] = function()
		local moves = { move({ path = "sweep", side = "R", x = BOSS.x, z = BOSS.z }) }
		local before = Hands.pose(moves, "R", BOSS, 2.24)
		local after = Hands.pose(moves, "R", BOSS, 2.64)
		assert(before.x > BOSS.x + 15 and after.x < BOSS.x - 15, `{before.x} {after.x}`)
	end,

	["a mark is kept inside of the arena, and a front one between the bell and its man"] = function()
		local x, z = Hands.spot("under", BOSS, 500, 20, 10, 20, 72)
		assert(math.abs(x - 78) < 1e-6 and math.abs(z - 20) < 1e-6, `{x} {z}`)
		local fx, fz = Hands.spot("front", BOSS, 10, -80, 10, 20, 72)
		assert(math.abs(fx - 10) < 1e-6 and math.abs(fz + 4) < 1e-6, `{fx} {fz}`)
	end,

	["a hand falls slack after its share and comes back"] = function()
		local bars = Hands.new()
		assert(not Hands.hit(bars, "L", Hands.SHARE / 2, 1))
		assert(Hands.hit(bars, "L", Hands.SHARE / 2, 2))
		assert(Hands.limp(bars, "L", 3) and not Hands.limp(bars, "R", 3))
		assert(not Hands.hit(bars, "L", 1, 3))
		assert(not Hands.limp(bars, "L", 2 + Hands.LIMP))
		assert(bars.left.L == 1)
	end,

	["every aimed blow of the Toll is warned long enough to get out of it"] = function()
		for id, attack in BossFights.drowned_toll.attacks do
			for index, strike in attack.strikes :: { any } do
				if strike.aim then
					local shape = strike.shape or attack.shape
					local out = if shape.kind == "circle" then shape.radius else (shape.length + shape.back) / 2
					local need = 0.3 + (out + 1) / 18
					assert(strike.warn >= need, `{id} {index}: warned {strike.warn}, needs {need}`)
					assert(strike.warn <= strike.at, `{id} {index}: warned before it begins`)
				end
			end
		end
	end,
}
