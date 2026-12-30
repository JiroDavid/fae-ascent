local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local Clips: { [string]: any } = {}
for _, file in { "Clips6Npc", "Clips6NpcWork", "Clips6NpcLife" } do
	for name, clip in (require :: any)(`../src/shared/Data/{file}`) do
		Clips[name] = clip
	end
end
local Tools = require("../src/shared/Data/NpcTools")
local Features = require("../src/shared/Features")

-- the data modules use Roblox types as globals
local function load(path: string): any
	local source = fs.readFile(path)
	local chunk = require("@lune/luau").load(source, {
		debugName = path,
		environment = {
			Color3 = roblox.Color3,
			Vector3 = roblox.Vector3,
			CFrame = roblox.CFrame,
		},
	})
	return chunk()
end

local Looks = load("src/shared/Data/NpcLooks.luau")
local Town = load("src/shared/Data/NpcTownsfolk.luau")
local Kit = require("../src/shared/Data/NpcKitData") :: any
local Rules = load("src/shared/Rules/NpcBlocks.luau")
local Fit = load("src/shared/Rules/NpcFit.luau")

local jobs: { [string]: string } = {}
for _, t in Town do
	jobs[t.id] = t.job
end

local function each(fn: (id: string, look: any, after: any, activity: string) -> ())
	for id, look in Looks do
		local activity = Rules.activity(id, jobs[id])
		fn(id, look, Rules.look(look, activity), activity)
	end
end

-- how far a piece stands out sideways or to front and back from the blocks it is on, at its worst
local function stands(piece: string): number
	local most = 0
	for _, m in Kit.pieces[piece] do
		local rest = Kit.rest[m[2]]
		for _, a in { 1, 3 } do
			local at, size, middle, block = m[2 + a], m[5 + a], rest[a], rest[a + 3]
			most = math.max(most, (at + size / 2) - (middle + block / 2), (middle - block / 2) - (at - size / 2))
		end
	end
	return most
end

-- a track of a clip at a whole frame
local function at(clip: any, name: string, frame: number): any
	local flat = clip.tracks[name]
	local function key(i: number)
		return CFrame.new(
			flat[i + 1] / 1000,
			flat[i + 2] / 1000,
			flat[i + 3] / 1000,
			flat[i + 4] / 10000,
			flat[i + 5] / 10000,
			flat[i + 6] / 10000,
			flat[i + 7] / 10000
		)
	end
	for i = 1, #flat, 8 do
		if flat[i] >= frame then
			if flat[i] == frame or i == 1 then
				return key(i)
			end
			local x = (frame - flat[i - 8]) / (flat[i] - flat[i - 8])
			return key(i - 8):Lerp(key(i), x)
		end
	end
	return key(#flat - 7)
end

local SIZE =
	{ RA = Vector3.new(1, 2, 1), LA = Vector3.new(1, 2, 1), RL = Vector3.new(1, 2, 1), LL = Vector3.new(1, 2, 1) }

local function limbAt(clip: any, name: string, frame: number): any
	return at(clip, "Torso", frame) * at(clip, name, frame)
end

local function lowest(clip: any, name: string, frame: number): number
	local block, size = limbAt(clip, name, frame), (SIZE :: any)[name]
	local low = math.huge
	for _, x in { -0.5, 0.5 } do
		for _, y in { -0.5, 0.5 } do
			for _, z in { -0.5, 0.5 } do
				low = math.min(low, (block * Vector3.new(x * size.X, y * size.Y, z * size.Z)).Y)
			end
		end
	end
	return low
end

local function held(clip: any, frame: number, point: any): any
	return limbAt(clip, "RA", frame) * at(clip, "RW", frame) * point
end

local function frames(clip: any): number
	return math.floor(clip.length * 60 + 0.5)
end

local HAND_OR_HEAD =
	{ "Hair", "Face", "Ears", "Horns", "Coral", "Beard", "Goggles", "Helm", "Circlet", "Hood", "Headwrap", "Cap" }
local LOAD = { Sack = true, LuteBack = true, TailCat = true, Crate = true }

return {
	["nothing anybody wears stands far out from the blocks"] = function()
		each(function(id, _, after)
			assert(after.width == 1 and after.height == 1, id)
			for _, piece in after.wear do
				assert(Kit.pieces[piece], `{id} {piece}`)
				assert(not Rules.SLIM[piece], `{id} still wears {piece}`)
				local own = LOAD[piece] or Rules.HANDHELD[piece]
				for _, word in HAND_OR_HEAD do
					own = own or string.find(piece, word, 1, true) ~= nil
				end
				assert(own or stands(piece) <= 0.4, `{id} {piece} stands out {stands(piece)}`)
			end
		end)
	end,
	["everybody shows what their race is known by, and the authored look is left alone"] = function()
		each(function(id, look, after)
			for _, feature in Rules.RACES[look.race] do
				local found = false
				for _, piece in after.wear do
					found = found or string.find(piece, feature.has, 1, true) ~= nil
				end
				for _, e in after.extras do
					found = found or string.find(e.kind, string.lower(feature.has), 1, true) ~= nil
				end
				local helm = feature.has == "Goggles" and table.find(after.wear, "Helm") ~= nil
				assert(found or helm, `{id} {look.race} has no {feature.has}`)
			end
			assert(look ~= after and look.wear ~= after.wear, id)
		end)
	end,
	["a working hand holds the tool and nothing else, and nobody needs furniture by himself"] = function()
		each(function(id, _, after, activity)
			assert(table.find(Rules.ACTIVITIES, activity), id)
			assert(Rules.need(activity) == nil or Rules.without(activity, jobs[id]) ~= activity, id)
			local tool = Rules.TOOL[activity]
			if tool then
				assert(Tools.tools[tool], tool)
				for _, piece in after.wear do
					assert(not Rules.HANDHELD[piece], `{id} {piece}`)
				end
				for _, w in after.weapons do
					assert(w.part ~= "RightHand" and w.part ~= "LeftHand", id)
				end
			end
		end)
	end,
	["hands on a counter or in a lap are empty"] = function()
		for id, look in Looks do
			for _, activity in { "lean", "sit" } do
				local after = Rules.look(look, activity)
				for _, piece in after.wear do
					assert(not Rules.HANDHELD[piece], `{id} {piece}`)
				end
				for _, w in after.weapons do
					assert(w.part ~= "RightHand" and w.part ~= "LeftHand", id)
				end
			end
		end
	end,
	["every clip anybody can be given is there; the loops close and the moments begin and end standing"] = function()
		local seen: { [string]: boolean } = {}
		for _, activity in Rules.ACTIVITIES do
			for _, moving in { false, true } do
				for _, talking in { false, true } do
					for talk = 1, 2 do
						for _, t in { 0, 20 } do
							seen["npc_" .. Rules.clip(activity, moving, talking, false, talk, t, 8.4, 7.6)] = true
						end
					end
				end
			end
		end
		local once: { [string]: boolean } = {}
		for _, name in Rules.SMALL do
			once["npc_" .. name] = true
		end
		for _, home in { "moon", "forge" } do
			for _, armed in { false, true } do
				once["npc_" .. Rules.greeting(home, true, armed)] = true
			end
		end
		for name in seen do
			assert(Clips[name] and Clips[name].loop, name)
		end
		for name in once do
			assert(Clips[name] and not Clips[name].loop, name)
		end
		local function same(a: any, from: number, b: any, to: number, what: string)
			for track in a.tracks do
				local first, last = at(a, track, from), at(b, track, to)
				assert((first.Position - last.Position).Magnitude < 0.01, `{what} {track}`)
				assert(first.LookVector:Dot(last.LookVector) > 0.999, `{what} {track}`)
			end
		end
		for name, clip in Clips do
			assert(seen[name] or once[name], `{name} is never played`)
			same(clip, 0, clip, frames(clip), name)
			if once[name] then
				same(clip, 0, Clips.npc_stand, 0, name)
			end
		end
	end,
	["what needs a place has something else to do without it"] = function()
		for id in Looks do
			local activity = Rules.activity(id, jobs[id])
			if Rules.need(activity) then
				local other = Rules.without(activity, jobs[id])
				assert(table.find(Rules.ACTIVITIES, other) and not Rules.need(other), `{id} {other}`)
			end
		end
		assert(Rules.without("smith", "smith") == "stand" and Rules.without("lean", "merchant") == "call")
		for activity, tool in Rules.TOOL do
			assert(Tools.tools[tool], activity)
		end
	end,
	["things are known by their names"] = function()
		for name, kind in
			{
				FAnvil = "anvil",
				Anvil = "anvil",
				CounterAnvil = "anvil",
				ShopCounter = "counter",
				Square_Bench = "seat",
				StoolWood = "seat",
				EPCrate = "seat",
				Boulder = "rock",
			}
		do
			assert(Fit.kind(name, false) == kind, `{name} {Fit.kind(name, false)}`)
		end
		for _, name in { "ReliefAnvil", "anvilyard", "Wall", "Workbench", "StoreRoom" } do
			assert(Fit.kind(name, false) == nil, name)
		end
		assert(Fit.top({ { top = 2, area = 4 }, { top = 4, area = 0.5 }, { top = 1, area = 4 } }) == 2)
	end,
	["he is put where the hammer, the arms or the seat meet the thing"] = function()
		local from = Vector3.new(10, 5, 20)
		for _, height in { 1.25, 2.1, 3.05, 3.35 } do
			local thing = {
				kind = "anvil",
				middle = from + Vector3.new(3, height, -4),
				axis = Vector3.new(1, 0, 0),
				long = 1,
				short = 0.5,
			}
			local spots = Fit.spots(thing, from)
			assert(#spots > 0, height)
			for _, spot in spots do
				local root = CFrame.new(spot.stand) * CFrame.Angles(0, spot.yaw, 0)
				local hit = root * Vector3.new(0.45, height, -1.85)
				assert((hit - thing.middle).Magnitude < 1e-3 and math.abs(spot.rise - (height - 2.1)) < 1e-6)
			end
		end
		assert(#Fit.spots({
			kind = "anvil",
			middle = from + Vector3.new(0, 5, 0),
			axis = Vector3.new(1, 0, 0),
			long = 1,
			short = 1,
		}, from) == 0)
		local seat =
			{ kind = "seat", middle = from + Vector3.new(2, 1.8, 0), axis = Vector3.new(1, 0, 0), long = 1, short = 1 }
		for _, spot in Fit.spots(seat, from) do
			-- the underside of his legs is drawn 1.2 over his feet
			assert(math.abs(spot.stand.Y + 1.2 - seat.middle.Y) < 1e-6)
		end
		local counter = {
			kind = "counter",
			middle = from + Vector3.new(0, 3, -5),
			axis = Vector3.new(1, 0, 0),
			long = 4,
			short = 0.7,
		}
		local spot = Fit.spots(counter, from)[1]
		assert(math.abs(spot.stand.Z - (counter.middle.Z + 0.7 + 1)) < 1e-3 and math.abs(spot.yaw) < 1e-3)
	end,
	["whatever the height, the arms meet the face"] = function()
		local function pose(clip: any, frame: number): any
			local cf = {}
			for track in clip.tracks do
				cf[track] = at(clip, track, frame)
			end
			return { cf = cf, hold = { RW = "R", LW = "L" }, grip = 0, gripAt = 0.8 }
		end
		local function held_(p: any, point: any): any
			return p.cf.Torso * p.cf.RA * p.cf.RW * point
		end
		local face = Vector3.new(table.unpack(Tools.hammerFace))
		local anvil = Vector3.new(table.unpack(Tools.anvil))
		for _, rise in { -0.9, -0.5, 0, 0.5, 0.95, 1.3 } do
			local nearest = math.huge
			for f = 0, frames(Clips.npc_smith) do
				local p = Fit.pose(pose(Clips.npc_smith, f), "anvil", rise)
				nearest = math.min(nearest, (held_(p, face) - (anvil + Vector3.new(0, rise, 0))).Magnitude)
			end
			assert(nearest < 0.2, `anvil {rise}: {nearest}`)
		end
		for _, rise in { -0.5, 0, 0.6, 0.95 } do
			for f = 0, frames(Clips.npc_lean), 30 do
				local p = Fit.pose(pose(Clips.npc_lean, f), "counter", rise)
				local block = p.cf.Torso * p.cf.LA
				local low = math.huge
				for _, x in { -0.5, 0.5 } do
					for _, y in { -1, 1 } do
						for _, z in { -0.5, 0.5 } do
							low = math.min(low, (block * Vector3.new(x, y, z)).Y)
						end
					end
				end
				assert(math.abs(low - Tools.counter - rise) < 0.12, `counter {rise}: {low - Tools.counter - rise}`)
			end
		end
	end,
	["the trades reach what they work at"] = function()
		local rock, pick = Vector3.new(table.unpack(Tools.rock)), Vector3.new(table.unpack(Tools.pick))
		local nearest = math.huge
		for f = 0, frames(Clips.npc_mine) do
			nearest = math.min(nearest, (held(Clips.npc_mine, f, pick) - rock).Magnitude)
		end
		assert(nearest < 0.1, `pick {nearest}`)
		local tip, lowest_ = Vector3.new(table.unpack(Tools.trowel)), math.huge
		for f = 0, frames(Clips.npc_garden) do
			lowest_ = math.min(lowest_, held(Clips.npc_garden, f, tip).Y)
		end
		assert(math.abs(lowest_ + 3) < 0.15, `trowel {lowest_}`)
		for f = 0, frames(Clips.npc_drum), 2 do
			for _, arm in { "RA", "LA" } do
				assert(lowest(Clips.npc_drum, arm, f) > Tools.drum - 0.06, `drum {arm} {f}`)
			end
		end
	end,
	["a moment of his own waits while a neighbour has one"] = function()
		local here = Vector3.new(0, 0, 0)
		assert(Rules.quiet(here, {}))
		assert(Rules.quiet(here, { Vector3.new(30, 0, 0) }))
		assert(not Rules.quiet(here, { Vector3.new(30, 0, 0), Vector3.new(4, 0, 0) }))
		assert(Rules.greeting("moon", true, false) == "bow" and Rules.greeting("forge", true, false) == "wave")
		assert(Rules.greeting("forge", true, true) == "wave_l" and Rules.greeting("moon", false, false) == "nod")
	end,
	["a guard keeps his own spear"] = function()
		for id, look in Looks do
			local after = Rules.look(look, "guard")
			assert(after.pole and after.pole.kit and after.pole.s, id)
		end
		assert(Rules.look(Looks.osric, "guard").pole.kit == "W2AsterHalberd")
		assert(Rules.look(Looks.flight_master, "guard").pole.kit == "W2ElderSpear")
		for f = 0, frames(Clips.npc_guard), 6 do
			assert(math.abs(held(Clips.npc_guard, f, Vector3.new(0, 0, Tools.spearButt)).Y + 3) < 0.05, f)
		end
	end,
	["feet are on the floor"] = function()
		for name, clip in Clips do
			if name ~= "npc_sit" and name ~= "npc_garden" and name ~= "npc_dance" then
				for f = 0, frames(clip), 3 do
					local right, left = lowest(clip, "RL", f), lowest(clip, "LL", f)
					assert(math.abs(math.min(right, left) + 3) < 0.07, `{name} {f} {right} {left}`)
					-- a walker lifts a foot, the lute player taps one
					if not string.find(name, "walk", 1, true) and name ~= "npc_lute" then
						assert(math.abs(right + 3) < 0.07 and math.abs(left + 3) < 0.07, `{name} {f} {right} {left}`)
					end
				end
			end
		end
	end,
	["the hammer lands on the anvil and the broom is on the floor"] = function()
		local anvil = Vector3.new(table.unpack(Tools.anvil))
		local face = Vector3.new(table.unpack(Tools.hammerFace))
		local nearest, smith = math.huge, Clips.npc_smith
		for f = 0, frames(smith) do
			local head = held(smith, f, face)
			nearest = math.min(nearest, (head - anvil).Magnitude)
			assert(head.Y > anvil.Y - 0.08, `the hammer is in the anvil at {f}: {head.Y}`)
		end
		assert(nearest < 0.05, nearest)
		for f = 0, frames(Clips.npc_sweep), 2 do
			local tip = held(Clips.npc_sweep, f, Vector3.new(table.unpack(Tools.broom)))
			assert(math.abs(tip.Y + 3) < 0.08, `broom {f} {tip.Y}`)
		end
	end,
	["arms lie on the counter, legs on the seat and the mug comes to the mouth"] = function()
		for f = 0, frames(Clips.npc_lean), 3 do
			assert(math.abs(lowest(Clips.npc_lean, "LA", f) - Tools.counter) < 0.08, `left arm {f}`)
			local right = lowest(Clips.npc_lean, "RA", f) - Tools.counter
			assert(right > -0.08 and right < 0.25, `right arm {f} {right}`)
		end
		for f = 0, frames(Clips.npc_sit), 6 do
			for _, leg in { "RL", "LL" } do
				assert(math.abs(lowest(Clips.npc_sit, leg, f) - Tools.seat) < 0.05, `{leg} {f}`)
			end
		end
		local mouth, lip = Vector3.new(table.unpack(Tools.mouth)), Vector3.new(table.unpack(Tools.lip))
		local nearest = math.huge
		for f = 0, frames(Clips.npc_drink) do
			nearest = math.min(nearest, (held(Clips.npc_drink, f, lip) - mouth).Magnitude)
		end
		assert(nearest < 0.1, nearest)
	end,
	["no two move in step"] = function()
		local seen: { [string]: boolean } = {}
		local i = 0
		for _ in Looks do
			i += 1
			local rate, offset = Rules.pace((i * 0.618) % 1)
			assert(rate >= 0.88 and rate <= 1.12)
			local key = string.format("%.3f %.1f", rate, offset % 8.4)
			assert(not seen[key], key)
			seen[key] = true
		end
	end,
	["only the nearest are drawn"] = function()
		local far: { [number]: number } = {}
		for i = 1, 60 do
			far[i] = i * 2
		end
		local chosen = Rules.choose(far)
		local count = 0
		for i in chosen do
			assert(i <= Rules.MAX and far[i] <= Rules.FAR)
			count += 1
		end
		assert(count == Rules.MAX)
		assert(next(Rules.choose({ Rules.FAR + 1 })) == nil)
	end,
	["off unless the place says so"] = function()
		assert(Features.read(nil).NpcBlocks == false)
		local storage = roblox.Instance.new("Folder")
		local flag = roblox.Instance.new("BoolValue")
		flag.Name = "NpcBlocksMode"
		flag.Value = true
		flag.Parent = storage
		assert(Features.read(storage).NpcBlocks == true)
		local project = fs.readFile("default.project.json")
		assert(
			string.find(
				project,
				'"NpcBlocksMode": { "$className": "BoolValue", "$properties": { "Value": false } }',
				1,
				true
			)
		)
	end,
}
