--!strict
local BossFights = require("../src/shared/Data/BossFights")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local BossFight = require("../src/shared/Rules/BossFight")
local Dodge = require("../src/shared/Rules/Dodge")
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
					assert(clip and near(clip.length, change.time), `{kind} phase {i}`)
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
				for i = 1, 3000 do
					local now = i * 10
					local distance = 40 * roll()
					local id = BossFight.choose(
						row,
						memory,
						{ now = now, distance = distance, off = 0, phase = n, ready = {} },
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

	["a few tries for most, one for the practised, harder further on"] = function()
		local wrong = {}
		-- the average player's first try, and the players the fight is measured with
		local goals = {
			hesta = { 0.3, 0.55, 1 },
			drowned_toll = { 0.3, 0.6, 1 },
			antler_king = { 0.3, 0.6, 1 },
			red_cradle = { 0.3, 0.6, 1 },
			vaelith = { 0.2, 0.5, 1 },
			dust_heir = { 0.08, 0.35, 4 },
		}
		for kind, goal in goals do
			local count = goal[3]
			local careful = Sim.score(kind, "careful", count, 150)
			local average = Sim.score(kind, "average", count, 150)
			local careless = Sim.score(kind, "careless", count, 150)
			if average.first < goal[1] or average.first > goal[2] then
				table.insert(wrong, `{kind}: average wins {average.first} of first tries`)
			end
			if careful.first < average.first or average.first < careless.first then
				table.insert(wrong, `{kind}: care does not pay`)
			end
		end
		all(wrong)
	end,
}
