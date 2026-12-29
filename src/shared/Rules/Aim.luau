--!strict
-- aim mode: hold a key, the world loses its colour, then a quick shot or a shadow strike at the chosen enemy. The
-- client only says which enemy it means; State is what the server knows and it decides everything else.
local Aim = {}

-- the longest it can be held, and the time in and out of it on screen
Aim.LONGEST, Aim.IN, Aim.OUT = 2.5, 0.1, 0.18
-- stamina a second while it is held
Aim.DRAIN = 14
-- seconds after letting go until it can be held again
Aim.REST = 0.4
-- how much later than it should a request may still arrive
local GRACE = 0.35

export type Kind = "shot" | "strike"
export type Way = {
	range: number,
	cost: number,
	cooldown: number,
	multiplier: number,
	-- seconds from the press to the blow
	delay: number,
	react: string,
}
Aim.WAYS = {
	shot = { range = 70, cost = 8, cooldown = 0.45, multiplier = 1.4, delay = 0.06, react = "heavy" },
	strike = { range = 32, cost = 22, cooldown = 1.2, multiplier = 2.6, delay = 0.22, react = "heavy" },
} :: { [string]: Way }

-- the strike ends this far in front of its victim, and the server wants to see the body at most this far away
Aim.ARM, Aim.ARRIVED = 4, 10

export type State = { since: number?, rested: number, due: { [string]: number }, shots: number }

function Aim.new(): State
	return { since = nil, rested = -math.huge, due = {}, shots = 0 }
end

function Aim.holding(state: State, now: number): boolean
	local since = state.since
	return since ~= nil and now - since <= Aim.LONGEST + GRACE
end

-- held longer than possible and never let go: it still has to be ended and paid
function Aim.expired(state: State, now: number): boolean
	return state.since ~= nil and not Aim.holding(state, now)
end

function Aim.begin(state: State, now: number, grace: number?): boolean
	if state.since then
		return Aim.holding(state, now)
	elseif state.rested - now > (grace or 0) then
		return false
	end
	state.since = now
	return true
end

-- how long it was held, which is what it costs
function Aim.finish(state: State, now: number): number
	local since = state.since
	if not since then
		return 0
	end
	state.since, state.rested = nil, now + Aim.REST
	return math.min(now - since, Aim.LONGEST)
end

-- dx, dy, dz is where the enemy is seen from the attacker, -z ahead; slack is how far it may have run meanwhile.
-- says why not, or nothing when it is allowed
function Aim.refuse(state: State, kind: string, now: number, dx: number, dy: number, dz: number, slack: number): string?
	local way = Aim.WAYS[kind]
	if not way then
		return "kind"
	elseif not Aim.holding(state, now) then
		return "not aiming"
	elseif (state.due[kind] or -math.huge) - now > 0.1 then
		return "too soon"
	end
	local far = math.sqrt(dx * dx + dy * dy + dz * dz)
	-- a place that is not a number fails every test but this one
	if not (far <= way.range + slack) then
		return "too far"
	elseif far > 6 and -dz < far * 0.2 then
		return "behind"
	end
	return nil
end

-- the next one counts from when this one was due, so being early never adds up
function Aim.use(state: State, kind: string, now: number)
	state.due[kind] = math.max(now, state.due[kind] or -math.huge) + Aim.WAYS[kind].cooldown
	state.shots += 1
end

function Aim.damage(kind: string, power: number, attack: number, bonus: number, scale: number): number
	return math.floor(Aim.WAYS[kind].multiplier * (power + attack) * (1 + bonus) * scale)
end

-- where a strike goes from one place to another: stops at arm's length, stays where it is when it is already there
function Aim.path(distance: number): number
	return math.max(0, distance - Aim.ARM)
end

-- the choice of the crosshair. seen are places in the camera's space { x, y, z } with -z ahead; kept is the one chosen
-- before, which only loses to a clearly better one
function Aim.pick(seen: { { number } }, range: number, kept: number?): number?
	local best: number?, least = nil, math.huge
	for i, at in seen do
		local ahead = -at[3]
		local far = math.sqrt(at[1] ^ 2 + at[2] ^ 2 + at[3] ^ 2)
		if ahead > 0 and far <= range then
			local angle = math.deg(math.atan2(math.sqrt(at[1] ^ 2 + at[2] ^ 2), ahead))
			local score = angle + far * 0.05 - (if i == kept then 2.5 else 0)
			if angle <= 18 and score < least then
				best, least = i, score
			end
		end
	end
	return best
end

return Aim
