--!strict
-- buffs on players and curses on enemies, shields and the charge of an ultimate
-- a status lives in two attributes on the model: S_<stat> is how strong it is, S_<stat>_until is the server time it ends
local Status = {}

export type Stat = "damage" | "haste" | "armor" | "speed" | "weaken" | "expose" | "slow"
export type Effect = { stat: Stat, amount: number, time: number }

Status.STATS = { "damage", "haste", "armor", "speed", "weaken", "expose", "slow" } :: { Stat }
-- how long a shield holds before it fades
Status.SHIELD_TIME = 10
-- an ultimate fills by itself in this many seconds, landing blows makes it faster
Status.ULT_TIME = 90
Status.ULT_PER_HIT = 1.2
-- how close an ally has to be to share a heal, shield or buff
Status.TEAM_RANGE = 26
-- nothing gets stronger than this, so stacked buffs from several players stay fair
local CAP: { [string]: number } = {
	damage = 0.5,
	haste = 0.6,
	armor = 0.6,
	speed = 0.5,
	weaken = 0.6,
	expose = 0.5,
	slow = 0.7,
}

function Status.key(stat: string): (string, string)
	return `S_{stat}`, `S_{stat}_until`
end

-- how strong a status is now, 0 once it ran out
function Status.value(amount: number?, ends: number?, now: number): number
	if not amount or not ends or ends <= now then
		return 0
	end
	return amount
end

-- a second cast never weakens what is already there: the stronger amount stays and the time is whichever ends later
function Status.merge(
	stat: string,
	oldAmount: number?,
	oldEnds: number?,
	amount: number,
	ends: number,
	now: number
): (number, number)
	local current = Status.value(oldAmount, oldEnds, now)
	local strongest = math.min(CAP[stat] or 1, math.max(current, amount))
	local later = if current > 0 then math.max(oldEnds :: number, ends) else ends
	return strongest, later
end

-- what a shield soaks up of a blow: what is left of the shield and what still gets through
function Status.absorb(shield: number, damage: number): (number, number)
	local soaked = math.min(math.max(shield, 0), damage)
	return shield - soaked, damage - soaked
end

-- a blow on a player after armour, the attacker's weakness and the old guard bonus, never below a fifth
function Status.incoming(damage: number, armor: number, weaken: number, guard: number?): number
	local scale = (1 - armor) * (1 - weaken) * (1 + (guard or 0))
	return damage * math.max(0.2, scale)
end

-- the charge of an ultimate in percent after some seconds and a number of attacks that landed
function Status.charge(current: number, elapsed: number, landed: number): number
	return math.min(100, current + elapsed * 100 / Status.ULT_TIME + landed * Status.ULT_PER_HIT)
end

function Status.ready(charge: number?): boolean
	return (charge or 0) >= 100
end

return Status
