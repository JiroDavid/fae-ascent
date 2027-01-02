--!nonstrict
--[[
	Impact: hits for blunt and very heavy weapons. Nothing here looks like a cut.

	Impact.play("swing", CFrame.lookAt(hitPosition, hitPosition + attackDir), { color = c })
		air pressure: a ring that bursts out around the strike, plus thick broken shards
	Impact.play("slam", CFrame.lookAt(groundPoint, groundPoint + attackDir), { color = c })
		ground: shockwave rings, jagged cracks that stay a moment, debris lines going up
	Impact.play("fissure", CFrame.lookAt(groundPoint, groundPoint + attackDir), { color = c })
		ground: one long crack running away from you (greatsword chop)

	Pair it with HitFeel.slam (rocks, dust), HitFeel.shake and 7 to 9 frames of hitstop.
	groundPoint must sit on the floor. Client only.
]]

local Impact = {}

local function out(x, p)
	return 1 - (1 - math.clamp(x, 0, 1)) ^ (p or 3)
end

-- Everything is a polyline: { points, width, kind, delay, life, grow, spread }
-- flat = lies on the ground. kind: "glow", "core" or "crack".
function Impact.layout(name, scale, rng)
	local lines = {}
	local function r(a, b)
		return a + (b - a) * rng:NextNumber()
	end
	local function ring(radius, width, delay, life, flat, kind)
		local pts = {}
		for i = 0, 24 do
			local a = i / 24 * math.pi * 2
			local wob = if i % 24 == 0 then 1 else r(0.95, 1.05)
			pts[i + 1] = if flat
				then Vector3.new(math.cos(a), 0, math.sin(a)) * radius * wob * scale
				else Vector3.new(math.cos(a), math.sin(a), 0) * radius * wob * scale
		end
		table.insert(lines, { points = pts, width = width * scale, delay = delay, life = life, ring = true, flat = flat, kind = kind })
	end
	local function crack(angle, length, width, delay)
		local pts, p, a = { Vector3.new() }, Vector3.new(), angle
		local n = math.max(3, math.floor(length / 0.9))
		for i = 1, n do
			a = angle + r(-0.55, 0.55)
			p += Vector3.new(math.sin(a), 0, -math.cos(a)) * (length / n) * scale
			pts[i + 1] = p
			if i > 1 and i < n and rng:NextNumber() < 0.4 then
				local b = a + (if rng:NextNumber() < 0.5 then -1 else 1) * r(0.5, 0.9)
				local q = p + Vector3.new(math.sin(b), 0, -math.cos(b)) * length * 0.2 * scale
				table.insert(lines, { points = { p, q }, width = width * 0.5 * scale, delay = delay + 0.05, life = 1, flat = true, kind = "crack", taper = true })
			end
		end
		table.insert(lines, { points = pts, width = width * scale, delay = delay, life = 1.1, flat = true, kind = "crack", taper = true })
		table.insert(lines, { points = pts, width = width * 0.5 * scale, delay = delay, life = 0.28, flat = true, kind = "glow", taper = true })
	end
	local function shard(dir, from, to, width, delay)
		table.insert(lines, { points = { dir * from * scale, dir * to * scale }, width = width * scale,
			delay = delay, life = r(0.16, 0.24), shard = true, kind = if rng:NextNumber() < 0.5 then "core" else "glow" })
	end

	if name == "swing" then
		ring(4.2, 0.75, 0, 0.26, false, "core")
		ring(2.6, 0.5, 0.04, 0.22, false, "glow")
		for i = 1, 11 do
			local a = i / 11 * math.pi * 2 + r(-0.2, 0.2)
			shard(Vector3.new(math.cos(a), math.sin(a), r(-0.3, 0.3)).Unit, r(1, 1.6), r(3.2, 5.4), r(0.35, 0.7), r(0, 0.03))
		end
	elseif name == "slam" then
		ring(8.5, 1.1, 0, 0.42, true, "core")
		ring(5.5, 0.8, 0.07, 0.4, true, "glow")
		for i = 1, 8 do
			crack(i / 8 * math.pi * 2 + r(-0.25, 0.25), r(3.6, 6.4), r(0.35, 0.55), r(0, 0.03))
		end
		for i = 1, 10 do
			local a = i / 10 * math.pi * 2 + r(-0.3, 0.3)
			shard(Vector3.new(math.cos(a) * 0.55, 1, math.sin(a) * 0.55).Unit, r(0.6, 1.5), r(3, 5.5), r(0.3, 0.6), r(0, 0.04))
		end
	elseif name == "fissure" then
		ring(4.5, 0.7, 0, 0.32, true, "glow")
		crack(0, 11, 0.8, 0)
		crack(r(0.5, 0.8), 4, 0.4, 0.05)
		crack(-r(0.5, 0.8), 4, 0.4, 0.05)
		for i = 1, 7 do
			shard(Vector3.new(r(-0.5, 0.5), 1, -r(0.1, 0.9)).Unit, r(0.5, 1.2), r(2.5, 4.6), r(0.3, 0.5), i * 0.012)
		end
	else
		error("Impact: no kind called " .. tostring(name))
	end
	return lines
end

-- One line at a given age: points, width at each point, and opacity.
function Impact.shape(line, age)
	local u = math.clamp(age / line.life, 0, 1)
	local pts, widths = {}, {}
	local n = #line.points
	local alpha = 1 - u ^ 2
	if line.ring then
		local grow = 0.15 + 0.85 * out(u, 4)
		for i, p in line.points do
			pts[i], widths[i] = p * grow, line.width * (1 - u) ^ 1.4
		end
	elseif line.shard then
		local a, b = line.points[1], line.points[2]
		local head, tail = out(u, 4), out(u * 0.9, 2) * 0.85
		pts[1], pts[2], pts[3] = a:Lerp(b, tail), a:Lerp(b, (tail + head) / 2), a:Lerp(b, head)
		widths[1], widths[2], widths[3] = 0, line.width * (1 - u), 0
	else
		-- cracks shoot out, stay put, then fade
		local reach = out(age / 0.1, 2) * (n - 1)
		for i, p in line.points do
			if i - 1 <= reach then
				pts[i] = p
			else
				pts[i] = line.points[i - 1]:Lerp(p, math.clamp(reach - (i - 2), 0, 1))
				widths[i] = 0
				break
			end
		end
		for i in pts do
			widths[i] = widths[i] or line.width * (1 - (i - 1) / (n - 1)) ^ 0.7
		end
		alpha = 1 - math.clamp((u - 0.55) / 0.45, 0, 1)
	end
	return pts, widths, alpha
end

---------------------------------------------------------------- rendering

local live, connection = {}, nil

local function update(dt)
	for i = #live, 1, -1 do
		local e = live[i]
		e.age += dt
		local age = e.age - e.line.delay
		if age >= e.line.life then
			e.part:Destroy()
			table.remove(live, i)
		elseif age >= 0 then
			local pts, widths, alpha = Impact.shape(e.line, age)
			for k, beam in e.beams do
				beam.Enabled = pts[k + 1] ~= nil
				if pts[k + 1] then
					beam.Width0, beam.Width1 = widths[k], widths[k + 1]
					beam.Transparency = NumberSequence.new(1 - alpha)
				end
			end
			for k, p in pts do
				-- flat lines face up, so the Beam lies on the floor
				e.at[k].CFrame = if e.line.flat
					then CFrame.new(p + Vector3.new(0, 0.06, 0)) * CFrame.Angles(0, 0, math.pi / 2)
					else CFrame.new(p)
			end
		end
	end
	if #live == 0 and connection then
		connection:Disconnect()
		connection = nil
	end
end

function Impact.play(name, origin, opts)
	opts = opts or {}
	local color = opts.color or Color3.fromRGB(255, 190, 110)
	for _, line in Impact.layout(name, opts.scale or 1, opts.rng or Random.new()) do
		local part = Instance.new("Part")
		part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
		part.Transparency, part.Size, part.CFrame = 1, Vector3.new(0.1, 0.1, 0.1), origin
		local count = if line.shard then 3 else #line.points
		local at, beams = {}, {}
		for i = 1, count do
			at[i] = Instance.new("Attachment")
			at[i].Parent = part
		end
		for i = 1, count - 1 do
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1 = at[i], at[i + 1]
			b.Segments, b.FaceCamera, b.Enabled = 1, not line.flat, false
			if line.kind == "crack" then
				b.Color = ColorSequence.new(Color3.fromRGB(22, 18, 16))
				b.LightEmission, b.LightInfluence = 0, 1
			else
				b.Color = ColorSequence.new(if line.kind == "core" then color:Lerp(Color3.new(1, 1, 1), 0.12) else color)
				b.LightEmission, b.LightInfluence = 0.3, 0
				b.ZOffset = 0.05
			end
			b.Parent = part
			beams[i] = b
		end
		part.Parent = workspace
		table.insert(live, { part = part, at = at, beams = beams, line = line, age = 0 })
	end
	if not connection then
		connection = game:GetService("RunService").PreRender:Connect(update)
	end
end

return Impact
