--!strict
-- the ribbon a blade leaves in the air, drawn from where the blade really was: the clip is looked at 120 times a second
-- of its own time (Rules/BladePath), so a fast cut on a slow machine is still a curve and slow motion looks the same.
-- One hue per race; each weapon has its own cut of it. Casts feeds it, for you and in a cheaper form for others.
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clip = require(Shared.Rules.Clip)
local BladePath = require(Shared.Rules.BladePath)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local SlashFx = require(script.Parent:WaitForChild("SlashFx"))

-- one lane of the ribbon. at: where along the blade its middle is, 0 the guard and 1 the tip; wide: share of the
-- blade's length; clear: how see-through at its best; tone: -1 dark, 0 the hue of the race, 1 nearly white;
-- glow: LightEmission; side: studs to the side of the blade, for claws; colour: instead of the hue of the race
type Lane = {
	at: number,
	wide: number,
	clear: number,
	tone: number,
	glow: number,
	side: number?,
	edge: boolean?,
	colour: Color3?,
	-- ragged: uneven width, and it breaks up before the rest is gone
	torn: boolean?,
}

local WHITE, INK = Color3.new(1, 1, 1), Color3.fromRGB(16, 12, 28)

local LANES: { [string]: { Lane } } = {
	-- a slab that burns: dark at the hands, white hot at the rim
	cindren = {
		{ at = 0.45, wide = 0.7, clear = 0.62, tone = 0, glow = 0.15, colour = Color3.fromRGB(150, 26, 8) },
		{ at = 0.68, wide = 0.5, clear = 0.3, tone = 0, glow = 0.5, colour = Color3.fromRGB(255, 92, 20) },
		{ at = 0.86, wide = 0.24, clear = 0.15, tone = 0, glow = 0.75, colour = Color3.fromRGB(255, 176, 62) },
		{
			at = 0.97,
			wide = 0.07,
			clear = 0,
			tone = 0,
			glow = 0.9,
			edge = true,
			colour = Color3.fromRGB(255, 236, 190),
		},
	},
	-- ink with a lit rim, or black would drown in the dark
	umbral = {
		{ at = 0.6, wide = 0.62, clear = 0.22, tone = -2, glow = 0 },
		{ at = 0.95, wide = 0.12, clear = 0.05, tone = 0.45, glow = 0.8, edge = true },
	},
	-- a needle: a hair of light and a breath of green
	zephyrin = {
		{ at = 0.8, wide = 0.3, clear = 0.72, tone = 0, glow = 0.45 },
		{ at = 0.97, wide = 0.06, clear = 0, tone = 0.7, glow = 0.95, edge = true },
	},
	-- three nails side by side
	felyn = {
		{ at = 0.86, wide = 0.2, clear = 0.2, tone = 0.1, glow = 0.6, side = -0.42, edge = true },
		{ at = 0.92, wide = 0.24, clear = 0.05, tone = 0.4, glow = 0.8, side = 0, edge = true },
		{ at = 0.86, wide = 0.2, clear = 0.2, tone = 0.1, glow = 0.6, side = 0.42, edge = true },
	},
	-- water follows the staff in two soft folds
	undra = {
		{ at = 0.45, wide = 0.5, clear = 0.7, tone = -0.3, glow = 0.35 },
		{ at = 0.84, wide = 0.34, clear = 0.38, tone = 0.1, glow = 0.55 },
		{ at = 0.99, wide = 0.08, clear = 0.1, tone = 0.7, glow = 0.8, edge = true },
	},
	-- the hook of the scythe, dark on its back
	noxling = {
		{ at = 0.68, wide = 0.5, clear = 0.36, tone = -0.75, glow = 0.15 },
		{ at = 0.95, wide = 0.15, clear = 0.05, tone = 0.4, glow = 0.8, edge = true },
	},
	-- strings: three thin lines that ring on
	melodin = {
		{ at = 0.55, wide = 0.05, clear = 0.35, tone = 0.2, glow = 0.7 },
		{ at = 0.75, wide = 0.05, clear = 0.25, tone = 0.3, glow = 0.75 },
		{ at = 0.95, wide = 0.1, clear = 0.05, tone = 0.6, glow = 0.85, edge = true },
	},
	terran = {
		{ at = 0.5, wide = 0.55, clear = 0.6, tone = -0.35, glow = 0.25 },
		{ at = 0.92, wide = 0.2, clear = 0.08, tone = 0.45, glow = 0.7, edge = true },
	},
	-- only the head of the hammer moves the air
	forgekin = {
		{ at = 0.74, wide = 0.5, clear = 0.55, tone = 0, glow = 0.15, colour = Color3.fromRGB(44, 72, 122) },
		{ at = 0.86, wide = 0.3, clear = 0.3, tone = 0, glow = 0.35, colour = Color3.fromRGB(84, 138, 216) },
		{
			at = 0.97,
			wide = 0.07,
			clear = 0,
			tone = 0,
			glow = 0.85,
			edge = true,
			colour = Color3.fromRGB(255, 204, 120),
		},
	},
}
LANES.other = LANES.terran
-- a weapon without magic: a breath of air and a pale rim
local DUSTY, RIM = Color3.fromRGB(214, 218, 222), Color3.fromRGB(246, 246, 242)
LANES.plain = {
	{ at = 0.76, wide = 0.42, clear = 0.86, tone = 0, glow = 0.05, colour = DUSTY },
	{ at = 0.96, wide = 0.08, clear = 0.68, tone = 0, glow = 0.05, edge = true, colour = RIM },
}
LANES.plain_claws = {
	{ at = 0.86, wide = 0.14, clear = 0.72, tone = 0, glow = 0.05, side = -0.42, colour = RIM },
	{ at = 0.92, wide = 0.16, clear = 0.64, tone = 0, glow = 0.05, side = 0, edge = true, colour = RIM },
	{ at = 0.86, wide = 0.14, clear = 0.72, tone = 0, glow = 0.05, side = 0.42, colour = RIM },
}

-- laid round the lanes of a race: the thin dark rim outside, the torn edge that trails on the inner side, and at
-- High two loose hairs past the tip
local RIMMED: Lane = { at = 1.07, wide = 0.05, clear = 0.2, tone = -0.85, glow = 0 }
local TRAILING: Lane = { at = 0.3, wide = 0.34, clear = 0.45, tone = -0.35, glow = 0.15, torn = true }
local HAIRS: { Lane } = {
	{ at = 1.16, wide = 0.032, clear = 0.25, tone = 0.3, glow = 0.8, edge = true, torn = true },
	{ at = 1.3, wide = 0.022, clear = 0.5, tone = 0, glow = 0.6, torn = true },
}
local PLAIN_RIM: Lane = { at = 1.04, wide = 0.04, clear = 0.7, tone = 0, glow = 0, colour = Color3.fromRGB(58, 56, 60) }

local function dressed(lanes: { Lane }, nails: boolean, plain: boolean?): { Lane }
	local level = SlashFx.level()
	if level == "Low" or nails then
		return lanes
	end
	local out: { Lane } = if plain then { PLAIN_RIM } else { RIMMED, TRAILING }
	for _, lane in lanes do
		table.insert(out, lane)
	end
	if level == "High" and not plain then
		for _, lane in HAIRS do
			table.insert(out, lane)
		end
	end
	return out
end

-- a ribbon further from the eye than this is not drawn, one closer than this thins out
local FAR, NEAR = 100, 5
-- the longest a ribbon can get: a whole life at normal speed, with room for a slow swing
local ROWS = 64
-- a piece is seen this much longer than BladePath.LIFE says, so a ribbon stands about a quarter of a second
local STAND = math.max(1, 0.25 / BladePath.LIFE)
-- the six block swings are so fast that the blade is looked at more often, and a piece is kept for every so many
-- degrees it turned or studs its tip went. mine, others
local FINE, TURNED, GONE = { 1 / 480, 1 / 240 }, { 7, 14 }, { 3.3, 6.6 }
-- how slowly the ribbon of a heavy weapon goes out, 1 is BladePath.LIFE
local LINGER: { [string]: number } = { cindren = 0.88, forgekin = 0.88 }
-- what flies off the weapon: flames with embers, or only sparks
local BURNS: { [string]: string } = { cindren = "fire", forgekin = "sparks" }
-- soft at both sides (SkillFx.TEX.brush), so a lane is laid on wider than it looks
local BRUSH, SOFT = "rbxassetid://136086340894632", 1.4

type Row = {
	guard: Vector3,
	tip: Vector3,
	across: Vector3,
	age: number,
	moving: number,
	loose: boolean?,
	real: { Vector3 }?,
	-- what makes the torn lanes uneven here
	seed: number,
}
type Strip = { joints: { Attachment }, beams: { Beam } }
export type Ribbon = {
	rows: { Row },
	strips: { Strip },
	lanes: { Lane },
	hue: Color3,
	blade: BasePart,
	open: boolean,
	held: boolean,
	pace: number,
	loud: number,
	strength: number,
	linger: number,
	size: number,
	heat: number,
	-- leaves fire behind it
	burns: string?,
	mine: boolean,
	-- a smith's temper has a hue of its own, so the colours of the race step back
	own: boolean,
	burnt: number,
	-- laid along a part that is no blade: the front edge stays where it was fed
	free: boolean?,
	-- SlashFx.weight of the weapon
	weight: number?,
}

local BladeTrail = {}

-- how much brighter your own ribbon is, for the look at five hits (ComboView)
BladeTrail.power = 0

local live: { Ribbon } = {}
local holder: Part? = nil

local function home(): Part
	local found = holder
	if not found or not found.Parent then
		local made = Instance.new("Part")
		made.Name = "BladeTrails"
		made.Anchored, made.CanCollide, made.CanQuery, made.CanTouch = true, false, false, false
		made.Transparency, made.Size, made.CFrame = 1, Vector3.one * 0.05, CFrame.identity
		made.Parent = workspace
		holder = made
		return made
	end
	return found
end

local function shade(hue: Color3, tone: number): Color3
	if tone <= -1 then
		return INK
	elseif tone < 0 then
		return hue:Lerp(Color3.new(), -tone)
	end
	return hue:Lerp(WHITE, tone)
end

-- the lanes above were drawn for a dark scene: by day their light adds up to white. HEAT is how white an edge starts
local PALE, LIGHT, HEAT = 0.35, 0.5, 0.25
local deepened: { [any]: { Lane } } = {}
local function deep(lanes: { Lane }): { Lane }
	local out = deepened[lanes]
	if not out then
		out = {}
		for i, lane in lanes do
			local one = table.clone(lane)
			one.tone = if lane.tone > 0 then lane.tone * PALE elseif lane.tone <= -1 then -0.45 else lane.tone
			one.glow = lane.glow * LIGHT
			out[i] = one
		end
		deepened[lanes] = out
	end
	return out
end

-- mine: your own, with every lane; others get the edge and one more. plain: a weapon without the element of the race
-- claws: three nails instead of one edge, left out it goes by the race
function BladeTrail.open(blade: BasePart, race: string?, mine: boolean, plain: boolean?, claws: boolean?, size: number?): Ribbon
	local nails = if claws == nil then race == "felyn" else claws
	-- a temper from the smith has a light of its own
	local hue = blade:GetAttribute("Hue")
	local lanes = if nails then LANES.felyn elseif race == "felyn" then LANES.other else LANES[race or ""] or LANES.other
	if plain then
		lanes = if nails then LANES.plain_claws else LANES.plain
	end
	lanes = deep(lanes)
	if not mine and #lanes > 2 and not nails then
		lanes = { lanes[#lanes - 1], lanes[#lanes] }
	end
	if mine then
		lanes = dressed(lanes, nails, plain)
	end
	local ribbon: Ribbon = {
		rows = {},
		strips = {},
		lanes = lanes,
		hue = if typeof(hue) == "Color3"
			then hue
			else SlashFx.hue(race),
		blade = blade,
		open = true,
		held = false,
		pace = 1,
		loud = if mine then 1 else 0,
		strength = 1,
		linger = LINGER[race or ""] or 1,
		burns = if plain then nil else BURNS[race or ""],
		mine = mine,
		own = typeof(hue) == "Color3",
		burnt = 0,
		size = size or 1,
		heat = HEAT,
		weight = SlashFx.weightOf(blade.Parent :: Model?, race),
	}
	for i in lanes do
		ribbon.strips[i] = { joints = {}, beams = {} }
	end
	table.insert(live, ribbon)
	return ribbon
end

-- a ribbon with lanes of its own for something that is not a player's weapon: a boss's blade, claw or limb. It is fed
-- with add, the part only says when it is gone
function BladeTrail.custom(blade: BasePart, lanes: { Lane }, hue: Color3): Ribbon
	local ribbon: Ribbon = {
		rows = {},
		strips = {},
		lanes = lanes,
		hue = hue,
		blade = blade,
		open = true,
		held = false,
		pace = 1,
		loud = 0,
		strength = 1,
		linger = 1,
		burns = nil,
		mine = false,
		own = false,
		burnt = 0,
		size = 1,
		heat = 1,
		free = true,
	}
	for i in lanes do
		ribbon.strips[i] = { joints = {}, beams = {} }
	end
	table.insert(live, ribbon)
	return ribbon
end

-- flames and embers that stay where the blade was. A few emitters take turns: one that moves on within a frame would
-- throw everything from its last place
local FIRES = 28
local fires: { { at: Attachment, flame: ParticleEmitter, ember: ParticleEmitter } } = {}
local turnOf = 0
local function burn(place: Vector3, way: Vector3, size: number, flames: boolean)
	turnOf = turnOf % FIRES + 1
	local fire = fires[turnOf]
	if not fire or not fire.at:IsDescendantOf(workspace) then
		local at = Instance.new("Attachment")
		local flame, ember = Instance.new("ParticleEmitter"), Instance.new("ParticleEmitter")
		Fx.asFlame(flame, 1)
		flame.Rate, flame.Lifetime, flame.Speed = 0, NumberRange.new(0.24, 0.42), NumberRange.new(4, 9)
		flame.Drag, flame.Acceleration = 5, Vector3.new(0, 7, 0)
		flame.SpreadAngle, flame.EmissionDirection = Vector2.new(18, 18), Enum.NormalId.Front
		flame.Rotation = NumberRange.new(0, 360)
		flame.Orientation = Enum.ParticleOrientation.FacingCamera
		ember.Texture, ember.Rate = Fx.TEX.spark, 0
		ember.Color = ColorSequence.new(Color3.fromRGB(255, 222, 150), Color3.fromRGB(255, 92, 20))
		ember.LightEmission, ember.LightInfluence, ember.Brightness = 0.8, 0, 1.6
		ember.Size = NumberSequence.new(0.34, 0)
		ember.Lifetime, ember.Speed = NumberRange.new(0.3, 0.7), NumberRange.new(14, 38)
		ember.SpreadAngle, ember.EmissionDirection = Vector2.new(16, 16), Enum.NormalId.Front
		ember.Drag, ember.Acceleration = 2, Vector3.new(0, -40, 0)
		ember.Orientation, ember.Squash = Enum.ParticleOrientation.VelocityParallel, NumberSequence.new(1.5)
		flame.Parent, ember.Parent, at.Parent = at, at, home()
		fire = { at = at, flame = flame, ember = ember }
		fires[turnOf] = fire
	end
	fire.at.CFrame = CFrame.lookAlong(place, way)
	Fx.asFlame(fire.flame, size)
	fire.flame.Orientation, fire.flame.Rotation = Enum.ParticleOrientation.FacingCamera, NumberRange.new(0, 360)
	local pace = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	fire.flame.TimeScale, fire.ember.TimeScale = pace, pace
	if flames then
		fire.flame:Emit(1)
	end
	fire.ember:Emit(if flames then 1 else 2)
end

local function add(ribbon: Ribbon, at: CFrame, size: number, age: number, speed: number)
	local rows = ribbon.rows
	table.insert(rows, {
		guard = (at * CFrame.new(0, 0, size / 2)).Position,
		tip = (at * CFrame.new(0, 0, -size / 2)).Position,
		across = at.RightVector,
		age = age,
		moving = BladePath.moving(speed),
		seed = math.random(),
	})
	if #rows > ROWS then
		table.remove(rows, 1)
	end
end

local ARM =
	{ Right = { "RightShoulder", "RightElbow", "RightWrist" }, Left = { "LeftShoulder", "LeftElbow", "LeftWrist" } }

-- where the blade is in the space of the body when its joints stand like this
local function reach(rig: Rig.Rig, turns: ClipPlayer.Turns, left: boolean, grip: CFrame): CFrame
	local at = CFrame.identity
	local function go(name: string)
		local joint = rig.joints[name]
		at *= joint.c0 * turns[name] * joint.c1:Inverse()
	end
	go("Root")
	go("Waist")
	for _, name in if left then ARM.Left else ARM.Right do
		go(name)
	end
	return at * grip
end

export type Feed = {
	rig: Rig.Rig,
	clip: Clip.Clip,
	race: string?,
	name: string?,
	-- the legs of the walk under the move, and how much of them shows
	under: ClipPlayer.Turns?,
	share: number,
	-- seconds of the clip that were played since the last frame
	from: number,
	to: number,
	-- the body before and now
	before: CFrame,
	now: CFrame,
	pace: number,
	step: number,
	held: boolean,
}

-- adds the way the blade went since the last frame
function BladeTrail.feed(ribbon: Ribbon, f: Feed)
	ribbon.held, ribbon.pace = f.held, f.pace
	-- a blow that stands still adds nothing, its front edge is kept on the blade when it is drawn
	if ribbon.rows[1] and f.held and f.to - f.from < f.step * 0.5 then
		return
	end
	local blade = ribbon.blade
	local weld = blade:FindFirstChildOfClass("Weld")
	local hand = weld and weld.Part0
	if not weld or not hand then
		return
	end
	local left, size = string.sub(hand.Name, 1, 4) == "Left", blade.Size.Z
	local last = ribbon.rows[#ribbon.rows]
	local tip = last and last.tip
	local gap = (f.to - f.from) / math.max(1, math.ceil((f.to - f.from) / f.step - 1e-6))
	-- the front edge was only put on the drawn blade for the picture. Left there, every frame of a body that turns fast
	-- would add a corner
	for _, row in ribbon.rows do
		local real = row.real
		if real then
			row.guard, row.tip, row.across, row.real = real[1], real[2], real[3], nil
		end
	end
	local fine = Body6.is(f.rig) and ribbon.linger < 1
	local who = if ribbon.mine then 1 else 2
	local step = if fine then FINE[who] else f.step
	gap = if fine then (f.to - f.from) / math.max(1, math.ceil((f.to - f.from) / step - 1e-6)) else gap
	local kept = ribbon.rows[#ribbon.rows]
	if fine and kept and kept.loose then
		kept = ribbon.rows[#ribbon.rows - 1] or kept
	end
	for _, t in BladePath.times(f.from, f.to, step) do
		local turns = ClipPlayer.sample(f.clip, t)
		if f.under then
			ClipPlayer.walk(turns, f.under, f.share)
		end
		local x = (t - f.from) / math.max(f.to - f.from, 1e-6)
		local six = Body6.blade(f.rig, turns, f.race, f.name, t, left)
		local at = f.before:Lerp(f.now, x) * (if six then six * weld.C0 else reach(f.rig, turns, left, weld.C0))
		local point = (at * CFrame.new(0, 0, -size / 2)).Position
		-- the first look has nothing to measure from
		local speed = if tip then (point - tip).Magnitude / math.max(gap, 1e-4) else 60
		if fine then
			local way = -at.ZVector
			local far = if kept
				then math.deg((kept.tip - kept.guard).Unit:Angle(way)) >= TURNED[who]
					or (kept.tip - point).Magnitude >= GONE[who]
				else true
			if far or t >= f.to - 1e-6 then
				local rows = ribbon.rows
				local newest = rows[#rows]
				if newest and newest.loose then
					table.remove(rows)
				end
				add(ribbon, at, size, (f.to - t) / math.max(f.pace, 0.01), speed)
				rows[#rows].loose = not far
				if far then
					if ribbon.burns and kept and speed > 60 then
						ribbon.burnt += 1
						-- more towards the tip, which is where it is hottest
						if ribbon.burnt % who == 0 then
							local along = 0.45 + 0.55 * math.sqrt(math.random())
							local place = at * CFrame.new(0, 0, size * (0.5 - along))
							burn(
								place.Position,
								(point - kept.tip).Unit,
								(0.7 + 1.1 * math.random()) * (0.6 + 1.2 * along),
								ribbon.burns == "fire"
							)
						end
					end
					kept = rows[#rows]
				end
			end
		else
			add(ribbon, at, size, (f.to - t) / math.max(f.pace, 0.01), speed)
		end
		tip = point
	end
end

-- which way the tip of this body's blade is going right now, nothing when no blade cuts or it hardly moves
function BladeTrail.way(char: Model): Vector3?
	for i = #live, 1, -1 do
		local ribbon = live[i]
		local rows = ribbon.rows
		if ribbon.open and #rows >= 2 and ribbon.blade.Parent == char then
			local way = rows[#rows].tip - rows[math.max(1, #rows - 2)].tip
			if way.Magnitude > 0.2 then
				return way.Unit
			end
		end
	end
	return nil
end

-- for a blade that is no player's: one look at it. age: how long ago, speed: studs a second at its tip
BladeTrail.add = add

-- the swing is over, what is in the air fades out by itself
function BladeTrail.shut(ribbon: Ribbon)
	ribbon.open, ribbon.held = false, false
end

-- attachments and beams of ribbons that are gone, for the next one
local idle: { joints: { Attachment }, beams: { Beam } } = { joints = {}, beams = {} }

local function strip(ribbon: Ribbon, i: number, count: number)
	local s, lane = ribbon.strips[i], ribbon.lanes[i]
	local parent = home()
	for k = #s.joints + 1, count do
		local at = table.remove(idle.joints)
		if not at or not at.Parent then
			at = Instance.new("Attachment")
			at.Parent = parent
		end
		s.joints[k] = at :: Attachment
		if k > 1 then
			local beam = table.remove(idle.beams)
			if not beam or not beam.Parent then
				beam = Instance.new("Beam")
				beam.Parent = parent
			end
			local made = beam :: Beam
			made.Enabled = false
			made.Attachment0, made.Attachment1 = s.joints[k - 1], s.joints[k]
			made.FaceCamera, made.Segments = false, 3
			made.LightInfluence, made.LightEmission = if lane.glow > 0 then 0 else 0.4, lane.glow
			made.ZOffset = i * 0.12
			made.Texture = if lane.torn then SlashFx.TEX.torn else BRUSH
			made.TextureSpeed, made.TextureMode = 0, Enum.TextureMode.Stretch
			s.beams[k - 1] = made
		end
	end
	return s, lane
end

local function drop(ribbon: Ribbon)
	for _, s in ribbon.strips do
		for _, beam in s.beams do
			-- a beam left enabled between ends that are used again would draw a wire across the picture
			beam.Enabled = false
			if #idle.beams < 600 then
				table.insert(idle.beams, beam)
			else
				beam:Destroy()
			end
		end
		for _, at in s.joints do
			if #idle.joints < 600 then
				table.insert(idle.joints, at)
			else
				at:Destroy()
			end
		end
	end
end

local function draw(ribbon: Ribbon, eye: Vector3)
	local rows = ribbon.rows
	local count = #rows
	local power = ribbon.loud * BladeTrail.power
	-- a heavy weapon leaves a wider ribbon
	local heft = 0.7 + 0.3 * (ribbon.weight or 1)
	for i, own in ribbon.lanes do
		local s, lane = strip(ribbon, i, count)
		local places, widths, sees, colours, broken = {}, {}, {}, {}, {}
		local body = if lane.colour and not ribbon.own then lane.colour else shade(ribbon.hue, lane.tone)
		for k, row in rows do
			local blade = row.tip - row.guard
			-- a bigger one reaches out past the tip and stays off the hands
			local along = lane.at * (1 + (ribbon.size - 1) * 0.5)
			local uneven = (row.seed * (i * 7.31)) % 1
			places[k] = row.guard + blade * along + row.across * (lane.side or 0)
			local age = row.age / STAND
			if own.torn then
				age *= 1 + 0.9 * uneven
			end
			local old = BladePath.old(age, along)
			-- the tail runs out to a point
			widths[k] = blade.Magnitude * lane.wide * ribbon.size * SOFT * heft * (1 + 0.2 * power) * (1 - 0.85 * old ^ 1.5)
			if own.torn then
				widths[k] *= 0.3 + 1.3 * uneven
				broken[k] = uneven < 0.3 and old > 0.25
			end
			local see = BladePath.see(age, along, lane.clear)
			local near = math.clamp(((places[k] - eye).Magnitude - 2.5) / (NEAR - 2.5), 0, 1)
			sees[k] = 1 - (1 - see) * near * row.moving * ribbon.strength
			colours[k] = if lane.edge then body:Lerp(WHITE, BladePath.hot(age) * ribbon.heat) else body
		end
		for k, at in s.joints do
			if k > count then
				break
			end
			local way = places[math.min(k + 1, count)] - places[math.max(k - 1, 1)]
			local blade = rows[k].tip - rows[k].guard
			if blade.Magnitude > 1e-3 then
				local y = blade.Unit
				local x = way - y * way:Dot(y)
				if x.Magnitude <= 1e-3 then
					-- two looks at the same place, or a thrust straight along the blade. Left where it was, this end
					-- would hang at the middle of the map and draw a wire through the whole picture
					local across = rows[k].across
					x = across - y * across:Dot(y)
					x = if x.Magnitude > 1e-3
						then x
						else y:Cross(if math.abs(y.Y) < 0.9 then Vector3.yAxis else Vector3.xAxis)
				end
				at.CFrame = CFrame.fromMatrix(places[k], x.Unit, y)
			end
		end
		for k, beam in s.beams do
			local on = k < count and math.min(sees[k], sees[k + 1]) < 0.99 and not broken[k]
			beam.Enabled = on
			if on then
				local curve = (places[k + 1] - places[k]).Magnitude / 3
				beam.CurveSize0, beam.CurveSize1 = curve, curve
				beam.Width0, beam.Width1 = widths[k], widths[k + 1]
				beam.Transparency = NumberSequence.new(sees[k], sees[k + 1])
				beam.Color = ColorSequence.new(colours[k], colours[k + 1])
				beam.Brightness = (if lane.edge then 1.8 else 1.2) + power * 0.6
			end
		end
	end
end

-- draws it now, for one fed after this module has drawn this frame
function BladeTrail.flush(ribbon: Ribbon)
	if #ribbon.rows > 0 then
		draw(ribbon, workspace.CurrentCamera.CFrame.Position)
	end
end

-- after the bodies were moved and before the picture is made
RunService.PreRender:Connect(function(dt: number)
	local eye = workspace.CurrentCamera.CFrame.Position
	for i = #live, 1, -1 do
		local ribbon = live[i]
		local rows = ribbon.rows
		local more = dt * ribbon.pace * ribbon.linger * (if ribbon.held then BladePath.HELD else 1)
		for _, row in rows do
			row.age += more
		end
		while rows[1] and rows[1].age >= BladePath.LIFE * STAND do
			table.remove(rows, 1)
		end
		local newest = rows[#rows]
		local blade = ribbon.blade
		if not blade.Parent then
			ribbon.open = false
		elseif ribbon.open and newest and not ribbon.free then
			-- the front edge sits on the blade as it is drawn, whatever pushed the body in between
			local size = blade.Size.Z
			newest.real = newest.real or { newest.guard, newest.tip, newest.across }
			newest.guard = (blade.CFrame * CFrame.new(0, 0, size / 2)).Position
			newest.tip = (blade.CFrame * CFrame.new(0, 0, -size / 2)).Position
			newest.across = blade.CFrame.RightVector
		end
		if #rows == 0 and not ribbon.open then
			drop(ribbon)
			table.remove(live, i)
		elseif #rows > 0 and (rows[#rows].tip - eye).Magnitude < FAR then
			draw(ribbon, eye)
		else
			for _, s in ribbon.strips do
				for _, beam in s.beams do
					beam.Enabled = false
				end
			end
		end
	end
end)

return BladeTrail
