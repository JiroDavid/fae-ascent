local BossFx = require("../src/shared/Data/BossFx")
local BossSounds = require("../src/shared/Data/BossSounds")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local NewMobs = require("../src/shared/Data/NewMobs")
local Rules = require("../src/shared/Rules/BossFx")

local rigs = {
	wolf = require("../src/shared/Data/MobRigs/wolf"),
	wendigo = require("../src/shared/Data/MobRigs/wendigo"),
	spitter = require("../src/shared/Data/MobRigs/spitter"),
	slime = require("../src/shared/Data/MobRigs/slime"),
	oni = require("../src/shared/Data/MobRigs/oni"),
	boar = require("../src/shared/Data/MobRigs/boar"),
	ridge_wolf = require("../src/shared/Data/MobRigs/ridge_wolf"),
	wendigo_new = require("../src/shared/Data/MobRigs/wendigo_v2"),
	briar_lurker = require("../src/shared/Data/MobRigs/briar_lurker"),
	bramble_witch = require("../src/shared/Data/MobRigs/bramble_witch"),
	bramble_witch_new = require("../src/shared/Data/MobRigs/bramble_witch_new"),
	antler_king = require("../src/shared/Data/MobRigs/antler_king"),
	assayer = require("../src/shared/Data/MobRigs/assayer"),
	aurel = require("../src/shared/Data/MobRigs/aurel"),
	bristle_boar = require("../src/shared/Data/MobRigs/bristle_boar"),
	cloister_oni = require("../src/shared/Data/MobRigs/cloister_oni_v2"),
	mire_slime = require("../src/shared/Data/MobRigs/mire_slime_v2"),
	mire_slime_big = require("../src/shared/Data/MobRigs/mire_slime_big_v2"),
	drowned_toll = require("../src/shared/Data/MobRigs/drowned_toll"),
	dust_heir = require("../src/shared/Data/MobRigs/dust_heir"),
	hesta = require("../src/shared/Data/MobRigs/hesta"),
	red_cradle = require("../src/shared/Data/MobRigs/red_cradle"),
	redroot_boar = require("../src/shared/Data/MobRigs/redroot_boar"),
	silk_matron = require("../src/shared/Data/MobRigs/silk_matron"),
	slagback = require("../src/shared/Data/MobRigs/slagback"),
	vaelith = require("../src/shared/Data/MobRigs/vaelith"),
}
NewMobs.dress(rigs :: any)

local function parts(kind: string): { [string]: boolean }
	local out = {}
	for _, part in (rigs :: any)[kind].parts do
		out[part.name] = true
	end
	return out
end

local function every(): { [string]: BossFx.Creature }
	local out = table.clone(BossFx.CREATURES)
	for kind, spec in BossFx.ORDINARY do
		assert(not out[kind], kind .. " is in both tables")
		out[kind] = spec
	end
	return out
end

-- every list of bits a creature has, by where it is written
local function lists(spec: BossFx.Creature): { [string]: { BossFx.Bit } }
	local out: { [string]: { BossFx.Bit } } = {
		gather = spec.gather,
		contact = spec.contact,
		release = spec.release or {},
		posture = spec.posture or {},
		death = spec.death or {},
		entrance = if spec.entrance then spec.entrance.bits else {},
		phase = if spec.phase then spec.phase.bits else {},
		breath = if spec.breath then spec.breath.bits else {},
	}
	for name, attack in spec.attacks do
		out[`{name} hit`] = attack.hit or {}
		out[`{name} release`] = attack.release or {}
		for i, bits in attack.hits or {} do
			out[`{name} hit{i}`] = bits
		end
	end
	for name, bits in spec.marks do
		out[`mark {name}`] = bits
	end
	return out
end

local function clips(kind: string): { [string]: any }
	return MobClipIndex.raw[kind] or {}
end

local function run(kind: string, clip: string, til: number): { any }
	local raw = clips(kind)[clip]
	local marks = MobClipIndex.get(kind, clip).marks
	local out, from = {}, 0
	for i = 0, math.floor(til * 60) do
		local t = i / 60
		for _, event in Rules.events(kind, clip, marks, raw.length, from, t, i == 0) do
			table.insert(out, { event = event, t = t })
		end
		from = t
	end
	return out
end

return {
	["the same creatures as the sounds, each with a rig"] = function()
		for kind in BossSounds.CREATURES do
			assert(BossFx.CREATURES[kind], kind .. " has no effects")
		end
		for kind in BossFx.CREATURES do
			assert(BossSounds.CREATURES[kind], kind .. " has no sounds")
			assert((rigs :: any)[kind], kind .. " has no rig here")
		end
	end,

	["every part that is named is on the rig"] = function()
		for kind, spec in every() do
			local have = parts(kind)
			local function need(name: string, where: string)
				assert(have[name], `{kind}: {where} names {name}`)
			end
			need(spec.body, "body")
			assert(#spec.parts >= 1 and #spec.parts <= BossFx.TRAILS, kind .. " trails more than the budget")
			for _, name in spec.parts do
				need(name, "parts")
			end
			for name, holder in spec.holders or {} do
				need(name, "holders")
				need(holder, "holders")
			end
			for name, attack in spec.attacks do
				assert(#(attack.parts or {}) <= BossFx.TRAILS, `{kind} {name}: more trails than the budget`)
				for _, part in attack.parts or {} do
					need(part, name)
				end
			end
			for _, part in if spec.glow then spec.glow.parts else {} do
				need(part, "glow")
			end
			for where, bits in lists(spec) do
				for _, bit in bits do
					local at = bit.at or "floor"
					if not table.find({ "tip", "floor", "feet", "body", "front" }, at) then
						need(at, where)
					end
				end
			end
		end
	end,

	["no colour outside the creature's palette and the style bible"] = function()
		for kind, spec in every() do
			for name, colour in spec.palette do
				assert(table.find(BossFx.COLOURS, colour), `{kind}: {name} is a colour of its own`)
			end
			assert(spec.palette[spec.trail] and spec.palette.dust, kind .. " has no trail or dust colour")
			if spec.glow then
				assert(spec.palette[spec.glow.colour], kind .. " glows in no colour")
			end
			for where, bits in lists(spec) do
				for _, bit in bits do
					assert(spec.palette[bit.colour or "dust"], `{kind} {where}: no colour {bit.colour}`)
				end
			end
		end
	end,

	["one cue stays inside the budget of particles, lights and pieces"] = function()
		local sparked = { puff = 6, mist = 6, motes = 6, ring = 1, glint = 1 }
		for kind, spec in every() do
			for where, bits in lists(spec) do
				local particles, lights, pieces = 0, 0, 0
				for _, bit in bits do
					if (sparked :: any)[bit.fx] then
						particles += if bit.fx == "ring" or bit.fx == "glint" then 1 else bit.n or 6
					elseif bit.fx == "light" then
						lights += 1
						assert((bit.size or 0) <= 16, `{kind} {where}: a light that wide floods the picture`)
					elseif bit.fx == "pieces" then
						pieces += bit.n or 6
					end
				end
				assert(particles <= BossFx.PARTICLES, `{kind} {where}: {particles} particles`)
				assert(lights <= BossFx.LIGHTS, `{kind} {where}: {lights} lights`)
				assert(pieces <= BossFx.PIECES, `{kind} {where}: {pieces} pieces`)
			end
		end
	end,

	["every attack of every clip is written down and answered as it sounds"] = function()
		for kind, spec in every() do
			for name in clips(kind) do
				local attack = string.match(name, "^attack_(.+)$")
				if attack then
					assert(Rules.attack(spec, attack), `{kind}: {attack} has no effects`)
					local answer = Rules.answer(kind, attack)
					assert(table.find({ "parry", "dodge", "jump", "out" }, answer), `{kind} {attack}: {answer}`)
				end
			end
		end
	end,

	["an attack gathers, glints before it hits, and hits once for every mark"] = function()
		for kind in BossFx.CREATURES do
			for name, raw in clips(kind) do
				if string.sub(name, 1, 7) ~= "attack_" then
					continue
				end
				local marks = MobClipIndex.get(kind, name).marks
				local seen, first = {}, {}
				for _, one in run(kind, name, raw.length) do
					local cue = one.event.cue
					seen[cue] = (seen[cue] or 0) + 1
					first[cue] = first[cue] or one.t
				end
				assert(seen.gather == 1 and seen.glint == 1, `{kind} {name}: no single warning`)
				local hits = 0
				for i = 1, 6 do
					hits += if marks[`hit{i}`] then 1 else 0
				end
				assert((seen.hit or 0) == hits, `{kind} {name}: {seen.hit or 0} of {hits} hits`)
				if hits > 0 then
					assert(first.glint < first.hit, `{kind} {name}: the glint comes too late`)
				end
			end
		end
	end,

	["a limb strikes only between its marks"] = function()
		local marks = { release = 0.8, trail_on = 0.8, hit1 = 0.9, trail_off = 1 }
		assert(not Rules.striking(marks, 0.5) and Rules.striking(marks, 0.9) and not Rules.striking(marks, 1.2))
		local bare = { release = 1.1, hit1 = 1.2 }
		assert(not Rules.striking(bare, 0.9) and Rules.striking(bare, 1.15) and not Rules.striking(bare, 1.6))
		assert(not Rules.striking({ stroke1 = 0.3 }, 0.3))
	end,

	["heat rises to the blow and cools after it"] = function()
		local marks = { release = 1, hit1 = 1.2 }
		assert(Rules.heat(marks, 0.3, 1) < Rules.heat(marks, 0.8, 1))
		assert(Rules.heat(marks, 1.1, 1) == 1)
		assert(Rules.heat(marks, 1.8, 1) < 0.6 and Rules.heat(marks, 5, 1) < 0.05)
	end,

	["an entrance and a phase change happen once, where their clip is"] = function()
		for kind, spec in BossFx.CREATURES do
			if spec.boss then
				assert(spec.entrance and spec.phase, kind .. " has no bigger moment")
			end
			for _, cue in { "entrance", "phase" } do
				local moment = (spec :: any)[cue]
				local raw = moment and clips(kind)[moment.clip]
				if raw then
					local marks = MobClipIndex.get(kind, moment.clip).marks
					assert(not moment.mark or marks[moment.mark], `{kind} {cue}: {moment.clip} has no {moment.mark}`)
					local count = 0
					for _, one in run(kind, moment.clip, raw.length) do
						count += if one.event.cue == cue then 1 else 0
					end
					assert(count == 1, `{kind} {cue}: {count} times`)
				end
			end
		end
	end,

	["somebody who arrives late sees nothing of what is over"] = function()
		local marks = { release = 0.8, hit1 = 0.9 }
		assert(#Rules.events("hesta", "attack_anvil", marks, 2, 0, 1.5, true) == 0)
	end,

	["no creature has more than its share of particles at once"] = function()
		local spent = {}
		assert(Rules.admit(spent, 100, 1, 0) == 100)
		assert(Rules.admit(spent, 100, 1, 0.5) == BossFx.PARTICLES - 100)
		assert(Rules.admit(spent, 10, 1, 0.6) == 0)
		assert(Rules.admit(spent, 10, 1, 1.2) == 10)
	end,

	["the game has it off until the switch"] = function()
		assert(Rules.on(true, nil) and Rules.on(false, true))
		assert(not Rules.on(false, nil) and not Rules.on(false, false))
	end,

	["every picture has a slot, no id until it is uploaded, and mote pictures exist"] = function()
		local count = 0
		for name, id in BossFx.TEXTURES do
			count += 1
			assert(id >= 0 and id % 1 == 0, name .. " is no asset id")
		end
		assert(count == 23, `{count} slots`)
		for kind, spec in every() do
			assert(not spec.motes or BossFx.TEXTURES[spec.motes], kind .. " motes have no slot")
		end
	end,

	["an ordinary enemy gains a blow and nothing else"] = function()
		for kind, spec in BossFx.ORDINARY do
			assert(not spec.boss and #spec.gather == 0 and not spec.entrance and not spec.phase, kind)
			assert(Rules.creature(kind) == spec)
			for name in clips(kind) do
				local attack = string.match(name, "^attack_(.+)$")
				if attack then
					assert(Rules.answer(kind, attack) == "out", `{kind} {attack} would show a warning of its own`)
				end
			end
		end
	end,
}
