--!strict
-- a body that falls like a rag: six blocks held at neck, shoulders and hips, and whatever he let go of. Position based:
-- a fixed step in small parts, joints and floor are put right in each of them and the speed is what came out of it.
-- The world is asked through `cast`, a ray that says where it hits and which way that surface looks, so it runs
-- anywhere. Everything is in the space of the world. client/Ragdoll6 draws it
export type Cast = (from: vector, by: vector) -> (vector?, vector?)
export type Frame = { p: vector, x: number, y: number, z: number, w: number }
type Contact = { at: vector, point: vector, normal: vector, hit: boolean }
export type Block = {
	name: string,
	half: vector,
	-- one over the mass, and over the inertia about its own axes
	light: number,
	spin: vector,
	p: vector,
	qx: number,
	qy: number,
	qz: number,
	qw: number,
	-- its own axes in the world
	X: vector,
	Y: vector,
	Z: vector,
	v: vector,
	w: vector,
	-- the drawn frame before this one, to blend between two steps
	before: Frame,
	-- where its middle surely was in the open
	safe: vector,
	corners: { vector },
	contacts: { Contact },
	-- where it was when the world was last asked about it
	asked: vector?,
	askedX: vector,
	askedY: vector,
	-- where the small step began
	p0: vector,
	X0: vector,
	Y0: vector,
	Z0: vector,
}
type Cone = { axis: vector, most: number }
type Joint = {
	a: Block,
	b: Block,
	-- the point both share, as each of them sees it. In the pose an arm may be drawn out or in: it slides back
	onA: vector,
	onB: vector,
	from: vector,
	-- the way the limb points in its own space, and where it may point as the torso sees it
	way: vector,
	cones: { Cone },
	-- which way its x looks while it points along the first cone, and how far it may twist from there
	side: vector,
	twist: number,
}
export type Rag = {
	blocks: { Block },
	named: { [string]: Block },
	joints: { Joint },
	age: number,
	-- seconds in which something touched the ground or the water
	touched: number,
	quiet: number,
	-- he lies still, nothing is worked out any more
	done: boolean,
	-- the surface of water, if there is any
	water: number?,
	-- he stays within `far` of this point and goes over no edge deeper than that
	leash: { at: vector, far: number }?,
	ground: vector?,
}

local Ragdoll = {}

Ragdoll.STEP = 1 / 60
local PARTS = 5
local H = Ragdoll.STEP / PARTS
local GRAVITY = 196.2
-- studs and radians a second, nothing gets faster
local FASTEST, WILDEST = 90, 16
local GRIP = 0.5
-- a joint turns back at most this much in one small part, so a pose beyond its limits is no spring
local BACK = 0.05
-- after so long on the ground everything gets heavier, and in the end it stops
local TIRED, OVER, NEVER = 1, 2.9, 10
local SLIDES = 0.2
-- after so many seconds everybody lies, whoever comes later need not work out more
Ragdoll.LONGEST = 4
local UP = vector.create(0, 1, 0)
local ZERO = vector.zero
local dot, cross, len = vector.dot, vector.cross, vector.magnitude

local function flat(v: vector): vector
	return vector.create(v.x, 0, v.z)
end

---------------------------------------------------------------- one block

local function axes(b: Block)
	local x, y, z, w = b.qx, b.qy, b.qz, b.qw
	b.X = vector.create(1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w))
	b.Y = vector.create(2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w))
	b.Z = vector.create(2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y))
end

local function turn(b: Block, r: vector)
	local x, y, z, w = b.qx, b.qy, b.qz, b.qw
	local rx, ry, rz = r.x * 0.5, r.y * 0.5, r.z * 0.5
	local nx = x + rx * w + ry * z - rz * y
	local ny = y + ry * w + rz * x - rx * z
	local nz = z + rz * w + rx * y - ry * x
	local nw = w - rx * x - ry * y - rz * z
	local s = 1 / math.sqrt(nx * nx + ny * ny + nz * nz + nw * nw)
	b.qx, b.qy, b.qz, b.qw = nx * s, ny * s, nz * s, nw * s
	axes(b)
end

local function world(b: Block, at: vector): vector
	return b.X * at.x + b.Y * at.y + b.Z * at.z
end

-- what a turning push does to it
local function spun(b: Block, r: vector): vector
	return b.X * (dot(r, b.X) * b.spin.x) + b.Y * (dot(r, b.Y) * b.spin.y) + b.Z * (dot(r, b.Z) * b.spin.z)
end

-- how easily the point r away from its middle moves along n
local function ease(b: Block, r: vector, n: vector): number
	local c = cross(r, n)
	return b.light + dot(c, spun(b, c))
end

local function shove(b: Block, r: vector, by: vector)
	b.p += by * b.light
	turn(b, spun(b, cross(r, by)))
end

local function remember(b: Block)
	local f = b.before
	f.p, f.x, f.y, f.z, f.w = b.p, b.qx, b.qy, b.qz, b.qw
end

export type Spec = { name: string, half: vector, mass: number, at: Frame, v: vector?, w: vector? }

local function block(spec: Spec, safe: vector): Block
	local h, at = spec.half, spec.at
	-- a thin thing may not whirl like a needle
	local x, y, z = math.max(h.x, 0.3), math.max(h.y, 0.3), math.max(h.z, 0.3)
	local third = spec.mass / 3
	local b: Block = {
		name = spec.name,
		half = h,
		light = 1 / spec.mass,
		spin = vector.create(
			1 / (third * (y * y + z * z)),
			1 / (third * (x * x + z * z)),
			1 / (third * (x * x + y * y))
		),
		p = at.p,
		qx = at.x,
		qy = at.y,
		qz = at.z,
		qw = at.w,
		X = ZERO,
		Y = ZERO,
		Z = ZERO,
		v = spec.v or ZERO,
		w = spec.w or ZERO,
		before = { p = at.p, x = at.x, y = at.y, z = at.z, w = at.w },
		safe = safe,
		corners = {},
		contacts = {},
		asked = nil,
		askedX = ZERO,
		askedY = ZERO,
		p0 = at.p,
		X0 = ZERO,
		Y0 = ZERO,
		Z0 = ZERO,
	}
	for i = 0, 7 do
		local sx = if i % 2 == 0 then -1 else 1
		local sy = if i // 2 % 2 == 0 then -1 else 1
		local sz = if i // 4 == 0 then -1 else 1
		table.insert(b.corners, vector.create(sx * h.x, sy * h.y, sz * h.z))
	end
	axes(b)
	return b
end

---------------------------------------------------------------- joints

-- v after the shortest turn that brings a to b
local function swung(a: vector, b: vector, v: vector): vector
	local both = a + b
	return v - both * (dot(both, v) / math.max(1 + dot(a, b), 0.05)) + b * (2 * dot(a, v))
end

local function twisted(j: Joint): (number, vector)
	local along = world(j.b, j.way)
	local ref = swung(world(j.a, j.cones[1].axis), along, world(j.a, j.side))
	return math.atan2(dot(cross(ref, j.b.X), along), dot(ref, j.b.X)), along
end

local function bend(a: Block, b: Block, axis: vector, angle: number)
	local onA, onB = spun(a, axis), spun(b, axis)
	local by = math.clamp(angle, -BACK, BACK) / (dot(axis, onA) + dot(axis, onB))
	turn(b, onB * by)
	turn(a, onA * -by)
end

local function hold(j: Joint, slid: number)
	local a, b = j.a, j.b
	for _, cone in j.cones do
		local along, middle = world(b, j.way), world(a, cone.axis)
		local axis = cross(along, middle)
		local size = len(axis)
		local over = math.atan2(size, dot(along, middle)) - cone.most
		if over > 0 and size > 1e-4 then
			bend(a, b, axis / size, over)
		end
	end
	local angle, along = twisted(j)
	if math.abs(angle) > j.twist then
		bend(a, b, along, (if angle > 0 then j.twist else -j.twist) - angle)
	end
	local ra, rb = world(a, j.onA), world(b, j.from + (j.onB - j.from) * slid)
	local gap = b.p + rb - a.p - ra
	local far = len(gap)
	if far > 1e-5 then
		local n = gap / far
		local by = n * (far / (ease(a, ra, n) + ease(b, rb, n)))
		shove(a, ra, by)
		shove(b, rb, -by)
	end
end

local HALF: { [string]: vector } = {
	Torso = vector.create(1, 1, 0.5),
	Head = vector.create(0.6, 0.6, 0.6),
	RA = vector.create(0.5, 1, 0.5),
	LA = vector.create(0.5, 1, 0.5),
	RL = vector.create(0.5, 1, 0.5),
	LL = vector.create(0.5, 1, 0.5),
}
local MASS: { [string]: number } = { Torso = 4, Head = 1.4, RA = 1.3, LA = 1.3, RL = 1.8, LL = 1.8 }

local function link(rag: Rag, name: string, onA: vector, onB: vector, way: vector, cones: { Cone }, twist: number)
	local a, b = rag.named.Torso, rag.named[name]
	for _, cone in cones do
		cone.axis = vector.normalize(cone.axis)
	end
	local apart = a.p + world(a, onA) - b.p
	local j: Joint = {
		a = a,
		b = b,
		onA = onA,
		onB = onB,
		from = vector.create(dot(apart, b.X), dot(apart, b.Y), dot(apart, b.Z)),
		way = way,
		cones = cones,
		side = swung(way, cones[1].axis, vector.create(1, 0, 0)),
		twist = twist,
	}
	-- a square limb looks the same after a quarter turn, and poses make use of that
	local quarters = math.round((twisted(j)) / (math.pi / 2)) * math.pi / 2
	j.side = j.side * math.cos(quarters) + cross(cones[1].axis, j.side) * math.sin(quarters)
	table.insert(rag.joints, j)
end

-- parts has the six blocks by the names of a Pose of client/Body6 and anything loose besides. open: a point that is
-- surely not inside a wall, the middle of the root
function Ragdoll.new(parts: { Spec }, open: vector): Rag
	local rag: Rag = {
		blocks = {},
		named = {},
		joints = {},
		age = 0,
		touched = 0,
		quiet = 0,
		done = false,
		water = nil,
		leash = nil,
		ground = nil,
	}
	for _, spec in parts do
		local one = block(spec, open)
		table.insert(rag.blocks, one)
		rag.named[spec.name] = one
	end
	local down, V = -UP, vector.create
	link(rag, "Head", UP, V(0, -0.5, 0), UP, { { axis = V(0, 1, -0.15), most = 0.75 } }, 0.9)
	for name, s in { R = 1, L = -1 } do
		-- an arm goes nearly everywhere but not through the chest, a leg not through the other one
		link(rag, name .. "A", V(1.5 * s, 0.5, 0), V(0, 0.5, 0), down, {
			{ axis = V(s, -0.25, -0.25), most = 1.62 },
		}, 0.8)
		link(rag, name .. "L", V(0.5 * s, -1, 0), V(0, 1, 0), down, {
			{ axis = V(0.1 * s, -1, -0.35), most = 1.15 },
			{ axis = V(s, 0, 0), most = 1.62 },
		}, 0.35)
	end
	return rag
end

function Ragdoll.six(name: string, at: Frame, v: vector?, w: vector?): Spec
	return { name = name, half = HALF[name], mass = MASS[name], at = at, v = v, w = w }
end

-- a blow: what is high up gets more of it, so he goes over
local SHARE: { [string]: number } = { Torso = 1, Head = 1.15, RA = 0.95, LA = 0.95, RL = 0.55, LL = 0.55 }
function Ragdoll.push(rag: Rag, by: vector)
	for _, b in rag.blocks do
		b.v += by * (SHARE[b.name] or 0.8)
	end
end

---------------------------------------------------------------- the world

local function add(b: Block, at: vector, point: vector, normal: vector)
	table.insert(b.contacts, { at = at, point = point, normal = normal, hit = false })
end

-- one ray after the middle, so nothing goes through a wall, one straight down, and one to every corner that is low or
-- goes ahead. A block that has hardly moved keeps what it knows
local function feel(b: Block, cast: Cast)
	local asked = b.asked
	if asked and len(b.p - asked) < 0.01 and dot(b.X, b.askedX) > 0.9999 and dot(b.Y, b.askedY) > 0.9999 then
		return
	end
	b.asked, b.askedX, b.askedY = b.p, b.X, b.Y
	table.clear(b.contacts)
	local thin = math.min(b.half.x, b.half.y, b.half.z)
	local ahead = b.v * Ragdoll.STEP
	local to = b.p + ahead - b.safe
	local far = len(to)
	if far > 1e-3 then
		local n = to / far
		local point, normal = cast(b.safe, to + n * thin)
		if point and normal then
			-- a ball in its middle, so the middle itself never gets there
			add(b, ZERO, point + normal * thin, normal)
			if dot(b.p - point, normal) <= 0.02 then
				return
			end
		end
	end
	b.safe = b.p
	local down = 1e3
	for _, name in { "x", "y", "z" } do
		local axis = if name == "x" then b.X elseif name == "y" then b.Y else b.Z
		local half = if name == "x" then b.half.x elseif name == "y" then b.half.y else b.half.z
		down = math.min(down, half / math.max(math.abs(axis.y), 1e-4))
	end
	local slack = 0.15 + len(ahead)
	local function ray(at: vector, reach: vector): vector?
		local long = len(reach)
		local point, normal = cast(b.p, reach * (1 + slack / long))
		if point and normal and dot(normal, reach) < 0 then
			add(b, at, point, normal)
			return normal
		end
		return nil
	end
	-- on a slope the upper corners are at the ground too
	local up = ray(vector.create(-b.X.y, -b.Y.y, -b.Z.y) * down, UP * -down) or UP
	local speed = len(b.v)
	for _, corner in b.corners do
		local reach = world(b, corner)
		if reach.y < 0.15 or dot(reach, up) < 0.15 or (speed > 3 and dot(reach, b.v) > 0.3 * speed) then
			ray(corner, reach)
		end
	end
end

local function press(b: Block, c: Contact, grip: number)
	local r = world(b, c.at)
	local deep = dot(c.point - b.p - r, c.normal)
	if deep <= 0 then
		return
	end
	c.hit = true
	local n = c.normal
	-- out of the floor quickly, but a body that began in a wall is not shot out of it
	local by = math.min(deep, 0.12 + len(b.v) * H) / ease(b, r, n)
	shove(b, r, n * by)
	-- the ground holds the point where it was, as far as the pressure goes
	r = world(b, c.at)
	local was = b.p0 + b.X0 * c.at.x + b.Y0 * c.at.y + b.Z0 * c.at.z
	local slip = b.p + r - was
	slip -= n * dot(slip, n)
	local far = len(slip)
	if far > 1e-6 then
		local way = slip / far
		shove(b, r, way * -math.min(far / ease(b, r, way), grip * by))
	end
end

-- he does not go over a deep edge and not too far from where he died
local function tether(rag: Rag, cast: Cast)
	local leash, torso = rag.leash, rag.named.Torso
	if not leash then
		return
	end
	local off = flat(torso.p - leash.at)
	local far = len(off)
	if far > leash.far then
		local out = off / far
		for _, b in rag.blocks do
			add(b, ZERO, leash.at + out * leash.far, -out)
		end
	end
	local water = rag.water
	if water and torso.p.y < water + 3 then
		return
	end
	local ahead = torso.p + flat(torso.v) * Ragdoll.STEP
	local low = leash.at.y - leash.far
	local point = cast(ahead, vector.create(0, math.min(low - ahead.y, -1), 0))
	if point then
		rag.ground = torso.p
	elseif rag.ground then
		local back = flat(rag.ground - ahead)
		local size = len(back)
		if size > 1e-3 then
			add(torso, ZERO, rag.ground, back / size)
			torso.asked = nil
		end
	end
end

---------------------------------------------------------------- the step

local function small(rag: Rag, slid: number, grip: number, drag: number)
	for _, b in rag.blocks do
		b.v -= UP * (GRAVITY * H)
		local water = rag.water
		if water and b.p.y < water + 0.3 then
			local under = math.clamp(water + 0.3 - b.p.y, 0, 1)
			b.v = (b.v + UP * (GRAVITY * 1.3 * H * under)) * (1 - 5 * H * under)
			b.w *= 1 - 4 * H * under
		end
		b.v *= drag
		b.w *= drag
		b.p0, b.X0, b.Y0, b.Z0 = b.p, b.X, b.Y, b.Z
		b.p += b.v * H
		turn(b, b.w * H)
		for _, c in b.contacts do
			c.hit = false
		end
	end
	for _, j in rag.joints do
		hold(j, slid)
	end
	for _, b in rag.blocks do
		for _, c in b.contacts do
			press(b, c, grip)
		end
		b.v = (b.p - b.p0) / H
		b.w = (cross(b.X0, b.X) + cross(b.Y0, b.Y) + cross(b.Z0, b.Z)) / (2 * H)
	end
	for _, b in rag.blocks do
		for _, c in b.contacts do
			if c.hit then
				-- being put back on the floor is no jump
				local r = world(b, c.at)
				local n = c.normal
				local up = dot(b.v + cross(b.w, r), n)
				if up > 0 then
					local by = -up / ease(b, r, n)
					b.v += n * (by * b.light)
					b.w += spun(b, cross(r, n * by))
				end
			end
		end
	end
	for _, j in rag.joints do
		-- joints are tough, not oiled
		local a, b = j.a, j.b
		local gap = (b.w - a.w) * (6 * H)
		b.w -= gap * 0.75
		a.w += gap * 0.25
	end
	for _, b in rag.blocks do
		local speed, whirl = len(b.v), len(b.w)
		if speed > FASTEST then
			b.v *= FASTEST / speed
		end
		if whirl > WILDEST then
			b.w *= WILDEST / whirl
		end
	end
end

-- one step of STEP seconds
function Ragdoll.step(rag: Rag, cast: Cast)
	if rag.done then
		return
	end
	for _, b in rag.blocks do
		remember(b)
		feel(b, cast)
	end
	tether(rag, cast)
	local tired = math.max(rag.touched - TIRED, 0)
	local slid = math.min(rag.age / SLIDES, 1)
	local drag = math.exp(-(0.3 + tired * 7) * H)
	for _ = 1, PARTS do
		small(rag, slid, GRIP + tired * 1.2, drag)
	end
	rag.age += Ragdoll.STEP
	local touches, calm = false, true
	for _, b in rag.blocks do
		if b.p ~= b.p then
			-- never seen, but a body at nowhere would take the whole character along
			local f = b.before
			b.p, b.qx, b.qy, b.qz, b.qw = f.p, f.x, f.y, f.z, f.w
			axes(b)
			rag.done = true
		end
		for _, c in b.contacts do
			touches = touches or c.hit
		end
		touches = touches or (rag.water ~= nil and b.p.y < rag.water)
		calm = calm and len(b.v) < 0.5 and len(b.w) < 0.7
	end
	rag.touched += if touches then Ragdoll.STEP else 0
	rag.quiet = if calm and touches then rag.quiet + Ragdoll.STEP else 0
	if rag.quiet > 0.25 or rag.touched > OVER or rag.age > NEVER then
		rag.done = true
	end
	if rag.done then
		for _, b in rag.blocks do
			remember(b)
			b.v, b.w = ZERO, ZERO
		end
	end
end

-- where a block is, x of the way from the step before to the last one
function Ragdoll.at(b: Block, x: number): Frame
	local f = b.before
	local s = if f.x * b.qx + f.y * b.qy + f.z * b.qz + f.w * b.qw < 0 then -x else x
	local k = 1 - x
	local qx, qy, qz, qw = f.x * k + b.qx * s, f.y * k + b.qy * s, f.z * k + b.qz * s, f.w * k + b.qw * s
	local size = math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw)
	return { p = f.p * k + b.p * x, x = qx / size, y = qy / size, z = qz / size, w = qw / size }
end

-- the corners of a block in the world
function Ragdoll.corners(b: Block): { vector }
	local out = {}
	for _, corner in b.corners do
		table.insert(out, b.p + world(b, corner))
	end
	return out
end

return Ragdoll
