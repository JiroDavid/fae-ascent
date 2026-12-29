-- writes every motion of the nine races as numbers for clip_check.py: the clips as joint turns, walking, running and the
-- idle acts as the poses the game solves. clip_check.py puts a copy next to an export of the commit it checks and runs it:
--   lune run <copy of this file> <out.json>
local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")

local out = process.args[1]
local function data(path: string): any
	return require("./src/shared/" .. path)
end
local Clip = data("Rules/Clip")
local Gait = data("Rules/Gait")
local Items = data("Data/Items")
local Races = data("Data/Races")
local Stance = data("Rules/Stance")

local EVERY = 1 / 20
local clips, poses = {}, {}

local function at(track, t)
	local a, b, x = Clip.span(track.times, t)
	local p, q = track.values[a], track.values[b]
	local v, dot = {}, 0
	for i = 1, #p do
		dot += p[i] * q[i]
	end
	local sign = if #p == 4 and dot < 0 then -1 else 1
	for i = 1, #p do
		v[i] = p[i] + (q[i] * sign - p[i]) * x
	end
	return v
end

local function sample(name, raw)
	local clip = Clip.decode(raw)
	local frames = {}
	for t = 0, clip.length, EVERY do
		local frame = { root = at(clip.root, t) }
		for joint, track in clip.joints do
			frame[joint] = at(track, t)
		end
		table.insert(frames, frame)
	end
	clips[name] = frames
end

for race in Races do
	for name, raw in data("Data/Clips/" .. race) do
		sample(race .. ":" .. name, raw)
	end
end
for _, file in { "movement", "movement_more", "movement_weapons" } do
	for name, raw in data("Data/Clips/" .. file) do
		if type(raw) == "table" and raw.joints then
			sample("all:" .. name, raw)
		elseif type(raw) == "table" then
			for inner, one in raw do
				if type(one) == "table" and one.joints then
					sample(`all:{name}_{inner}`, one)
				end
			end
		end
	end
end

local WAYS = { { "ahead", 0, -1 }, { "side", 1, 0 }, { "back", 0, 1 } }
for race, card in Races do
	local weapon = Items[card.training].weaponType
	local style = Stance.style(weapon, race)
	local function add(name, list)
		poses[`{race}:{name}`] = { holder = if weapon == "lute" then "left" else "right", keys = list }
	end
	for _, pace in { "walk", "run" } do
		for _, way in WAYS do
			local list = {}
			for i = 0, 23 do
				table.insert(list, Gait.step(style[pace], i / 24, way[2], way[3], 1))
			end
			add(`{pace}_{way[1]}`, list)
		end
	end
	local still = {}
	for i = 0, 5 do
		table.insert(still, Gait.rest(style, i))
	end
	add("idle", still)
	for i, one in style.acts do
		add("act_" .. i, one.keys)
	end
end
fs.writeFile(out, serde.encode("json", { clips = clips, poses = poses }, false))
