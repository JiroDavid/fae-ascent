--!strict
-- the first ten minutes under Features.OpeningMode: who gets the opening, and the numbers of its one duel. The server
-- runs it (Services/OpeningService), the client shows it (client/Opening.client)
local Opening = {}

export type Profile = {
	race: string,
	level: number,
	quests: { active: { [string]: number }, done: { [string]: boolean }, opening: boolean? },
}

-- only somebody whose story has not begun: a save from before this has a quest taken or done, or a level
function Opening.due(p: Profile): boolean
	return p.race ~= ""
		and p.level <= 1
		and not p.quests.opening
		and next(p.quests.active) == nil
		and next(p.quests.done) == nil
end

-- seconds from the arrival at the gate: something strikes it, then the runner is there
Opening.SLAM, Opening.RUNNER = 3, 6.5
-- how long the fallen runner lies before the camera turns to the gate, and how long it is held there
Opening.PAUSE, Opening.SHOW = 3, 9
-- the duel is over kindly when he has not struck it for IDLE seconds or stands this far off, after at least LEAST
Opening.LEAST, Opening.IDLE, Opening.FAR, Opening.MOST = 60, 20, 40, 150
-- how long Pip has to say where he is going, before the training (Rules/Training)
Opening.AWAY = 8.5
-- he does not fall below this share of his health
Opening.FLOOR = 0.15
-- what the runner does of a road cutter's blow, and how long he waits between two attacks
Opening.DAMAGE, Opening.BREATH = 0.5, { 2.2, 2.8 }
-- seconds of a beginner's fight, and the share of it in which he really hits
Opening.SECONDS, Opening.CONTACT = 40, 0.4
-- what the runner leaves in his hand at once
Opening.PRIZE, Opening.PRIZES = "iron_bar", 1

-- what is left of a blow on somebody at health of most, and whether the floor was reached by it
function Opening.spare(health: number, most: number, damage: number): (number, boolean)
	local floor = most * Opening.FLOOR
	if health - damage > floor then
		return damage, false
	end
	return math.max(health - floor, 0), true
end

-- how the duel stands. idle: since his last hit on it, far: studs between them
function Opening.over(since: number, idle: number, far: number): boolean
	return since >= Opening.MOST or (since >= Opening.LEAST and (idle >= Opening.IDLE or far >= Opening.FAR))
end

return Opening
