--!strict
-- what is behind the bars of the tower gate, by how far somebody's story is
export type State = {
	-- none: shut and dark
	mist: "none" | "moving" | "still",
	golem: boolean,
	-- the splinter of the arch is where it belongs
	shard: boolean,
}
type Quests = { active: { [string]: number }, done: { [string]: boolean } }

local GateState = {}

function GateState.of(quests: Quests?): State
	if not quests then
		return { mist = "none", golem = false, shard = true }
	end
	local done, active = quests.done, quests.active
	if done.the_thorn_golem then
		-- Olwen has put it back: "your shard fits the crack"
		return { mist = "still", golem = false, shard = true }
	elseif done.the_bramble_witch then
		-- "Olwen's gate went quiet: the Golem has walked home"
		return { mist = "still", golem = false, shard = false }
	elseif done.shadow_at_gate then
		return { mist = "moving", golem = true, shard = false }
	elseif active.shadow_at_gate then
		return { mist = "moving", golem = true, shard = true }
	end
	return { mist = "none", golem = false, shard = true }
end

-- how far he leans on the doors, 0 to 1, so many seconds after he began. He comes slowly, pushes and lets go
GateState.LEAN = 3.4
function GateState.lean(t: number): number
	if t <= 0 or t >= GateState.LEAN then
		return 0
	end
	local x = if t < 1.1 then t / 1.1 elseif t < 2.5 then 1 else (GateState.LEAN - t) / (GateState.LEAN - 2.5)
	return x * x * (3 - 2 * x)
end

-- the way of the shard: how much of the way to the side is done, its height over where it will lie, and whether it lies
GateState.FALL = 0.62
GateState.HOP = 0.34
function GateState.fall(t: number, high: number): (number, number, boolean)
	if t < GateState.FALL then
		local x = t / GateState.FALL
		return x * 0.7, high * (1 - x * x), false
	end
	local x = math.min((t - GateState.FALL) / GateState.HOP, 1)
	return 0.7 + 0.3 * x, 1.1 * 4 * x * (1 - x), x >= 1
end

return GateState
