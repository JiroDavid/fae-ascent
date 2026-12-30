--!strict
-- from where a finisher is filmed: both bodies are followed through the whole clip and a place counts only when the lens
-- stays clear of them, both chests are in the picture when the blade goes in and when it goes out, and neither body
-- hides the other. Plain numbers, so the tests go through every scene. client/Finishers asks, ShoulderCamera films.
--
-- the space of a pair: the ground under the victim is 0, -z leads to the attacker, y is up
local Clip = require("./Clip")
local Finisher = require("./Finisher")

local FinisherShot = {}

-- studs between the lens and either body, the share of the picture both chests stay in, how much of a body may be hidden
FinisherShot.CLEAR, FinisherShot.INSIDE, FinisherShot.HIDDEN = 2, 0.8, 0.5
-- half of the angle the camera sees from top to bottom
local TALL = math.tan(math.rad(35))
-- the lens stays this far over the ground
local LOW = 0.8
-- the way of the camera to its place takes this long
FinisherShot.EASE = 0.2

type Point = { number }
-- a place and a turn: x, y, z and a quaternion
type Frame = { number }
export type Ball = { x: number, y: number, z: number, r: number }
export type Joint = { name: string, part0: string, part1: string, c0: { number }, c1: { number } }
export type Moment = { t: number, attacker: { Ball }, victim: { Ball }, heart: Point, chest: Point }
export type Scene = {
	air: { Point },
	moments: { Moment },
	-- the moments at which the picture has to be right
	marks: { Moment },
	-- from the blow to the end of the hold: the enemy has to be seen here
	held: { Moment },
	look: Point,
	size: number,
	-- its heart is behind a gate that opens to the front, from the side its own trunk is before it
	gate: boolean,
}
export type Shot = { from: Point, look: Point }

-- where the attacker's root is at a moment, y above standing: further off from a fat enemy, higher up on a tall one.
-- body is the enemy he fights, made the one the clips are drawn with
type Size = { radius: number, height: number }
function FinisherShot.mark(entry: { gap: number, travel: { { number } }? }, body: Size, made: Size, t: number): Point
	local travel = entry.travel
	if not travel then
		return { 0, 0, -(body.radius + entry.gap) }
	end
	local p = Finisher.along(travel, t)
	return { p[2], p[3] * body.height / made.height, p[4] - (body.radius - made.radius) }
end

---------------------------------------------------------------- bodies

local function mul(a: Frame, b: Frame): Frame
	local ax, ay, az, aw = a[4], a[5], a[6], a[7]
	local x, y, z = b[1], b[2], b[3]
	local tx, ty, tz = 2 * (ay * z - az * y), 2 * (az * x - ax * z), 2 * (ax * y - ay * x)
	local bx, by, bz, bw = b[4], b[5], b[6], b[7]
	return {
		a[1] + x + aw * tx + ay * tz - az * ty,
		a[2] + y + aw * ty + az * tx - ax * tz,
		a[3] + z + aw * tz + ax * ty - ay * tx,
		aw * bx + ax * bw + ay * bz - az * by,
		aw * by - ax * bz + ay * bw + az * bx,
		aw * bz + ax * by - ay * bx + az * bw,
		aw * bw - ax * bx - ay * by - az * bz,
	}
end

local function back(a: Frame): Frame
	return mul({ 0, 0, 0, -a[4], -a[5], -a[6], a[7] }, { -a[1], -a[2], -a[3], 0, 0, 0, 1 })
end

-- turned about x, then y, then z, like CFrame.Angles
local function turned(x: number, y: number, z: number): Frame
	local a, b, c = math.rad(x) / 2, math.rad(y) / 2, math.rad(z) / 2
	local out = mul({ 0, 0, 0, math.sin(a), 0, 0, math.cos(a) }, { 0, 0, 0, 0, math.sin(b), 0, math.cos(b) })
	return mul(out, { 0, 0, 0, 0, 0, math.sin(c), math.cos(c) })
end

local function hinge(c: { number }, scale: number): Frame
	local turn = if c[4] then turned(c[4], c[5] or 0, c[6] or 0) else { 0, 0, 0, 0, 0, 0, 1 }
	turn[1], turn[2], turn[3] = c[1] * scale, c[2] * scale, c[3] * scale
	return turn
end

local function at(track: Clip.Track, t: number): { number }
	local a, b, x = Clip.span(track.times, t)
	local from, to = track.values[a], track.values[b]
	if x == 0 then
		return from
	end
	local out, dot = {}, 1
	if #from == 4 then
		dot = from[1] * to[1] + from[2] * to[2] + from[3] * to[3] + from[4] * to[4]
	end
	local size = 0
	for i = 1, #from do
		out[i] = from[i] * (1 - x) + (if dot < 0 then -to[i] else to[i]) * x
		size += out[i] * out[i]
	end
	if #from == 4 then
		size = math.sqrt(size)
		for i = 1, 4 do
			out[i] /= size
		end
	end
	return out
end

local function side(name: string, x: number): { Joint }
	local function joint(what: string, from: string, to: string, c0: Point, c1: Point): Joint
		return { name = name .. what, part0 = from, part1 = name .. to, c0 = c0, c1 = c1 }
	end
	return {
		joint("Shoulder", "UpperTorso", "UpperArm", { x, 0.56, 0 }, { -x * 0.5, 0.39, 0 }),
		joint("Elbow", name .. "UpperArm", "LowerArm", { 0, -0.33, 0 }, { 0, 0.26, 0 }),
		joint("Hip", "LowerTorso", "UpperLeg", { x * 0.5, -0.2, 0 }, { 0, 0.42, 0 }),
		joint("Knee", name .. "UpperLeg", "LowerLeg", { 0, -0.4, 0 }, { 0, 0.38, 0 }),
	}
end
-- the body of a player, close enough for any avatar
local PLAYER: { Joint } = {
	{ name = "Root", part0 = "HumanoidRootPart", part1 = "LowerTorso", c0 = { 0, -1, 0 }, c1 = { 0, -0.2, 0 } },
	{ name = "Waist", part0 = "LowerTorso", part1 = "UpperTorso", c0 = { 0, 0.2, 0 }, c1 = { 0, -0.8, 0 } },
	{ name = "Neck", part0 = "UpperTorso", part1 = "Head", c0 = { 0, 0.8, 0 }, c1 = { 0, -0.59, 0 } },
}
for _, half in { side("Right", 1), side("Left", -1) } do
	for _, joint in half do
		table.insert(PLAYER, joint)
	end
end
local THICK: { [string]: number } = { UpperTorso = 1.05, LowerTorso = 0.9, Head = 0.75 }

local function placed(joints: { Joint }, root: Frame, turns: { [string]: Frame }, scale: number): { [string]: Frame }
	local out: { [string]: Frame } = { HumanoidRootPart = root }
	for _, joint in joints do
		local cf = mul(out[joint.part0], hinge(joint.c0, scale))
		local turn = turns[joint.name]
		if turn then
			cf = mul(cf, turn)
		end
		out[joint.part1] = mul(cf, back(hinge(joint.c1, scale)))
	end
	return out
end

local function posed(joints: { [string]: Clip.Track }, t: number): { [string]: Frame }
	local out = {}
	for name, track in joints do
		local q = at(track, t)
		out[name] = { 0, 0, 0, q[1], q[2], q[3], q[4] }
	end
	return out
end

FinisherShot.mul, FinisherShot.back = mul, back

-- the parts of a player who plays a clip with his root at a place
function FinisherShot.player(joints: { Joint }, clip: any, t: number, root: Frame): { [string]: Frame }
	local turns = if clip then posed(clip.joints, t) else {}
	if clip then
		local p = at(clip.root, t)
		turns.Root = turns.Root or { 0, 0, 0, 0, 0, 0, 1 }
		turns.Root[1], turns.Root[2], turns.Root[3] = p[1], p[2], p[3]
	end
	return placed(joints, root, turns, 1)
end

-- a clip of the six block body as it is written in Data/Clips6*: its blocks in the space of a root at a moment
local BLOCKS = { "Torso", "Head", "RA", "LA", "RL", "LL" }
function FinisherShot.six(raw: any, t: number, root: Frame): { [string]: Frame }
	local f, out = t * 60, {}
	local function sampled(flat: { number }): Frame
		local last = #flat - 7
		local a = 1
		while a < last and flat[a + 8] <= f do
			a += 8
		end
		local b = math.min(a + 8, last)
		local x = if b > a then math.clamp((f - flat[a]) / (flat[b] - flat[a]), 0, 1) else 0
		local dot = 0
		for i = 4, 7 do
			dot += flat[a + i] * flat[b + i]
		end
		local cf, size = {}, 0
		for i = 1, 7 do
			local to = if i > 3 and dot < 0 then -flat[b + i] else flat[b + i]
			cf[i] = (flat[a + i] * (1 - x) + to * x) / (if i > 3 then 10000 else 1000)
			size += if i > 3 then cf[i] ^ 2 else 0
		end
		for i = 4, 7 do
			cf[i] /= math.sqrt(size)
		end
		return cf
	end
	local torso = mul(root, sampled(raw.tracks.Torso))
	out.Torso = torso
	for i = 2, #BLOCKS do
		out[BLOCKS[i]] = mul(torso, sampled(raw.tracks[BLOCKS[i]]))
	end
	-- the weapon in his right fist
	local held = raw.tracks.RW
	if held and raw.hold.RW[1][2] == "R" then
		out.RW = mul(out.RA, sampled(held))
	end
	return out
end
local STOUT: { [string]: number } = { Torso = 1.15, Head = 0.75 }

-- the attacker with his root at a place, looking at the victim
local function attacker(clip: any, t: number, root: Point): ({ Ball }, Point)
	if clip and clip.tracks then
		local parts = FinisherShot.six(clip, t, { root[1], root[2], root[3], 0, 1, 0, 0 })
		local out = {}
		for _, name in BLOCKS do
			local cf = parts[name]
			table.insert(out, { x = cf[1], y = cf[2], z = cf[3], r = STOUT[name] or 0.75 })
		end
		return out, { parts.Torso[1], parts.Torso[2], parts.Torso[3] }
	end
	local parts = FinisherShot.player(PLAYER, clip, t, { root[1], root[2], root[3], 0, 1, 0, 0 })
	local out = {}
	for name, cf in parts do
		if name ~= "HumanoidRootPart" then
			table.insert(out, { x = cf[1], y = cf[2], z = cf[3], r = THICK[name] or 0.6 })
		end
	end
	local chest = parts.UpperTorso
	return out, { chest[1], chest[2], chest[3] }
end

export type Victim = {
	stand: number,
	radius: number,
	height: number,
	throw: number,
	-- its bones and the clip, or the few keys that stand in for one
	rig: any,
	clip: any,
	keys: { any },
}

-- the names a chest may have, the same ones the blade is led to
local CHEST = { "Heart", "UpperTorso", "Top", "Chest", "Spine", "Stem2", "Body" }

-- the parts of an enemy that plays its clip, and how it is squashed: that goes for the places of the parts too
function FinisherShot.enemy(v: Victim, t: number): ({ [string]: Frame }, { number })
	local scale = v.rig.scale or 1
	local p = at(v.clip.root, t)
	local root = { p[1] * scale, p[2] * scale + v.stand, math.min(p[3] * scale, v.throw), 0, 0, 0, 1 }
	local squash = if v.clip.scale then at(v.clip.scale, t) else { 1, 1, 1 }
	local turns = posed(v.clip.joints, t)
	-- somebody with six blocks, whose joints move as well
	for name, track in v.clip.at or {} do
		local p, turn = at(track, t), turns[name] or { 0, 0, 0, 0, 0, 0, 1 }
		turn[1], turn[2], turn[3] = p[1] * scale, p[2] * scale, p[3] * scale
		turns[name] = turn
	end
	return placed(v.rig.joints, root, turns, scale), squash
end

local function victim(v: Victim, t: number): ({ Ball }, Point)
	local out = {}
	if v.clip then
		local scale = v.rig.scale or 1
		local parts, squash = FinisherShot.enemy(v, t)
		local chest: Point? = nil
		for _, part in v.rig.parts do
			local cf = parts[part.name]
			if cf then
				local x, y, z = cf[1] * squash[1], cf[2] * squash[2], cf[3] * squash[3]
				local s = part.size
				table.insert(out, { x = x, y = y, z = z, r = (s[1] * s[2] * s[3]) ^ (1 / 3) * scale / 2 })
			end
		end
		for _, name in CHEST do
			local cf = parts[name]
			if cf then
				chest = { cf[1] * squash[1], cf[2] * squash[2], cf[3] * squash[3] }
				break
			end
		end
		return out, chest or { 0, v.stand, 0 }
	end
	local a, b = v.keys[1], v.keys[#v.keys]
	for i = 1, #v.keys - 1 do
		if t < v.keys[i + 1].t then
			a, b = v.keys[i], v.keys[i + 1]
			break
		end
	end
	local x = if a == b then 1 else math.clamp((t - a.t) / math.max(b.t - a.t, 1e-3), 0, 1)
	x = x * x * (3 - 2 * x)
	local function mixed(name: string): Point
		local from, to = a[name] or { 0, 0, 0 }, b[name] or { 0, 0, 0 }
		return { from[1] + (to[1] - from[1]) * x, from[2] + (to[2] - from[2]) * x, from[3] + (to[3] - from[3]) * x }
	end
	local p, turn = mixed("at"), mixed("turn")
	local cf = mul({ p[1], p[2] + v.stand, math.min(p[3], v.throw), 0, 0, 0, 1 }, turned(0, turn[2], 0))
	cf = mul(cf, turned(turn[1], 0, turn[3]))
	-- a round body, or a pile of balls when it is taller than wide
	local r = math.min(v.radius, v.height / 2)
	local count = math.max(1, math.ceil(v.height / (2 * r)))
	for i = 1, count do
		local up = if count == 1 then 0 else (v.height - 2 * r) * ((i - 1) / (count - 1) - 0.5)
		local ball = mul(cf, { 0, up, 0, 0, 0, 0, 1 })
		table.insert(out, { x = ball[1], y = ball[2], z = ball[3], r = r })
	end
	return out, { cf[1], cf[2], cf[3] }
end

local function gated(v: Victim): boolean
	for _, part in if v.clip then v.rig.parts else {} do
		if part.name == "Heart" then
			return true
		end
	end
	return false
end

-- both bodies from the start to the moment anything may follow. mark says where the attacker's root is
function FinisherShot.scene(beats: Finisher.Beats, clip: any, mark: (t: number) -> Point, enemy: Victim): Scene
	local times = { 0, beats.meet, beats.contact, (beats.contact + beats.hold) / 2, beats.hold }
	-- Undra swings hers round herself: what is only near the lens in between counts as well
	for _, share in { 0.25, 0.75, 0.875 } do
		table.insert(times, beats.contact + (beats.hold - beats.contact) * share)
	end
	table.insert(times, (beats.hold + beats.cut) / 2)
	table.insert(times, beats.cut)
	table.insert(times, (beats.cut + beats.free) / 2)
	table.insert(times, beats.free)
	local moments, marks, held = {}, {}, {}
	local low, high = { math.huge, math.huge, math.huge }, { -math.huge, -math.huge, -math.huge }
	for _, t in times do
		local him, heart = attacker(clip, t, mark(t))
		local it, chest = victim(enemy, t)
		local moment = { t = t, attacker = him, victim = it, heart = heart, chest = chest }
		table.insert(moments, moment)
		if t > beats.contact and t <= beats.hold then
			table.insert(held, moment)
		end
		if t == beats.contact or t == beats.cut then
			table.insert(marks, moment)
			for i = 1, 3 do
				low[i] = math.min(low[i], heart[i], chest[i])
				high[i] = math.max(high[i], heart[i], chest[i])
			end
		end
	end
	-- a jump goes higher than the two blows, so its way belongs in the picture too
	local air = {}
	local ground = mark(0)[2]
	for i = 1, 24 do
		local t = beats.meet + (beats.free - beats.meet) * i / 24
		local root = mark(t)
		if root[2] > ground + 1.2 then
			local _, heart = attacker(clip, t, root)
			table.insert(air, heart)
		end
	end
	return {
		air = air,
		moments = moments,
		marks = marks,
		held = held,
		look = { (low[1] + high[1]) / 2, (low[2] + high[2]) / 2, (low[3] + high[3]) / 2 },
		size = 1 + math.max(0, enemy.height - 6) * 0.07,
		gate = gated(enemy),
	}
end

---------------------------------------------------------------- the picture

local function gap(p: Point, balls: { Ball }): number
	local least = math.huge
	for _, b in balls do
		least = math.min(least, math.sqrt((p[1] - b.x) ^ 2 + (p[2] - b.y) ^ 2 + (p[3] - b.z) ^ 2) - b.r)
	end
	return least
end

type Eye = { at: Point, right: Point, up: Point, ahead: Point }
local function eye(shot: Shot): Eye
	local f, l = shot.from, shot.look
	local x, y, z = l[1] - f[1], l[2] - f[2], l[3] - f[3]
	local far = math.sqrt(x * x + y * y + z * z)
	x, y, z = x / far, y / far, z / far
	local flat = math.max(math.sqrt(x * x + z * z), 1e-4)
	local rx, rz = -z / flat, x / flat
	return {
		at = f,
		right = { rx, 0, rz },
		up = { -rz * y, rz * x - rx * z, rx * y },
		ahead = { x, y, z },
	}
end

-- how far to the right, up and ahead of the lens
local function seen(e: Eye, x: number, y: number, z: number): (number, number, number)
	local dx, dy, dz = x - e.at[1], y - e.at[2], z - e.at[3]
	return dx * e.right[1] + dz * e.right[3],
		dx * e.up[1] + dy * e.up[2] + dz * e.up[3],
		dx * e.ahead[1] + dy * e.ahead[2] + dz * e.ahead[3]
end

-- where a point is in the picture, -1 to 1 from edge to edge both ways, further out when it is not in it
function FinisherShot.point(shot: Shot, aspect: number, p: Point): (number, number)
	local x, y, far = seen(eye(shot), p[1], p[2], p[3])
	if far < 0.1 then
		return 9, 9
	end
	return x / far / TALL / aspect, y / far / TALL
end

-- how much of one body the other one hides, 0 to 1
local function hidden(e: Eye, who: { Ball }, by: { Ball }): number
	local front = {}
	for _, b in by do
		local x, y, far = seen(e, b.x, b.y, b.z)
		if far > 0.1 then
			table.insert(front, { x = x / far, y = y / far, r = b.r / far, far = far })
		end
	end
	local lost, whole = 0, 0
	for _, b in who do
		local x, y, far = seen(e, b.x, b.y, b.z)
		if far <= 0.1 then
			continue
		end
		local r = b.r / far
		whole += r * r
		-- the middle and four points halfway out
		for _, spot in { { 0, 0 }, { 0.6, 0 }, { -0.6, 0 }, { 0, 0.6 }, { 0, -0.6 } } do
			local px, py = x / far + spot[1] * r, y / far + spot[2] * r
			for _, f in front do
				if f.far < far and (px - f.x) ^ 2 + (py - f.y) ^ 2 < f.r * f.r then
					lost += r * r / 5
					break
				end
			end
		end
	end
	return if whole > 0 then lost / whole else 1
end

export type Report = { clear: number, inside: number, hidden: number, air: number }
-- clear: studs from the lens to the closest body in the whole clip. inside: how far out the outer chest is, 1 is the edge.
-- air: the same for the attacker while he is off the ground. hidden: the larger share of a body that the other one covers
function FinisherShot.report(scene: Scene, shot: Shot, aspect: number): Report
	local out = { clear = math.huge, inside = 0, hidden = 0, air = 0 }
	for _, moment in scene.moments do
		out.clear = math.min(out.clear, gap(shot.from, moment.attacker), gap(shot.from, moment.victim))
	end
	local e = eye(shot)
	for _, moment in scene.held do
		out.hidden = math.max(out.hidden, hidden(e, moment.victim, moment.attacker))
	end
	for _, moment in scene.marks do
		for _, p in { moment.heart, moment.chest } do
			local x, y = FinisherShot.point(shot, aspect, p)
			out.inside = math.max(out.inside, math.abs(x), math.abs(y))
		end
		out.hidden =
			math.max(out.hidden, hidden(e, moment.attacker, moment.victim), hidden(e, moment.victim, moment.attacker))
	end
	for _, p in scene.air do
		local x, y = FinisherShot.point(shot, aspect, p)
		out.air = math.max(out.air, math.abs(x), math.abs(y))
	end
	return out
end

function FinisherShot.good(r: Report): boolean
	return r.clear >= FinisherShot.CLEAR and r.inside <= FinisherShot.INSIDE and r.hidden <= FinisherShot.HIDDEN
end

-- well inside of the limits
local function fine(r: Report): boolean
	return r.clear >= 3.1 and r.inside <= 0.7 and r.hidden <= 0.35 and r.air <= 0.8
end

-- does the camera run through a body on the way to its place? It leaves at the start of the clip
function FinisherShot.crosses(scene: Scene, from: Point, to: Point): boolean
	local first = scene.moments[1]
	for i = 1, 8 do
		local x = i / 8
		local p = { from[1] + (to[1] - from[1]) * x, from[2] + (to[2] - from[2]) * x, from[3] + (to[3] - from[3]) * x }
		if gap(p, first.victim) < 0.5 or gap(p, first.attacker) < 0.5 then
			return true
		end
	end
	return false
end

-- degrees round from behind the attacker, degrees up, studs away
local DRAWN = { { 74, 9, 7.9 }, { 129, -8, 7.2 }, { 30, 38, 8.9 } }
local ROUND = { { 55, 14, 8.5 }, { 95, 12, 8 }, { 110, 25, 8.5 }, { 65, 32, 9 }, { 145, 20, 8.5 } }
-- while other enemies are close he has to see what comes, so the view stays behind him
local BEHIND = { { 48, 13, 8.5 }, { 40, 13, 8.5 }, { 57, 13, 8.5 }, { 45, 28, 9 } }
-- into an open gate, past him: here most of the heart is seen on the real meshes (docs/combat/FINISHERS.md)
local GATE =
	{ { 35, 12, 8.5 }, { 42, 9, 8.5 }, { 35, 22, 8.5 }, { 27, 10, 8.5 }, { 42, 20, 8.5 }, { 25, 24, 9 }, { 36, 36, 9 } }
-- who jumps is seen from the side, rather from further off than from behind, where his back hides the blow
local SIDE = { { 74, 9, 7.9 }, { 90, 12, 8 }, { 110, 14, 8 }, { 60, 14, 8.5 } }
local FURTHER = { 1, 1.25, 1.55, 1.9, 2.4 }

-- so many places are enough to find one without a wall in front of it
local MOST = 12

-- the good places, best first. way: the side the camera is on now, 1 for the attacker's right. The drawn places come
-- first, then further round, then all of them again from further back; what only just passes goes to the end
function FinisherShot.list(scene: Scene, aspect: number, way: number, crowd: boolean): { Shot }
	local best: { Shot }, rest: { Shot } = {}, {}
	local look = scene.look
	local function try(place: { number }, more: number)
		for _, turn in { way, -way } do
			local a, up = math.rad(place[1]), math.rad(place[2])
			local far = place[3] * scene.size * more
			-- his right is -x, behind him is -z
			local from = {
				look[1] - turn * math.sin(a) * math.cos(up) * far,
				math.max(look[2] + math.sin(up) * far, LOW),
				look[3] - math.cos(a) * math.cos(up) * far,
			}
			local shot = { from = from, look = look }
			local report = FinisherShot.report(scene, shot, aspect)
			if FinisherShot.good(report) then
				table.insert(if fine(report) then best else rest, shot)
			end
		end
	end
	local order = if crowd then { { BEHIND }, { DRAWN, ROUND } } else { { DRAWN, ROUND } }
	if scene.gate then
		table.insert(order, 1, { GATE })
	elseif #scene.air > 0 and not crowd then
		table.insert(order, 1, { SIDE })
	end
	for _, lists in order do
		for _, more in FURTHER do
			for _, list in lists do
				for _, place in list do
					if #best < MOST then
						try(place, more)
					end
				end
			end
		end
	end
	return table.move(rest, 1, #rest, #best + 1, best)
end

return FinisherShot
