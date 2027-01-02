--!nonstrict
-- the left click of every weapon but the spear, drawn by the anim-kit (M1). Each move of the game's own combo gets a
-- clip made out of one or two steps of the kit, so Body6, Casts and OtherPlayers play it like any other clip and
-- everybody sees it. Damage, hit times, reach and the moment the next click is taken stay those of Data/Moves: the cut
-- runs at the speed it was drawn in, the wind-up and the way out are fitted round it
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local AirAttack = require(Shared.Rules.AirAttack)
local Combat = require(Shared.Rules.Combat)
local KitIndex = require(Shared.Data.KitIndex)
local Moves = require(Shared.Data.Moves)
local PoseKit = require(script.Parent:WaitForChild("PoseKit"))
local KitShape = require(script.Parent:WaitForChild("KitShape"))
local M1 = require(script.Parent:WaitForChild("M1"))(PoseKit)

local KitSwing = {}

-- which steps of the kit make which click. Two in one click where the move of the game strikes more often than a step
local COMBOS = {
	cindren = { "greatsword", { { 1 }, { 2 }, { 3 }, { 1, 2 }, { 4 } } },
	forgekin = { "hammer", { { 1 }, { 2 }, { 1 }, { 3 }, { 4 } } },
	zephyrin = { "rapier", { { 1, 2 }, { 2, 3 }, { 1, 2 }, { 1, 3 }, { 4, 2, 5 } } },
	terran = { "sword_shield", { { 1 }, { 2 }, { 3 }, { 1, 2 }, { 4 } } },
	melodin = { "fan", { { 1 }, { 2 }, { 3 }, { 4 }, { 5 } } },
	felyn = { "claws", { { 1 }, { 2 }, { 1, 2 }, { 3, 4 }, { 5 } } },
	undra = { "umbrella", { { 1 }, { 2 }, { 3 }, { 4 }, { 5 } } },
	umbral = { "katana", { { 1 }, { 2 }, { 3 }, { 4, 1 }, { 5 } } },
	noxling = { "scythe", { { 1 }, { 2 }, { 4 }, { 3 }, { 5 } } },
	dual_blades = { "dual_blades", { { 1 }, { 2 }, { 3 }, { 4 }, { 5 } } },
	light_greatsword = { "light_greatsword", { { 1 }, { 2 }, { 4 }, { 3 }, { 5 } } },
}
-- the plain blade has no kit, its moves are named here in the order of Rules/Weapon.combo
local BLADE = { blade1 = { 1 }, blade5 = { 2 }, blade3 = { 3 }, blade2 = { 1 }, blade4 = { 2 }, blade6 = { 4 } }

local SNAP, PAST, AFTER = 4, 5, 6 -- frames at the drawn speed before and after a blow; where the next step takes over

-- several steps as one attack: each goes on from the last one shortly after its blow
local function joined(name, steps)
	if #steps == 1 then
		return M1.attack(name, steps[1])
	end
	local set = M1[name]
	local out = { weight = set.weight, keys = {}, events = {}, step = { hits = {}, marks = {}, impact = {}, blunt = false } }
	local offset, gone, turned = 0, Vector3.zero, 0
	for n, index in steps do
		local attack = M1.attack(name, index)
		local step, last = attack.step, n == #steps
		local cut = if last then math.huge else step.hits[#step.hits] + AFTER
		local go, spin = gone, turned
		for i, key in PoseKit.keys(attack) do
			if key.f <= cut and not (n > 1 and i == 1) then
				local k = table.clone(key)
				k.f += offset
				k.go = (k.go or Vector3.zero) + gone
				k.spin = (k.spin or 0) + turned
				go, spin = k.go, k.spin
				table.insert(out.keys, k)
			end
		end
		for f, event in attack.events do
			if f <= cut then
				out.events[f + offset] = event
			end
		end
		for _, f in step.hits do
			table.insert(out.step.hits, f + offset)
		end
		for _, list in { "marks", "impact" } do
			for _, m in step[list] or {} do
				local copy = table.clone(m)
				copy[1] += offset
				table.insert(out.step[list], copy)
			end
		end
		if last then
			out.cancel = offset + attack.cancel
		else
			offset += cut
			-- a whole turn is left behind, or the next step would begin by unwinding it
			gone, turned = go, math.round(spin / 360) * 360
		end
	end
	return out
end

-- seconds of the move and the frame of the kit that is seen then
local function anchors(attack, times, open, duration)
	local hits = attack.step.hits
	local out = { { 0, 0 } }
	local function add(t, f)
		local before = out[#out]
		if t > before[1] + 1e-3 then
			table.insert(out, { t, math.max(f, before[2]) })
		end
	end
	local coil = (attack.keys[2] or attack.keys[1]).f
	for i, at in times do
		local hit = hits[math.min(i, #hits)]
		local before = out[#out]
		local span = at - before[1]
		local snap = math.min(SNAP / 60, span * 0.5)
		if i == 1 and coil < hit - SNAP and span > hit / 60 then
			-- a slow weapon coils up at once and then gathers, it does not crawl through the whole wind-up
			add(before[1] + math.min(coil / 60 * 1.5, (span - snap) * 0.75), coil)
		end
		add(at - snap, math.max(before[2], hit - math.max(snap * 60, 2)))
		add(at, hit)
		local next = times[i + 1] or open
		add(at + math.min(PAST / 60, (next - at) * 0.5), math.min(hit + PAST, (hits[i + 1] or math.huge) - SNAP))
	end
	add(open, attack.cancel)
	add(duration, PoseKit.length(attack))
	return out
end

local function frameAt(map, t)
	for i = 2, #map do
		local a, b = map[i - 1], map[i]
		if t <= b[1] then
			return a[2] + (b[2] - a[2]) * math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
		end
	end
	return map[#map][2]
end

local function timeOf(map, frame)
	for i = 2, #map do
		local a, b = map[i - 1], map[i]
		if frame <= b[2] and b[2] > a[2] then
			return a[1] + (b[1] - a[1]) * math.clamp((frame - a[2]) / (b[2] - a[2]), 0, 1)
		end
	end
	return map[#map][1]
end

local swings = {} -- by move

local function build(id, weaponType, steps, old)
	local rule = Moves[id]
	local attack = joined(KitShape.weapons[weaponType].kit, steps)
	local times, hits = Combat.hitTimes(id), attack.step.hits
	local map = anchors(attack, times, Combat.open(id), rule.duration)
	local marks = {}
	for name, at in old and old.marks or {} do
		-- the shape of an umbrella and a turn of its own belonged to the old drawing
		if not string.match(name, "^spread%d*$") and not string.match(name, "^shut%d*$") and name ~= "spin" then
			marks[name] = at
		end
	end
	for i, at in times do
		marks["hit" .. i] = at
	end
	local shapes = 0
	for f, event in attack.events do
		if event == "open" or event == "close" or event == "shut" then
			shapes += 1
			marks[(if event == "open" then "spread" else "shut") .. shapes] = if f == 0 then 0 else timeOf(map, f)
		end
	end
	local travel = {}
	for f = 0, math.ceil(rule.duration * 60), 2 do
		local go = PoseKit.sample(attack, frameAt(map, f / 60)).go or Vector3.zero
		table.insert(travel, f)
		table.insert(travel, go.X * 1000)
		table.insert(travel, go.Z * 1000)
	end
	local looks = {}
	for _, m in attack.step.marks or {} do
		table.insert(looks, { at = timeOf(map, m[1]), name = m[2], scale = m[3], mirror = m[4], turn = m[5] })
	end
	for _, m in attack.step.impact or {} do
		table.insert(looks, { at = timeOf(map, m[1]), name = m[2], scale = m[3], impact = true })
	end
	table.sort(looks, function(a, b)
		return a.at < b.at
	end)
	-- where the blade cuts, and not where a point or a blunt head goes
	local cuts = {}
	for i, at in times do
		local hit, mark = hits[math.min(i, #hits)], nil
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
	}
	local frames
	-- made when it is first seen, sixty a second like every clip
	function raw.make()
		if frames then
			return frames
		end
		local rig, tracks = KitShape.new(weaponType), {}
		for f = 0, math.ceil(rule.duration * 60) do
			local pose = PoseKit.pose(attack, frameAt(map, f / 60))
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
	for race, combo in COMBOS do
		local kit = KitIndex.get(race)
		for i, id in kit.combo do
			local name = AirAttack.clip(clips, race, Moves[id].clip)
			if name and combo[2][i] then
				clips[name] = build(id, combo[1], combo[2][i], clips[name])
			end
		end
	end
	for id, steps in BLADE do
		clips["blade_" .. id] = build(id, "blade", steps)
	end
end

-- what belongs to a move that is drawn by the kit: looks (the marks it leaves) and cuts (when the blade leaves its trail)
function KitSwing.of(id)
	return swings[id]
end

-- a move of the plain blade as if it came from a kit
function KitSwing.plain(id)
	return BLADE[id] ~= nil
end
function KitSwing.rule(id, rule, race)
	local own = table.clone(rule)
	own.kit, own.clip, own.race, own.legs = "blade", id, race, "walk"
	own.timeline = {
		{ at = "hit1", offset = -0.1, sound = "whoosh" },
		{ at = "hit1", sound = "impact", volume = 0.35, stop = 0.06, shake = 0.3 },
	}
	return own
end

return KitSwing
