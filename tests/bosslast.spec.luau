-- the view on a dying boss: from wherever the player stood, body and player are in the picture and neither hides the other
local HallPlan = require("../lab/server/HallPlan")
local BossEnd = require("../src/shared/Rules/BossEnd")
local BossKeep = require("../src/shared/Rules/BossKeep")
local BossLast = require("../src/shared/Rules/BossLast")
local Mobs = require("../src/shared/Data/Mobs") :: any

local tests = {}
local FOV = 70

local function scene(kind: string, away: number, round: number, aspect: number?): BossLast.Scene
	local row = Mobs[kind]
	local a = math.rad(round)
	local x, z = math.sin(a), -math.cos(a)
	return {
		body = { x = 0, z = 0 },
		floor = 0,
		high = row.height,
		wide = row.radius * 2,
		player = { x = x * away, z = z * away },
		-- low behind the hero, as in a fight
		lens = { x = x * (away + 12) + z * 3, z = z * (away + 12) - x * 3 },
		fov = FOV,
		aspect = aspect or 16 / 9,
		hall = if row.fight and row.fight.fixed then { x = 0, z = -1, past = 1.2 - row.fight.closed.front } else nil,
	}
end

local kinds = {}
for kind in BossEnd.ROWS do
	assert(Mobs[kind], kind)
	table.insert(kinds, kind)
end
table.sort(kinds)

tests["for every boss the body and the player are in the picture, and nothing covers the body"] = function()
	for _, kind in kinds do
		local fixed = Mobs[kind].fight and Mobs[kind].fight.fixed
		for _, aspect in { 4 / 3, 16 / 9 } do
			for _, away in { 0, 2, 3.5, 6, 10, 18 } do
				for round = 0, 330, 30 do
					if fixed and (math.abs((round + 180) % 360 - 180) > 60 or away < 10) then
						continue
					end
					local s = scene(kind, away, round, aspect)
					local place = BossLast.places(s)[1]
					local why = `{kind} {away} {round} {place.side}`
					local body, man = BossLast.hidden(s, place)
					-- between the legs of a giant one of the two is always a little before the other
					local inside = away < BossLast.reach(s.high, s.wide)
					assert(body <= (if inside then 0.25 else 0.15), `{why} body {body}`)
					assert(man <= 0.35 or away < BossLast.reach(s.high, s.wide) + 2, `{why} player {man}`)
					assert(BossLast.fills(s, place, place.look.y) <= 1, why)
					assert(BossLast.fills(s, place, place.low) <= 1, why)
					assert(math.abs(place.side) >= 50 and math.abs(place.side) <= 140, why)
				end
			end
		end
	end
end

tests["the old view from behind him did cover the witch"] = function()
	local s = scene("bramble_witch_new", 3, 0)
	assert(BossLast.hidden(s, { x = 0, z = -14 }) > 0.4)
end

tests["the lens is higher than the hero and goes further up for a giant"] = function()
	local low = BossLast.places(scene("bramble_witch_new", 3, 0))[1]
	local high = BossLast.places(scene("assayer", 14, 0))[1]
	assert(low.y >= 3.4 and high.y > low.y)
end

tests["of two good sides it takes the one the lens is on"] = function()
	local s = scene("vaelith", 5, 0)
	for _, side in { 12, -12 } do
		s.lens = { x = side, z = -12 }
		assert(BossLast.places(s)[1].x * side > 0, tostring(side))
	end
end

tests["somebody else before the body sends it to the other side"] = function()
	local s = scene("vaelith", 5, 0)
	local first = BossLast.places(s)[1]
	s.others = { { x = first.x * 0.4, z = first.z * 0.4 } }
	local now = BossLast.places(s)[1]
	assert(BossLast.hidden(s, now) <= 0.12 and BossLast.hidden(s, first) > 0.12)
end

tests["the lens stays in the hall of the Assayer, before its block and inside of the floor"] = function()
	local closed = Mobs.assayer.fight.closed
	local box = BossKeep.box(closed, HallPlan.arena)
	for round = -60, 60, 15 do
		for _, away in { 10, 16, 30 } do
			local places = BossLast.places(scene("assayer", away, round))
			assert(#places > 0)
			for _, place in places do
				assert(BossKeep.free(box, place.x, place.z, 1), `{round} {away}`)
			end
			local best = places[1]
			assert(math.sqrt(best.x ^ 2 + best.z ^ 2) < HallPlan.floor, `{round} {away} {best.x} {best.z}`)
		end
	end
end

tests["a wall on one side leaves other places, nearer ones too"] = function()
	local places = BossLast.places(scene("antler_king", 6, 0))
	local left, near = false, false
	local best = places[1]
	for _, place in places do
		left = left or place.x * best.x < 0
		near = near or (place.side == best.side and place.x ^ 2 + place.z ^ 2 < (best.x ^ 2 + best.z ^ 2) * 0.8)
	end
	assert(left and near)
end

tests["the mouse has the view back at once, walking only after a moment"] = function()
	assert(BossLast.ends(0.1, 0.05, false) == "hand")
	assert(BossLast.ends(3, 0, true) == "hand")
	assert(BossLast.ends(3, 3.3, false) == nil)
	assert(BossLast.ends(0.5, 0.8, true) == nil and BossLast.ends(0.9, 1.2, true) == "acts")
	assert(BossLast.EASE == 0.5 and BossLast.BACK < BossLast.EASE)
end

tests["it waits for the finisher and for a resting hand, and does not come back to a hand that took it"] = function()
	assert(BossLast.goes(1, 4, false, true, 0))
	assert(not BossLast.goes(1, 4, true, false, 0), "a finisher")
	assert(not BossLast.goes(0, 4, false, false, 0), "a moving mouse")
	assert(not BossLast.goes(1, 1, false, false, 0), "nothing left to see")
	assert(not BossLast.goes(1, 4, false, true, 1) and BossLast.goes(1, 4, false, false, 1))
	assert(not BossLast.goes(1, 4, false, false, 2))
end

tests["a seat is whole while he sleeps, cut as he stands, and cut long ago for whoever comes late"] = function()
	assert(BossKeep.cut("asleep", nil, 0, 100) == nil)
	assert(BossKeep.cut("on", 100, 2, 101) == nil)
	assert(math.abs((BossKeep.cut("on", 100, 2, 103) :: number) - 102.2) < 1e-9)
	for _, stage in { "on", "home", "over" } do
		assert(BossKeep.cut(stage, nil, 0, 100) == 0, stage)
	end
end

return tests
