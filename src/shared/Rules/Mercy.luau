--!strict
-- nobody gets stuck on a hunt of the story. Whoever keeps falling in its field gets a knot of wind tied round the blade
-- by the keeper of the camp: more power and less hurt with every fall, until the hunt is done. It counts against the
-- enemies of that hunt and nobody else. Stats counts it in
local Map = require("../Data/MapLayout")
local NewMobs = require("../Data/NewMobs")
local Quests = require("../Data/Quests")
local Progression = require("./Progression")

local Mercy = {}

-- the knots begin with the first fall: a player who struggles should be through by the third or fourth try
Mercy.FREE, Mercy.MOST = 0, 5
-- what each knot adds: a share of the power, and a share of every blow that does not land
Mercy.POWER, Mercy.GUARD = 0.22, 0.2
-- fights spill over the edge of a field
local SPILL = 40

local function hunting(p: Progression.Profile, id: string): Quests.Quest?
	local quest, progress = Quests[id], p.quests.active[id]
	return if quest and progress and quest.kind == "kill" and progress < quest.count then quest else nil
end

-- somebody fell at this place. Says how many knots he has now, 0 when the place has nothing to do with his hunt
function Mercy.fell(p: Progression.Profile, x: number, z: number): number
	for id in p.quests.active do
		local quest = hunting(p, id)
		for kind in if quest then quest.targets else {} do
			local area = Map.areas[Map.hunts[kind] or ""]
			if area and (area.x - x) ^ 2 + (area.z - z) ^ 2 <= (area.r + SPILL) ^ 2 then
				local falls = p.quests.falls or {}
				p.quests.falls = falls
				falls[id] = math.min((falls[id] or 0) + 1, Mercy.FREE + Mercy.MOST)
				return Mercy.knots(p)
			end
		end
	end
	return 0
end

-- kind: only the knots that count against this enemy
function Mercy.knots(p: Progression.Profile, kind: string?): number
	local most = 0
	local hunted = if kind then NewMobs.counts[kind] or kind else nil
	for id, count in p.quests.falls or {} do
		local quest = hunting(p, id)
		if quest and (hunted == nil or quest.targets[hunted]) then
			most = math.max(most, count - Mercy.FREE)
		end
	end
	return math.clamp(most, 0, Mercy.MOST)
end

-- what the keeper says about it, nil without a knot
function Mercy.line(p: Progression.Profile): string?
	local knots = Mercy.knots(p)
	if knots == 0 then
		return nil
	end
	local count = if knots == 1 then "One knot" else `{knots} knots`
	return `{count} of Aeris' wind on your blade: you hit harder and take less until this hunt is done.`
end

return Mercy
