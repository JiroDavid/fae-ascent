-- the name of a boss: long enough to be read, and never on the map, the sword or the body
local BossCard = require("../src/shared/Rules/BossCard")
local BossEnd = require("../src/shared/Rules/BossEnd")
local BossLast = require("../src/shared/Rules/BossLast")
local Mobs = require("../src/shared/Data/Mobs") :: any

local tests = {}
local SIZES =
	{ { 800, 600 }, { 1024, 576 }, { 1280, 720 }, { 1440, 850 }, { 1920, 1080 }, { 2560, 1440 }, { 3440, 1440 } }

local function share(
	spot: BossCard.Spot,
	wide: number,
	tall: number,
	w: number,
	h: number,
	boxes: { BossCard.Box }
): number
	local x, y = BossCard.at(spot, wide, tall, w, h)
	assert(x >= 0 and y >= 0 and x + w <= wide and y + h <= tall)
	return BossCard.covers(x, y, w, h, boxes)
end

tests["the card can be read for 1.8 seconds however early the view is given back"] = function()
	for _, since in { 0, 0.3, 0.5, 1, 2 } do
		assert(since + BossCard.stays(since) - BossCard.COMES >= 1.8 - 1e-9, tostring(since))
	end
	assert(BossCard.stays(3) == 0)
end

tests["the entrance card is clear of the map and of the rest of the hud"] = function()
	for _, size in SIZES do
		local wide, tall = size[1], size[2] - 58
		for _, w in { 320, 380, 520 } do
			local hud = BossCard.hud(size[1], size[2])
			local spot = BossCard.spot(BossCard.ASIDE, wide, tall, w, 87, hud)
			assert(share(spot, wide, tall, w, 87, hud) == 0, `{size[1]} {size[2]} {w}`)
		end
	end
end

tests["the struck name leaves the body"] = function()
	for _, size in SIZES do
		local wide, tall = size[1], size[2] - 58
		local hud = BossCard.hud(size[1], size[2])
		-- lying low in the middle, as the witch did, and a giant that fills the middle
		for _, box in
			{
				{ x = wide * 0.38, y = tall * 0.55, w = wide * 0.24, h = tall * 0.35 },
				{ x = wide * 0.3, y = tall * 0.25, w = wide * 0.35, h = tall * 0.55 },
			}
		do
			local all = { box }
			table.move(hud, 1, #hud, 2, all)
			local spot = BossCard.spot(BossCard.STRUCK, wide, tall, 420, 87, all)
			assert(share(spot, wide, tall, 420, 87, { box }) < 0.02, `{size[1]} {spot[1]} {spot[2]}`)
		end
	end
end

tests["with nothing in its way it stays low in the middle"] = function()
	local spot = BossCard.spot(BossCard.STRUCK, 1920, 1022, 420, 87, {})
	assert(spot[1] == 0.5 and spot[2] == 0.72)
end

tests["one place, chosen for where the body will lie and the view will end, is clear for every boss"] = function()
	for kind in BossEnd.ROWS do
		local row = Mobs[kind]
		for _, size in SIZES do
			local wide, tall = size[1], size[2] - 58
			for _, away in { 3, 8, 14 } do
				local aspect = size[1] / size[2]
				local place = BossLast.places({
					body = { x = 0, z = 0 },
					floor = 0,
					high = row.height,
					wide = row.radius * 2,
					player = { x = 0, z = -away },
					lens = { x = 3, z = -away - 12 },
					fov = 70,
					aspect = aspect,
				})[1]
				local reach = BossLast.reach(row.height, row.radius * 2)
				local a, b, c, d =
					BossLast.box(place, place.low, 70, aspect, { x = 0, z = 0 }, reach, 0, row.height * 0.4)
				assert(a and a > -0.1 and c < 1.1 and b > 0 and d < 1.1, `{kind} {away} {a} {b} {c} {d}`)
				local body = { x = a * size[1], y = b * size[2] - 58, w = (c - a) * size[1], h = (d - b) * size[2] }
				local boxes = BossCard.hud(size[1], size[2])
				table.insert(boxes, body)
				local w = #row.name * 23 + 24
				local spot = BossCard.spot(BossCard.STRUCK, wide, tall, w, 87, boxes)
				assert(share(spot, wide, tall, w, 87, { body }) < 0.1, `{kind} {size[1]} {away} {spot[1]} {spot[2]}`)
			end
		end
	end
end

return tests
