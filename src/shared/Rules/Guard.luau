--!strict
-- the guard of every weapon: how much of a blow gets through, how fresh it has to be to be perfect, how long it can be
-- held and how far round it covers. Times are the server clock in seconds
local Guard = {}

export type Spec = {
	-- the share of the damage a blow still does
	through: number,
	-- a blow this soon after the press is thrown back
	perfect: number,
	-- held longer than this it covers nothing until it is raised again
	hold: number,
	-- the blow has to come from where the dot with the way the body faces is at least this
	front: number,
}

-- a shield covers long and well, the rest only for a moment: heavy weapons stop more, light ones are quicker to use
Guard.SPECS = {
	sword_shield = { through = 0.2, perfect = 0.3, hold = math.huge, front = 0.2 },
	greatsword = { through = 0.4, perfect = 0.2, hold = 1, front = 0.35 },
	light_greatsword = { through = 0.45, perfect = 0.2, hold = 0.9, front = 0.35 },
	hammer = { through = 0.4, perfect = 0.18, hold = 1, front = 0.35 },
	umbrella = { through = 0.4, perfect = 0.2, hold = 1, front = 0.3 },
	spear = { through = 0.5, perfect = 0.2, hold = 0.9, front = 0.35 },
	scythe = { through = 0.5, perfect = 0.2, hold = 0.8, front = 0.35 },
	blade = { through = 0.5, perfect = 0.2, hold = 0.8, front = 0.35 },
	katana = { through = 0.5, perfect = 0.22, hold = 0.7, front = 0.35 },
	fan = { through = 0.55, perfect = 0.22, hold = 0.7, front = 0.35 },
	rapier = { through = 0.55, perfect = 0.22, hold = 0.6, front = 0.35 },
	claws = { through = 0.6, perfect = 0.22, hold = 0.6, front = 0.35 },
	dual_blades = { through = 0.55, perfect = 0.22, hold = 0.6, front = 0.35 },
} :: { [string]: Spec }

-- how much earlier than it arrived a press or a release may claim to have been made. A blow waits this long for a press
-- that is still on its way
Guard.CLAMP = 0.1
-- a raise this soon after the last one is never perfect, and a short guard does not get its time back
Guard.REST = 0.8

-- from: when this raise began. since: what the hold is counted from. till: when it was let go. tried: the last raise
export type State = { from: number?, since: number?, till: number?, dull: boolean?, tried: number? }

function Guard.of(weapon: string?): Spec?
	return Guard.SPECS[weapon or ""]
end

-- how long a blow waits for a press: as long as one takes to get here, so a clean line feels no wait at all.
-- ping is the round trip in seconds
function Guard.grace(ping: number): number
	return math.clamp(ping / 2 + 0.02, 0, Guard.CLAMP)
end

-- the time a client says, never later than it arrived and never more than CLAMP before
function Guard.stamp(said: unknown, now: number): number
	if type(said) ~= "number" or said ~= said then
		return now
	end
	return math.clamp(said, now - Guard.CLAMP, now)
end

function Guard.up(state: State): boolean
	return state.from ~= nil and state.till == nil
end

function Guard.raise(state: State, at: number)
	if Guard.up(state) then
		return
	end
	local dull = state.tried ~= nil and at - state.tried <= Guard.REST
	state.since = if dull then state.since or at else at
	state.from, state.till, state.dull, state.tried = at, nil, dull, at
end

function Guard.lower(state: State, at: number)
	if Guard.up(state) then
		state.till = at
	end
end

-- what the guard does to a blow that landed at this moment: nothing, "blocked" or "perfect"
function Guard.judge(spec: Spec, state: State, at: number): string?
	local from, since = state.from, state.since
	if not from or not since or at < from or (state.till and at > state.till) or at - since > spec.hold then
		return nil
	end
	return if not state.dull and at - from < spec.perfect then "perfect" else "blocked"
end

return Guard
