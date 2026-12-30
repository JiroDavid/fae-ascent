--!strict
-- the outline of an attack on the ground, so that what is drawn is what hurts (Rules/Enemy.inShape). Points are { x, z }
-- in the space of the body: x to the right, -z ahead. The colours stand here too, so the tests can hold them against
-- the ground they lie on. The space is that of the place the blow lands (Enemy.landing), so nothing here knows how
-- far the body goes before
local Mobs = require("../Data/Mobs")
local Enemy = require("./Enemy")

export type Point = { number }
export type Loop = { Point }
-- what lies inside of the lines. Angles in radians to the left
export type Face =
	{ kind: "disc", x: number, z: number, radius: number }
	| { kind: "slice", x: number, z: number, radius: number, middle: number, half: number }
	| { kind: "slab", angle: number, from: number, length: number, half: number }
	| { kind: "band", x: number, z: number, inner: number, outer: number }
-- what a warning asks for, told by its form and not by its colour. roll: a filled area. jump: no area, a low band that
-- runs out to the edge. out: a filled area with a double edge. parry: a thin line, the light on the weapon says the rest
export type Form = "roll" | "jump" | "out" | "parry"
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
-- studs between the two edges of an area to leave, less where it is narrow
WarnShape.DOUBLE = 0.9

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

-- how a blow can be answered at best. The letters are those of Rules/BossFight, the rows of Data/Mobs say it with guard
function WarnShape.form(attack: Mobs.Attack, index: number): Form
	local blow = Enemy.blows(attack)[index]
	if attack.sweep then
		return "roll"
	elseif blow.shape.kind == "ring" then
		-- the line alone does not say which side of it is safe
		return "out"
	end
	local answers = blow.answers
	if not answers then
		answers = if attack.jump
			then "DJ"
			elseif attack.style == "cast" then "DW"
			elseif attack.guard == "ignore" then "D"
			else "PBD"
	end
	local letters = answers :: string
	return if string.find(letters, "P")
		then "parry"
		elseif string.find(letters, "W") then "out"
		elseif string.find(letters, "J") then "jump"
		else "roll"
end

function WarnShape.double(attack: Mobs.Attack, index: number): number
	local shape: any = Enemy.blows(attack)[index].shape
	local half = if shape.kind == "strip"
		then shape.half
		elseif shape.kind == "ring" then (shape.radius - shape.inner) / 2
		else shape.radius
	return math.min(WarnShape.DOUBLE, half / 2)
end

-- every closed line of a blow. long: how far a body that runs into people goes. less: this much further in on all
-- sides. Nothing for a shot
function WarnShape.loops(attack: Mobs.Attack, index: number, long: number, less: number?): { Loop }
	local shape: any = Enemy.blows(attack)[index].shape
	local in_ = less or 0
	if attack.sweep then
		local wide = attack.sweep.radius - in_
		local out: Loop = {}
		for i = 0, 8 do
			local a = i / 8 * math.pi
			table.insert(out, { -math.cos(a) * wide, -long - math.sin(a) * wide })
		end
		for i = 0, 8 do
			local a = i / 8 * math.pi
			table.insert(out, { math.cos(a) * wide, math.sin(a) * wide })
		end
		return { out }
	elseif attack.style == "ranged" or attack.zones then
		return {}
	elseif shape.kind == "circle" then
		return { WarnShape.round(shape.right or 0, -shape.ahead, shape.radius - in_) }
	elseif shape.kind == "ring" then
		return { WarnShape.round(0, 0, shape.radius - in_), WarnShape.round(0, 0, shape.inner + in_) }
	elseif shape.kind == "strip" then
		local out = {}
		for _, angle in shape.angles or { 0 } do
			local turn = angle + math.deg(Enemy.turnOf(shape, index))
			table.insert(out, lane(shape.length - in_, shape.half - in_, turn, (shape.back or 0) - in_))
		end
		return out
	end
	-- the sides of a cone go in by moving its tip
	local half = math.rad(shape.half)
	local tip = if in_ > 0 then in_ / math.max(math.sin(half), 0.5) else 0
	local radius = shape.radius - in_ - tip * math.max(math.cos(half), 0)
	local count = steps(shape.radius, half / math.pi)
	local out: Loop = { { 0, -tip } }
	for i = 0, count do
		local a = -half + i / count * 2 * half
		table.insert(out, { math.sin(a) * radius, -tip - math.cos(a) * radius })
	end
	return { out }
end

-- the inside of the same blow
function WarnShape.faces(attack: Mobs.Attack, index: number, long: number): { Face }
	local shape: any = Enemy.blows(attack)[index].shape
	if attack.sweep then
		local wide = attack.sweep.radius
		return { { kind = "slab", angle = 0, from = -wide * 0.6, length = long + wide * 0.8, half = wide } }
	elseif attack.style == "ranged" or attack.zones then
		return {}
	elseif shape.kind == "circle" then
		return { { kind = "disc", x = shape.right or 0, z = -shape.ahead, radius = shape.radius } }
	elseif shape.kind == "ring" then
		return { { kind = "band", x = 0, z = 0, inner = shape.inner, outer = shape.radius } }
	end
	local out: { Face } = {}
	if shape.kind == "strip" then
		for _, angle in shape.angles or { 0 } do
			local turn = math.rad(angle) + Enemy.turnOf(shape, index)
			local from = -(shape.back or 0)
			table.insert(out, { kind = "slab", angle = turn, from = from, length = shape.length, half = shape.half })
		end
		return out
	end
	local count = math.ceil(shape.half * 2 / 24)
	local step = math.rad(shape.half * 2 / count)
	for i = 1, count do
		local middle = (i - (count + 1) / 2) * step
		table.insert(out, { kind = "slice", x = 0, z = 0, radius = shape.radius, middle = middle, half = step / 2 })
	end
	return out
end

-- the front of a blow to jump over, on its way from the enemy to the edge: open lines, always with as many points
function WarnShape.front(attack: Mobs.Attack, index: number, share: number): { Loop }
	local shape: any = Enemy.blows(attack)[index].shape
	if shape.kind == "strip" then
		local out = {}
		for _, angle in shape.angles or { 0 } do
			local from = -(shape.back or 0)
			local far = from + (shape.length - from) * share
			local a = math.rad(angle) + Enemy.turnOf(shape, index)
			local s, c = math.sin(a), math.cos(a)
			table.insert(out, {
				{ -s * far - c * shape.half, -c * far + s * shape.half },
				{ -s * far + c * shape.half, -c * far - s * shape.half },
			})
		end
		return out
	end
	local far = math.max(shape.radius * share, 0.3)
	local cone = shape.kind == "cone"
	local half = if cone then math.rad(shape.half) else math.pi
	local count = steps(shape.radius, half / math.pi)
	local x, z = if cone then 0 else shape.right or 0, if cone then 0 else -shape.ahead
	local out: Loop = {}
	for i = 0, count do
		local a = -half + i / count * 2 * half
		table.insert(out, { x + math.sin(a) * far, z - math.cos(a) * far })
	end
	return { out }
end

-- a face after this share of the time: it grows from the enemy, or from the middle, to the line
function WarnShape.grown(face: Face, share: number): Face
	local out = table.clone(face) :: any
	if face.kind == "slab" then
		out.length = face.from + (face.length - face.from) * share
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
		local a, long = face.angle, math.max(face.length - face.from, LEAST)
		local c, s, far = math.cos(a), math.sin(a), face.from + long / 2
		return {
			{
				class = "Part",
				round = false,
				size = { face.half * 2, THICK, long },
				at = { -s * far, 0, -c * far, c, 0, s, 0, 1, 0, -s, 0, c },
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

-- how much of the time to the next blow has gone, 0 to 1. After the first blow it starts again for the second, from
-- when the place of that one is settled
function WarnShape.filled(attack: Mobs.Attack, t: number): number
	local from = 0
	for _, blow in Enemy.blows(attack) do
		if t < blow.at then
			from = math.max(from, blow.settled)
			return math.clamp((t - from) / (blow.at - from), 0, 1)
		elseif t <= blow.til then
			return 1
		end
		from = blow.til
	end
	return 1
end

return WarnShape
