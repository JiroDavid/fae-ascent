--!nonstrict
-- how some weapons are held between blows, out of the guards of the anim-kit (M1). The older idles of hammer and scythe
-- shrugged the weapon round in a few frames every three seconds, which read as a glitch. These only breathe, and as the
-- combos begin and end in the same guard nothing has to move when a fight starts
local KitShape = require(script.Parent:WaitForChild("KitShape"))
local PoseKit = require(script.Parent:WaitForChild("PoseKit"))

local KitStance = {}

local IDLE = { hammer = { "forgekin_idle", 3.6 }, scythe = { "noxling_idle", 3.4 }, dual_blades = { "dual_blades_idle", 2.6 } }
local STEP = 6 -- frames between two keys, the rest is blended

local function add(tracks, f, cfs)
	for name, cf in cfs do
		local track = tracks[name]
		if not track then
			track = { times = {}, frames = {} }
			tracks[name] = track
		end
		table.insert(track.times, f)
		table.insert(track.frames, cf)
	end
end

local V = PoseKit.V
-- claws are not held in front of him, that looked like a sleepwalker (owner's film: Roblox Claws Animation Pack). He
-- stands tall and side on, one paw drawn across the chest with the nails over the other shoulder, the other hangs low
local CLAWS = {
	root = V(0, -0.08, 0), lean = -2, twist = -24, tilt = 0,
	arm = V(0.3, -0.95, -0.12), blade = V(0.22, -1, 0.05), edge = V(0, -0.1, 1),
	off = V(0.72, 0.16, 0.68), blade2 = V(0.66, 0.66, 0.36), edge2 = V(0, -0.5, 1),
	rf = V(0.75, -3, -0.55), lf = V(-0.5, -3, 0.55),
}
-- on the move he leans into it, elbows out and the nails swept back past his sides
local PROWL = {
	root = V(0, -0.35, 0), lean = 26, twist = 0, tilt = 0,
	arm = V(0.86, -0.42, -0.2), blade = V(0.8, -0.5, -0.5), edge = V(0, -1, 0),
	off = V(-0.86, -0.42, -0.2), blade2 = V(-0.8, -0.5, -0.5), edge2 = V(0, -1, 0),
	rf = V(0.5, -3, 0), lf = V(-0.5, -3, 0),
}

local function guard(M1, weaponType, own)
	local kit = KitShape.weapons[weaponType].kit
	local key = table.clone(own or M1[kit].ready)
	key.f = 0
	return PoseKit.sample({ weight = M1[kit].weight, keys = { key } }, 0)
end

local function clip(weaponType, length, make)
	local done
	return {
		length = length,
		loop = true,
		marks = {},
		tracks = {},
		hold = { RW = { { 0, "R" } }, LW = if KitShape.weapons[weaponType].both then { { 0, "L" } } else nil },
		grip = { { 0, 0, 0.8 } },
		make = function()
			done = done or make()
			return done
		end,
	}
end

-- one breath: chest and fists rise a little, the fists after the chest, the soles stay
local function idle(M1, weaponType, length, own)
	return clip(weaponType, length, function()
		local rig, tracks, rest = KitShape.new(weaponType), {}, guard(M1, weaponType, own)
		local last = math.floor(length * 60 + 0.5)
		for f = 0, last, STEP do
			local pose, a = table.clone(rest), f / last * 2 * math.pi
			pose.root += Vector3.new(0, math.sin(a) * 0.045, 0)
			pose.lean += math.sin(a) * -1.2
			pose.arm += Vector3.new(0, math.sin(a - 0.7) * 0.03, 0)
			if typeof(pose.off) == "Vector3" then
				pose.off += Vector3.new(0, math.sin(a - 0.9) * 0.03, 0)
			end
			add(tracks, f, KitShape.pose(rig, pose).cf)
		end
		return tracks
	end)
end

-- a track of Data/Clips6*
local function decoded(flat)
	local track = { times = {}, frames = {} }
	for i = 1, #flat, 8 do
		local x, y, z = flat[i + 1] / 1000, flat[i + 2] / 1000, flat[i + 3] / 1000
		local qx, qy, qz, qw = flat[i + 4] / 10000, flat[i + 5] / 10000, flat[i + 6] / 10000, flat[i + 7] / 10000
		table.insert(track.times, flat[i])
		table.insert(track.frames, CFrame.new(x, y, z, qx, qy, qz, qw))
	end
	return track
end
local function at(track, f)
	for i = #track.times, 1, -1 do
		local from, to = track.times[i], track.times[i + 1]
		if from <= f then
			return if to then track.frames[i]:Lerp(track.frames[i + 1], (f - from) / (to - from)) else track.frames[i]
		end
	end
	return track.frames[1]
end

-- the steps of the older walk under the guard: the fists stay in front and only give with each step
local function walk(M1, weaponType, old)
	return clip(weaponType, old.length, function()
		local tracks, held = {}, KitShape.pose(KitShape.new(weaponType), guard(M1, weaponType)).cf
		for _, name in { "Torso", "Head", "RL", "LL" } do
			tracks[name] = decoded(old.tracks[name])
		end
		local last = math.floor(old.length * 60 + 0.5)
		for f = 0, last, 2 do
			local a = math.min(f, last) / last * 2 * math.pi
			local out = { RW = held.RW, LW = held.LW }
			for limb, side in { RA = 1, LA = -1 } do
				local shoulder = CFrame.new(1.5 * side, 0.5, 0)
				-- down with every sole that lands, and a little against the other fist
				local give = CFrame.Angles(math.rad(2.5 * math.sin(2 * a) + 3 * side * math.sin(a)), 0, 0)
				out[limb] = shoulder * give * shoulder:Inverse() * held[limb]
			end
			add(tracks, f, out)
		end
		return tracks
	end)
end

-- a walk with a body of its own over the soles of the older one
local function prowl(M1, weaponType, old, own)
	return clip(weaponType, old.length, function()
		local rig, tracks, rest = KitShape.new(weaponType), {}, guard(M1, weaponType, own)
		local cycle = {}
		for _, name in { "Torso", "RL", "LL" } do
			cycle[name] = decoded(old.tracks[name])
		end
		local last = math.floor(old.length * 60 + 0.5)
		for f = 0, last do
			local pose, a = table.clone(rest), f / last * 2 * math.pi
			local torso = at(cycle.Torso, f)
			for field, limb in { rf = "RL", lf = "LL" } do
				pose[field] = (torso * at(cycle[limb], f) * CFrame.new(0, -1, 0)).Position
			end
			-- the shoulder goes with the other leg, the chest sinks on each sole that lands
			local step = math.clamp((pose.rf.Z - pose.lf.Z) / 2.4, -1, 1)
			pose.twist -= step * 9
			pose.tilt += step * 3
			pose.root += Vector3.new(0, math.cos(2 * a) * 0.06, 0)
			pose.arm += Vector3.new(0, 0, step * 0.3)
			pose.off -= Vector3.new(0, 0, step * 0.3)
			add(tracks, f, KitShape.pose(rig, pose).cf)
		end
		return tracks
	end)
end

function KitStance.fill(clips, M1)
	clips.felyn_idle = idle(M1, "claws", 3.2, CLAWS)
	clips.felyn_walk = prowl(M1, "claws", clips.felyn_walk, PROWL)
	for weaponType, entry in IDLE do
		clips[entry[1]] = idle(M1, weaponType, entry[2])
	end
	clips.dual_blades_walk = walk(M1, "dual_blades", clips.dual_blades_walk)
end

return KitStance
