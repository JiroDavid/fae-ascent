--!strict
-- how far the eye must stand from a thing so nothing of it is cut off, also while it goes round. Plain numbers, so the
-- tests can hold every weapon against it
export type Vec = { number }

local PictureFit = {}

-- a thin rim stays free, a line drawn right on the edge of a frame looks cut off
PictureFit.RIM = 1.06
-- how many places on the way round are looked at
PictureFit.STEPS = 24

local function dot(a: Vec, b: Vec): number
	return a[1] * b[1] + a[2] * b[2] + a[3] * b[3]
end

local function cross(a: Vec, b: Vec): Vec
	return { a[2] * b[3] - a[3] * b[2], a[3] * b[1] - a[1] * b[3], a[1] * b[2] - a[2] * b[1] }
end

local function unit(a: Vec): Vec
	local long = math.sqrt(dot(a, a))
	return { a[1] / long, a[2] / long, a[3] / long }
end

-- p turned round a line through the origin
function PictureFit.spin(p: Vec, axis: Vec, angle: number): Vec
	local c, s = math.cos(angle), math.sin(angle)
	local side, along = cross(axis, p), dot(axis, p) * (1 - c)
	return {
		p[1] * c + side[1] * s + axis[1] * along,
		p[2] * c + side[2] * s + axis[2] * along,
		p[3] * c + side[3] * s + axis[3] * along,
	}
end

-- where a point stands in the picture: right, up, and towards the eye
function PictureFit.seen(p: Vec, from: Vec, up: Vec): (number, number, number)
	local back = unit(from)
	local right = unit(cross(up, back))
	return dot(p, right), dot(p, cross(back, right)), dot(p, back)
end

-- points: the corners, counted from the middle the eye looks at. field: degrees from below to above. aspect: width by
-- height of the frame. axis: the unit line it goes round, nil for a picture that stands still
function PictureFit.distance(points: { Vec }, from: Vec, up: Vec, field: number, aspect: number, axis: Vec?): number
	local slope = math.tan(math.rad(field / 2))
	local far = 0
	for step = 0, if axis then PictureFit.STEPS - 1 else 0 do
		for _, p in points do
			local at = if axis then PictureFit.spin(p, axis, step / PictureFit.STEPS * 2 * math.pi) else p
			local x, y, z = PictureFit.seen(at, from, up)
			far = math.max(far, z + math.max(math.abs(y), math.abs(x) / aspect) * PictureFit.RIM / slope)
		end
	end
	return far
end

return PictureFit
