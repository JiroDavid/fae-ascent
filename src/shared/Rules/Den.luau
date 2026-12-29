--!strict
-- what an ordinary enemy does at home (Data/HomeLife): it rests, picks a slot nobody has, walks there, is busy for a while
-- and comes back. The moment it notices somebody all of that is over: a short start-up, then it hunts like any other.
-- It steps an enemy in the calm states, Rules/Enemy does the rest. No engine types
local Enemy = require("./Enemy")
local HomeLife = require("../Data/HomeLife")

-- one home in the world. taken: which slots somebody has
export type Place = { x: number, z: number, home: HomeLife.Home, taken: { [number]: boolean } }
export type Life = {
	place: Place,
	rest: { number },
	slot: number?,
	-- where it walks, the next corner first
	route: { { number } },
	since: number,
	-- until then it finds its feet before it walks off
	still: number,
	-- when it looks for something to do
	pick: number,
	-- it is up in its slot and has to jump out. Studs over the ground, nothing: it stands on whatever is there
	perched: boolean,
	-- where it lands when it jumps out
	exit: { number },
	rise: number?,
	leap: { x: number, z: number, rise: number, toX: number, toZ: number, toRise: number, after: Enemy.State? }?,
	-- the lab only: it stays at it, and nobody disturbs it
	held: boolean,
	deaf: boolean,
}

local Den = {}

-- a jump: all of it, and the part in which it is in the air
Den.LEAP = { seconds = 0.9, from = 0.3, to = 0.78 }
-- somebody behind it is noticed at this share of its sight
Den.BEHIND = 0.5
-- it gives up on a way after so many seconds
local LOST = 25
local RISES = 0.6
local PAUSE = { 2, 5 }

function Den.yaw(face: number): number
	local h = math.rad(face)
	return Enemy.facing(math.cos(h), math.sin(h))
end

function Den.place(kind: string, x: number, z: number): Place?
	local home = HomeLife.homes[kind]
	return if home then { x = x, z = z, home = home, taken = {} } else nil
end

-- the home of an enemy is its place to rest, so it hunts and runs home as one of the field does
function Den.join(place: Place, index: number, now: number): Life
	local rests = place.home.rest
	local rest = rests[(index - 1) % #rests + 1]
	return {
		place = place,
		rest = { place.x + rest[1], place.z + rest[2] },
		slot = nil,
		route = {},
		since = now,
		still = now,
		pick = now,
		perched = false,
		exit = { place.x + rest[1], place.z + rest[2] },
		rise = nil,
		leap = nil,
		held = false,
		deaf = false,
	}
end

-- it knows of nobody. Everything but these counts as a fight
function Den.calm(state: Enemy.State): boolean
	return state == "idle" or state == "busy"
end

local function slotOf(life: Life): HomeLife.Slot?
	return life.slot and life.place.home.slots[life.slot]
end

-- does step here do the thinking now
function Den.owns(life: Life, b: Enemy.Brain): boolean
	local state = b.state
	return state == "idle"
		or state == "busy"
		or state == "leap"
		or state == "alert"
		or (life.perched and (state == "chase" or state == "leash"))
end

-- its slot is free again
function Den.quit(life: Life)
	if life.slot then
		life.place.taken[life.slot] = nil
	end
	life.slot, life.route, life.held = nil, {}, false
	if not life.perched then
		life.rise = nil
	end
end

-- times its sight for somebody dx, dz away from it
function Den.sight(life: Life, b: Enemy.Brain, dx: number, dz: number): number
	local slot = slotOf(life)
	if b.state ~= "busy" or not slot then
		return 1
	elseif life.deaf then
		return 0
	end
	local fx, fz = Enemy.look(b.yaw)
	local far = math.sqrt(dx * dx + dz * dz)
	return slot.sight * (if dx * fx + dz * fz < -0.25 * far then Den.BEHIND else 1)
end

function Den.choose(place: Place, night: boolean, roll: number): number?
	local free = {}
	for i, slot in place.home.slots do
		if not place.taken[i] and (night or not slot.night) then
			table.insert(free, i)
		end
	end
	return free[math.min(math.floor(roll * #free) + 1, #free)]
end

local function take(life: Life, index: number): HomeLife.Slot
	local place = life.place
	local slot = place.home.slots[index]
	life.slot, place.taken[index] = index, true
	local last = slot.way[#slot.way]
	life.exit = if last then { place.x + last[1], place.z + last[2] } else life.rest
	return slot
end

local function perform(life: Life, b: Enemy.Brain, slot: HomeLife.Slot, now: number, roll: number)
	b.react, b.side, b.speed = slot.act, nil, 0
	life.rise = slot.rise
	Enemy.become(b, "busy", now, slot.secs[1] + (slot.secs[2] - slot.secs[1]) * roll)
	local beat = slot.beat
	if beat then
		b.start = (now - beat[2]) // beat[1] * beat[1] + beat[2]
	end
end

local function jump(life: Life, b: Enemy.Brain, to: { number }, rise: number, after: Enemy.State?, now: number)
	life.leap = { x = b.x, z = b.z, rise = life.rise or 0, toX = to[1], toZ = to[2], toRise = rise, after = after }
	life.perched = true
	b.react, b.side, b.speed = nil, nil, 0
	Enemy.become(b, "leap", now, Den.LEAP.seconds)
end

-- puts it into a slot at once: nobody has seen it anywhere else yet
function Den.settle(life: Life, b: Enemy.Brain, index: number, now: number, roll: number)
	Den.quit(life)
	local slot = take(life, index)
	life.perched, life.leap = slot.leap == true, nil
	b.x, b.z, b.yaw = life.place.x + slot.x, life.place.z + slot.z, Den.yaw(slot.face)
	perform(life, b, slot, now, roll)
end

-- back to its place to rest, the way it came
local function leave(life: Life, now: number)
	local slot = slotOf(life)
	local route = {}
	if slot then
		for i = #slot.way, 1, -1 do
			table.insert(route, { life.place.x + slot.way[i][1], life.place.z + slot.way[i][2] })
		end
	end
	Den.quit(life)
	table.insert(route, life.rest)
	life.route, life.since, life.still, life.pick = route, now, now + RISES, math.huge
end

local function set(life: Life, index: number, now: number)
	local slot = take(life, index)
	life.route, life.since = {}, now
	for _, corner in slot.way do
		table.insert(life.route, { life.place.x + corner[1], life.place.z + corner[2] })
	end
	if not slot.leap then
		table.insert(life.route, { life.place.x + slot.x, life.place.z + slot.z })
	end
end

local function flying(life: Life, b: Enemy.Brain, now: number)
	local leap = life.leap
	if not leap then
		life.perched = false
		Enemy.become(b, "idle", now)
		return
	end
	local x = math.clamp((now - b.start - Den.LEAP.from) / (Den.LEAP.to - Den.LEAP.from), 0, 1)
	b.x, b.z = leap.x + (leap.toX - leap.x) * x, leap.z + (leap.toZ - leap.z) * x
	life.rise = leap.rise + (leap.toRise - leap.rise) * x
end

function Den.step(life: Life, b: Enemy.Brain, s: Enemy.Sense, now: number, dt: number, night: boolean)
	local state, target = b.state, s.target
	b.speed = 0
	if state == "leap" then
		flying(life, b, now)
		local leap = life.leap
		if leap then
			if (leap.toX - leap.x) ^ 2 + (leap.toZ - leap.z) ^ 2 > 0.01 then
				Enemy.turn(b, Enemy.facing(leap.toX - leap.x, leap.toZ - leap.z), dt)
			end
			if now < b.till then
				return
			end
			life.leap = nil
			local slot = slotOf(life)
			if leap.after then
				life.perched, life.rise = false, nil
				if leap.after == "idle" then
					leave(life, now)
				else
					Den.quit(life)
				end
				Enemy.become(b, leap.after, now)
			elseif slot then
				perform(life, b, slot, now, s.roll())
			end
		end
		return
	end
	Enemy.slid(b, dt)
	if state == "alert" then
		-- it finds its feet first
		if target and now - b.start > (b.till - b.start) * 0.35 then
			Enemy.turn(b, Enemy.facing(target.x - b.x, target.z - b.z), dt)
		end
		if now >= b.till then
			Enemy.become(b, "chase", now)
			b.rest = now + 0.25
		end
		return
	end
	if life.perched and (target or not Den.calm(state)) then
		jump(life, b, life.exit, 0, if target or state == "chase" then "chase" else "leash", now)
		return
	end
	local slot = slotOf(life)
	if target then
		Den.quit(life)
		if state == "busy" and slot and slot.up > 0 then
			b.react = slot.act
			Enemy.become(b, "alert", now, slot.up)
		else
			Enemy.become(b, "chase", now)
		end
		return
	end
	if state == "busy" then
		if not slot then
			Enemy.become(b, "idle", now)
			return
		end
		Enemy.turn(b, Den.yaw(slot.face), dt)
		if now >= b.till and not life.held then
			if life.perched then
				jump(life, b, life.exit, 0, "idle", now)
			else
				leave(life, now)
				life.rise = nil
				Enemy.become(b, "idle", now)
			end
		end
		return
	end

	local corner = life.route[1]
	if corner and now < life.still then
		return
	elseif corner then
		local dx, dz = corner[1] - b.x, corner[2] - b.z
		local far = math.sqrt(dx * dx + dz * dz)
		if far < 0.25 then
			b.x, b.z = corner[1], corner[2]
			table.remove(life.route, 1)
		elseif now - life.since > LOST then
			-- something is in the way
			Den.quit(life)
			Enemy.become(b, "leash", now)
			return
		else
			local pace = b.data.walk * 0.8
			Enemy.go(b, dx, dz, math.min(pace, far / math.max(dt, 1e-3)), s, dt)
			b.speed = pace * (1 - s.slow)
			return
		end
		if life.route[1] then
			return
		elseif slot and slot.leap then
			jump(life, b, { life.place.x + slot.x, life.place.z + slot.z }, slot.rise or 0, nil, now)
		elseif slot then
			perform(life, b, slot, now, s.roll())
		else
			life.pick = now + PAUSE[1] + PAUSE[2] * s.roll()
		end
		return
	end
	local hx, hz = life.rest[1] - b.x, life.rest[2] - b.z
	if hx * hx + hz * hz > 2 then
		life.route, life.since = { life.rest }, now
	elseif now >= life.pick then
		local index = Den.choose(life.place, night, s.roll())
		if index then
			set(life, index, now)
		else
			life.pick = now + 3
		end
	end
end

return Den
