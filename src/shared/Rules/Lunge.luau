--!strict
-- the way an attack carries the body (dash in the timeline of a kit). It is walked on the attacker's own machine, which
-- knows walls and bodies at that moment; he says where it ends, the server looks whether that is possible and passes it
-- on with its start, and everybody else walks the body to the same point while the clip dashes (Rules/Remote)
local Lunge = {}

-- studs the server sees a fast body behind where it is, and what the end may be off by
Lunge.SLACK = 14
-- seconds before the dash is due that word of it may arrive, and how old it may be to be drawn
Lunge.EARLY, Lunge.OLD = 0.3, 0.4

export type Ask = {
	-- the timeline of the move, which beat of it and which was the last one told of
	timeline: { any }?,
	index: unknown,
	last: number,
	-- where it ends, and where the server sees the body
	to: { unknown },
	from: { number },
	-- seconds since the move began, and how long it goes on
	time: number,
	length: number,
}

-- the seconds the dash takes, nothing when it cannot be
function Lunge.check(ask: Ask): number?
	local index = ask.index
	if type(index) ~= "number" or index % 1 ~= 0 or index <= ask.last then
		return nil
	end
	local event = ask.timeline and ask.timeline[index]
	if not event or not event.dash or ask.time < -Lunge.EARLY or ask.time > ask.length + Lunge.EARLY then
		return nil
	end
	-- a number on the timeline is known without the clip
	if type(event.at) == "number" and ask.time < event.at - Lunge.EARLY then
		return nil
	end
	local d = {}
	for i = 1, 3 do
		local n = ask.to[i]
		if type(n) ~= "number" or n ~= n or math.abs(n) > 1e6 then
			return nil
		end
		d[i] = n - ask.from[i]
	end
	if math.sqrt(d[1] ^ 2 + d[3] ^ 2) > event.dash + Lunge.SLACK or math.abs(d[2]) > Lunge.SLACK then
		return nil
	end
	return event.over or 0
end

return Lunge
