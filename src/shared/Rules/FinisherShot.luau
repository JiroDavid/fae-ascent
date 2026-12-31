--!strict
-- from where a finisher is filmed: both bodies are followed through the whole clip and a place counts only when the lens
-- stays clear of them, both chests are in the picture when the blade goes in and when it goes out, and neither body
-- hides the other. Plain numbers, so the tests go through every scene. client/Finishers asks, ShoulderCamera films.
--
-- the space of a pair: the ground under the victim is 0, -z leads to the attacker, y is up
local Clip = require("./Clip")
local Finisher = require("./Finisher")
local FinisherMeet = require("./FinisherMeet")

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
export type Moment = { t: number, attacker: { Ball }, victim: { Ball }, bulk: { Ball }, heart: Point, chest: Point }
export type Scene = {
	air: { Point },
	-- he runs past the enemy or drags it along, and that is only seen from the side
	run: boolean,
	moments: { Moment },
	-- the moments at which the picture has to be right
	marks: { Moment },
	-- from the blow to the end of the hold: the enemy has to be seen here
	held: { Moment },
	look: Point,
	-- the middle of the two blows alone
	blows: Point,
	size: number,
	-- its heart is behind a gate that opens to the front, from the side its own trunk is before it
	gate: boolean,
	-- the last blow
	cut: number,
	-- where the weapon meets the body at the two blows
	wounds: { { spot: Point, moment: Moment } },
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
	-- what he holds, in the fist that holds it now
	for _, name in { "RW", "LW" } do
		local held, by = raw.tracks[name], "N"
		for _, run in raw.hold[name] or {} do
			if run[1] <= f then
				by = run[2]
			end
		end
		if held then
			out[name] = mul(if by == "N" then root else out[by .. "A"], sampled(held))
		end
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

-- the names a chest may have, the same ones the blade is led to. The road band's is called Torso
local CHEST = { "Heart", "UpperTorso", "Torso", "Top", "Chest", "Spine", "Stem2", "Body" }
FinisherShot.CHEST = CHEST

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

-- how high the trunk is
function FinisherShot.trunk(v: Victim, t: number): number
	local parts, squash = FinisherShot.enemy(v, t)
	for _, name in CHEST do
		if parts[name] then
			return parts[name][2] * squash[2]
		end
	end
	return v.stand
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

-- where the drawn weapon of a race meets an enemy that plays its clip, and how far it stays from it, 0 when it is in
function FinisherShot.meet(race: string, clip: any, t: number, root: Point, v: Victim): (number, Point, string)
	local his = FinisherShot.six(clip, t, { root[1], root[2], root[3], 0, 1, 0, 0 })
	local parts, squash = FinisherShot.enemy(v, t)
	local scale = v.rig.scale or 1
	local least, spot, name = math.huge, { 0, v.stand, 0 }, ""
	local function point(cf: Frame, p: Point): Point
		return mul(cf, { p[1], p[2], p[3], 0, 0, 0, 1 })
	end
	for _, piece in FinisherMeet.WEAPON[race] or {} do
		local held = his[piece.which]
		if not held then
			continue
		end
		local from, to = point(held, piece.from), point(held, piece.to)
		for _, part in v.rig.parts do
			local cf = parts[part.name]
			if not cf or FinisherMeet.CARRIED[part.name] then
				continue
			end
			cf = { cf[1] * squash[1], cf[2] * squash[2], cf[3] * squash[3], cf[4], cf[5], cf[6], cf[7] }
			local home, size = back(cf), part.size
			local far, on = FinisherMeet.box(
				point(home, from),
				point(home, to),
				{ size[1] * scale / 2, size[2] * scale / 2, size[3] * scale / 2 }
			)
			far = math.max(0, far - piece.r) + (if FinisherMeet.TRUNK[part.name] then 0 else FinisherMeet.LIMB)
			if far < least then
				local p = point(cf, on)
				least, spot, name = far, { p[1], p[2], p[3] }, part.name
			end
		end
	end
	return least, spot, name
end

local function gated(v: Victim): boolean
	for _, part in if v.clip then v.rig.parts else {} do
		if part.name == "Heart" then
			return true
		end
	end
	return false
end

-- the body without what is thin and hangs on it: the whips of the witch are forty parts, and nobody has to see their ends.
-- bulk: the larger parts of the enemy
local BULK = 20
local function bulk(balls: { Ball }): { Ball }
	if #balls <= BULK then
		return balls
	end
	local out = table.clone(balls)
	table.sort(out, function(a: Ball, b: Ball): boolean
		return a.r > b.r
	end)
	return table.move(out, 1, BULK, 1, {})
end

-- both bodies from the start to the moment anything may follow. mark says where the attacker's root is, race whose weapon it is
function FinisherShot.scene(
	beats: Finisher.Beats,
	clip: any,
	mark: (t: number) -> Point,
	enemy: Victim,
	race: string?
): Scene
	local times = { 0, beats.meet, beats.contact, (beats.contact + beats.hold) / 2, beats.hold }
	-- Undra swings hers round herself: what is only near the lens in between counts as well
	for _, share in { 0.25, 0.75, 0.875 } do
		table.insert(times, beats.contact + (beats.hold - beats.contact) * share)
	end
	table.insert(times, (beats.hold + beats.cut) / 2)
	table.insert(times, beats.cut)
	-- the last blow throws the enemy, and the furthest point of that is seldom in the middle
	for _, share in { 0.2, 0.4, 0.6, 0.8 } do
		table.insert(times, beats.cut + (beats.free - beats.cut) * share)
	end
	table.insert(times, beats.free)
	-- the camera needs a moment to leave, and he still flies in it
	table.insert(times, math.min(beats.free + 0.1, beats.length))
	local moments, marks, held = {}, {}, {}
	local wounds = {}
	local low, high = { math.huge, math.huge, math.huge }, { -math.huge, -math.huge, -math.huge }
	local gate = gated(enemy)
	local near, far = table.clone(low), table.clone(high)
	local function wide(balls: { Ball })
		for _, b in balls do
			for i, p in { b.x, b.y, b.z } do
				low[i], high[i] = math.min(low[i], p), math.max(high[i], p)
			end
		end
	end
	for _, t in times do
		local him, heart = attacker(clip, t, mark(t))
		local it, chest = victim(enemy, t)
		local moment = { t = t, attacker = him, victim = it, bulk = bulk(it), heart = heart, chest = chest }
		table.insert(moments, moment)
		if t > beats.contact and t <= beats.hold then
			table.insert(held, moment)
		end
		if t == beats.contact or t == beats.cut then
			table.insert(marks, moment)
			if race and clip and clip.tracks and enemy.clip then
				local off, spot = FinisherShot.meet(race, clip, t, mark(t), enemy)
				if off < 0.5 then
					table.insert(wounds, { spot = spot, moment = moment })
				end
			end
			for i = 1, 3 do
				near[i] = math.min(near[i], heart[i], chest[i])
				far[i] = math.max(far[i], heart[i], chest[i])
			end
		end
		-- the middle of everything the two do from the blow on, or the one that is lifted leaves the picture at the top
		if t >= beats.contact and not gate then
			wide(him)
			wide(moment.bulk)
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
	local blows = { (near[1] + far[1]) / 2, (near[2] + far[2]) / 2, (near[3] + far[3]) / 2 }
	return {
		air = air,
		run = math.abs(mark(beats.free)[3] - mark(0)[3]) > 6,
		moments = moments,
		marks = marks,
		held = held,
		look = if gate then blows else { (low[1] + high[1]) / 2, (low[2] + high[2]) / 2, (low[3] + high[3]) / 2 },
		blows = blows,
		size = 1 + math.max(0, enemy.height - 6) * 0.07,
		gate = gate,
		cut = beats.cut,
		wounds = wounds,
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

export type Report = { clear: number, inside: number, hidden: number, air: number, whole: number, veiled: number }
-- clear: studs from the lens to the closest body in the whole clip. inside: how far out the outer chest is, 1 is the edge.
-- air: the same for the attacker while he is off the ground. veiled: how often a body
-- stands before the wound at a blow. whole: the same for every part of both bodies, from the moment
-- the lens is in its place. hidden: the larger share of a body that the other one covers
-- quick: stops as soon as it is clear that the place is no good, for the many that are tried
function FinisherShot.report(scene: Scene, shot: Shot, aspect: number, quick: boolean?): Report
	local out = { clear = math.huge, inside = 0, hidden = 0, air = 0, whole = 0, veiled = 0 }
	for _, moment in scene.moments do
		out.clear = math.min(out.clear, gap(shot.from, moment.attacker), gap(shot.from, moment.victim))
	end
	for _, moment in scene.marks do
		for _, p in { moment.heart, moment.chest } do
			local x, y = FinisherShot.point(shot, aspect, p)
			out.inside = math.max(out.inside, math.abs(x), math.abs(y))
		end
	end
	if quick and (out.clear < FinisherShot.CLEAR or out.inside > FinisherShot.INSIDE) then
		return out
	end
	local e = eye(shot)
	for _, moment in scene.moments do
		for _, body in if moment.t >= FinisherShot.EASE then { moment.attacker, moment.bulk } else {} do
			for _, b in body do
				local x, y, far = seen(e, b.x, b.y, b.z)
				local more = b.r * 0.7
				-- what the last blow throws gets more room: he also turns, and the number goes with him
				local room = if moment.t > scene.cut and body == moment.bulk then 1.15 else 1
				out.whole = if far < 0.1
					then 9
					else math.max(
						out.whole,
						room * (math.abs(x) + more) / far / TALL / aspect,
						room * (math.abs(y) + more) / far / TALL
					)
			end
		end
	end
	for _, wound in scene.wounds do
		local x, y, far = seen(e, wound.spot[1], wound.spot[2], wound.spot[3])
		for _, body in { wound.moment.attacker, wound.moment.bulk } do
			for _, b in body do
				local bx, by, near = seen(e, b.x, b.y, b.z)
				-- a wound on the side that is seen lies about as far away as the middle of the part it is on
				if near > 0.1 and near < far - b.r * 0.5 then
					local off = math.sqrt((bx - x / far * near) ^ 2 + (by - y / far * near) ^ 2)
					if off < b.r * 0.8 then
						out.veiled += 1
						break
					end
				end
			end
		end
	end
	for _, moment in scene.held do
		if quick and out.hidden > FinisherShot.HIDDEN then
			return out
		end
		out.hidden = math.max(out.hidden, hidden(e, moment.bulk, moment.attacker))
	end
	for _, moment in scene.marks do
		out.hidden =
			math.max(out.hidden, hidden(e, moment.attacker, moment.bulk), hidden(e, moment.bulk, moment.attacker))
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

-- well inside of the limits. The golem is never in the picture as a whole
local function fine(r: Report, gate: boolean): boolean
	return r.clear >= (if gate then 3.1 else 4.4)
		and r.inside <= 0.7
		and r.hidden <= 0.35
		and r.air <= 0.8
		and (gate or r.whole <= 0.92 and r.veiled == 0)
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
local DRAWN = { { 74, 9, 7.9 }, { 129, -8, 7.2 } }
local ROUND = { { 55, 14, 8.5 }, { 95, 12, 8 }, { 110, 25, 8.5 }, { 65, 32, 9 }, { 145, 20, 8.5 }, { 30, 38, 8.9 } }
-- while other enemies are close he has to see what comes, so the view stays behind him
local BEHIND = { { 48, 13, 8.5 }, { 40, 13, 8.5 }, { 57, 13, 8.5 }, { 45, 28, 9 } }
-- into an open gate, past him: here most of the heart is seen on the real meshes (docs/combat/FINISHERS.md)
local GATE =
	{ { 35, 12, 8.5 }, { 42, 9, 8.5 }, { 35, 22, 8.5 }, { 27, 10, 8.5 }, { 42, 20, 8.5 }, { 25, 24, 9 }, { 36, 36, 9 } }
-- who jumps is seen from the side, rather from further off than from behind, where his back hides the blow
local SIDE = { { 74, 9, 7.9 }, { 90, 12, 8 }, { 110, 14, 8 }, { 60, 14, 8.5 } }
-- who strikes in passing stands beside the enemy: from ahead both are seen next to each other with the arm between them
local AHEAD = { { 150, 16, 8.5 }, { 165, 18, 8.5 }, { 135, 16, 8.5 }, { 178, 24, 9 }, { 110, 14, 8 }, { 90, 12, 8 } }
local FURTHER = { 1, 1.25, 1.55, 1.9, 2.4 }

-- so many places are enough to find one without a wall in front of it
local MOST = 12

-- the good places, best first. way: the side the camera is on now, 1 for the attacker's right. The drawn places come
-- first, then further round, then all of them again from further back; what only just passes goes to the end
function FinisherShot.list(scene: Scene, aspect: number, way: number, crowd: boolean): { Shot }
	local best: { Shot }, rest: { { shot: Shot, worth: number, index: number } } = {}, {}
	local plain: { [Shot]: number } = {}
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
			local report = FinisherShot.report(scene, shot, aspect, true)
			if FinisherShot.good(report) then
				if fine(report, scene.gate) then
					table.insert(best, shot)
					plain[shot] = report.hidden + more * 0.1
				else
					local worse = math.clamp(report.whole, 0.92, 2) + report.veiled * 0.5 + report.hidden
					worse += if report.hidden > 0.36 or report.clear < 3 then 2 else 0
					local worth = if scene.gate then 0 else worse
					table.insert(rest, { shot = shot, worth = worth, index = #rest })
				end
			end
		end
	end
	local order = if crowd then { { BEHIND }, { DRAWN, ROUND } } else { { DRAWN, ROUND } }
	if scene.gate then
		table.insert(order, 1, { GATE })
	elseif scene.run and not crowd then
		table.insert(order, 1, { AHEAD })
	elseif #scene.air > 0 and not crowd then
		table.insert(order, 1, { SIDE })
	end
	local function all()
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
	end
	all()
	-- a boss too wide for the picture: at least the blows are in the middle of it
	if #best == 0 then
		look = scene.blows
		all()
	end
	if scene.run then
		table.sort(best, function(a: Shot, b: Shot): boolean
			return plain[a] < plain[b]
		end)
	end
	-- none that shows everything: the one that shows the most
	table.sort(rest, function(a, b)
		return if a.worth == b.worth then a.index < b.index else a.worth < b.worth
	end)
	for _, one in rest do
		table.insert(best, one.shot)
	end
	return best
end

---------------------------------------------------------------- boss finishers by weapon kit (docs/combat/FINISH_GUIDE.md)
-- The clip of the attacker is the same for every boss. It says where the wound is and where the blade takes it, and the
-- boss is drawn so that the wound is there: leaned and lifted to the height of the blade, then carried along with it.
-- All in the space of the pair. The attacker stands at his mark and looks along +z

type Row = { [string]: number }
export type Kit = {
	clip: string,
	-- the wound at the blow, in the space of the attacker's root (3 above his floor)
	wound: Point,
	-- where the wound goes from there while the blade is in it, the turn the boss has then, and after the release
	lock: { Row },
	held: { Row },
	freed: { Row },
	camera: { any },
	events: { any },
}
export type Plan = { lean: number, rise: number, mark: Point, wound: Point }

-- a boss leans at most so far back or towards him, is lifted so far and sunk at most this share of its height
FinisherShot.LEAN = { -12, 38 }
FinisherShot.LIFT, FinisherShot.SINK = 3, 0.3
-- what a blade may go into, the best first
local SOFT = { "Heart", "UpperTorso", "Chest", "Torso", "Top", "Spine", "Body", "Bell", "Head", "Neck", "LowerTorso" }
FinisherShot.SOFT = SOFT

local function eased(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

local function turn(q: Frame, p: Point): Point
	local out = mul({ 0, 0, 0, q[4], q[5], q[6], q[7] }, { p[1], p[2], p[3], 0, 0, 0, 1 })
	return { out[1], out[2], out[3] }
end

-- where the skin of a box is on the side toward looks to, as seen from its middle
function FinisherShot.surface(cf: Frame, size: Point, toward: Point): Point
	local d = turn({ 0, 0, 0, -cf[4], -cf[5], -cf[6], cf[7] }, toward)
	local far = math.huge
	for i = 1, 3 do
		if math.abs(d[i]) > 1e-4 then
			far = math.min(far, size[i] / 2 / math.abs(d[i]))
		end
	end
	local p = turn(cf, { d[1] * far, d[2] * far, d[3] * far })
	return { cf[1] + p[1], cf[2] + p[2], cf[3] + p[3] }
end

-- the first of the boxes a straight line meets on its way to the boss (along +z), at this height and side
function FinisherShot.skin(parts: { [string]: { cf: Frame, size: Point } }, x: number, y: number): number?
	local near: number? = nil
	for _, part in parts do
		local cf, size = part.cf, part.size
		local back_ = { 0, 0, 0, -cf[4], -cf[5], -cf[6], cf[7] }
		local from = turn(back_, { x - cf[1], y - cf[2], -100 - cf[3] })
		local way = turn(back_, { 0, 0, 1 })
		local enter, leave = -math.huge, math.huge
		for i = 1, 3 do
			local half = size[i] / 2
			if math.abs(way[i]) > 1e-6 then
				local a, b = (-half - from[i]) / way[i], (half - from[i]) / way[i]
				enter, leave = math.max(enter, math.min(a, b)), math.min(leave, math.max(a, b))
			elseif math.abs(from[i]) > half then
				enter, leave = math.huge, -math.huge
			end
		end
		if enter <= leave and (not near or enter - 100 < near) then
			near = enter - 100
		end
	end
	return near
end

-- the boss as it is drawn, its wound at p (from its foot, -z towards the attacker): how it leans and where he stands
function FinisherShot.plan(kit: Kit, p: Point, height: number): Plan
	local high, far = p[2], -p[3]
	local want = kit.wound[2] + 3
	local lean, off = 0, math.huge
	for degrees = FinisherShot.LEAN[1], FinisherShot.LEAN[2] do
		local a = math.rad(degrees)
		local at = high * math.cos(a) - far * math.sin(a)
		local by = math.clamp(want - at, -FinisherShot.SINK * height, FinisherShot.LIFT)
		-- sinking is cheaper than leaning: a giant that leans far hangs over the one who is striking it
		local cost = math.abs(want - at - by) + math.abs(degrees) * 0.04 + math.abs(by) * 0.3
		if cost < off then
			lean, off = degrees, cost
		end
	end
	local a = math.rad(lean)
	local y = high * math.cos(a) - far * math.sin(a)
	local rise = math.clamp(want - y, -FinisherShot.SINK * height, FinisherShot.LIFT)
	local wound = { p[1], y + rise, -(high * math.sin(a) + far * math.cos(a)) }
	return { lean = lean, rise = rise, wound = wound, mark = { p[1] + kit.wound[1], 0, wound[3] + kit.wound[3] } }
end

-- which part of a boss he goes for: parts by name as they are drawn, seen from its foot
function FinisherShot.wound(
	kit: Kit,
	parts: { [string]: { cf: Frame, size: Point } },
	height: number
): (string?, Point?, Plan?)
	local best: string?, point: Point?, plan: Plan?, least = nil, nil, nil, math.huge
	for rank, name in SOFT do
		local part = parts[name]
		if part then
			local p = FinisherShot.surface(part.cf, part.size, { 0, 0, -1 })
			-- what is seen there may be something else that stands before it: the weapon enters where that begins
			p[3] = math.min(p[3], FinisherShot.skin(parts, p[1], p[2]) or p[3])
			local made = FinisherShot.plan(kit, p, height)
			local score = math.abs(made.wound[2] - kit.wound[2] - 3) + rank * 0.15
			if score < least then
				best, point, plan, least = name, p, made, score
			end
		end
	end
	return best, point, plan
end

local function sampled(rows: { Row }, t: number, field: string): number
	local a = rows[1]
	if not a then
		return 0
	elseif t <= a.t then
		return a[field]
	end
	for i = 2, #rows do
		local b = rows[i]
		if t < b.t then
			return a[field] + (b[field] - a[field]) * eased((t - a.t) / (b.t - a.t))
		end
		a = b
	end
	return a[field]
end

local function faced(lean: number, yaw: number, roll: number): Frame
	return mul(mul(turned(0, yaw, 0), turned(-lean, 0, 0)), turned(0, 0, roll))
end

-- the straight offset of the wound while the blade has it
local function carried(kit: Kit, t: number): Point
	return { -sampled(kit.lock, t, "x"), sampled(kit.lock, t, "y"), -sampled(kit.lock, t, "z") }
end

export type Struck = { at: Point, lean: number, yaw: number, roll: number, head: number, chest: number }

local function held(kit: Kit, plan: Plan, beats: Finisher.Beats, p: Point, t: number): Struck
	local x = eased(t / beats.contact)
	local at = math.max(t, beats.contact)
	local lean = plan.lean * x + sampled(kit.held, at, "lean")
	local yaw, roll = sampled(kit.held, at, "yaw"), sampled(kit.held, at, "roll")
	local q = faced(lean, yaw, roll)
	local r = turn(q, p)
	local d = if t > beats.contact then carried(kit, t) else { 0, 0, 0 }
	return {
		at = {
			(plan.wound[1] + d[1] - r[1]) * x,
			(plan.wound[2] + d[2] - r[2]) * x,
			(plan.wound[3] + d[3] - r[3]) * x,
		},
		lean = lean,
		yaw = yaw,
		roll = roll,
		head = sampled(kit.held, at, "head"),
		chest = sampled(kit.held, at, "chest"),
	}
end

-- the boss at a moment. p: its wound from its foot as it is drawn now (the same all along unless its own pose moves).
-- Gives where its foot is, how it is turned (a frame), and what head and chest add to their joints, in degrees
function FinisherShot.struck(kit: Kit, plan: Plan, beats: Finisher.Beats, p: Point, t: number): (Frame, number, number)
	local now = held(kit, plan, beats, p, math.min(t, beats.hold))
	if t > beats.hold and kit.freed[1] then
		local from = now.at
		local rows: { Row } = {
			{
				t = beats.hold,
				x = from[1],
				y = from[2],
				z = from[3],
				lean = now.lean,
				yaw = now.yaw,
				roll = now.roll,
				head = now.head,
				chest = now.chest,
			},
		}
		for _, key in kit.freed do
			local row = table.clone(key)
			-- home: how much of the way it was dragged it has given up again
			row.x = key.x + from[1] * (1 - key.home)
			row.z = key.z + from[3] * (1 - key.home)
			table.insert(rows, row)
		end
		now = {
			at = { sampled(rows, t, "x"), sampled(rows, t, "y"), sampled(rows, t, "z") },
			lean = sampled(rows, t, "lean"),
			yaw = sampled(rows, t, "yaw"),
			roll = sampled(rows, t, "roll"),
			head = sampled(rows, t, "head"),
			chest = sampled(rows, t, "chest"),
		}
	end
	local q = faced(now.lean, now.yaw, now.roll)
	return { now.at[1], now.at[2], now.at[3], q[4], q[5], q[6], q[7] }, now.head, now.chest
end

-- a place in the space of the attacker's root, in that of the pair
function FinisherShot.from(plan: Plan, p: Point): Point
	return { plan.mark[1] - p[1], p[2] + 3, plan.mark[3] - p[3] }
end

-- the lens of the clip at a moment. side: 1 for his right, -1 mirrored. wide: times as far off, for a big boss
function FinisherShot.lens(kit: Kit, plan: Plan, t: number, side: number, wide: number): Shot
	local keys = kit.camera
	local a, b = keys[1], keys[1]
	for i = 1, #keys do
		a, b = keys[i], keys[i + 1] or keys[i]
		if t < b.t then
			break
		end
	end
	local x = if b.cut or b.t <= a.t then (if t >= b.t then 1 else 0) else eased((t - a.t) / (b.t - a.t))
	local from, look = {}, {}
	for i = 1, 3 do
		look[i] = a.look[i] + (b.look[i] - a.look[i]) * x
		from[i] = look[i] + (a.from[i] + (b.from[i] - a.from[i]) * x - look[i]) * wide
	end
	from[1], look[1] = from[1] * side, look[1] * side
	local seat = FinisherShot.from(plan, from)
	seat[2] = math.max(seat[2], LOW)
	return { from = seat, look = FinisherShot.from(plan, look) }
end

-- how much further off the lens is for a tall boss
function FinisherShot.wide(height: number): number
	return math.clamp((height / 8) ^ 0.3, 1, 1.3)
end

return FinisherShot
