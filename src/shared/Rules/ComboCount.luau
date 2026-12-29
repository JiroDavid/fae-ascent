--!strict
-- how many blows in a row have landed. It ends when you are hurt or when nothing lands for a while
local ComboCount = {}

ComboCount.WINDOW = 3
-- from here on the weapon burns in the colour of its race
ComboCount.FIRE = 5

export type State = { hits: number, last: number, best: number }

function ComboCount.new(): State
	return { hits = 0, last = -math.huge, best = 0 }
end

-- how many it is at this moment
function ComboCount.value(state: State, now: number): number
	return if now - state.last <= ComboCount.WINDOW then state.hits else 0
end

function ComboCount.hit(state: State, now: number): number
	state.hits = ComboCount.value(state, now) + 1
	state.last = now
	state.best = math.max(state.best, state.hits)
	return state.hits
end

function ComboCount.reset(state: State)
	state.hits, state.last = 0, -math.huge
end

function ComboCount.lit(state: State, now: number): boolean
	return ComboCount.value(state, now) >= ComboCount.FIRE
end

-- what is left of the wait, 1 right after a blow and 0 when it runs out
function ComboCount.left(state: State, now: number): number
	return math.clamp(1 - (now - state.last) / ComboCount.WINDOW, 0, 1)
end

return ComboCount
