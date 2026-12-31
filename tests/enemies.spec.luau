local fs = require("@lune/fs")
local Enemy = require("../src/shared/Rules/Enemy")
local MobClip = require("../src/shared/Rules/MobClip")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local MobPose = require("../src/shared/Rules/MobPose")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local MobWire = require("../src/shared/Rules/MobWire")
local Mobs = require("../src/shared/Data/Mobs")
local Turns = require("../src/shared/Rules/Turns")

local FRAME = 1 / 60

local function sense(over: { [string]: any }?): any
	local s = {
		target = nil,
		corner = nil,
		ask = function()
			return true
		end,
		room = function(_, _, distance)
			return distance
		end,
		roll = function()
			return 0.5
		end,
		slow = 0,
		pushX = 0,
		pushZ = 0,
	}
	for key, value in over or {} do
		s[key] = value
	end
	return s
end

-- runs an enemy for some seconds, each(b, events, now) after every frame
local function run(b, s, from: number, seconds: number, each: ((any, any, number) -> ())?)
	local now = from
	for _ = 1, math.round(seconds / FRAME) do
		now += FRAME
		local events = Enemy.step(b, s, now, FRAME)
		if each then
			each(b, events, now)
		end
	end
end

local function boss(): any
	local data = table.clone(Mobs.oni) :: any
	data.boss = true
	data.tough = { poise = 300, guard = 8, breaks = "kneel", kneel = 3, pull = 1, stun = 1 }
	return data
end

return {
	["every kind and every attack is complete and possible"] = function()
		for kind, mob in Mobs do
			assert(MobClipIndex.raw[kind] and MobRigIndex[kind], `{kind} is missing from an index`)
			assert(mob.walk < mob.run and mob.sight <= mob.keep, `{kind} speeds or ranges`)
			local count = 0
			for id, a in mob.attacks do
				count += 1
				local name = `{kind} {id}`
				assert(a.from < a.to and a.track <= a.release and a.release < a.duration, `{name} order`)
				assert(#a.hits > 0 or a.sweep or a.open, `{name} never hurts`)
				-- QUALITY_BAR rule 11
				assert(Enemy.firstBlow(a) >= 0.5, `{name} comes without a warning`)
				local last = a.release
				for _, hit in a.hits do
					assert(hit > last and hit < a.duration, `{name} hits out of order`)
					last = hit
				end
				-- a row moves in steps of its own, before it has aimed too
				if a.travel and not (a :: any).moves then
					assert(a.travel.from >= a.track and a.travel.to < a.duration, `{name} travels before it has aimed`)
				end
				assert((a.style == "ranged") == (a.shot ~= nil), `{name} shot`)
				assert((a.style == "charge") == (a.sweep ~= nil), `{name} sweep`)
				assert(Turns.MOST[Turns.class(a)], `{name} class`)
			end
			assert(count >= 2, `{kind} has only one attack`)
		end
	end,
	["an enemy sees, hunts, attacks and hurts on the frame the data says"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				-- never begun by itself
				if (attack :: any).onlyAfter then
					continue
				end
				local b = Enemy.new(kind, 1, 0, 0, 0)
				-- a row only starts what its phase has
				for i, phase in (mob :: any).fight and (mob :: any).fight.phases or {} do
					if not b.phase and table.find(phase.attacks, id) then
						b.phase = i
					end
				end
				-- only this attack is ready
				for other in mob.attacks do
					b.ready[other] = if other == id then 0 else math.huge
				end
				local away = (attack.from + attack.to) / 2
				local side = if (attack :: any).arcFrom then 1 else -1
				local s = sense({ target = { x = 0, z = side * away, seen = true } })
				local began, landed, swept = nil, {}, nil
				run(b, s, 0, attack.duration + 3, function(_, events, now)
					if b.attack and not began then
						began = b.start
						b.ready[id] = math.huge
					end
					for _, event in events do
						if event.type == "hit" or event.type == "shoot" or event.type == "burst" then
							table.insert(landed, now - began)
						elseif event.type == "sweep" and not swept then
							swept = now - began
						end
					end
				end)
				assert(began, `{kind} never starts {id}`)
				for i, hit in attack.hits do
					assert(landed[i] and math.abs(landed[i] - hit) <= FRAME + 1e-6, `{kind} {id} hit {i} is late`)
				end
				assert(#landed == #attack.hits, `{kind} {id} hits {#landed} times`)
				if attack.sweep then
					assert(swept and math.abs(swept - attack.sweep.from) <= FRAME + 1e-6, `{kind} {id} sweep`)
				end
			end
		end
	end,
	["the drawn blow lands within one frame of the damage"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				local name = `{kind} {id}`
				for _, hit in attack.hits do
					-- the furthest reach of the body that is moved as a whole
					local best, at = -1, 0
					for t = hit - 0.09, hit + 0.09, 1 / 480 do
						local blow = MobPose.blow(attack, t)
						if blow > best then
							best, at = blow, t
						end
					end
					assert(best > 0.99 and math.abs(at - hit) <= FRAME, `{name} is drawn {at - hit} s off`)
				end
				if attack.style == "leap" then
					local moment = {
						state = "strike",
						t = attack.hits[1],
						attack = attack,
						wayX = 0,
						wayZ = 0,
						speed = 0,
						clock = 0,
						seed = 0,
					}
					local pose = MobPose.at(moment, mob.stand, mob.radius)
					assert(math.abs(pose.y) < 0.4, `{name} is still in the air when it hurts`)
				end
				local clip = MobClipIndex.raw[kind][`attack_{id}`]
				if clip then
					assert(math.abs(clip.length - attack.duration) <= 0.05, `{name} clip length`)
					local release = clip.marks.release
					assert(release and math.abs(release - attack.release) <= 0.05, `{name} release`)
					for i, hit in attack.hits do
						local mark = clip.marks[`hit{i}`]
						assert(mark and math.abs(mark - hit) <= FRAME + 1e-6, `{name} mark hit{i}`)
					end
				end
			end
		end
	end,
	["rigs hang together and clips only move joints that exist"] = function()
		for kind, rig in MobRigIndex do
			local known, joints, parts = { HumanoidRootPart = true }, {}, {}
			for _, part in rig.parts do
				assert(not parts[part.name] and #part.size == 3 and #part.color == 3, `{kind} part {part.name}`)
				parts[part.name] = true
			end
			for _, joint in rig.joints do
				assert(known[joint.part0], `{kind} {joint.name} comes before its parent {joint.part0}`)
				assert(parts[joint.part1] and not known[joint.part1], `{kind} {joint.name} moves {joint.part1}`)
				known[joint.part1], joints[joint.name] = true, true
			end
			for name in parts do
				assert(known[name], `{kind} {name} hangs on nothing`)
			end
			for _, name in rig.flinch or {} do
				assert(joints[name], `{kind} flinches with {name}`)
			end
			for name, raw in MobClipIndex.raw[kind] do
				MobClipIndex.get(kind, name)
				for joint in raw.joints do
					assert(joints[joint], `{kind} {name} moves {joint}, which the rig does not have`)
				end
			end
		end
	end,
	["a moment finds the best clip there is"] = function()
		assert(MobClip.names({ state = "strike", attack = "bite" })[1] == "attack_bite")
		local names = MobClip.names({ state = "stagger", react = "heavy", side = "left" })
		assert(names[1] == "hit_heavy_left" and names[2] == "hit_heavy_front" and names[3] == "stagger")
		assert(MobClip.names({ state = "launched", react = "slam" })[1] == "slammed")
		assert(MobClip.names({ state = "chase", speed = 12 })[1] == "run")
		assert(MobClip.names({ state = "chase", speed = 0 })[1] == "idle")
		assert(MobClip.at("walk", 1, 2.25) == 0.25 and MobClip.at("kneel", 0.3, 2) == 0.3)
	end,
	["a clip with its own joints and a squash decodes"] = function()
		local clip = MobClip.decode({
			length = 1,
			fps = 10,
			marks = {},
			joints = { Jaw = { 0, 0, 0, 0, 10000, 10, 10000, 0, 0, 0 } },
			scale = { 0, 1000, 1000, 1000, 5, 1200, 700, 1200 },
		})
		assert(clip.joints.Jaw.values[2][1] == 1 and clip.joints.Jaw.times[2] == 1)
		assert(clip.scale and clip.scale.values[2][2] == 0.7 and clip.scale.times[2] == 0.5)
		assert(clip.root.values[1][1] == 0)
	end,
	["reactions follow the blow, from four sides"] = function()
		assert(Enemy.sideOf(0, 0, -5) == "front" and Enemy.sideOf(0, 0, 5) == "back")
		assert(Enemy.sideOf(0, 5, 0) == "right" and Enemy.sideOf(0, -5, 0) == "left")
		-- turned to look along -x
		assert(Enemy.sideOf(math.pi / 2, -5, 0) == "front" and Enemy.sideOf(math.pi / 2, 0, -5) == "right")
		local expect = { light = "stagger", heavy = "stagger", launch = "launched", slam = "launched" }
		for react, state in expect do
			local b = Enemy.new("slime", 1, 0, 0, 0)
			assert(Enemy.hit(b, react, 5, 0, 1) == "break" and b.state == state and b.react == react)
			assert(b.side == "right", b.side)
			assert(Enemy.look(b.push) < -0.99, "it is pushed towards the blow")
			local seen, furthest = {}, 0
			run(b, sense(), 1, 3, function()
				seen[b.state] = true
				furthest = math.min(furthest, b.x)
			end)
			assert(b.state == "idle" or b.state == "chase", b.state)
			assert((seen.downed and seen.rise or false) == (state == "launched"))
			assert(furthest < -0.3, `{react} does not move it`)
		end
	end,
	["a stronger body takes more before it gives way"] = function()
		local b = Enemy.new("oni", 1, 0, 0, 0)
		assert(Enemy.hit(b, "light", 0, -5, 1) == "flinch" and b.state == "idle")
		assert(Enemy.hit(b, "heavy", 0, -5, 1.2) == "flinch")
		assert(Enemy.hit(b, "light", 0, -5, 1.4) == "break")
		-- left alone it recovers its stance
		b = Enemy.new("oni", 1, 0, 0, 0)
		Enemy.hit(b, "heavy", 0, -5, 1)
		assert(Enemy.hit(b, "heavy", 0, -5, 1 + Enemy.CALM + 1) == "flinch")
	end,
	["a pull never cuts a stun short"] = function()
		local b = Enemy.new("slime", 1, 0, 0, 0)
		Enemy.stun(b, 2, 0)
		local till = b.till
		Enemy.pull(b, 10, 0, 5)
		Enemy.stun(b, 0, 0.1)
		Enemy.stun(b, 0.3, 0.1)
		assert(b.state == "stagger" and b.till == till)
		run(b, sense(), 0, 1.9)
		assert(b.state == "stagger" and b.x > 4, "the pull did not move it")
		run(b, sense(), 1.9, 0.3)
		assert(b.state ~= "stagger")
	end,
	["nobody can be held for ever"] = function()
		local reacts = { "light", "light", "heavy", "launch", "slam" }
		for kind in Mobs do
			for _, big in { false, true } do
				local b = Enemy.new(kind, 1, 0, 0, 0, if big then boss() else nil)
				local s = sense({ target = { x = 0, z = -4, seen = true } })
				local held, frames, blows, tick = 0, 0, 0, 0
				run(b, s, 0, 60, function(_, events, now)
					frames += 1
					held += if Enemy.controlled(b) then 1 else 0
					for _, event in events do
						blows += if event.type == "hit" or event.type == "sweep" then 1 else 0
					end
					-- three blows a second, a stun and a pull with each
					if now // (1 / 3) ~= tick then
						tick = now // (1 / 3)
						Enemy.hit(b, reacts[tick % #reacts + 1], 0, -4, now)
						Enemy.pull(b, 0, -4, 3)
						Enemy.stun(b, 1, now)
					end
					b.x, b.z = 0, 0
				end)
				local share = held / frames
				local name = if big then "a boss" else kind
				assert(share < (if big then 0.35 else 0.72), `{name} is held {share * 100} % of the time`)
				if big then
					assert(blows > 5, `a boss under fire lands {blows} blows in a minute`)
				end
			end
		end
	end,
	["a boss is not stunned, pulled or thrown, and damage alone never brings it down"] = function()
		local b = Enemy.new("oni", 1, 0, 0, 0, boss())
		Enemy.stun(b, 2, 0)
		Enemy.pull(b, 10, 0, 8)
		assert(b.state == "idle" and b.slide == nil)
		for i = 1, 200 do
			Enemy.hit(b, "slam", 0, -5, i * 0.5, 0.1, true)
			Enemy.stun(b, 2, i * 0.5)
			assert(not Enemy.pierce(b, i * 0.5) and b.state ~= "kneel")
		end
		assert(not Enemy.canFinish(b, "a"))
	end,
	["a perfect block brings an ordinary enemy to its knee, with no finisher"] = function()
		local b = Enemy.new("oni", 1, 0, 0, 0)
		b.guardTill = 100
		Enemy.daze(b, 1.5, 1)
		assert(b.state == "kneel" and b.till == 2.5 and not Enemy.canFinish(b, "a"))
	end,
	["three perfect guards in a row by one player bring a boss down"] = function()
		local b = Enemy.new("oni", 1, 0, 0, 0, boss())
		assert(Enemy.parried(b, "a", 1) == 1 and Enemy.parried(b, "b", 2) == 1 and Enemy.parried(b, "a", 3) == 2)
		assert(Enemy.unstreak(b, "a") and not Enemy.unstreak(b, "a"), "a hit starts his count again")
		assert(Enemy.parried(b, "a", 4) == 1 and Enemy.parried(b, "b", 5) == 2 and b.state ~= "kneel")
		assert(Enemy.parried(b, "b", 6) == 3 and b.state == "kneel" and b.till - 6 >= Enemy.DOWN_LEAST)
		assert(Enemy.canFinish(b, "a") and Enemy.parried(b, "a", 7) == 0 and next(b.parries) == nil)
		local small = Enemy.new("oni", 1, 0, 0, 0)
		assert(Enemy.parried(small, "a", 1) == 0)
	end,
	["a boss turns a flood of blows aside and answers, a few in a row count"] = function()
		local b = Enemy.new("hesta", 1, 0, 0, 0)
		b.state = "chase"
		for i = 1, Enemy.SPAM - 1 do
			assert(not Enemy.wards(b, "a", 0, -5, i * 0.45), `blow {i}`)
		end
		assert(Enemy.wards(b, "a", 0, -5, Enemy.SPAM * 0.45) and b.next and b.slide.z > 0)
		assert(Enemy.wards(b, "a", 0, -5, Enemy.SPAM * 0.45 + 0.3))
		-- a breath between, and the count starts again
		for i = 1, 20 do
			local at = 10 + i * 0.45 + (i // 4) * Enemy.SPAM_GAP
			assert(not Enemy.wards(b, "c", 0, -5, at), `paced blow {i}`)
		end
		b.state = "kneel"
		for i = 1, 12 do
			assert(not Enemy.wards(b, "a", 0, -5, 30 + i * 0.3), "down, it takes all of it")
		end
	end,
	["without health it kneels until it is finished, and nothing else reaches it"] = function()
		local b = Enemy.new("hesta", 1, 0, 0, 0)
		b.state = "chase"
		Enemy.beat(b, 1)
		assert(b.state == "kneel" and b.beaten and Enemy.canFinish(b, "a", 1, 0.5))
		run(b, sense(), 1, 30)
		Enemy.goHome(b, 31)
		Enemy.roar(b, 2, 31)
		assert(b.state == "kneel" and Enemy.hit(b, "slam", 5, 0, 31) == nil)
		-- a finisher that is broken off leaves it waiting on its knee
		assert(Enemy.reserve(b, "a", 2, 31) and Enemy.release(b, "a", 32) and b.state == "kneel" and b.beaten)
	end,
	["a finisher holds its victim for one player only"] = function()
		local b = Enemy.new("oni", 1, 0, 0, 0)
		assert(not Enemy.canFinish(b, "a"))
		assert(Enemy.reserve(b, "a", 2, 1))
		assert(not Enemy.reserve(b, "b", 2, 1) and not Enemy.canFinish(b, "b"))
		Enemy.stun(b, 5, 1)
		Enemy.pull(b, 10, 0, 5)
		assert(Enemy.hit(b, "launch", 5, 0, 1) == "flinch" and b.state == "pinned" and b.till == 3)
		assert(not Enemy.release(b, "b", 2) and Enemy.release(b, "a", 2) and b.state == "downed")
		-- the holder is gone: half a second later it is free
		b = Enemy.new("oni", 1, 0, 0, 0)
		Enemy.reserve(b, "a", 4, 1)
		Enemy.abandon(b, "a", 1.2)
		run(b, sense(), 1.2, 0.4)
		assert(b.state == "pinned")
		run(b, sense(), 1.6, 0.2)
		assert(b.state == "downed" and b.holder == nil)
	end,
	["one light, one heavy and two ranged attacks at a time, their blows apart"] = function()
		local book = {}
		assert(Turns.ask(book, "p", 1, "light", 10, 9))
		assert(not Turns.ask(book, "p", 1, "heavy", 12, 9), "one enemy took two turns")
		assert(not Turns.ask(book, "p", 2, "light", 11, 9), "two light attacks")
		assert(not Turns.ask(book, "p", 2, "heavy", 10.2, 9), "two blows at once")
		assert(Turns.ask(book, "p", 2, "heavy", 10.5, 9))
		assert(Turns.ask(book, "p", 3, "ranged", 11, 9) and Turns.ask(book, "p", 4, "ranged", 11.5, 9))
		assert(not Turns.ask(book, "p", 5, "ranged", 12, 9), "three shots")
		assert(Turns.ask(book, "q", 5, "light", 10, 9), "another player has turns of his own")
		Turns.done(book, 1)
		assert(Turns.ask(book, "p", 6, "light", 12.5, 9))
		-- a turn nobody ended runs out
		assert(Turns.ask(book, "p", 7, "light", 20, 19))
	end,
	["a pack of eight never strikes together, and everybody gets a turn"] = function()
		local book, pack, blows, struck = {}, {}, {}, {}
		local now = 0
		math.randomseed(4)
		for i = 1, 8 do
			local angle = i / 8 * 2 * math.pi
			pack[i] = Enemy.new("wolf", i, math.cos(angle) * 20, math.sin(angle) * 20, 0)
		end
		for _ = 1, 60 * 60 do
			now += FRAME
			for i, b in pack do
				local s = sense({
					target = { x = 0, z = 0, seen = true },
					roll = math.random,
					ask = function(blow, attack)
						return Turns.ask(book, "p", i, Turns.class(attack), blow, now)
					end,
				})
				for _, event in Enemy.step(b, s, now, FRAME) do
					if event.type == "hit" then
						table.insert(blows, now)
						struck[i] = true
					end
				end
				if not Enemy.attacking(b) then
					Turns.done(book, i)
				end
			end
		end
		assert(#blows > 20, `only {#blows} blows in a minute`)
		for i = 2, #blows do
			assert(blows[i] - blows[i - 1] >= Turns.GAP - 2 * FRAME, `two blows {blows[i] - blows[i - 1]} s apart`)
		end
		for i = 1, 8 do
			assert(struck[i], `wolf {i} never got a turn`)
		end
	end,
	["it goes home when it is led too far, and is well again"] = function()
		local b = Enemy.new("slime", 1, 0, 0, 0)
		local healed, left = false, false
		run(b, sense({ target = { x = 30, z = 0, seen = true } }), 0, 0.1)
		b.x = 61
		b.ready.pounce, b.ready.bump = math.huge, math.huge
		b.hurt = true
		run(b, sense({ target = { x = 70, z = 0, seen = true } }), 0.1, 10, function(_, events)
			left = left or b.state == "leash"
			for _, event in events do
				if event.type == "heal" then
					healed = true
					assert(math.abs(b.x) < 5 and not b.hurt)
				end
			end
		end)
		assert(left and healed)
	end,
	["a wall cuts a charge short and a corner is walked round"] = function()
		local b = Enemy.new("boar", 1, 0, 0, 0)
		b.ready.gore = math.huge
		local s = sense({
			target = { x = 0, z = -30, seen = true },
			room = function(_, _, distance)
				return math.min(distance, 6)
			end,
		})
		run(b, s, 0, 2.5)
		assert(b.z < -5 and b.z > -14, `it ran to {b.z}`)
		b = Enemy.new("boar", 1, 0, 0, 0)
		run(b, sense({ target = { x = 0, z = -30, seen = false }, corner = { x = 20, z = 0 } }), 0, 1)
		assert(b.x > 8 and b.state == "chase", "it does not follow the path")
	end,
	["shapes and shots reach what they should"] = function()
		local cone = { kind = "cone", radius = 9, half = 60 }
		assert(Enemy.inShape(cone, 0, 0, -8) and not Enemy.inShape(cone, 0, 0, 5) and Enemy.inShape(cone, 0, 0, 1))
		assert(not Enemy.inShape(cone, 0, 0, -9.5) and Enemy.inShape(cone, 0, 0, -9.5, 1))
		local circle = { kind = "circle", ahead = 5, radius = 3 }
		assert(Enemy.inShape(circle, 0, 0, -7) and not Enemy.inShape(circle, 0, 0, 0))
		-- a fast shot does not jump over anybody
		assert(Enemy.passes({ 0, 3, 0 }, { 0, 3, -40 }, { 1, 3, -20 }, 1.5))
		assert(not Enemy.passes({ 0, 3, 0 }, { 0, 3, -40 }, { 2, 3, -20 }, 1.5))
		assert(not Enemy.passes({ 0, 3, 0 }, { 0, 3, -10 }, { 0, 3, -20 }, 1.5))
	end,
	["places survive the trip to the clients and fit an unreliable event"] = function()
		local spots = {}
		for i = 1, MobWire.MOST do
			spots[i] = { id = i * 7, x = i * 10.25, y = -3.5, z = -2000 - i, yaw = i * 0.4 - 6, speed = i / 4 }
		end
		local data = MobWire.pack(1234.5, spots)
		assert(buffer.len(data) <= 900)
		local time, back = MobWire.unpack(data)
		assert(time == 1234.5 and #back == #spots)
		for i, spot in spots do
			local got = back[i]
			assert(got.id == spot.id and got.x == spot.x and got.y == spot.y and got.z == spot.z)
			local off = (got.yaw - spot.yaw + math.pi) % (2 * math.pi) - math.pi
			assert(math.abs(off) < 0.001 and math.abs(got.speed - spot.speed) <= 0.07)
		end
	end,
	["a blow jerks a body the way it was pushed and lets it settle"] = function()
		assert(MobPose.flinch("light", 0.035) > 0.1 and MobPose.flinch("light", MobPose.FLINCH) == 0)
		assert(MobPose.flinch("heavy", 0.035) > MobPose.flinch("light", 0.035))
		local moment =
			{ state = "launched", t = 0.31, react = "launch", wayX = 0, wayZ = 1, speed = 0, clock = 0, seed = 0 }
		local pose = MobPose.at(moment, 2, 2)
		assert(pose.y > 4 and pose.tiltX > 0.3, "it does not fly backwards")
	end,
	["one loop runs every enemy, and only players close by hear of it"] = function()
		local source = fs.readFile("src/server/Services/MobService.luau")
		local _, loops = string.gsub(source, "Heartbeat:Connect", "")
		assert(loops == 1, `{loops} loops`)
		assert(not string.find(source, "FireAllClients", 1, true))
		local client = fs.readFile("src/client/Mobs.client.luau")
		assert(string.find(client, 'Features"%)%)%.Combat then\n\treturn\nend'), "drawn in a place without combat")
	end,
	["every blow on a player asks whether he is rolling"] = function()
		local source = fs.readFile("src/server/Services/MobService.luau")
		local _, damages = string.gsub(source, "victim%.hum:TakeDamage", "")
		local guard = string.find(source, "PlayerGuard.protected(player", 1, true)
		local damage = string.find(source, "victim.hum:TakeDamage", 1, true)
		assert(damages == 1 and guard and damage and guard < damage)
	end,
}
