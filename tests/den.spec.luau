local fs = require("@lune/fs")
local serde = require("@lune/serde")
local Arenas = require("../src/shared/Data/Arenas")
local ArenaData = require("../src/server/Map/ArenaData")
local Den = require("../src/shared/Rules/Den")
local Enemy = require("../src/shared/Rules/Enemy")
local Footing = require("../src/shared/Rules/Footing")
local HomeLife = require("../src/shared/Data/HomeLife")
local MobClip = require("../src/shared/Rules/MobClip")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local Mobs = require("../src/shared/Data/Mobs")

local GROUND = serde.decode("json", fs.readFile("art/arenas/ground_homes.json"))

local function height(kind: string, x: number, z: number): number
	local g = GROUND[kind].wide
	local n = #g.rows
	local i = math.clamp((x + g.half) / g.step, 0, n - 1.001)
	local j = math.clamp((z + g.half) / g.step, 0, n - 1.001)
	local a, b = i // 1, j // 1
	local u, v = i - a, j - b
	local top, low = g.rows[b + 1], g.rows[b + 2]
	return (top[a + 1] * (1 - u) + top[a + 2] * u) * (1 - v)
		+ (low[a + 1] * (1 - u) + low[a + 2] * u) * v
		- ArenaData.middles[kind][2]
end

-- does a body this wide touch something solid of its home when it stands at a place
local function bumps(kind: string, x: number, z: number, room: number): boolean
	local foot = height(kind, x, z)
	for name in Arenas.homes[kind].kits do
		for _, s in ArenaData.kits[name].solids do
			for up = 1, Mobs[kind].height * 0.7, 0.5 do
				local dx, dy, dz = x - s[2], foot + up - s[3], z - s[4]
				local out = 0
				for k = 0, 2 do
					local along = dx * s[8 + k] + dy * s[11 + k] + dz * s[14 + k]
					out += math.max(math.abs(along) - s[5 + k] / 2, 0) ^ 2
				end
				if out <= room * room then
					return true
				end
			end
		end
	end
	return false
end

local function sense(): Enemy.Sense
	return {
		target = nil,
		corner = nil,
		ask = function()
			return false
		end,
		room = function(_, _, distance)
			return distance
		end,
		roll = math.random,
		slow = 0,
		pushX = 0,
		pushZ = 0,
	}
end

local DT = 1 / 30

local function living(kind: string, index: number, now: number): (Den.Place, Den.Life, Enemy.Brain)
	local place = Den.place(kind, 0, 0) :: Den.Place
	local life = Den.join(place, index, now)
	return place, life, Enemy.new(kind, index, life.rest[1], life.rest[2], now)
end

local function find(kind: string, act: string): number
	for i, slot in HomeLife.homes[kind].slots do
		if slot.act == act then
			return i
		end
	end
	error(`{kind} does not {act}`)
end

return {
	["every ordinary enemy with a home has two or more things to do there, with a clip for each"] = function()
		for kind in Arenas.homes do
			local home = HomeLife.homes[kind]
			assert(home, `{kind} has nothing to do`)
			local acts, count, days = {}, 0, 0
			for _, slot in home.slots do
				if not acts[slot.act] then
					acts[slot.act] = true
					count += 1
				end
				days += if slot.night then 0 else 1
				local name = MobClip.names({ state = "busy", react = slot.act })[1]
				assert(MobClipIndex.has(kind, name), `{kind} has no {name}`)
				assert(MobClip.at(name, 2, 5) == 1, `{name} does not loop`)
				if slot.beat then
					local clip = MobClipIndex.get(kind, name)
					assert(clip and math.abs(clip.length - slot.beat[1]) < 0.001, `{name} loses the beat`)
				end
				if slot.up > 0 then
					local up = nil
					for _, wanted in MobClip.names({ state = "alert", react = slot.act }) do
						up = up or MobClipIndex.get(kind, wanted)
					end
					assert(
						up and math.abs(up.length - slot.up) < 0.02,
						`{kind} {slot.act}: the start-up is not {slot.up} s`
					)
				end
				if slot.leap then
					local leap = MobClipIndex.get(kind, "leap")
					assert(
						leap and math.abs(leap.length - Den.LEAP.seconds) < 0.02,
						`{kind} cannot jump into its place`
					)
				end
			end
			assert(count >= 2, `{kind} has only {count}`)
			assert(days >= #home.rest, `{kind}: by day {#home.rest} share {days} slots`)
		end
	end,

	["nobody stands in a stone, and the ways in and out are free"] = function()
		local wrong: { [string]: boolean } = {}
		local function want(fine: boolean, why: string)
			if not fine then
				wrong[why] = true
			end
		end
		for kind, home in HomeLife.homes do
			-- a camp of the lab lies on flat ground, there is nothing to walk into (tests/band.spec)
			if not Arenas.homes[kind] then
				continue
			end
			local data = Mobs[kind]
			-- the way on foot is felt with 0.7 of the width (MobService)
			local body = data.radius * 0.7
			local function free(from: { number }, to: { number }, what: string, touch: boolean?)
				local dx, dz = to[1] - from[1], to[2] - from[2]
				local far = math.max(math.sqrt(dx * dx + dz * dz), 0.01)
				for at = 0, far, 0.4 do
					local x, z = from[1] + dx * at / far, from[2] + dz * at / far
					if bumps(kind, x, z, if touch and far - at < 2.5 then 0.3 else body) then
						want(false, string.format("%s %s: blocked at %.1f, %.1f", kind, what, x, z))
						break
					end
				end
				-- no step and no edge on the way, both ways
				for side = 1, -1, -2 do
					local a = if side == 1 then from else to
					local edge = Footing.clear(function(at: number): (number, boolean)
						return height(kind, a[1] + side * dx * at / far, a[2] + side * dz * at / far), false
					end, height(kind, a[1], a[2]), far, Footing.up(data.stand))
					want(edge >= far - 0.01, `{kind} {what}: an edge after {edge} of {far}`)
				end
			end
			for i, a in home.rest do
				want(not bumps(kind, a[1], a[2], body), `{kind} rest {i}`)
				for j, b in home.rest do
					local far = math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2)
					want(i == j or far > data.radius * 2 + 0.8, `{kind}: rest {i} and {j} are too close`)
				end
			end
			for i, slot in home.slots do
				local what = `{i} {slot.act}`
				for _, rest in home.rest do
					local from = rest
					for _, corner in slot.way do
						free(from, corner, what)
						from = corner
					end
					if not slot.leap then
						free(from, { slot.x, slot.z }, what, slot.touch)
					end
				end
				for j, other in home.slots do
					local far = math.sqrt((slot.x - other.x) ^ 2 + (slot.z - other.z) ^ 2)
					want(i == j or far > data.radius * 2 + 0.8, `{kind}: {what} and {j} are too close`)
				end
			end
		end
		local list = {}
		for why in wrong do
			table.insert(list, why)
		end
		table.sort(list)
		assert(#list == 0, table.concat(list, "; "))
	end,

	["left alone they do everything there is, one in each slot, and always find back"] = function()
		math.randomseed(7)
		for kind, home in HomeLife.homes do
			local place = Den.place(kind, 0, 0) :: Den.Place
			local lives, brains, done = {}, {}, {}
			for i = 1, #home.rest do
				lives[i] = Den.join(place, i, 0)
				brains[i] = Enemy.new(kind, i, lives[i].rest[1], lives[i].rest[2], 0)
			end
			for step = 1, 60 * 20 * 30 do
				local now, had = step * DT, {}
				for i, b in brains do
					local life = lives[i]
					assert(Den.owns(life, b), `{kind} is {b.state}`)
					Den.step(life, b, sense(), now, DT, now > 600)
					if life.slot then
						assert(not had[life.slot], `{kind}: two in slot {life.slot}`)
						had[life.slot] = true
					end
					if b.state == "busy" then
						local slot = home.slots[life.slot :: number]
						done[life.slot :: number] = true
						assert(
							math.abs(b.x - slot.x) + math.abs(b.z - slot.z) < 0.3,
							`{kind} {slot.act} somewhere else`
						)
						assert(not slot.night or now > 600 - 0.1, `{kind} does {slot.act} by day`)
						assert(life.rise == slot.rise)
					elseif b.state == "idle" then
						assert(life.rise == nil and not life.perched, `{kind} walks {life.rise} over the ground`)
					end
				end
			end
			for i, slot in home.slots do
				assert(done[i], `{kind} never came to {i} {slot.act}`)
			end
		end
	end,

	["it notices somebody: a short start-up, then it hunts, and its slot is free"] = function()
		for kind, home in HomeLife.homes do
			for i, slot in home.slots do
				local place, life, b = living(kind, 1, 0)
				Den.settle(life, b, i, 0, 0.5)
				assert(b.state == "busy" and place.taken[i] and Den.calm(b.state))
				local s = sense()
				s.target = { x = b.x + 20, z = b.z + 20, seen = true }
				local now = 1
				Den.step(life, b, s, now, DT, true)
				assert(b.state == (if slot.leap then "leap" else "alert") and not Den.calm(b.state), `{kind} {b.state}`)
				local up = if slot.leap then Den.LEAP.seconds else slot.up
				while Den.owns(life, b) and now < 5 do
					now += DT
					Den.step(life, b, s, now, DT, true)
				end
				assert(b.state == "chase", `{kind} {slot.act}: {b.state}`)
				assert(math.abs(now - 1 - up) < 0.1, `{kind} {slot.act} takes {now - 1}`)
				assert(up <= 1.2, "that is not a short start-up")
				assert(not place.taken[i] and life.slot == nil and life.rise == nil and not life.perched)
			end
		end
	end,

	["a blow in the spring: it still gets out over the edge before it does anything else"] = function()
		local place, life, b = living("slime", 1, 0)
		local index = find("slime", "bathe")
		Den.settle(life, b, index, 0, 0.5)
		assert(life.perched)
		assert(Enemy.hit(b, "heavy", b.x, b.z + 4, 1) == "break" and b.state == "stagger")
		assert(not Den.owns(life, b))
		Den.quit(life)
		assert(life.rise and life.perched and not place.taken[index], "it would fall through the jelly")
		local now, s = 1, sense()
		s.target = { x = 0, z = 14, seen = true }
		while b.state ~= "chase" do
			now += DT
			Enemy.step(b, s, now, DT)
		end
		assert(Den.owns(life, b))
		Den.step(life, b, s, now, DT, false)
		assert(b.state == "leap")
		while b.state == "leap" do
			now += DT
			Den.step(life, b, s, now, DT, false)
		end
		local way = HomeLife.homes.slime.slots[index].way[1]
		assert(b.state == "chase" and math.abs(b.x - way[1]) < 0.01 and math.abs(b.z - way[2]) < 0.01)
		assert(not Den.owns(life, b) and life.rise == nil)
	end,

	["one can sneak up on a sleeping wolf, best from behind"] = function()
		local _, life, b = living("wolf", 1, 0)
		assert(Den.sight(life, b, 0, 10) == 1, "awake it sees as far as ever")
		Den.settle(life, b, find("wolf", "sleep"), 0, 0.5)
		local fx, fz = Enemy.look(b.yaw)
		local ahead = Mobs.wolf.sight * Den.sight(life, b, fx * 10, fz * 10)
		local behind = Mobs.wolf.sight * Den.sight(life, b, -fx * 10, -fz * 10)
		assert(ahead < 10 and behind < 5 and behind > Mobs.wolf.radius + 1, `{ahead} {behind}`)
		life.deaf = true
		assert(Den.sight(life, b, 1, 1) == 0)
	end,

	["nobody howls by day"] = function()
		local place = Den.place("wolf", 0, 0) :: Den.Place
		for roll = 0, 1, 0.01 do
			local slot = place.home.slots[Den.choose(place, false, roll) :: number]
			assert(not slot.night)
		end
		for i in place.home.slots do
			place.taken[i] = true
		end
		assert(Den.choose(place, true, 0.5) == nil)
	end,
}
