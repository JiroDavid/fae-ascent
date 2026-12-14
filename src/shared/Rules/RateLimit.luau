--!strict
local RateLimit = {}

-- times holds the accepted requests still inside the window
function RateLimit.allow(times: { number }, now: number, limit: number, window: number): boolean
	while times[1] and now - times[1] >= window do
		table.remove(times, 1)
	end
	if #times >= limit then
		return false
	end
	table.insert(times, now)
	return true
end

return RateLimit
