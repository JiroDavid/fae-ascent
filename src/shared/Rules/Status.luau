--!strict
-- buffs on players and curses on enemies, and shields
-- a status lives in two attributes on the model: S_<stat> is how strong it is, S_<stat>_until is the server time it ends
local Status = {}

export type Stat = "damage" | "haste" | "armor" | "speed" | "weaken" | "expose" | "slow"
export type Effect = { stat: Stat, amount: number, time: number }

Status.STATS = { "damage", "haste", "armor", "speed", "weaken", "expose", "slow" } :: { Stat }
-- how long a shield holds before it fades
Status.SHIELD_TIME = 10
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

export type Layer = { amount: number, ends: number }

-- another cast of the same stat. Every cast keeps its own end: a weak one never makes a strong one last longer, it
-- waits underneath and shows when the strong one is over. What can never show any more is thrown away
function Status.add(layers: { Layer }, stat: string, amount: number, ends: number, now: number): { Layer }
	local new = { amount = math.min(CAP[stat] or 1, amount), ends = ends }
	local out: { Layer } = {}
	for _, layer in layers do
		if layer.ends <= now or (layer.amount <= new.amount and layer.ends <= new.ends) then
			continue
		end
		if layer.amount >= new.amount and layer.ends >= new.ends then
			new.ends = now
		end
		table.insert(out, layer)
	end
	if new.ends > now then
		table.insert(out, new)
	end
	return out
end

-- the strongest cast that still runs, nothing when all are over
function Status.top(layers: { Layer }, now: number): Layer?
	local best: Layer? = nil
	for _, layer in layers do
		if layer.ends > now and (not best or layer.amount > best.amount) then
			best = layer
		end
	end
	return best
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

return Status
