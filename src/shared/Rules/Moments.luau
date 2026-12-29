--!strict
-- what speaks first at the top of the screen when much happens at once: the victory, the new level, the new skill, then
-- everything else. One at a time
export type Kind = "card" | "level" | "skill" | "news"
export type Moment = {
	kind: Kind,
	-- a newer one with the same key takes the place of the one that still waits
	key: string?,
	-- when nobody wants to hear it any more
	till: number?,
}

local Moments = {}
Moments.RANK = { card = 1, level = 2, skill = 3, news = 4 } :: { [Kind]: number }
-- news that lost less than this when something better came is over, not said again
Moments.REST = 2
-- news older than this is not told any more, or a long fight would be followed by a row of old tips
Moments.STALE = 15

function Moments.add(waiting: { any }, one: Moment)
	if one.key then
		for i, other in waiting do
			if other.key == one.key then
				waiting[i] = one
				return
			end
		end
	end
	table.insert(waiting, one)
end

function Moments.forget(waiting: { any }, now: number)
	for i = #waiting, 1, -1 do
		local till = waiting[i].till
		if till and now > till then
			table.remove(waiting, i)
		end
	end
end

-- the best one, and among equals the one that has waited longest. What cannot be shown now (`held`) lets others pass
function Moments.first(waiting: { any }, held: ((any) -> boolean)?): number?
	local best: number? = nil
	for i, one in waiting do
		if held and held(one) then
			continue
		end
		if not best or Moments.RANK[one.kind :: Kind] < Moments.RANK[waiting[best].kind :: Kind] then
			best = i
		end
	end
	return best
end

-- only news makes way while it is being read
function Moments.cuts(current: Kind, waiting: { any }, held: ((any) -> boolean)?): boolean
	local best = Moments.first(waiting, held)
	return current == "news" and best ~= nil and waiting[best].kind ~= "news"
end

return Moments
