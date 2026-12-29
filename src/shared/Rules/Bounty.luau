--!strict
-- the jobs that come back. They change at midnight UTC, the weekly one on Monday, and count without being accepted
-- a job that was finished but not handed in stays until it is, so nobody loses the work of an evening
local Bounties = require("../Data/Bounties")
local Progression = require("./Progression")
local Quest = require("./Quest")

local DAY = 86400
local PER_DAY = 3

local Bounty = {}

function Bounty.day(now: number): number
	return math.floor(now / DAY)
end

-- the first of January 1970 was a Thursday
function Bounty.week(now: number): number
	return math.floor((Bounty.day(now) + 3) / 7)
end

local function open(p: Progression.Profile, id: string, weekly: boolean): boolean
	local bounty = Bounties[id]
	return (bounty.weekly == true) == weekly
		and p.level >= bounty.from
		and p.level <= bounty.to
		and (bounty.requires == nil or p.quests.done[bounty.requires] == true)
		and p.quests.active[id] == nil
		and p.bounties.active[id] == nil
		and Quest.possible(bounty)
end

-- the same day gives the same jobs to everybody of a level
local function pick(p: Progression.Profile, weekly: boolean, count: number, seed: number)
	local ids: { string } = {}
	for id in Bounties do
		if open(p, id, weekly) then
			table.insert(ids, id)
		end
	end
	table.sort(ids)
	local state = (seed * 7919 + 104729) % 2147483647
	for _ = 1, math.min(count, #ids) do
		state = state * 48271 % 2147483647
		p.bounties.active[table.remove(ids, state % #ids + 1) :: string] = 0
	end
end

local function clear(p: Progression.Profile, weekly: boolean)
	local b = p.bounties
	for id, progress in b.active do
		local bounty = Bounties[id]
		if not bounty or ((bounty.weekly == true) == weekly and progress < bounty.count) then
			b.active[id] = nil
		end
	end
	for id in b.done do
		local bounty = Bounties[id]
		if not bounty or (bounty.weekly == true) == weekly then
			b.done[id] = nil
		end
	end
end

-- brings the lists up to date, true when they changed. They open once Pip has seen three slimes fall
function Bounty.refresh(p: Progression.Profile, now: number): boolean
	if not p.quests.done.first_blade then
		return false
	end
	local b, day, week = p.bounties, Bounty.day(now), Bounty.week(now)
	local changed = false
	if day > b.day then
		clear(p, false)
		b.day = day
		pick(p, false, PER_DAY, day)
		changed = true
	end
	if week > b.week then
		clear(p, true)
		b.week = week
		pick(p, true, 1, week)
		changed = true
	end
	return changed
end

function Bounty.record(p: Progression.Profile, event: { kind: string, target: string }): { string }
	local changed = {}
	for id, progress in p.bounties.active do
		local bounty = Bounties[id]
		if bounty and Quest.counts(bounty, event) and progress < bounty.count then
			p.bounties.active[id] = progress + 1
			table.insert(changed, id)
		end
	end
	return changed
end

function Bounty.turnIn(p: Progression.Profile, id: string, npcId: string): (boolean, string?)
	local bounty, progress = Bounties[id], p.bounties.active[id]
	if not bounty or not progress then
		return false, "not active"
	end
	if bounty.npc ~= npcId then
		return false, "wrong npc"
	end
	if progress < bounty.count then
		return false, "unfinished"
	end
	p.bounties.active[id] = nil
	p.bounties.done[id] = true
	Quest.pay(p, bounty)
	return true
end

return Bounty
