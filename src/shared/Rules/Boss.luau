--!strict
-- how a boss fight runs: who takes part, which phase it is in, how strong it is for that many, when it starts over and
-- who is paid. No engine types; MobService feeds it where everybody stands and does what it answers
local Bosses = require("../Data/Bosses")

export type Person = {
	-- last seen alive inside the arena
	seen: number,
	-- seconds spent in the fight
	time: number,
	inside: boolean,
}
export type Fight = {
	spec: Bosses.Boss,
	-- studs from the middle of the arena to its edge
	arena: number,
	stage: "asleep" | "on" | "home" | "over",
	phase: number,
	people: { [any]: Person },
	-- how many the strength is set for
	count: number,
	began: number,
	last: number,
	-- since when nobody has been left standing inside
	empty: number?,
	target: any?,
	targetSince: number,
}
-- far: studs from the middle of the arena; near: studs from the boss
export type One = { far: number, near: number, alive: boolean }
export type Event = "wake" | "phase" | "scale" | "reset"

local Boss = {}

-- nobody standing inside for this long and it starts over
Boss.EMPTY = 6
-- somebody who fell or left counts for its strength this long, long enough to come back from a respawn
Boss.GONE = 20
-- what every player after the first adds
Boss.HEALTH, Boss.STANCE = 0.7, 0.7
Boss.MOST = 8
Boss.SKIN = 1.5
-- it looks for somebody else after this long, so one player is not its only target
Boss.BORED = 9
-- paid without much damage: this share of the fight inside, and never less than so many seconds
Boss.STAYED, Boss.LEAST = 0.5, 20
-- health is kept in 32 bits, so a share is never met exactly
local CLOSE = 1e-4

function Boss.new(spec: Bosses.Boss, arena: number): Fight
	return {
		spec = spec,
		arena = arena,
		stage = "asleep",
		phase = 1,
		people = {},
		count = 1,
		began = 0,
		last = 0,
		empty = nil,
		target = nil,
		targetSince = 0,
	}
end

-- where a blow from a point meets a body this big: x, y, z of the striker seen from the ground under it. A blow is
-- measured to the middle of an enemy, and the middle of a giant is out of reach
function Boss.surface(x: number, y: number, z: number, radius: number, height: number): (number, number, number)
	local far = math.sqrt(x * x + z * z)
	-- as deep under the skin as the middle of a common enemy is
	local out = math.min(math.max(radius - Boss.SKIN, 0), far)
	local k = if far > 0.01 then out / far else 0
	return x * k, math.clamp(y, math.min(2, height / 2), height), z * k
end

-- does somebody stand where the fight is? Whoever does not is no target, does not wake it and does not hurt it, so nobody
-- strikes it from where it never answers. up: how much higher than its feet he is
Boss.HIGH = 45
function Boss.within(f: Fight, far: number, up: number): boolean
	return far <= f.arena and math.abs(up) < Boss.HIGH
end

-- how much health and stance it has for so many players, one is 1
function Boss.strength(count: number): (number, number)
	local more = math.clamp(count, 1, Boss.MOST) - 1
	return 1 + Boss.HEALTH * more, 1 + Boss.STANCE * more
end

-- hurt: somebody inside has hit it. free: it is not in the middle of a reaction, so a new phase may begin. share: how
-- much health is left
function Boss.step(f: Fight, crowd: { [any]: One }, hurt: boolean, free: boolean, share: number, now: number): { Event }
	local out: { Event } = {}
	local passed = math.clamp(now - f.last, 0, 1)
	f.last = now
	if f.stage == "home" or f.stage == "over" then
		return out
	end
	if f.stage == "asleep" then
		local woken = false
		for _, one in crowd do
			woken = woken or (one.alive and one.far <= f.arena and (hurt or one.near <= f.spec.notice))
		end
		if not woken then
			return out
		end
		f.stage, f.phase, f.began, f.empty, f.count = "on", 1, now, nil, 0
		f.people, f.target = {}, nil
		table.insert(out, "wake")
	end

	local standing, count = false, 0
	for _, person in f.people do
		person.inside = false
	end
	for who, one in crowd do
		if one.alive and one.far <= f.arena then
			local person = f.people[who] or { seen = now, time = 0, inside = true }
			f.people[who] = person
			person.seen, person.inside = now, true
			person.time += passed
			standing = true
		end
	end
	for _, person in f.people do
		count += if now - person.seen < Boss.GONE then 1 else 0
	end

	if standing then
		f.empty = nil
	else
		local since = f.empty or now
		f.empty = since
		if now - since >= Boss.EMPTY then
			f.stage, f.target = "home", nil
			return { "reset" }
		end
	end
	if count ~= f.count and count > 0 then
		f.count = count
		table.insert(out, "scale")
	end
	local following = f.spec.phases[f.phase + 1]
	if free and following and share <= following.from + CLOSE then
		-- one at a time, so no phase is ever left out
		f.phase += 1
		table.insert(out, "phase")
	end
	return out
end

-- it has come to the share where its next phase begins, and nothing hurts it until that has begun
function Boss.gated(f: Fight, health: number, max: number): boolean
	local following = f.spec.phases[f.phase + 1]
	return following ~= nil and health <= (following.from + CLOSE) * max
end

-- how much of a blow it takes: however big, it ends where the next phase begins, so none is skipped
function Boss.most(f: Fight, health: number, max: number, damage: number): number
	local following = f.spec.phases[f.phase + 1]
	if Boss.gated(f, health, max) then
		return 0
	end
	return math.clamp(damage, 0, if following then health - following.from * max else health)
end

-- it is home and well: the next fight begins from the start
function Boss.rest(f: Fight)
	f.stage, f.phase, f.people, f.count, f.empty, f.target = "asleep", 1, {}, 1, nil, nil
end

-- for the lab: awake and in its last phase, so nothing that is due interrupts it
function Boss.last(f: Fight, now: number)
	f.stage, f.phase, f.began, f.last, f.empty = "on", #f.spec.phases, now, now, nil
end

function Boss.leave(f: Fight, who: any)
	f.people[who] = nil
	if f.target == who then
		f.target = nil
	end
end

function Boss.fights(f: Fight, who: any): boolean
	local person = f.people[who]
	return f.stage == "on" and person ~= nil and person.inside
end

-- whom it goes for: the nearest one inside, now and then somebody else
function Boss.pick(f: Fight, crowd: { [any]: One }, now: number): any?
	if f.stage ~= "on" then
		return nil
	end
	local best, closest = nil, math.huge
	local current = f.target
	local bored = now - f.targetSince > Boss.BORED
	for who, one in crowd do
		if not Boss.fights(f, who) or not one.alive then
			continue
		end
		local felt = one.near
		if who == current then
			-- it keeps to the one it has chosen, unless somebody else is far closer
			felt += if bored then 1000 else -25
		end
		if felt < closest then
			best, closest = who, felt
		end
	end
	if best ~= current or bored then
		f.target, f.targetSince = best, now
	end
	return best
end

-- who is paid. enough: those whose damage alone is enough (Reward.credit). Whoever stayed for half of the fight and did
-- something is paid as well, a healer does not hit much. key turns a player into the key of damage
function Boss.credit(f: Fight, enough: { any }, damage: { [any]: number }, now: number, key: (any) -> any): { any }
	local out, has = table.clone(enough), {}
	for _, id in enough do
		has[id] = true
	end
	local least = math.max(Boss.LEAST, (now - f.began) * Boss.STAYED)
	for who, person in f.people do
		local id = key(who)
		if not has[id] and person.time >= least and (damage[id] or 0) > 0 then
			table.insert(out, id)
		end
	end
	table.sort(out)
	return out
end

return Boss
