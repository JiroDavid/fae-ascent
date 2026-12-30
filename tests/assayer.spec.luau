local BossFights = require("../src/shared/Data/BossFights")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs")
local BossFight = require("../src/shared/Rules/BossFight")
local BossLaw = require("../src/shared/Rules/BossLaw")
local Enemy = require("../src/shared/Rules/Enemy")
local MobClip = require("../src/shared/Rules/MobClip")
local Sim = require("../tools/boss_sim")

local row = BossFights.assayer

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 0.02
end

local function random(seed: number): () -> number
	local state = seed
	return function()
		state = (state * 48271) % 2147483647
		return state / 2147483647
	end
end

local function marks(kind: string, name: string): any
	local clip = MobClipIndex.get(kind, name)
	assert(clip, `{kind}: no clip {name}`)
	return clip.marks
end

return {
	["every attack has its clip, its warning, its blows and the window of its rule"] = function()
		for id, attack in row.attacks do
			local found = marks("assayer", `attack_{id}`)
			assert(near(found.release, attack.release), `{id} release`)
			for i, strike in attack.strikes do
				assert(near(found[`hit{i}`], strike.at), `{id} hit{i}`)
			end
			local law = attack.law
			if law then
				local word = if law.kind == "hold" then "guard" else "watch"
				assert(near(found[`{word}_on`], law.from) and near(found[`{word}_off`], law.to), `{id} window`)
				assert(attack.strikes[1].law and attack.strikes[1].at >= law.to - 0.02, `{id} strikes too soon`)
			end
			local second = string.sub(id, -1) == "2"
			assert((found.own ~= nil) == second, `{id} own`)
		end
		for _, kind in { "assayer_witness", "assayer_witness_cracked" } do
			for id, attack in Mobs[kind].attacks do
				local found = marks(kind, `attack_{id}`)
				assert(near(found.release, attack.release) and near(found.hit1, attack.hits[1]), `{kind} {id}`)
			end
			for _, name in { "idle", "wake", "walk", "stagger", "death" } do
				marks(kind, name)
			end
		end
	end,

	["on its feet it breaks, rises and dies with clips of its own"] = function()
		for state, wanted in
			{ kneel = "kneel2", rise = "rise2", pinned = "pinned2", dead = "death_full2", downed = "downed" }
		do
			local names = MobClip.names({ state = state, phase = 2 })
			assert(names[1] == wanted, `{state}: {names[1]}`)
			assert(MobClip.names({ state = state, phase = 1 })[1] ~= wanted or state == "downed")
		end
		for _, name in { "kneel2", "rise2", "pinned2", "death2", "death_full2", "roar2", "phase2" } do
			marks("assayer", name)
		end
		assert(MobClip.dress(2, function(name)
			return MobClipIndex.has("assayer", name)
		end) == "phase2")
		assert(near(MobClipIndex.get("assayer", "roar2").length, row.phases[2].change.time))
		assert(near(MobClipIndex.get("assayer", "wake").length, row.wake))
		assert(near(MobClipIndex.get("assayer", "death_full").length, row.fall))
		assert(MobClip.at("pinned2", 1, 2.5) == 0.5)
	end,

	["what waits under the floor is hidden until it stands"] = function()
		local parts = {}
		for _, part in MobRigIndex.assayer.parts do
			parts[part.name] = true
		end
		for _, name in { "Skirt", "Rubble1", "Rubble2", "Rubble3" } do
			assert(parts[name], name)
			assert(table.find(BossFight.look(row, 1).hide, name), `{name} is seen while it sits`)
			assert(table.find(BossFight.look(row, 2).show, name), `{name} is missing when it stands`)
		end
	end,

	["each Witness holds one of six things, and both kinds wear the same body"] = function()
		for _, kind in { "assayer_witness", "assayer_witness_cracked" } do
			local parts = {}
			for _, part in MobRigIndex[kind].parts do
				parts[part.name] = true
			end
			local holds = (Mobs[kind] :: any).holds
			assert(#holds == 6)
			for _, name in holds do
				assert(parts[name], `{kind} has no {name}`)
			end
		end
	end,

	["only who breaks a rule is marked"] = function()
		local still = row.attacks.court.law :: BossLaw.Law
		local state = BossLaw.new()
		assert(not BossLaw.seen(state, still, "a", 0.2, 0, 0), "before the lamps are out")
		for t = 1.5, 3, 0.1 do
			assert(not BossLaw.seen(state, still, "a", t, 1, 1), "he only shifts his feet")
		end
		assert(not BossLaw.seen(state, still, "b", 1.5, 0, 0))
		assert(BossLaw.seen(state, still, "b", 1.8, 5, 0) and state.broke.b and not state.broke.a)
		assert(not BossLaw.seen(state, still, "b", 2, 9, 0), "told once")
		assert(not BossLaw.struck(state, still, "a", 2), "a blow breaks no law of standing")
		local hold = row.attacks.verdict.law :: BossLaw.Law
		local bell = BossLaw.new()
		assert(not BossLaw.struck(bell, hold, "a", 1) and BossLaw.struck(bell, hold, "a", 2))
		assert(not BossLaw.struck(bell, hold, "c", 3) and not BossLaw.seen(bell, hold, "c", 2, 0, 0))
	end,

	["from waking to the last blow it uses every attack, calls both clerks and never leaves its seat"] = function()
		local FRAME = 1 / 30
		local used, called = {}, {}
		for run = 1, 8 do
			local roll = random(run * 104729)
			local b = Enemy.new("assayer", 1, 0, 0, 0)
			b.hurt, b.allowed, b.memory = true, {}, BossFight.memory()
			local number, now = 0, 0
			local px, pz = 0, -20
			Enemy.roar(b, row.wake, now, "wake")
			for frame = 1, 30 * 300 do
				now += FRAME
				local share = 1 - frame / (30 * 290)
				local coming = row.phases[number + 1]
				if coming and share <= coming.from and not Enemy.attacking(b) then
					number += 1
					b.phase, b.breath, b.next = number, coming.breath, coming.opens
					table.clear(b.allowed :: any)
					for _, id in coming.attacks do
						(b.allowed :: any)[id] = true
					end
					if coming.change then
						Enemy.roar(b, coming.change.time, now)
					end
				end
				if frame % 60 == 0 then
					px, pz = (roll() - 0.5) * 50, -3 - roll() * 40
				end
				local events = Enemy.step(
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
				for _, event in events do
					if event.type == "call" and b.attack then
						called[row.attacks[b.attack].call.kind] = true
					end
				end
				assert(math.abs(b.x) < 0.5 and math.abs(b.z) < 0.5, "it left its seat")
				assert(b.yaw == 0, "it turned")
				if b.attack then
					used[b.attack] = true
				end
			end
		end
		for id in row.attacks do
			assert(used[id], `never {id}`)
		end
		assert(called.assayer_witness and called.assayer_witness_cracked)
	end,

	["it can be learned in a few tries"] = function()
		local average = Sim.score("assayer", "average", 1, 150)
		local careful = Sim.score("assayer", "careful", 1, 150)
		assert(average.first >= 0.2 and average.first <= 0.55, `average wins {average.first} of first tries`)
		assert(careful.first > average.first)
	end,
}
