--!strict
-- keeps the statistics honest: some things count once in a lifetime, and what happens all the time is added up and sent
-- in one piece, because Roblox only takes so many events a minute
local Tally = {}

export type Sums = { [string]: { amount: number, times: number } }

-- true only the first time for this key
function Tally.first(seen: { [string]: boolean }, key: string): boolean
	if seen[key] then
		return false
	end
	seen[key] = true
	return true
end

function Tally.add(sums: Sums, key: string, amount: number)
	local sum = sums[key] or { amount = 0, times = 0 }
	sums[key] = sum
	sum.amount += amount
	sum.times += 1
end

-- everything so far, and starts again from nothing
function Tally.drain(sums: Sums): Sums
	local out: Sums = {}
	for key, sum in table.clone(sums) do
		out[key] = sum
		sums[key] = nil
	end
	return out
end

return Tally
