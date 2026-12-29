--!strict
-- how the burns of one player on one enemy run. A second blow never moves the next tick, so fast hits cannot starve a
-- fire: it only burns on for longer, and hotter when the new blow is stronger
local Burn = {}

Burn.EVERY = 1

-- ticks: the damage still to come, the next one first
export type Fire = { due: number, ticks: { number } }

-- ticks is what Combat.burn gives; stack is how many may burn at once
function Burn.add(fires: { Fire }, ticks: { number }, now: number, stack: number?)
	if #ticks == 0 then
		return
	end
	if #fires < math.max(1, stack or 1) then
		table.insert(fires, { due = now + Burn.EVERY, ticks = table.clone(ticks) })
		return
	end
	-- the one that would go out first is the one that is fed
	local least = fires[1]
	for _, fire in fires do
		if #fire.ticks < #least.ticks then
			least = fire
		end
	end
	for i, damage in ticks do
		least.ticks[i] = math.max(least.ticks[i] or 0, damage)
	end
end

-- the ticks that are due now; fires that went out are taken off the list
function Burn.step(fires: { Fire }, now: number): { number }
	local out = {}
	for i = #fires, 1, -1 do
		local fire = fires[i]
		while fire.ticks[1] and now >= fire.due do
			table.insert(out, table.remove(fire.ticks, 1) :: number)
			fire.due += Burn.EVERY
		end
		if not fire.ticks[1] then
			table.remove(fires, i)
		end
	end
	return out
end

return Burn
