--!strict
-- where the name of a boss stands on the screen and for how long, without the engine. Pixels, from the left and from
-- below the top bar (as in Rules/HudLayout). client/BossTitle draws it
local HudLayout = require("./HudLayout")

local BossCard = {}

export type Box = { x: number, y: number, w: number, h: number }
export type Spot = { number }

-- it fades in for this long, and then it can be read for at least this long, whatever the view does
BossCard.COMES, BossCard.READ = 0.4, 1.8

-- shares of the screen for its middle, the best first. For the entrance it stands left of the boss and goes up from the
-- map, then to the right of it; for the end it stands in the middle
local ASIDE: { Spot }, STRUCK: { Spot } =
	{}, {
		{ 0.5, 0.72 },
		{ 0.5, 0.82 },
		{ 0.5, 0.16 },
		{ 0.24, 0.72 },
		{ 0.76, 0.72 },
		{ 0.24, 0.2 },
		{ 0.76, 0.2 },
	}
for y = 72, 36, -3 do
	table.insert(ASIDE, { 0.27, y / 100 })
end
table.insert(ASIDE, { 0.5, 0.6 })
BossCard.ASIDE, BossCard.STRUCK = ASIDE, STRUCK

-- seconds it still stays when the view is given back this long after it came
function BossCard.stays(since: number): number
	return math.max(BossCard.COMES + BossCard.READ - since, 0)
end

-- what of the HUD holds the lower edge, with a little air round it
function BossCard.hud(wide: number, tall: number): { Box }
	local keys = HudLayout.keys(wide, tall)
	local out = {}
	for _, box in { keys.map, keys.place, keys.sword, keys.skills } do
		table.insert(out, { x = box.x - 8, y = box.y - 8, w = box.w + 16, h = box.h + 16 })
	end
	return out
end

-- its corner for a spot, never out of the screen
function BossCard.at(spot: Spot, wide: number, tall: number, w: number, h: number): (number, number)
	return math.clamp(spot[1] * wide - w / 2, 8, math.max(wide - w - 8, 8)),
		math.clamp(spot[2] * tall - h / 2, 8, math.max(tall - h - 8, 8))
end

-- the share of it that lies on one of these
function BossCard.covers(x: number, y: number, w: number, h: number, boxes: { Box }): number
	local most = 0
	for _, box in boxes do
		local across = math.min(x + w, box.x + box.w) - math.max(x, box.x)
		local down = math.min(y + h, box.y + box.h) - math.max(y, box.y)
		if across > 0 and down > 0 then
			most += across * down
		end
	end
	return most / (w * h)
end

-- the first spot that is clear, else the one that hides least
function BossCard.spot(spots: { Spot }, wide: number, tall: number, w: number, h: number, boxes: { Box }): Spot
	local best, least = spots[1], math.huge
	for _, spot in spots do
		local x, y = BossCard.at(spot, wide, tall, w, h)
		local share = BossCard.covers(x, y, w, h, boxes)
		if share < least - 0.01 or (share == 0 and least > 0) then
			best, least = spot, share
		end
	end
	return best
end

return BossCard
