--!strict
-- how the road band fights together (docs/combat/BANDITS.md): where each man stands, whose turn it is, the captain's
-- whistle, what happens when he falls and how the bowman gets away. No engine types. MobService tells it who joined,
-- asks it before an attack and passes on what a man senses; everything else it does through the brains
local NewMobs = require("../Data/NewMobs")
local Enemy = require("./Enemy")
local Turns = require("./Turns")

-- men whose homes lie this close are one band
local Band = {}

Band.REACH = 40
-- how far apart two cutters stay, and the angle between them as the target sees it
Band.APART, Band.SPREAD = 4, math.rad(60)
-- the pause between one man's recover and the next one's start, least and what chance adds; and once he has fallen
Band.PAUSE, Band.BROKEN_PAUSE = { 0.8, 0.7 }, { 1.5, 1 }
-- the captain whistles this long after the fight begins and then again, least and what chance adds
Band.FIRST, Band.WHISTLE = 1, { 14, 4 }
-- the player has to be this far from him
Band.FAR = 8
-- the rally after a whistle, and the quiet after it in which only one man acts
Band.RALLY, Band.QUIET = 1.6, 3
Band.FALTER = 2.5
-- the bowman draws again this long after his hop
Band.BREATH = 2

local ROLES = NewMobs.dress({ road_cutter = "cutter", road_bowman = "bowman", band_captain = "captain" })
local ARROWS = { aimed = true, volley = true }
local HELD = { late = true, cleave = true }
-- what a man may still begin behind the player's back
local UNSEEN = { shove = true, string = true, riposte = true, kick = true, swipe = true, whistle = true }

type Slot = { who: any?, til: number }

export type Camp = {
	members: { Member },
	-- for every target: whose melee and whose arrow is under way
	melee: { [any]: Slot },
	arrow: { [any]: Slot },
	heldTil: number,
	rallyTil: number,
	quietTil: number,
	whistleAt: number?,
	broken: boolean,
}

export type Member = {
	camp: Camp,
	brain: Enemy.Brain,
	role: string,
	target: any?,
	tx: number,
	tz: number,
	behind: boolean,
	reeling: boolean,
	-- share of its health that is left
	share: number,
	rallied: boolean,
	noDraw: number,
	fleeTil: number,
	fled: boolean,
	raise: number,
}

export type Book = { Camp }

function Band.is(kind: string): boolean
	return (ROLES :: any)[kind] ~= nil
end

-- the id of an attack of a row
function Band.name(attacks: { [string]: any }, attack: any): string
	for id, one in attacks do
		if one == attack then
			return id
		end
	end
	return ""
end

function Band.join(book: Book, brain: Enemy.Brain): Member?
	local role = (ROLES :: any)[brain.kind]
	if not role then
		return nil
	end
	local camp: Camp? = nil
	for _, one in book do
		for _, other in one.members do
			local dx, dz = other.brain.homeX - brain.homeX, other.brain.homeZ - brain.homeZ
			if dx * dx + dz * dz < Band.REACH ^ 2 then
				camp = one
				break
			end
		end
		if camp then
			break
		end
	end
	local own: Camp = camp
		or {
			members = {},
			melee = {},
			arrow = {},
			heldTil = 0,
			rallyTil = 0,
			quietTil = 0,
			whistleAt = nil,
			broken = false,
		}
	if not camp then
		table.insert(book, own)
	end
	-- with a captain back they have their heart again
	if role == "captain" then
		own.broken = false
	end
	local member: Member = {
		camp = own,
		brain = brain,
		role = role,
		target = nil,
		tx = 0,
		tz = 0,
		behind = false,
		reeling = false,
		share = 1,
		rallied = false,
		noDraw = 0,
		fleeTil = 0,
		fled = false,
		raise = brain.raise,
	}
	table.insert(own.members, member)
	return member
end

local function up(member: Member): boolean
	return member.brain.state ~= "dead"
end

local function far(member: Member): number
	return math.sqrt((member.tx - member.brain.x) ^ 2 + (member.tz - member.brain.z) ^ 2)
end

local function busy(slot: Slot?, who: any, now: number): boolean
	return slot ~= nil and slot.who ~= who and now < slot.til
end

-- may this man begin this attack on this target now, and if so it is his turn. blow and last: when its first and last
-- blow land
function Band.ask(
	member: Member,
	turns: Turns.Book,
	target: any,
	who: any,
	id: string,
	class: string,
	blow: number,
	last: number,
	now: number,
	roll: () -> number
): boolean
	local camp, attack = member.camp, member.brain.data.attacks[id]
	if id == "whistle" then
		return member.brain.next == id
	end
	if not attack or (camp.broken and id == "late") or (member.behind and not (UNSEEN :: any)[id]) then
		return false
	end
	if member.fled and now < member.fleeTil and member.role == "cutter" then
		return false
	end
	if member.reeling and attack.blow == "heavy" then
		return false
	end
	local rally = now < camp.rallyTil and not member.rallied
	local arrow = (ARROWS :: any)[id] == true
	local quiet = now >= camp.rallyTil and now < camp.quietTil
	if arrow then
		-- an arrow and a held blow would have to be read at once
		if now < member.noDraw or now < camp.heldTil or busy(camp.arrow[target], who, now) then
			return false
		end
		if quiet and busy(camp.melee[target], who, now) then
			return false
		end
	else
		if not rally and busy(camp.melee[target], who, now) then
			return false
		end
		if quiet and busy(camp.arrow[target], who, now) then
			return false
		end
		local shot = camp.arrow[target]
		if (HELD :: any)[id] and shot and now < shot.til then
			return false
		end
	end
	if rally then
		-- together, but never on the same frame
		local slot = camp.melee[target]
		if not arrow and slot and slot.who ~= who and math.abs(blow - (slot.til - 0.3)) < 0.2 then
			return false
		end
		Turns.take(turns, target, who, class, blow, now, last)
		member.rallied = true
	elseif not Turns.ask(turns, target, who, class, blow, now, last) then
		return false
	end
	if arrow then
		camp.arrow[target] = { who = who, til = last + 0.3 }
	else
		local pause = if camp.broken then Band.BROKEN_PAUSE else Band.PAUSE
		local wait = if id == "swipe" then 0 else pause[1] + pause[2] * roll()
		camp.melee[target] = { who = who, til = last + 0.3 + wait }
	end
	if (HELD :: any)[id] then
		camp.heldTil = blow
	end
	return true
end

-- his attack is over or was broken off
function Band.done(member: Member, who: any, now: number)
	for _, slots in { member.camp.melee, member.camp.arrow } do
		for _, slot in slots do
			if slot.who == who then
				slot.who = nil
				slot.til = math.min(slot.til, now + Band.PAUSE[1])
			end
		end
	end
end

local function rally(camp: Camp, now: number)
	camp.rallyTil = now + Band.RALLY
	camp.quietTil = camp.rallyTil + Band.QUIET
	table.clear(camp.melee)
	local cutters = 0
	for _, one in camp.members do
		one.rallied = false
		local brain = one.brain
		if brain.state ~= "chase" or not one.target then
			continue
		end
		if one.role == "cutter" and cutters < 2 and far(one) <= 18 then
			brain.next = if far(one) > 8 then "lunge" else "string"
			brain.rest, brain.denied = now + 0.25 * cutters, 0
			cutters += 1
		elseif one.role == "bowman" and far(one) >= 14 then
			brain.next, brain.rest, brain.denied = "aimed", now + 0.4, 0
			one.noDraw = 0
		end
	end
end

-- a blow of his attack lands (or the whistle sounds)
function Band.blow(member: Member, id: string, now: number)
	if id == "whistle" then
		rally(member.camp, now)
	elseif id == "swipe" then
		-- nine studs back
		local fx, fz = Enemy.look(member.brain.yaw)
		member.brain.slide = { x = -fx * 20, z = -fz * 20, left = 0.45 }
		member.noDraw = now + 1.2 + Band.BREATH
		member.fleeTil = now + 3.5
	end
end

local function falter(member: Member, now: number)
	local brain = member.brain
	local state = brain.state
	if state == "idle" or state == "chase" or state == "guard" or state == "parry" or Enemy.attacking(brain) then
		brain.react, brain.side, brain.next, brain.slide = "falter", nil, nil, nil
		Enemy.become(brain, "stagger", now, Band.FALTER)
	end
end

-- he is dead or gone. died: killed, so the others see it
function Band.leave(book: Book, member: Member, who: any, now: number, died: boolean)
	local camp = member.camp
	local index = table.find(camp.members, member)
	if not index then
		return
	end
	Band.done(member, who, now)
	table.remove(camp.members, index)
	if died and member.role == "captain" then
		camp.broken, camp.rallyTil, camp.whistleAt = true, 0, nil
		for _, one in camp.members do
			if up(one) then
				falter(one, now)
			end
		end
	end
	if #camp.members == 0 then
		table.remove(book, table.find(book, camp) :: number)
	end
end

local function whistle(member: Member, now: number, roll: () -> number)
	local camp = member.camp
	if not member.target then
		camp.whistleAt = nil
		return
	end
	local at = camp.whistleAt
	if not at then
		camp.whistleAt = now + Band.FIRST
		return
	end
	local brain = member.brain
	if now < at or brain.state ~= "chase" or far(member) <= Band.FAR then
		return
	end
	local men = 0
	for _, one in camp.members do
		if one ~= member and up(one) and one.brain.state ~= "kneel" then
			men += 1
		end
	end
	if men < 2 then
		return
	end
	brain.next, brain.rest, brain.denied = "whistle", now, 0
	camp.whistleAt = now + Band.WHISTLE[1] + Band.WHISTLE[2] * roll()
end

-- what a man knows, a few times a second. Returns where his place in the band pushes him, studs a second
function Band.think(
	member: Member,
	target: any?,
	tx: number,
	tz: number,
	behind: boolean,
	reeling: boolean,
	share: number,
	now: number,
	roll: () -> number
): (number, number)
	member.target, member.tx, member.tz, member.behind, member.reeling, member.share =
		target, tx, tz, behind, reeling, share
	local camp, brain = member.camp, member.brain
	if member.role == "captain" then
		whistle(member, now, roll)
	end
	if not target or not up(member) then
		return 0, 0
	end
	local x, z = 0, 0
	local dx, dz = brain.x - tx, brain.z - tz
	local mine = math.max(math.sqrt(dx * dx + dz * dz), 0.1)
	if camp.broken then
		-- they guard less
		if brain.raise ~= member.raise then
			brain.raise += 6
			member.raise = brain.raise
		end
	end
	local cutters = 0
	for _, one in camp.members do
		if not up(one) then
			continue
		end
		cutters += if one.role == "cutter" then 1 else 0
		if one == member then
			continue
		end
		local ox, oz = brain.x - one.brain.x, brain.z - one.brain.z
		local gap = math.sqrt(ox * ox + oz * oz)
		if member.role == "cutter" and one.role == "cutter" then
			if gap < Band.APART then
				if gap < 0.05 then
					ox, oz, gap = dz / mine, -dx / mine, 1
				end
				x += ox / gap * (Band.APART - gap + 0.5) * 3
				z += oz / gap * (Band.APART - gap + 0.5) * 3
			end
			local ux, uz = one.brain.x - tx, one.brain.z - tz
			local theirs = math.max(math.sqrt(ux * ux + uz * uz), 0.1)
			if (dx * ux + dz * uz) / (mine * theirs) > math.cos(Band.SPREAD) then
				-- round the target, away from the other one
				local side = if dx * uz - dz * ux > 0 then 1 else -1
				x += dz / mine * side * 3
				z += -dx / mine * side * 3
			end
		elseif member.role == "bowman" then
			-- a friend in his line: a step aside
			local px, pz = one.brain.x - brain.x, one.brain.z - brain.z
			local along = -(px * dx + pz * dz) / mine
			local off = (px * -dz + pz * dx) / mine
			if along > 1 and along < mine - 2 and math.abs(off) < 2.5 then
				local side = if off > 0 then -1 else 1
				x += -dz / mine * side * 5
				z += dx / mine * side * 5
			end
		end
	end
	if camp.broken and member.role == "cutter" and cutters == 1 and share < 0.25 and not member.fled then
		member.fled, member.fleeTil = true, now + 4
	end
	if now < member.fleeTil and (member.role == "bowman" or member.fled) and mine < 28 then
		x += dx / mine * 9
		z += dz / mine * 9
	end
	return math.clamp(x, -10, 10), math.clamp(z, -10, 10)
end

return Band
