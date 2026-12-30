--!strict
-- the server's own count of the stamina moves cost. Sprinting, gliding and dashing are spent on the player's machine
-- (Movement.client), which is why this can only ever be fuller than the bar on screen, never emptier
local Stamina = {}

Stamina.MAX = 100
-- this much comes back a second, after resting this long. Movement.client fills its bar with the same
Stamina.RATE = 24
Stamina.REST = 0.8
-- a request that arrives a moment early may borrow this much; the debt is kept, so it never adds up
local GRACE = 4

-- more: how much faster it fills just now, see hurry
export type Ledger = { left: number, at: number, more: number? }

function Stamina.new(): Ledger
	return { left = Stamina.MAX, at = -math.huge }
end

function Stamina.value(ledger: Ledger, now: number): number
	local rested = math.max(0, now - ledger.at - Stamina.REST)
	return if ledger.at == -math.huge
		then Stamina.MAX
		else math.min(Stamina.MAX, ledger.left + rested * Stamina.RATE * (ledger.more or 1))
end

-- from now on it fills this many times as fast
function Stamina.hurry(ledger: Ledger, more: number, now: number)
	if ledger.at ~= -math.huge and now - ledger.at > Stamina.REST then
		ledger.left, ledger.at = Stamina.value(ledger, now), now - Stamina.REST
	end
	ledger.more = more
end

function Stamina.can(ledger: Ledger, cost: number, now: number): boolean
	return cost <= 0 or Stamina.value(ledger, now) + GRACE >= cost
end

function Stamina.spend(ledger: Ledger, cost: number, now: number)
	if cost > 0 then
		ledger.left, ledger.at = Stamina.value(ledger, now) - cost, now
	end
end

-- what is left of a cost after the skill tree's stamina bonus, the same as effort() in Movement.client
function Stamina.effort(bonus: number): number
	return 1 - math.min(0.6, bonus)
end

return Stamina
