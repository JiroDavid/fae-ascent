local BossSounds = require("../src/shared/Data/BossSounds")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local Voice = require("../src/shared/Rules/BossVoice")

local BOSSES = {
	"antler_king",
	"assayer",
	"aurel",
	"drowned_toll",
	"dust_heir",
	"hesta",
	"red_cradle",
	"silk_matron",
	"slagback",
	"vaelith",
}
local BOARS = { "bristle_boar", "redroot_boar" }

local function lists(spec: BossSounds.Creature): { { name: string, layers: { BossSounds.Layer } } }
	local out = {}
	for name, layers in spec.cues do
		table.insert(out, { name = name, layers = layers })
	end
	for name, warn in spec.warns do
		table.insert(out, { name = `warn_{name}`, layers = warn.layers })
	end
	return out
end

local function names(events: { any }): string
	local out = {}
	for _, event in events do
		table.insert(out, event.cue)
	end
	return table.concat(out, " ")
end

local function run(
	kind: string,
	clip: string,
	marks: { [string]: number },
	length: number,
	til: number
): { [string]: number }
	local spec = BossSounds.CREATURES[kind]
	local heard, from = {}, 0
	for i = 0, math.floor(til * 60) do
		local t = i / 60
		for _, event in Voice.events(spec, clip, marks, length, from, t, i == 0) do
			heard[event.cue] = (heard[event.cue] or 0) + 1
		end
		from = t
	end
	return heard
end

return {
	["the ten bosses and two boars have a voice with every cue"] = function()
		local count = 0
		for _ in BossSounds.CREATURES do
			count += 1
		end
		assert(count == #BOSSES + #BOARS, `{count} creatures`)
		for _, list in { BOSSES, BOARS } do
			for _, kind in list do
				local spec = assert(BossSounds.CREATURES[kind], `{kind} has no voice`)
				assert(spec.identity ~= "" and BossSounds.PLACES[spec.place], `{kind}: identity or place`)
				for _, cue in { "idle", "notice", "strike", "ground", "parried", "posture", "death" } do
					assert(spec.cues[cue], `{kind} lacks {cue}`)
				end
				assert(spec.boss == (table.find(BOSSES, kind) ~= nil))
				assert(not spec.boss or spec.cues.phase, `{kind} lacks phase`)
				assert((spec.steps > 0) == (spec.cues.step ~= nil), `{kind}: steps and the step cue disagree`)
			end
		end
		assert(BossSounds.PLACES.redroot, "the infected forest has no loop")
		for _, zone in BossSounds.ZONES do
			assert(BossSounds.PLACES[zone.place])
		end
	end,
	["every layer is a known free library sound with sane numbers"] = function()
		local function check(where: string, layers: { BossSounds.Layer })
			assert(#layers >= 1, where)
			for _, layer in layers do
				assert(#layer.ids >= 1, where)
				for _, id in layer.ids do
					local asset = BossSounds.ASSETS[id]
					assert(asset and asset.creator == "ProSoundEffects", `{where}: {id} is not listed`)
				end
				assert(layer.volume > 0 and layer.volume <= 1, `{where}: volume`)
				assert(layer.pitch >= 0.4 and layer.pitch <= 1.8, `{where}: pitch`)
				assert(layer.spread >= 0 and layer.spread <= 0.08, `{where}: spread`)
				assert(layer.offset >= 0 and layer.offset < 4, `{where}: offset`)
				assert(layer.seconds > 0 and layer.seconds <= 8, `{where}: a long file must be cut`)
			end
		end
		for kind, spec in BossSounds.CREATURES do
			assert(spec.near > 0 and spec.far > spec.near and spec.breath[2] >= spec.breath[1], kind)
			for _, one in lists(spec) do
				check(`{kind} {one.name}`, one.layers)
				assert(#one.layers + 1 <= Voice.MOST, `{kind} {one.name} has more layers than may sound`)
			end
		end
		for answer, layers in BossSounds.ANSWERS do
			check(answer, layers)
		end
		for place, one in BossSounds.PLACES do
			for _, layer in one.layers do
				assert(BossSounds.ASSETS[layer.id] and layer.volume <= 0.4, place)
			end
		end
	end,
	["steps and common hits have more than one take"] = function()
		for kind, spec in BossSounds.CREATURES do
			for _, cue in { "step", "idle" } do
				local layers = spec.cues[cue]
				assert(not layers or #layers[1].ids >= 2, `{kind} {cue} always sounds the same`)
			end
		end
	end,
	["every warning of a creature can be told from its others"] = function()
		for kind, spec in BossSounds.CREATURES do
			local seen = {}
			for attack, warn in spec.warns do
				assert(BossSounds.ANSWERS[warn.answer], `{kind} {attack}: no answer`)
				local key = {}
				for _, layer in warn.layers do
					table.insert(key, table.concat(layer.ids, "+"))
					for _, answer in BossSounds.ANSWERS do
						assert(layer.ids[1] ~= answer[1].ids[1], `{kind} {attack} uses an answer sound as its own`)
					end
				end
				local signature = table.concat(key, " ")
				assert(not seen[signature], `{kind}: {attack} sounds like {seen[signature]}`)
				seen[signature] = attack
			end
		end
	end,
	["no warning borrows a sound the creature makes otherwise"] = function()
		for kind, spec in BossSounds.CREATURES do
			local other = {}
			for cue, layers in spec.cues do
				for _, layer in layers do
					for _, id in layer.ids do
						other[id] = cue
					end
				end
			end
			for attack, warn in spec.warns do
				for _, layer in warn.layers do
					for _, id in layer.ids do
						assert(not other[id], `{kind}: {attack} sounds like its {other[id]}`)
					end
				end
			end
		end
	end,
	["every attack clip that exists has its warning"] = function()
		for kind, spec in BossSounds.CREATURES do
			for name in MobClipIndex.raw[kind] or {} do
				local attack = string.match(name, "^attack_(.+)$")
				if attack then
					assert(Voice.warn(spec, attack), `{kind} has no warning for {attack}`)
				end
			end
		end
	end,
	["variants of an attack warn like the attack"] = function()
		local c = BossSounds.CREATURES
		for _, case in
			{
				{ "aurel", "measure_delayed", "measure" },
				{ "aurel", "highwater2", "highwater" },
				{ "dust_heir", "needle_late", "needle" },
				{ "slagback", "club_double", "club" },
				{ "hesta", "anvil2", "anvil" },
				{ "antler_king", "charge_turn", "charge_turn" },
				{ "drowned_toll", "toll3", "toll" },
			}
		do
			local warn, name = Voice.warn(c[case[1]], case[2])
			assert(warn and name == case[3], `{case[2]} gave {name}`)
		end
		assert(Voice.warn(c.hesta, "nothing") == nil)
	end,
	["an attack warns at its start, with the answer on the glint"] = function()
		local spec = BossSounds.CREATURES.aurel
		local marks = { glint1 = 0.53, release = 0.73, hit1 = 0.83 }
		local first = Voice.events(spec, "attack_measure", marks, 2, 0, 0.02, true)
		assert(#first == 1 and first[1].cue == "warn" and first[1].attack == "measure" and first[1].answerAt == 0.53)
		assert(#Voice.events(spec, "attack_measure", marks, 2, 0, 0.9, true) == 0, "joined late, still heard")
		local heard = run("aurel", "attack_measure", marks, 2, 2)
		assert(heard.warn == 1 and heard.strike == 1 and heard.ground == nil)
	end,
	["blows that reach the ground are heard there, each one"] = function()
		local heard = run("antler_king", "attack_rear", { release = 1, hit1 = 1.1, hit2 = 1.75 }, 3, 3)
		assert(heard.ground == 2 and heard.strike == 2, `{heard.ground} {heard.strike}`)
	end,
	["step marks are followed, a walk without them steps evenly"] = function()
		local marked = run("aurel", "walk", { step1 = 0.0167, step2 = 0.6667 }, 1.3, 2.59)
		assert(marked.step == 4, `{marked.step}`)
		assert(run("antler_king", "walk", {}, 1.2, 2.39).step == 8)
		assert(run("drowned_toll", "walk", {}, 2.4, 4.8).step == nil)
	end,
	["reactions, strokes and the marks of a phase"] = function()
		local toll = BossSounds.CREATURES.drowned_toll
		assert(names(Voice.events(toll, "kneel", {}, 5, 0, 0.01, true)) == "posture")
		assert(names(Voice.events(toll, "death_full", {}, 4, 0, 0.01, true)) == "death")
		local ring = Voice.events(toll, "attack_toll2", { stroke1 = 0.85, stroke2 = 1.55 }, 2.8, 1.5, 1.57, false)
		assert(#ring == 1 and ring[1].cue == "mark_stroke" and ring[1].index == 2)
		assert(Voice.ladder(1) == 1 and math.abs(Voice.ladder(7) - 2) < 1e-9)
		local roar = run("vaelith", "roar2", { tear1 = 1.4, burst1 = 2.5 }, 3.6, 3.6)
		assert(roar.phase == 1 and roar.mark_tear == 1 and roar.mark_burst == 1)
	end,
	["a creature has few voices, and a warning always gets one"] = function()
		local voices = {}
		local function add(cue: string, layers: number, now: number): boolean
			local ok = Voice.admit(voices, cue, layers, now)
			if ok then
				table.insert(voices, { cue = cue, rank = Voice.rank(cue), layers = layers, start = now, til = now + 9 })
			end
			return ok
		end
		assert(add("step", 2, 0) and not add("step", 2, 0.05))
		assert(add("step", 2, 0.5) and add("step", 2, 1) and #voices == 2, "a third footfall takes the oldest")
		assert(add("death", 4, 2))
		assert(not add("idle", 8, 3), "a breath must not silence a death")
		assert(add("warn_a", 3, 4) and add("warn_b", 6, 5), "a warning was refused")
		local used = 0
		for _, voice in voices do
			used += voice.layers
		end
		assert(used <= Voice.MOST, `{used} layers`)
		voices = { { cue = "death", rank = 9, layers = 8, start = 0, til = 1 } }
		assert(Voice.admit(voices, "idle", 1, 2) and #voices == 0, "what is over still counts")
	end,
	["the deepest place is heard, none outside"] = function()
		local best, level = Voice.place({
			{ place = "elderwood", distance = 80, radius = 100 },
			{ place = "redroot", distance = 10, radius = 55 },
		})
		assert(best == "redroot" and level == 1)
		assert(Voice.place({ { place = "redroot", distance = 60, radius = 55 } }) == nil)
	end,
	["off outside the lab unless the place switches it on"] = function()
		assert(Voice.on(true, nil) and Voice.on(false, true))
		assert(not Voice.on(false, nil) and not Voice.on(false, false))
		local fs = require("@lune/fs")
		assert(not string.find(fs.readFile("default.project.json"), "BossSoundMode", 1, true))
	end,
}
