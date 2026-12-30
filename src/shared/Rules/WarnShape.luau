--!strict
-- the outline of an attack on the ground, so that what is drawn is what hurts (Rules/Enemy.inShape). Points are { x, z }
-- in the space of the body: x to the right, -z ahead. The colours stand here too, so the tests can hold them against
-- the ground they lie on
local Mobs = require("../Data/Mobs")

export type Point = { number }
export type Loop = { Point }
-- what lies inside of the lines. Angles in radians to the left
export type Face =
	{ kind: "disc", x: number, z: number, radius: number }
	| { kind: "slice", x: number, z: number, radius: number, middle: number, half: number }
	| { kind: "slab", angle: number, length: number, half: number }
	| { kind: "band", x: number, z: number, inner: number, outer: number }
-- one part of a face: its size, and where it lies as the twelve numbers of a CFrame
export type Piece = { class: string, round: boolean, size: { number }, at: { number } }

local WarnShape = {}

-- vermilion and wine out of the city's own reds, not a pure red. Gold always means: strike it now
WarnShape.RIM = { 238, 84, 62 }
WarnShape.FILL = { 190, 52, 50 }
WarnShape.FACE = { 140, 47, 58 }
WarnShape.GOLD = { 255, 206, 96 }
-- studs of the bright line and of the soft band inside it
WarnShape.LINE, WarnShape.SOFT = 0.2, 0.9

local function steps(radius: number, share: number): number
	return math.clamp(math.ceil(radius * 2 * math.pi * share / 2.2), 6, 44)
end

-- a loop round a point, a whole turn
function WarnShape.round(x: number, z: number, radius: number): Loop
	local out: Loop, count = {}, math.max(steps(radius, 1), 14)
	for i = 1, count do
		local a = i / count * 2 * math.pi
		out[i] = { x + math.sin(a) * radius, z - math.cos(a) * radius }
	end
	return out
end

-- a lane of this width straight ahead, turned by an angle in degrees (to the left when more than zero)
local function lane(length: number, half: number, angle: number, back: number?): Loop
	local a = math.rad(angle)
	local fx, fz, rx, rz = -math.sin(a), -math.cos(a), math.cos(a), -math.sin(a)
	local bx, bz = -fx * (back or 0), -fz * (back or 0)
	return {
		{ bx - rx * half, bz - rz * half },
		{ fx * length - rx * half, fz * length - rz * half },
		{ fx * length + rx * half, fz * length + rz * half },
		{ bx + rx * half, bz + rz * half },
	}
end

-- every closed line of an attack. travel: how far the body goes before it strikes, blow: which of its hits.
-- Nothing for a shot
-- the shape of one blow, where a row gives each its own
local function shapeOf(attack: Mobs.Attack, blow: number?): any
	local strikes = (attack :: any).strikes
	local one = strikes and strikes[blow or 1]
	return one and one.shape or attack.shape
end

function WarnShape.loops(attack: Mobs.Attack, travel: number, blow: number?): { Loop }
	local shape = shapeOf(attack, blow)
	if attack.sweep then
		-- the way of a charge, round at its end
		local wide = attack.sweep.radius
		local out: Loop = { { -wide, 0 } }
		for i = 0, 8 do
			local a = i / 8 * math.pi
			table.insert(out, { -math.cos(a) * wide, -travel - math.sin(a) * wide })
		end
		table.insert(out, { wide, 0 })
		return { out }
	elseif attack.style == "ranged" or attack.zones then
		return {}
	elseif shape.kind == "circle" then
		return { WarnShape.round(shape.right or 0, -travel - shape.ahead, shape.radius) }
	elseif shape.kind == "ring" then
		return { WarnShape.round(0, -travel, shape.radius), WarnShape.round(0, -travel, shape.inner) }
	elseif shape.kind == "strip" then
		local out = {}
		for _, angle in shape.angles or { 0 } do
			local turn = angle + (shape.turn or 0) * ((blow or 1) - 1)
			table.insert(out, lane(shape.length, shape.half, turn, shape.back))
		end
		return out
	end
	local half = math.rad((shape :: any).half)
	local count = steps(shape.radius, half / math.pi)
	local out: Loop = { { 0, -travel } }
	for i = 0, count do
		local a = -half + i / count * 2 * half
		table.insert(out, { math.sin(a) * shape.radius, -travel - math.cos(a) * shape.radius })
	end
	return { out }
end

-- the inside of the same attack
function WarnShape.faces(attack: Mobs.Attack, travel: number, blow: number?): { Face }
	local shape = shapeOf(attack, blow)
	if attack.sweep then
		return { { kind = "slab", angle = 0, length = travel + attack.sweep.radius * 0.9, half = attack.sweep.radius } }
	elseif attack.style == "ranged" or attack.zones then
		return {}
	elseif shape.kind == "circle" then
		return { { kind = "disc", x = shape.right or 0, z = -travel - shape.ahead, radius = shape.radius } }
	elseif shape.kind == "ring" then
		return { { kind = "band", x = 0, z = -travel, inner = shape.inner, outer = shape.radius } }
	end
	local out: { Face } = {}
	if shape.kind == "strip" then
		for _, angle in shape.angles or { 0 } do
			local turn = math.rad(angle + (shape.turn or 0) * ((blow or 1) - 1))
			table.insert(out, { kind = "slab", angle = turn, length = shape.length, half = shape.half })
		end
		return out
	end
	local cone = shape :: any
	local count = math.ceil(cone.half * 2 / 24)
	local step = math.rad(cone.half * 2 / count)
	for i = 1, count do
		local middle = (i - (count + 1) / 2) * step
		table.insert(
			out,
			{ kind = "slice", x = 0, z = -travel, radius = cone.radius, middle = middle, half = step / 2 }
		)
	end
	return out
end

-- a face after this share of the time: it grows from the enemy, or from the middle, to the line
function WarnShape.grown(face: Face, share: number): Face
	local out = table.clone(face) :: any
	if face.kind == "slab" then
		out.length = face.length * share
	elseif face.kind == "band" then
		out.outer = face.inner + (face.outer - face.inner) * share
	else
		out.radius = (face :: any).radius * share
	end
	return out
end

-- 24 pieces make a band round enough
local BAND, THICK, LEAST = 24, 0.04, 0.05

-- the parts a face is made of, always as many for the same kind
function WarnShape.pieces(face: Face): { Piece }
	if face.kind == "disc" then
		local wide = math.max(face.radius * 2, LEAST)
		-- a cylinder lies along its x
		return {
			{
				class = "Part",
				round = true,
				size = { THICK, wide, wide },
				at = { face.x, 0, face.z, 0, 1, 0, -1, 0, 0, 0, 0, 1 },
			},
		}
	elseif face.kind == "slab" then
		local a, long = face.angle, math.max(face.length, LEAST)
		local c, s = math.cos(a), math.sin(a)
		return {
			{
				class = "Part",
				round = false,
				size = { face.half * 2, THICK, long },
				at = { -s * long / 2, 0, -c * long / 2, c, 0, s, 0, 1, 0, -s, 0, c },
			},
		}
	end
	local out: { Piece } = {}
	if face.kind == "band" then
		local deep = math.max(face.outer - face.inner, LEAST)
		local far = face.inner + deep / 2
		for i = 1, BAND do
			local a = i / BAND * 2 * math.pi
			local c, s = math.cos(a), math.sin(a)
			table.insert(out, {
				class = "Part",
				round = false,
				-- as wide as the middle of the band, so the pieces hardly lie over each other
				size = { 2 * far * math.tan(math.pi / BAND), THICK, deep },
				at = { face.x - s * far, 0, face.z - c * far, c, 0, s, 0, 1, 0, -s, 0, c },
			})
		end
		return out
	end
	local slice = face :: any
	local deep = math.max(slice.radius * math.cos(slice.half), LEAST)
	local wide = math.max(slice.radius * math.sin(slice.half), LEAST)
	local c, s = math.cos(slice.middle), math.sin(slice.middle)
	-- two wedges back to back. A wedge is thick along x and slopes from its low front to its tall back
	for _, side in { -1, 1 } do
		local x, z = side * wide / 2, -deep / 2
		table.insert(out, {
			class = "WedgePart",
			round = false,
			size = { THICK, wide, deep },
			at = {
				slice.x + c * x + s * z,
				0,
				slice.z - s * x + c * z,
				-- columns: up or down, away from the middle, towards the tip
				0,
				side * c,
				-s,
				side,
				0,
				0,
				0,
				-side * s,
				-c,
			},
		})
	end
	return out
end

-- 1 when the inside of the hurting area is to the right of the way a line runs, -1 when it is to the left
function WarnShape.inward(loops: { Loop }, index: number): number
	local loop, turn = loops[index], 0
	for i, a in loop do
		local b = loop[i % #loop + 1]
		turn += a[1] * b[2] - b[1] * a[2]
	end
	local side = if turn > 0 then 1 else -1
	-- the second circle of a ring is the edge of the safe middle, what hurts lies outside of it
	local hole = #loops == 2 and #loops[1] >= 14 and #loops[2] >= 14 and index == 2
	return if hole then -side else side
end

-- how much of the time to the next blow has gone, 0 to 1. After the first blow it starts again for the second
function WarnShape.filled(attack: Mobs.Attack, t: number): number
	local from = 0
	local ends = if #attack.hits > 0 then attack.hits else { attack.sweep and attack.sweep.from or attack.release }
	for _, hit in ends do
		if t < hit then
			return math.clamp((t - from) / (hit - from), 0, 1)
		end
		from = hit
	end
	return 1
end

return WarnShape
