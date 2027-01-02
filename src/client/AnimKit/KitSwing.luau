--!nonstrict
-- the left click of every weapon but the spear, drawn by the anim-kit (M1). Each step of it becomes a clip, so Body6,
-- Casts and OtherPlayers play it like any other and everybody sees it. Nothing is stretched: the game takes its times
-- from the kit (Data/KitTimings), and the clip ends its click in the pose the next one begins with
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local AirAttack = require(Shared.Rules.AirAttack)
local KitTimings = require(Shared.Data.KitTimings)
local Moves = require(Shared.Data.Moves)
local PoseKit = require(script.Parent:WaitForChild("PoseKit"))
local KitShape = require(script.Parent:WaitForChild("KitShape"))
local M1 = require(script.Parent:WaitForChild("M1"))(PoseKit)

local KitSwing = {}

local swings = {} -- by move

local function build(id, weaponType, index)
	local rule = Moves[id]
	local attack = M1.attack(KitShape.weapons[weaponType].kit, index)
	local hits, marks = attack.step.hits, {}
	for i, f in hits do
		marks["hit" .. i] = f / 60
	end
	local shapes = 0
	for f, event in attack.events do
		if event == "open" or event == "close" or event == "shut" then
			shapes += 1
			marks[(if event == "open" then "spread" else "shut") .. shapes] = f / 60
		end
	end
	local travel = {}
	for f = 0, math.ceil(rule.duration * 60), 2 do
		local go = PoseKit.sample(attack, f).go or Vector3.zero
		table.insert(travel, f)
		table.insert(travel, go.X * 1000)
		table.insert(travel, go.Z * 1000)
	end
	local looks = {}
	for _, m in attack.step.marks or {} do
		table.insert(looks, { at = m[1] / 60, name = m[2], scale = m[3], mirror = m[4], turn = m[5] })
	end
	for _, m in attack.step.impact or {} do
		table.insert(looks, { at = m[1] / 60, name = m[2], scale = m[3], impact = true })
	end
	table.sort(looks, function(a, b)
		return a.at < b.at
	end)
	-- where the blade cuts, and not where a point or a blunt head goes
	local cuts = {}
	for _, hit in hits do
		local at, mark = hit / 60, nil
		for _, m in attack.step.marks or {} do
			if not mark or math.abs(m[1] - hit) < math.abs(mark[1] - hit) then
				mark = m
			end
		end
		if mark and not string.match(mark[2], "^rapier/") and not string.match(mark[2], "pierce") then
			table.insert(cuts, { math.max(0, at - 0.08), at + 0.09 })
		end
	end
	local raw = {
		length = rule.duration,
		loop = false,
		marks = marks,
		travel = travel,
		tracks = {},
		hold = { RW = { { 0, "R" } }, LW = if KitShape.weapons[weaponType].both then { { 0, "L" } } else nil },
		grip = { { 0, 0, 0.8 } },
		cancel = attack.cancel / 60,
	}
	local frames
	-- made when it is first seen, sixty a second like every clip
	function raw.make()
		if frames then
			return frames
		end
		local rig, tracks = KitShape.new(weaponType), {}
		for f = 0, math.ceil(rule.duration * 60) do
			local pose = PoseKit.pose(attack, f)
			local go = pose.go or Vector3.zero
			-- the character itself goes along, see travel
			pose.go = Vector3.new(0, go.Y, 0)
			for name, cf in KitShape.pose(rig, pose).cf do
				local track = tracks[name]
				if not track then
					track = { times = {}, frames = {} }
					tracks[name] = track
				end
				table.insert(track.times, f)
				table.insert(track.frames, cf)
			end
		end
		frames = tracks
		return frames
	end
	swings[id] = { looks = looks, cuts = cuts, raw = raw }
	return raw
end

-- puts the clips in the place of the old ones
function KitSwing.fill(clips)
	for weaponType, steps in KitTimings.combos do
		local before = nil
		for index, step in steps do
			local rule = Moves[step.id]
			local name = if weaponType == "blade" then "blade_" .. step.id else AirAttack.clip(clips, rule.kit, rule.clip)
			if name then
				clips[name] = build(step.id, weaponType, index)
				-- the clip this one goes on from without a seam
				clips[name].after, before = before, name
			end
		end
	end
end

-- what belongs to a move that is drawn by the kit: looks (the marks it leaves) and cuts (when the blade leaves its trail)
function KitSwing.of(id)
	return swings[id]
end

-- a move of the plain blade as if it came from a kit
function KitSwing.plain(id)
	return swings[id] ~= nil and Moves[id].kit == nil
end
function KitSwing.rule(id, rule, race)
	local own = table.clone(rule)
	own.kit, own.clip, own.race, own.legs = "blade", id, race, "walk"
	return own
end

return KitSwing
