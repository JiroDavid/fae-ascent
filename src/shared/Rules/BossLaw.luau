--!strict
-- the rules of The Assayer's kind: for a while after the warning something is forbidden, and only who did it is struck.
-- An attack carries the window (law), its strike says it only lands on those (Data/BossFights)
local BossLaw = {}

export type Law = {
	-- "still": nobody may move. "hold": nobody may strike
	kind: string,
	from: number,
	to: number,
}
export type State = {
	anchor: { [any]: { number } },
	broke: { [any]: boolean },
}

-- seconds after the window opens before standing still counts, a finger is slow
BossLaw.GRACE = 0.25
-- studs somebody may still drift
BossLaw.STEP = 2.5
-- what the breaker loses of his whole health
BossLaw.SHARE = 0.4

function BossLaw.new(): State
	return { anchor = {}, broke = {} }
end

-- where somebody is, t seconds into the attack. True the moment he breaks the law
function BossLaw.seen(state: State, law: Law, who: any, t: number, x: number, z: number): boolean
	if law.kind ~= "still" or state.broke[who] or t < law.from + BossLaw.GRACE or t > law.to then
		return false
	end
	local anchor = state.anchor[who]
	if not anchor then
		state.anchor[who] = { x, z }
		return false
	end
	if (x - anchor[1]) ^ 2 + (z - anchor[2]) ^ 2 <= BossLaw.STEP ^ 2 then
		return false
	end
	state.broke[who] = true
	return true
end

-- somebody's blow lands, t seconds into the attack. True the moment he breaks the law
function BossLaw.struck(state: State, law: Law, who: any, t: number): boolean
	if law.kind ~= "hold" or state.broke[who] or t < law.from or t > law.to then
		return false
	end
	state.broke[who] = true
	return true
end

return BossLaw
