--!strict
-- what a relic (Data/Relics) does: its rank, whether it is worn and what its one trait adds to a blow, a perfect block
-- or a defeat. Only plain swings and charges count: skills stay what they were
local Relics = require("../Data/Relics")
local Progression = require("./Progression")

export type Blow = { count: number, ender: boolean, heavy: boolean, unhurt: boolean }
export type Effects = {
	bleed: number?,
	push: number?,
	slow: number?,
	weaken: number?,
	expose: number?,
	root: number?,
	armor: number?,
	heal: number?,
	speed: number?,
}
export type Chain = { count: number, last: number }

local Relic = {}

Relic.RANKS = 5
-- blows count as in a row while no more than this lies between them
Relic.CHAIN = 3
Relic.ROOT_EVERY = 6
Relic.BLEED_TICKS = 3
Relic.TIMES = { slow = 2, weaken = 4, expose = 4, armor = 3, speed = 4 }

function Relic.rank(p: Progression.Profile, kind: string): number
	return math.min(Relic.RANKS, p.book.relics[kind] or 0)
end

-- the relic he carries, "" when none
function Relic.worn(p: Progression.Profile): string
	local kind = p.book.worn
	return if Relics[kind] and Relic.rank(p, kind) > 0 then kind else ""
end

-- "" puts it away. Says whether anything changed
function Relic.wear(p: Progression.Profile, kind: unknown): boolean
	if type(kind) ~= "string" or kind == p.book.worn then
		return false
	end
	if kind ~= "" and (not Relics[kind] or Relic.rank(p, kind) == 0) then
		return false
	end
	p.book.worn = kind
	return true
end

function Relic.value(kind: string, rank: number): number
	return Relics[kind].values[math.clamp(rank, 1, Relic.RANKS)]
end

-- the trait in words, at this rank
function Relic.words(kind: string, rank: number): string
	local relic = Relics[kind]
	local value = Relic.value(kind, rank)
	local whole = relic.trait == "push" or relic.trait == "root"
	local said = if whole then `{value}` else `{math.floor(value * 1000 + 0.5) / 10}%`
	return (string.gsub(relic.words, "%%s", (string.gsub(said, "%%", "%%%%"))))
end

-- counts one blow on one enemy and says which in a row it is
function Relic.chain(chain: Chain, now: number): number
	chain.count = if now - chain.last <= Relic.CHAIN then chain.count + 1 else 1
	chain.last = now
	return chain.count
end

function Relic.blow(kind: string, rank: number, blow: Blow): Effects
	local trait, value = Relics[kind].trait, Relic.value(kind, rank)
	if trait == "bleed" and blow.count % 3 == 0 then
		return { bleed = value }
	elseif trait == "push" and blow.heavy then
		return { push = value }
	elseif trait == "weaken" and blow.heavy then
		return { weaken = value }
	elseif trait == "expose" and blow.ender then
		return { expose = value }
	elseif trait == "slow" and blow.unhurt then
		return { slow = value }
	end
	return {}
end

function Relic.parried(kind: string, rank: number): Effects
	local trait, value = Relics[kind].trait, Relic.value(kind, rank)
	if trait == "root" then
		return { root = value }
	elseif trait == "bark" then
		return { armor = value }
	end
	return {}
end

function Relic.killed(kind: string, rank: number): Effects
	local trait, value = Relics[kind].trait, Relic.value(kind, rank)
	if trait == "mend" then
		return { heal = value }
	elseif trait == "quicken" then
		return { speed = value }
	end
	return {}
end

return Relic
