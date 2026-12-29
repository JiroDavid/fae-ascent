--!strict
-- how long a player staggers when an enemy hits him. No enemy and no group can hold anybody longer than MOST without a
-- chance to get away (docs/combat/QUALITY_BAR.md, rule 10)
local Hurt = {}

Hurt.TIMES = { light = 0.25, heavy = 0.5 } :: { [string]: number }
Hurt.MOST = 1
-- once that is used up nothing staggers him for this long, and a pause as long gives all of it back
Hurt.REST = 1.5

export type State = { used: number, til: number }

function Hurt.new(): State
	return { used = 0, til = -math.huge }
end

-- seconds of stagger this blow gives, from now on
function Hurt.take(state: State, blow: string, now: number): number
	if now - state.til >= Hurt.REST then
		state.used = 0
	end
	local from = math.max(now, state.til)
	local more = math.min(now + Hurt.TIMES[blow] - from, Hurt.MOST - state.used)
	if more <= 0.01 then
		return 0
	end
	state.used += more
	state.til = from + more
	return state.til - now
end

return Hurt
