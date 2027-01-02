--!nonstrict
--[[
	SlashBurst: one attack, many slashes on the enemy.

	The body does ONE clean swing. On the hit frame this draws a staggered burst
	of cuts on the target, so the eye reads five or six hits. Damage stays one hit.

	SlashBurst.play("dagger/cross", CFrame.lookAt(hitPosition, hitPosition + attackDirection), {
		color = Color3.fromRGB(150, 90, 255),
		mirror = false, -- true when the swing goes the other way
		scale = 1, -- 1 suits a player-sized enemy, try 2 to 3 for bosses
	})

	Client only (fire it from the same place as the hit effects). Visuals only.
	Uses pooled Beams, so no meshes or textures are needed.
]]

local SlashBurst = {}

local MAX_RIGS = 64 -- hard cap on slashes alive at once

-- angle/tilt in degrees, sizes in studs, times in seconds.
-- arc 0 = dead straight, 180 = half circle. needle = flies along the attack.
-- scatter = random offset so cuts don't all cross at one point.
-- ghost = thin white afterline with no glow.
-- Every weapon has several formations. They are starting points: add your own.
-- A formation should follow the move that made it. A rising cut leaves rising marks.
local function cut(t, angle, length, width, arc, more)
	local c = { t = t, angle = angle, length = length, width = width, arc = arc, life = 0.3 }
	for k, v in more or {} do
		c[k] = v
	end
	return c
end
local function ghost(t, angle, length, arc, more)
	local c = cut(t, angle, length, 0.12, arc, more)
	c.ghost, c.life = true, 0.45
	return c
end
local function stab(t, x, y, length, width)
	return { t = t, needle = true, length = length, width = width, life = 0.23, offset = Vector3.new(x, y, 0) }
end
local function at(x, y)
	return { offset = Vector3.new(x, y, 0) }
end

SlashBurst.Presets = {
	dagger = {
		order = { "cross", "rake", "fan", "whirl", "star" },
		cross = { -- big X, then small cuts
			cut(0, 42, 9, 0.75, 24), cut(0.03, 138, 9, 0.75, 24),
			cut(0.08, 8, 6, 0.4, 12, { jitter = 14, scatter = 1.2 }),
			cut(0.12, 100, 6, 0.4, 12, { jitter = 14, scatter = 1.2 }),
			ghost(0.06, 30, 12, 30),
		},
		rake = { -- parallel diagonals, one after another
			cut(0, 50, 7, 0.5, 14, at(-1.9, 0.5)), cut(0.03, 50, 8.5, 0.6, 14, at(-0.6, 0.2)),
			cut(0.06, 50, 8.5, 0.6, 14, at(0.7, -0.2)), cut(0.09, 50, 7, 0.5, 14, at(2, -0.5)),
			ghost(0.1, 140, 9, 20),
		},
		fan = { -- opens from one low corner
			cut(0, 12, 8, 0.45, 10, at(0.6, -1)), cut(0.03, 32, 8.5, 0.5, 10, at(0.5, -0.3)),
			cut(0.06, 52, 8.5, 0.5, 10, at(0.2, 0.3)), cut(0.09, 74, 8, 0.45, 10, at(-0.3, 0.8)),
			ghost(0.12, 130, 8, 40, at(1.5, 1.5)),
		},
		slash = { -- basic attack: one cut and its shadow
			cut(0, 0, 7.5, 0.6, 30), cut(0.03, 6, 6, 0.3, 24, at(0.3, -0.7)), ghost(0.05, -3, 9, 30),
		},
		whirl = { -- two hooks chasing each other round the target
			cut(0, 20, 7, 0.7, 150), cut(0.05, 200, 7, 0.7, 150),
			cut(0.1, 110, 5, 0.4, 150), cut(0.13, 290, 5, 0.4, 150),
		},
		star = { -- finisher: everything through one point, then a long line
			cut(0, 0, 8, 0.4, 0), cut(0.02, 60, 8, 0.4, 0), cut(0.04, 120, 8, 0.4, 0),
			cut(0.06, 30, 6, 0.3, 0), cut(0.08, 90, 6, 0.3, 0), cut(0.1, 150, 6, 0.3, 0),
			cut(0.17, 16, 16, 0.7, 6, { life = 0.4 }),
		},
	},
	rapier = {
		order = { "pierce", "twin", "cluster" },
		pierce = { stab(0, 0, 0, 13, 0.6), stab(0.04, 0.5, 0.35, 8, 0.25), stab(0.06, -0.5, -0.3, 8, 0.25) },
		high = { stab(0, 0, 1.1, 11, 0.5), cut(0.05, 20, 4, 0.25, 0, at(0, 1.1)) },
		low = { stab(0, 0, -1.1, 11, 0.5), cut(0.05, 160, 4, 0.25, 0, at(0, -1.1)) },
		twin = { stab(0, -0.8, 0.6, 10, 0.45), stab(0.04, 0.8, -0.6, 10, 0.45) },
		cluster = { -- one per stab in a flurry: small and never in the same place
			{ t = 0, needle = true, length = 8, width = 0.4, life = 0.2, scatter = 1.5 },
			{ t = 0.02, needle = true, length = 6, width = 0.22, life = 0.18, scatter = 1.7 },
		},
		finisher = { -- long pierce, then the point bursts into a cross
			stab(0, 0, 0, 17, 0.9),
			cut(0.05, 90, 9, 0.45, 0, { life = 0.35 }), cut(0.05, 0, 6, 0.4, 0, { life = 0.35 }),
			cut(0.09, 45, 4, 0.25, 0), cut(0.09, 135, 4, 0.25, 0),
		},
	},
	umbrella = {
		order = { "pinwheel", "rising", "petals" },
		pinwheel = { -- canopy snapping open on the target
			cut(0, 0, 5, 0.5, 80, at(0, 1.3)), cut(0.03, 288, 5, 0.5, 80, at(1.3, 0.4)),
			cut(0.06, 216, 5, 0.5, 80, at(0.8, -1.1)), cut(0.09, 144, 5, 0.5, 80, at(-0.8, -1.1)),
			cut(0.12, 72, 5, 0.5, 80, at(-1.3, 0.4)),
		},
		rising = { -- stacked waves climbing with the sweep
			cut(0, 14, 9, 0.6, 110, { tilt = 55, offset = Vector3.new(0, -1.3, 0), life = 0.36 }),
			cut(0.05, 20, 8, 0.5, 110, { tilt = 45, life = 0.36 }),
			cut(0.1, 28, 7, 0.45, 110, { tilt = 35, offset = Vector3.new(0, 1.3, 0), life = 0.36 }),
			ghost(0.06, 70, 10, 50),
		},
		petals = {
			cut(0, 8, 10, 0.7, 130, { tilt = 62, life = 0.4 }), cut(0.05, -22, 9, 0.5, 130, { tilt = 50, life = 0.38 }),
			cut(0.1, 34, 9, 0.5, 130, { tilt = 50, life = 0.38 }), ghost(0.04, 8, 13, 140, { tilt = 62 }),
		},
		drop = { -- closed chop
			cut(0, 82, 9, 0.7, 40), cut(0.05, 70, 6, 0.35, 30, at(-1.2, -0.6)), cut(0.05, 98, 6, 0.35, 30, at(1.2, -0.6)),
		},
	},
	scythe = {
		order = { "reap", "hook", "fall" },
		reap = { -- wide and level
			cut(0, 6, 13, 1.3, 105, { life = 0.38 }), ghost(0.05, 6, 15, 110), cut(0.08, 2, 9, 0.5, 90, at(0, -1)),
		},
		hook = { -- climbs and curls over the top
			cut(0, 64, 11, 1.2, 130, { life = 0.38 }), cut(0.06, 74, 8, 0.6, 130, at(1, 0.4)), ghost(0.05, 64, 13, 130),
		},
		fall = { -- straight down, then the cross reap
			cut(0, 94, 13, 1.4, 70, { life = 0.42 }), cut(0.09, 4, 11, 0.8, 100, { life = 0.36 }), ghost(0.05, 94, 15, 75),
		},
	},
	blade = {
		order = { "level", "split", "pierce" },
		level = { cut(0, 6, 13, 1.1, 60, { life = 0.34 }), ghost(0.08, 4, 15, 40) },
		split = { cut(0, 92, 13, 1.3, 22, { life = 0.4 }), ghost(0.07, 88, 15, 10) },
		pierce = { stab(0, 0, 0, 13, 1.1), cut(0.05, 50, 5, 0.3, 0), cut(0.05, 130, 5, 0.3, 0) },
		rising = { cut(0, 58, 12, 1, 60, { life = 0.34 }), ghost(0.08, 54, 14, 40) },
	},
	claw = {
		order = { "rake", "gouge", "shred" },
		rake = { -- one swipe, three talons
			cut(0, 0, 7, 0.45, 40, at(0, 0.9)), cut(0.012, 0, 8, 0.55, 40), cut(0.024, 0, 7, 0.45, 40, at(0, -0.9)),
		},
		gouge = { -- short, deep, straight down
			cut(0, 90, 6, 0.5, 20, at(-0.8, 0)), cut(0.012, 90, 7, 0.6, 20), cut(0.024, 90, 6, 0.5, 20, at(0.8, 0)),
		},
		shred = { -- both paws crossing
			cut(0, 45, 8, 0.5, 30, at(-0.7, 0.7)), cut(0.01, 45, 9, 0.6, 30), cut(0.02, 45, 8, 0.5, 30, at(0.7, -0.7)),
			cut(0.04, 135, 8, 0.5, 30, at(0.7, 0.7)), cut(0.05, 135, 9, 0.6, 30), cut(0.06, 135, 8, 0.5, 30, at(-0.7, -0.7)),
		},
	},
	fan = { -- wide soft gusts, not sword cuts
		order = { "gust", "bloom", "gale" },
		gust = { cut(0, 0, 7.5, 0.9, 95), ghost(0.04, 0, 9, 100), ghost(0.07, 0, 10.5, 105) },
		bloom = {
			cut(0, 0, 4.5, 0.55, 95, at(0, 1.1)), cut(0.02, 270, 4.5, 0.55, 95, at(1.1, 0)),
			cut(0.04, 180, 4.5, 0.55, 95, at(0, -1.1)), cut(0.06, 90, 4.5, 0.55, 95, at(-1.1, 0)),
		},
		gale = {
			cut(0, 0, 9, 1, 110), cut(0.05, 180, 9, 1, 110), ghost(0.03, 0, 11.5, 120), ghost(0.08, 180, 11.5, 120),
		},
	},
	-- No hammer here on purpose: blunt weapons do not cut. Use Impact.lua.
}

local GROW = 0.07 -- how fast a slash is drawn
local PEAK = 0.62 -- fattest point sits towards the leading end

local function easeOut(x)
	return 1 - (1 - x) ^ 4
end

-- Point and tangent at s (0 to 1) along a slash, in the slash's own XY plane.
local function curve(length, arc, s)
	if arc < 0.02 then
		return Vector3.new((s - 0.5) * length, 0, 0), Vector3.new(1, 0, 0)
	end
	local r = length / (2 * math.sin(math.min(arc, math.pi) / 2)) -- length is tip to tip
	local a = (s - 0.5) * arc
	return Vector3.new(r * math.sin(a), r * (math.cos(a) - math.cos(arc / 2)), 0),
		Vector3.new(math.cos(a), -math.sin(a), 0)
end

-- Bezier handle that makes a Beam follow a circular arc of this size.
local function handle(length, arc, span)
	if arc < 0.02 then
		return length * span / 3
	end
	local r = length / (2 * math.sin(math.min(arc, math.pi) / 2))
	return 4 / 3 * math.tan(arc * span / 4) * r
end

local nextFormation = {}

-- "dagger" gives the next dagger formation each time. "dagger/star" gives that one.
local function find(name)
	local weapon, formation = string.match(name, "^([^/]+)/?(.*)$")
	local set = assert(SlashBurst.Presets[weapon], "SlashBurst: no weapon called " .. tostring(weapon))
	if formation == "" then
		local n = (nextFormation[weapon] or 0) % #set.order + 1
		nextFormation[weapon] = n
		formation = set.order[n]
	end
	return assert(set[formation], "SlashBurst: no formation called " .. name)
end

-- Turns a formation into placed slashes. mirror flips it left to right, which
-- also doubles the variety: flip it when the swing comes from the other side.
function SlashBurst.layout(name, scale, rng, mirror, turn)
	local preset = find(name)
	local flip = if mirror then -1 else 1
	local lean = CFrame.Angles(0, 0, math.rad(turn or 0)) -- tilts the whole formation to match the swing
	local out = {}
	for _, p in preset do
		local cf
		if p.needle then
			-- local X runs along the attack; the streak ends just past the target
			local o = p.offset or Vector3.zero
			cf = CFrame.new(o.X * flip * scale, o.Y * scale, 0)
				* CFrame.Angles(0, math.rad(90 + (rng:NextNumber() * 2 - 1) * 5), 0)
				* CFrame.new(-p.length * scale * 0.3, 0, 0)
		else
			local wobble = (rng:NextNumber() * 2 - 1) * (p.jitter or 4)
			local o = p.offset or Vector3.zero
			cf = CFrame.new(o.X * flip * scale, o.Y * scale, 0)
				* CFrame.Angles(math.rad(-(p.tilt or 0)), 0, 0)
				* CFrame.Angles(0, 0, math.rad((p.angle + wobble) * flip))
			if p.arc and p.arc > 0 then
				-- centre the arc's belly on the target
				local belly = curve(p.length * scale, math.rad(p.arc), 0.5)
				cf *= CFrame.new(0, -belly.Y * 0.5, 0)
			end
		end
		if p.scatter then
			cf = CFrame.new(
				(rng:NextNumber() * 2 - 1) * p.scatter * scale,
				(rng:NextNumber() * 2 - 1) * p.scatter * scale, 0) * cf
		end
		table.insert(out, {
			cframe = lean * cf,
			delay = p.t,
			life = p.life,
			length = p.length * scale,
			width = p.width * math.sqrt(scale), -- big ones get longer, not fat
			arc = math.rad(p.arc or 0),
			ghost = p.ghost == true,
		})
	end
	return out
end

-- Geometry of one slash at a given age: three points, tangents and widths.
function SlashBurst.shape(slash, age)
	local grow = easeOut(math.clamp(age / GROW, 0, 1))
	local out = math.clamp((age - GROW) / (slash.life - GROW), 0, 1)
	local tail = out * out * 0.55 -- the back end chases the front as it dies
	local head = math.max(grow, tail + 0.02)
	local mid = tail + (head - tail) * PEAK
	local width = slash.width * (1 - out) ^ 1.5
	local points, tangents = {}, {}
	for i, s in { tail, mid, head } do
		points[i], tangents[i] = curve(slash.length, slash.arc, s)
	end
	return {
		points = points,
		tangents = tangents,
		handleA = handle(slash.length, slash.arc, mid - tail),
		handleB = handle(slash.length, slash.arc, head - mid),
		width = width,
		alpha = 1 - out ^ 3,
	}
end

---------------------------------------------------------------- rendering

local pool, live, rigCount, folder, connection = {}, {}, 0, nil, nil

local function newBeam(part, a0, a1, z)
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = a0, a1
	b.FaceCamera = true
	b.LightEmission, b.LightInfluence = 0.3, 0 -- 1 in the kit, which adds up to white by day
	b.Segments = 12
	b.ZOffset = z
	b.Enabled = false
	b.Parent = part
	return b
end

local function newRig()
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "SlashBurst"
		folder.Parent = workspace
	end
	local part = Instance.new("Part")
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.CastShadow, part.Transparency, part.Size = false, 1, Vector3.new(0.1, 0.1, 0.1)
	local at = {}
	for i = 1, 3 do
		at[i] = Instance.new("Attachment")
		at[i].Parent = part
	end
	local rig = {
		part = part,
		at = at,
		glow = { newBeam(part, at[1], at[2], 0), newBeam(part, at[2], at[3], 0) },
		core = { newBeam(part, at[1], at[2], 0.1), newBeam(part, at[2], at[3], 0.1) },
	}
	part.Parent = folder
	rigCount += 1
	return rig
end

local function setLayer(pair, shape, width, alpha)
	local a, b = pair[1], pair[2]
	a.CurveSize0, a.CurveSize1 = shape.handleA, shape.handleA
	b.CurveSize0, b.CurveSize1 = shape.handleB, shape.handleB
	a.Width0, a.Width1 = 0, width
	b.Width0, b.Width1 = width, 0
	local t = NumberSequence.new(1 - alpha)
	a.Transparency, b.Transparency = t, t
	a.Enabled, b.Enabled = true, true
end

local function hide(rig)
	for _, pair in { rig.glow, rig.core } do
		pair[1].Enabled, pair[2].Enabled = false, false
	end
	table.insert(pool, rig)
end

local function update(dt)
	for i = #live, 1, -1 do
		local e = live[i]
		e.age += dt
		local age = e.age - e.slash.delay
		if age >= e.slash.life then
			hide(e.rig)
			table.remove(live, i)
		elseif age >= 0 then
			local shape = SlashBurst.shape(e.slash, age)
			for k = 1, 3 do
				e.rig.at[k].CFrame = CFrame.fromMatrix(
					shape.points[k], shape.tangents[k], Vector3.zAxis:Cross(shape.tangents[k]))
			end
			if e.slash.ghost then
				setLayer(e.rig.core, shape, shape.width, shape.alpha * 0.8)
			else
				setLayer(e.rig.glow, shape, shape.width, shape.alpha * 0.85)
				setLayer(e.rig.core, shape, shape.width * 0.3, shape.alpha)
			end
		end
	end
	if #live == 0 and connection then
		connection:Disconnect()
		connection = nil
	end
end

function SlashBurst.play(name, origin, opts)
	opts = opts or {}
	local color = ColorSequence.new(opts.color or Color3.fromRGB(190, 220, 255))
	-- added to the kit: nothing is white, the heart of a cut and its afterline are paler shades of the race
	local base = opts.color or Color3.fromRGB(190, 220, 255)
	local heart = ColorSequence.new(base:Lerp(Color3.new(1, 1, 1), 0.3))
	local after = ColorSequence.new(base:Lerp(Color3.new(1, 1, 1), 0.1))
	for _, slash in SlashBurst.layout(name, opts.scale or 1, opts.rng or Random.new(), opts.mirror, opts.turn) do
		local rig = table.remove(pool)
		if not rig then
			if rigCount >= MAX_RIGS then
				break
			end
			rig = newRig()
		end
		rig.part.CFrame = origin * slash.cframe
		for k = 1, 2 do
			rig.glow[k].Color, rig.core[k].Color = color, if slash.ghost then after else heart
		end
		table.insert(live, { rig = rig, slash = slash, age = 0 })
	end
	if not connection then
		connection = game:GetService("RunService").PreRender:Connect(update)
	end
end

-- For late marks, when the attacker is already behind the enemy: turns the burst
-- towards the camera so it is never seen edge-on.
function SlashBurst.facing(position)
	local look = workspace.CurrentCamera.CFrame.LookVector
	return CFrame.lookAt(position, position + look)
end

return SlashBurst
