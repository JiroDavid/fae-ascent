local fs = require("@lune/fs")
local Boss = require("../src/shared/Rules/Boss")
local Bosses = require("../src/shared/Data/Bosses")
local Enemy = require("../src/shared/Rules/Enemy")
local MobClip = require("../src/shared/Rules/MobClip")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs")

local CLIPS = "src/shared/Data/MobClips"

return {
	["a boss sleeps until its fight, wakes with one clip and roars for a phase with another"] = function()
		assert(MobClip.names({ state = "idle", sleeps = true })[1] == "sleep")
		assert(MobClip.names({ state = "idle" })[1] == "idle", "others do not sleep")
		assert(MobClip.names({ state = "chase", sleeps = true })[1] == "idle", "awake it stands")
		local b = Enemy.new("bramble_witch", 1, 0, 0, 0)
		Enemy.roar(b, 2.4, 1, "wake")
		assert(MobClip.names({ state = b.state, react = b.react })[1] == "wake")
		b.state = "chase"
		Enemy.hit(b, "heavy", 5, 0, 8)
		Enemy.roar(b, 2, 9)
		assert(MobClip.names({ state = b.state, react = b.react })[1] == "roar", b.react)
		assert(MobClip.at("sleep", 4, 9) == 1 and MobClip.at("phase2", 2, 5) == 1 and MobClip.at("wake", 2.4, 9) == 2.4)
		assert(MobClip.names({ state = "dead" })[1] == "death_full" and MobClip.names({ state = "dead" })[2] == "death")
	end,
	["after a finisher that did not kill it a boss is drawn with a clip in every state"] = function()
		for kind in Bosses do
			local clips = MobClipIndex.raw[kind]
			for _, state in
				if clips.idle then { "pinned", "downed", "rise", "kneel", "chase", "idle", "roar", "dead" } else {}
			do
				local found = false
				for _, name in MobClip.names({ state = state }) do
					found = found or clips[name] ~= nil
				end
				assert(found, `{kind} has nothing for {state}`)
			end
		end
	end,
	["a phase with a roar of its own plays that one"] = function()
		assert(MobClip.names({ state = "roar", phase = 3 })[1] == "roar3")
		assert(MobClip.names({ state = "roar", phase = 3 })[2] == "roar")
		assert(MobClip.names({ state = "roar", react = "wake", phase = 1 })[1] == "wake")
		for kind, spec in Bosses do
			for i = 2, #spec.phases do
				local clip = MobClipIndex.raw[kind][`roar{i}`]
				assert(not clip or math.abs(clip.length - spec.roar) < 0.02, `{kind} roar{i}`)
			end
		end
	end,
	["the latest phase there is a body for is worn, none in the first"] = function()
		local two = function(name)
			return name == "phase2"
		end
		local three = function(name)
			return name == "phase2" or name == "phase3"
		end
		assert(MobClip.dress(1, three) == nil and MobClip.dress(2, three) == "phase2")
		assert(MobClip.dress(3, three) == "phase3" and MobClip.dress(3, two) == "phase2")
		assert(MobClip.dress(3, function()
			return false
		end) == nil)
	end,
	["the server waits as long as the clips of a boss take"] = function()
		for kind, spec in Bosses do
			local clips = MobClipIndex.raw[kind]
			for name, seconds in { wake = spec.wake, roar = spec.roar, death_full = spec.fall } do
				local clip = clips[name]
				assert(not clip or math.abs(clip.length - seconds) < 0.02, `{kind} {name}: {seconds} s on the server`)
			end
			for i = 2, #spec.phases do
				local clip = clips[`phase{i}`]
				assert(not clip or not clip.marks.own, `{kind} phase{i} cannot be its own`)
			end
			if clips.idle then
				for _, name in { "sleep", "wake", "roar", "phase2", "death_full" } do
					assert(clips[name], `{kind} has no {name}`)
				end
			end
		end
	end,
	["clips in several files all reach the index"] = function()
		for _, file in fs.readDir(CLIPS) do
			local kind, part = string.match(file, "^(.-)_(%d+)%.luau$")
			if kind and part then
				local more = require(`../{CLIPS}/{kind}_{part}`) :: any
				assert(MobClipIndex.raw[kind], `{file} belongs to nobody`)
				for name, clip in more do
					assert(MobClipIndex.raw[kind][name] == clip, `{file}: {name} is not in the index`)
				end
			end
			assert(#fs.readFile(`{CLIPS}/{file}`) < 200000, `{file} is too long for a script`)
		end
	end,
	["the lab kneels everybody for long enough, and no phase of a boss breaks it off"] = function()
		for kind, data in Mobs do
			for _, state in { "idle", "chase", "strike", "leash", "roar", "stagger", "launched" } do
				local b = Enemy.new(kind, 1, 0, 0, 0)
				b.state = state
				assert(Enemy.kneel(b, 10, 1) and b.state == "kneel" and b.till == 11, `{kind} {state}`)
				assert(Enemy.canFinish(b, "me", 0.2))
				local s: any = { slow = 0, pushX = 0, pushZ = 0, roll = math.random }
				for t = 1, 10.9, 0.1 do
					Enemy.step(b, s, t, 0.1)
				end
				assert(b.state == "kneel", `{kind} got up`)
				assert(Enemy.reserve(b, "me", 3, 10.9))
				assert(not Enemy.kneel(b, 10, 11), "held by a finisher")
			end
			if data.boss then
				local f = Boss.new(Bosses[kind], 60)
				Boss.last(f, 1)
				for t = 1, 10, 0.15 do
					for _, event in Boss.step(f, { a = { far = 5, near = 5, alive = true } }, true, true, 0.1, t) do
						assert(event == "scale", `{kind} {event}`)
					end
				end
				assert(Boss.most(f, 100, 1000, 1e9) == 100, "it can be killed")
			end
		end
	end,
	-- the drawing needs the engine, so these only read the source
	["MobView: the phase comes from the model, goes over finishers, and the body fades after its clip"] = function()
		local view = fs.readFile("src/client/MobView.luau")
		local server = fs.readFile("src/server/Services/MobService.luau")
		assert(string.find(view, 'GetAttribute("BossPhase")', 1, true))
		local pair = string.find(view, "pair(view.model", 1, true) :: number
		assert(string.find(view, "wear(view, pose, over", pair, true), "a finisher takes the body of the phase off")
		assert(string.find(view, "clip.marks.own", 1, true) and string.find(view, "full.length", 1, true))
		assert(string.find(server, "fight.spec.fall + FADES", 1, true))
		local paid = string.find(server, "	reward(mob)", 1, true) :: number
		assert(paid < string.find(server, "task.delay(remains, remove", 1, true) :: number, "paid at the blow")
		assert(string.find(server, "if not Features.Lab or not mob", 1, true), "only in the lab")
	end,
	["phase clips only hold joints the rig has"] = function()
		for kind in Bosses do
			local joints = {}
			for _, joint in MobRigIndex[kind].joints do
				joints[joint.name] = true
			end
			for i = 2, 3 do
				local clip = MobClipIndex.raw[kind][`phase{i}`]
				for name in if clip then clip.joints else {} do
					assert(joints[name], `{kind} phase{i} {name}`)
				end
			end
		end
	end,
}
