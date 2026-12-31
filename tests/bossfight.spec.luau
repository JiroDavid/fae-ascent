--!strict
local BossFights = require("../src/shared/Data/BossFights")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local BossFight = require("../src/shared/Rules/BossFight")
local Enemy = require("../src/shared/Rules/Enemy")
local Items = require("../src/shared/Data/Items")
local Loot = require("../src/shared/Data/Loot")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs")
local Dodge = require("../src/shared/Rules/Dodge")
local Enemy = require("../src/shared/Rules/Enemy")
local Sim = require("../tools/boss_sim")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 0.02
end

local function all(wrong: { string })
	table.sort(wrong)
	assert(#wrong == 0, "\n" .. table.concat(wrong, "\n"))
end

local function random(seed: number): () -> number
	local state = seed
	return function()
		state = (state * 48271) % 2147483647
		return state / 2147483647
	end
end

return {
	["every attack is timed as its clip is drawn"] = function()
		local wrong = {}
		for kind, row in BossFights do
			for id, attack in row.attacks do
				local clip = MobClipIndex.get(kind, attack.plays or `attack_{id}`)
				if not clip then
					table.insert(wrong, `{kind} {id}: no clip`)
					continue
				end
				local marks = clip.marks :: any
				if not attack.plays and not near(clip.length, attack.duration) then
					table.insert(wrong, `{kind} {id}: length {clip.length} not {attack.duration}`)
				end
				if not attack.plays and marks.release and not near(marks.release, attack.release) then
					table.insert(wrong, `{kind} {id}: release {marks.release} not {attack.release}`)
				end
				for i, strike in attack.strikes do
					if not marks[`hit{i}`] or not near(marks[`hit{i}`], strike.at) then
						table.insert(wrong, `{kind} {id}: hit{i} {marks[`hit{i}`]} not {strike.at}`)
					end
				end
			end
		end
		all(wrong)
	end,

	["the server holds a boss as long as the clips of its changes take"] = function()
		for kind, row in BossFights do
			for i, phase in row.phases do
				local change = phase.change
				if change then
					local clip = MobClipIndex.get(kind, change.clip)
					assert(clip and change.time <= 3, `{kind} phase {i}`)
					local knots = change.knots
					if knots then
						-- it may leave out the ends of its clip, never run past them
						assert(knots[1][1] == 0 and near(knots[#knots][1], change.time), `{kind} phase {i}`)
						for k = 2, #knots do
							assert(knots[k][1] > knots[k - 1][1] and knots[k][2] > knots[k - 1][2], `{kind} phase {i}`)
						end
						assert(knots[#knots][2] <= clip.length + 0.01, `{kind} phase {i}`)
					else
						assert(near(clip.length, change.time), `{kind} phase {i}`)
					end
				end
			end
		end
		for name, seconds in { wake = BossFights.vaelith.wake, death_full = BossFights.vaelith.fall } do
			local clip = MobClipIndex.get("vaelith", name)
			assert(clip and near(clip.length, seconds), `vaelith {name}`)
		end
	end,

	["rows hang together"] = function()
		local wrong = {}
		for kind, row in BossFights do
			for _, phase in row.phases do
				for _, id in phase.attacks do
					if not row.attacks[id] then
						table.insert(wrong, `{kind}: no attack {id}`)
					end
				end
				for _, id in { phase.opens or phase.attacks[1], phase.tire and phase.tire.attack or phase.attacks[1] } do
					if not row.attacks[id] then
						table.insert(wrong, `{kind}: no attack {id}`)
					end
				end
				for _, name in phase.swap or {} do
					if not MobClipIndex.has(kind, name) then
						table.insert(wrong, `{kind}: no clip {name}`)
					end
				end
				if phase.change and not MobClipIndex.has(kind, phase.change.clip) then
					table.insert(wrong, `{kind}: no clip {phase.change.clip}`)
				end
			end
			for id, attack in row.attacks do
				for _, follow in attack.follow or {} do
					if not row.attacks[follow.id] then
						table.insert(wrong, `{kind} {id}: follows with {follow.id}`)
					end
				end
				if attack.track > math.max(attack.release, attack.moves and attack.moves[1].from or 0) + 0.25 then
					table.insert(wrong, `{kind} {id}: still turns while it strikes`)
				end
			end
		end
		all(wrong)
	end,

	["every attack can be answered in time, one blow after another"] = function()
		local wrong = {}
		for kind, row in BossFights do
			for id, attack in row.attacks do
				local blows = Sim.blows(attack)
				if #blows > 0 and not Sim.plan(attack) then
					table.insert(wrong, `{kind} {id}: no way through`)
				end
				-- parrying is a skill, nobody may need it
				if #blows > 0 and not Sim.plan(attack, "P") then
					table.insert(wrong, `{kind} {id}: only a parry gets through`)
				end
				for i, blow in blows do
					if blow.at < 0.5 then
						table.insert(wrong, `{kind} {id}: blow {i} comes {blow.at} seconds after it shows`)
					end
				end
			end
		end
		all(wrong)
	end,

	["blows and rings that land together share an answer"] = function()
		local wrong = {}
		for kind, row in BossFights do
			for id, attack in row.attacks do
				local blows = Sim.blows(attack)
				for i, blow in blows do
					local before = blows[i - 1]
					if before and blow.at - before.at <= Dodge.TO - Dodge.FROM then
						local shared = false
						for _, way in string.split(before.answers, "") do
							shared = shared or string.find(blow.answers, way) ~= nil
						end
						if not shared then
							table.insert(wrong, `{kind} {id}: {i - 1} and {i} ask for two things at once`)
						end
					end
				end
				for i, strike in attack.strikes do
					local ring, shape = strike.ring, strike.shape or attack.shape
					if ring and (shape.radius or 0) / ring.speed > 0.4 then
						table.insert(wrong, `{kind} {id}: one jump does not clear blow {i} and its ring`)
					end
				end
			end
		end
		all(wrong)
	end,

	["after every attack the slowest weapon has a swing"] = function()
		local wrong = {}
		local slowest = Sim.slowest()
		for kind, row in BossFights do
			for n, phase in row.phases do
				for _, id in phase.attacks do
					local window = Sim.window(row, n, row.attacks[id])
					if window < slowest + 0.1 then
						table.insert(wrong, `{kind} {id}: {window} seconds, a swing takes {slowest}`)
					end
				end
			end
		end
		all(wrong)
	end,

	["close up there is always a choice, and never the same three times"] = function()
		local wrong = {}
		for kind, row in BossFights do
			for n, phase in row.phases do
				local roll, memory, seen = random(7), BossFight.memory(), {}
				local last, same, rests, tired = "", 0, 0, false
				local behind = false
				for _, id in phase.attacks do
					behind = behind or row.attacks[id].arcFrom ~= nil
				end
				for i = 1, 3000 do
					local now = i * 10
					local distance = 40 * roll()
					-- somebody behind it every so often, for the blows that only answer that
					local off = if behind and i % 4 == 0 then 180 else 0
					local id = BossFight.choose(
						row,
						memory,
						{ now = now, distance = distance, off = off, phase = n, ready = {} },
						roll
					)
					tired = tired or (phase.tire ~= nil and id == phase.tire.attack)
					if id and not (phase.tire and id == phase.tire.attack) then
						seen[id] = true
						local family = BossFight.family(row, id)
						same = if family == last then same + 1 else 1
						last = family
						if same > 2 then
							table.insert(wrong, `{kind}: {family} three times`)
							break
						end
					end
					rests += if BossFight.pause(row, memory, n, now, roll) > 0 then 1 else 0
				end
				assert(not phase.tire or tired, `{kind} never tires`)
				for _, id in phase.attacks do
					if not seen[id] then
						table.insert(wrong, `{kind} phase {n}: never {id}`)
					end
				end
				assert(phase.tire or rests > 100, `{kind} never lets up`)
				local close = 0
				for _, id in phase.attacks do
					local attack = row.attacks[id]
					close += if attack.from <= 5 and attack.to >= 5 then 1 else 0
				end
				if close < 2 then
					table.insert(wrong, `{kind} phase {n}: {close} attacks at five studs`)
				end
			end
		end
		all(wrong)
	end,

	["the body goes where the clip was drawn for"] = function()
		local moves = BossFights.vaelith.attacks.sidecut.moves :: any
		local ahead, right = BossFight.offset(moves, 2, 1)
		assert(near(ahead, 3.4) and near(right, -4))
		local back = BossFight.offset(BossFights.vaelith.attacks.grab.moves :: any, 3, 1)
		assert(near(back, 0), "he does not come back to the sword")
		local leap = BossFights.vaelith.attacks.leap.moves :: any
		assert(near(BossFight.offset(leap, 2, BossFight.scale(leap, 7, 3)), 4))
		local x, z, fx, fz = BossFight.blink(0, 0, 0, -20, 6)
		assert(near(x, 0) and near(z, -26) and near(fx, 0) and near(fz, 1))
	end,

	["a guard only does what the blow allows"] = function()
		assert(BossFight.guarded("PBD", "perfect", 0.4, 0.1, 0.2) == "perfect")
		assert(BossFight.guarded("BD", "perfect", 0.4, 0.1, 0.2) == "blocked")
		assert(BossFight.guarded("D", "perfect", 0.4, 0.1, 0.2) == nil)
		assert(BossFight.guarded("pbD", "perfect", 0.4, 0.15, 0.2) == "blocked")
		assert(select(2, BossFight.guarded("bD", "blocked", 0.4, 1, 0.2)) == 0.7)
	end,

	["Slagback rolls over the ground his body crosses and clubs only behind him"] = function()
		local row = BossFights.slagback
		local roll, club = row.attacks.roll, row.attacks.club
		local function struck(attack: any, x: number, z: number): number
			local count = 0
			for _, strike in attack.strikes do
				count += if Enemy.inShape(strike.shape or attack.shape, 0, x, z, 1) then 1 else 0
			end
			return count
		end
		-- he faces -z, his right is +x
		assert(struck(roll, 0, 0) == 1 and struck(roll, 10, -8) == 1 and struck(roll, 12, 10) == 1)
		assert(struck(roll, -9, 0) == 0 and struck(roll, 16, 0) == 0)
		assert(struck(club, 0, 12) == 1 and struck(club, 6, 9) == 1 and struck(club, 0, -10) == 0)
		for n, phase in row.phases do
			local memory, next_ = BossFight.memory(), random(3)
			for i = 1, 500 do
				local seen = { now = i * 30, distance = 8, off = 90, phase = n, ready = {} }
				local id = BossFight.choose(row, memory, seen, next_)
				assert(not id or not string.find(id, "club"), `phase {n}: {id} at 90 degrees`)
				memory.restUntil = 0
			end
			assert(phase.attacks[2] and row.attacks[phase.attacks[2]].arcFrom == 110)
		end
	end,

	["looks change at the marks of the change"] = function()
		local row = BossFights.vaelith
		local marks = { tear1 = 1.4, burst1 = 2.5 }
		assert(table.find(BossFight.look(row, 1).hide, "HeadBroken"))
		local early = BossFight.look(row, 2, 0.5, marks)
		assert(table.find(early.hide, "HeadBroken") and not table.find(early.hide, "BandUpper"))
		local torn = BossFight.look(row, 2, 2, marks)
		assert(table.find(torn.hide, "BandUpper") and not table.find(torn.hide, "Head"))
		local done = BossFight.look(row, 2)
		assert(table.find(done.hide, "Head") and not table.find(done.hide, "HeadBroken"))
	end,

	-- 7 of 10: the first time a boss takes a few tries, the first one fewer, and nobody wins by clicking
	["a few tries for a first timer, and left click alone nearly always loses"] = function()
		local wrong = {}
		local kinds = { "bramble_witch", "thorn_golem" }
		for kind in BossFights do
			table.insert(kinds, kind)
		end
		for _, kind in kinds do
			local count = Sim.row(kind).party
			-- the Silk Matron and the Assayer have tests of their own for some of this
			local first = Sim.score(kind, "first", count, 400, 30)
			local low, high = if kind == "hesta" then 3 else 4, if kind == "hesta" then 4 else 6
			if first.tries < low or first.tries > high then
				table.insert(wrong, `{kind}: a first timer needs {first.tries} tries`)
			end
			if Sim.score(kind, "careful", count, 400, 30).tries > first.tries then
				table.insert(wrong, `{kind}: care does not pay`)
			end
			local spam = Sim.wins(kind, "spam", count, 200)
			if spam > 0.05 then
				table.insert(wrong, `{kind}: left click alone wins {spam}`)
			end
			local time = first.time
			local shortest, longest = if kind == "hesta" then 60 else 80, if kind == "hesta" then 90 else 150
			if time < shortest or time > longest then
				table.insert(wrong, `{kind}: a win takes {time} seconds`)
			end
		end
		all(wrong)
	end,
	["every blow has a wind up and an answer, and every boss gives blows to parry"] = function()
		local wrong = {}
		for kind, row in BossFights do
			for n, phase in row.phases do
				local parried, whole = 0, 0
				for _, id in phase.attacks do
					local attack = row.attacks[id]
					local open = false
					for _, blow in Sim.blows(attack) do
						if blow.at < 0.35 or blow.answers == "" then
							table.insert(wrong, `{kind} {id}: at {blow.at}, answers "{blow.answers}"`)
						end
						open = open or not BossFight.unparryable(blow.answers, nil)
					end
					whole += attack.weight
					parried += if open then attack.weight else 0
				end
				if parried / whole < 0.25 then
					table.insert(wrong, `{kind} phase {n}: only {parried} of {whole} can be parried`)
				end
			end
		end
		all(wrong)
	end,
	["only the big, the areas and what no guard answers lie on the ground"] = function()
		local small = { shape = { kind = "cone", radius = 9, half = 70 }, answers = "PBD" }
		local attack: any = {}
		assert(not BossFight.marked(attack, small))
		assert(BossFight.marked(attack, { shape = small.shape, answers = "D" }) and BossFight.unparryable("BD", nil))
		assert(BossFight.marked(attack, { shape = { kind = "circle", ahead = 0, radius = 12 }, answers = "PBD" }))
		assert(BossFight.marked(attack, { shape = small.shape, answers = "PBD", ring = true }))
		assert(BossFight.marked({ guard = "ignore" }, { shape = small.shape }))
		assert(not BossFight.marked({ guard = "break" }, { shape = small.shape }))
	end,
	["every part, mark and clip a row names exists"] = function()
		local wrong = {}
		for kind, row in BossFights do
			local parts = {}
			for _, part in MobRigIndex[kind].parts do
				parts[part.name] = true
			end
			for _, spec in (MobRigIndex[kind] :: any).phase2 or {} do
				parts[string.sub(spec.mesh, #kind + 2)] = true
			end
			local function clip(name: string)
				if not MobClipIndex.has(kind, name) then
					table.insert(wrong, `{kind}: no clip {name}`)
				end
			end
			local function look(one: BossFight.Look)
				for _, list in { one.hide, one.show } do
					for _, name in list do
						if not parts[name] then
							table.insert(wrong, `{kind}: no part {name}`)
						end
					end
				end
				for name in one.glow do
					if not parts[name] then
						table.insert(wrong, `{kind}: no part {name} to glow`)
					end
				end
			end
			for _, name in { "idle", "walk", "kneel", "pinned", "rise", "death" } do
				clip(name)
			end
			clip(if MobClipIndex.has(kind, "wake") then "wake" else "up")
			if row.veil then
				look({ hide = row.veil.wake, show = row.veil.change, glow = {} })
			end
			for _, phase in row.phases do
				if phase.look then
					look(phase.look)
				end
				if phase.change then
					clip(phase.change.clip)
				end
				for mark, one in phase.marks or {} do
					local drawn = phase.change and MobClipIndex.get(kind, phase.change.clip)
					if not (drawn and (drawn.marks :: any)[mark]) then
						table.insert(wrong, `{kind}: no mark {mark}`)
					end
					look(one)
				end
				for _, to in phase.swap or {} do
					clip(to)
				end
				for _, id in phase.attacks do
					if not row.attacks[id] then
						table.insert(wrong, `{kind}: no attack {id}`)
					end
				end
			end
			local mob = Mobs[kind]
			if mob then
				local own = Loot[kind] and Loot[kind].drops[1].item
				if not (own and Items[own] and own == mob.drop) then
					table.insert(wrong, `{kind}: its own material {mob.drop} is not its first drop`)
				end
			end
		end
		all(wrong)
	end,

	["a whole fight from waking to death throws every attack"] = function()
		local FRAME = 1 / 30
		local wrong = {}
		for kind, row in BossFights do
			if not Mobs[kind] then
				continue
			end
			local used = {}
			for fight = 1, 6 do
				local roll = random(fight * 7919)
				local b = Enemy.new(kind, 1, 0, 0, 0)
				local bound = 60 - b.data.radius
				b.bound, b.hurt, b.allowed, b.memory = bound, true, {}, BossFight.memory()
				local number, now = 0, 0
				local px, pz, goalX, goalZ = 20, 0, 20, 0
				local last: string? = nil
				Enemy.roar(b, row.wake, now, "wake")
				for frame = 1, 30 * 300 do
					now += FRAME
					local share = 1 - frame / (30 * 290)
					local next = row.phases[number + 1]
					if next and share <= next.from and not Enemy.attacking(b) then
						number += 1
						b.phase, b.breath, b.next = number, next.breath, next.opens
						table.clear(b.allowed :: any)
						for _, id in next.attacks do
							(b.allowed :: any)[id] = true
						end
						if next.change then
							Enemy.roar(b, next.change.time, now)
						end
					end
					if frame % 60 == 0 then
						-- at his side, behind it, or across the field
						local a, far = roll() * 6.28, if roll() < 0.6 then 3 + roll() * 9 else roll() * 45
						goalX = math.clamp(b.x + math.cos(a) * far, -bound, bound)
						goalZ = math.clamp(b.z + math.sin(a) * far, -bound, bound)
					end
					local dx, dz = goalX - px, goalZ - pz
					local far = math.sqrt(dx * dx + dz * dz)
					if far > 0.5 then
						px, pz = px + dx / far * 18 * FRAME, pz + dz / far * 18 * FRAME
					end
					Enemy.step(
						b,
						{
							target = { x = px, z = pz, seen = true },
							ask = function()
								return true
							end,
							room = function(_, _, d)
								return d
							end,
							roll = roll,
							slow = 0,
							pushX = 0,
							pushZ = 0,
						} :: any,
						now,
						FRAME
					)
					Enemy.keepIn(b)
					if b.x ~= b.x or b.z ~= b.z then
						table.insert(wrong, `{kind}: lost its place`)
						break
					end
					if b.attack then
						used[b.attack] = true
						last = b.attack
					elseif last and number > 0 then
						local deed = ({ "parried", "healed", "fled", "hit" })[1 + math.floor(roll() * 4)]
						local more = BossFight.follow(row, b.memory :: any, last, deed :: any, number, roll)
						if more then
							b.next = more
						end
						last = nil
					end
				end
				if number ~= #row.phases then
					table.insert(wrong, `{kind}: reached phase {number} only`)
				end
				Enemy.die(b, now)
				if b.state ~= "dead" or b.attack then
					table.insert(wrong, `{kind}: does not die`)
				end
			end
			local duel = (Mobs[kind] :: any).duel
			for id in row.attacks do
				-- the answer of its guard is not a choice
				local answers = duel and duel.guard.answer == id
				for _, phase in row.phases do
					answers = answers or phase.answer == id
				end
				if not used[id] and not answers then
					table.insert(wrong, `{kind}: {id} was never thrown`)
				end
			end
		end
		all(wrong)
	end,
}
