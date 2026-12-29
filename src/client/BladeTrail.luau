--!strict
-- the ribbon a blade leaves in the air, drawn from where the blade really was: the clip is looked at 120 times a second
-- of its own time (Rules/BladePath), so a fast cut on a slow machine is still a curve and slow motion looks the same.
-- One hue per race; each weapon has its own cut of it. Casts feeds it, for you and in a cheaper form for others.
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clip = require(Shared.Rules.Clip)
local BladePath = require(Shared.Rules.BladePath)
local Races = require(Shared.Data.Races)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local Rig = require(script.Parent:WaitForChild("Rig"))

-- one lane of the ribbon. at: where along the blade its middle is, 0 the guard and 1 the tip; wide: share of the
-- blade's length; clear: how see-through at its best; tone: -1 dark, 0 the hue of the race, 1 nearly white;
-- glow: LightEmission; side: studs to the side of the blade, for claws
type Lane = { at: number, wide: number, clear: number, tone: number, glow: number, side: number?, edge: boolean? }

local WHITE, INK = Color3.new(1, 1, 1), Color3.fromRGB(16, 12, 28)

local LANES: { [string]: { Lane } } = {
	-- a slab: a broad body that thins towards the hands
	cindren = {
		{ at = 0.3, wide = 0.42, clear = 0.74, tone = -0.5, glow = 0.3 },
		{ at = 0.66, wide = 0.5, clear = 0.42, tone = 0, glow = 0.5 },
		{ at = 0.95, wide = 0.14, clear = 0.05, tone = 0.6, glow = 0.85, edge = true },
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
		{ at = 0.72, wide = 0.5, clear = 0.5, tone = -0.3, glow = 0.35 },
		{ at = 0.96, wide = 0.16, clear = 0.1, tone = 0.5, glow = 0.8, edge = true },
	},
}
LANES.other = LANES.terran

-- a ribbon further from the eye than this is not drawn, one closer than this thins out
local FAR, NEAR = 100, 5
-- the longest a ribbon can get: a whole life at normal speed, with room for a slow swing
local ROWS = 30
-- soft at both sides (SkillFx.TEX.brush), so a lane is laid on wider than it looks
local BRUSH, SOFT = "rbxassetid://136086340894632", 1.4

type Row = { guard: Vector3, tip: Vector3, across: Vector3, age: number, moving: number }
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

-- mine: your own, with every lane; others get the edge and one more
function BladeTrail.open(blade: BasePart, race: string?, mine: boolean): Ribbon
	local kin = Races[race or ""]
	local glow = kin and kin.glow
	-- a temper from the smith has a light of its own
	local hue = blade:GetAttribute("Hue")
	local lanes = LANES[race or ""] or LANES.other
	if not mine and #lanes > 2 and race ~= "felyn" then
		lanes = { lanes[#lanes - 1], lanes[#lanes] }
	end
	local ribbon: Ribbon = {
		rows = {},
		strips = {},
		lanes = lanes,
		hue = if typeof(hue) == "Color3"
			then hue
			elseif glow then Color3.fromRGB(glow[1], glow[2], glow[3])
			else Color3.fromRGB(150, 70, 255),
		blade = blade,
		open = true,
		held = false,
		pace = 1,
		loud = if mine then 1 else 0,
		strength = 1,
	}
	for i in lanes do
		ribbon.strips[i] = { joints = {}, beams = {} }
	end
	table.insert(live, ribbon)
	return ribbon
end

local function add(ribbon: Ribbon, at: CFrame, size: number, age: number, speed: number)
	local rows = ribbon.rows
	table.insert(rows, {
		guard = (at * CFrame.new(0, 0, size / 2)).Position,
		tip = (at * CFrame.new(0, 0, -size / 2)).Position,
		across = at.RightVector,
		age = age,
		moving = BladePath.moving(speed),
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
	for _, t in BladePath.times(f.from, f.to, f.step) do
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
		add(ribbon, at, size, (f.to - t) / math.max(f.pace, 0.01), speed)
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

local function strip(ribbon: Ribbon, i: number, count: number)
	local s, lane = ribbon.strips[i], ribbon.lanes[i]
	local parent = home()
	for k = #s.joints + 1, count do
		local at = Instance.new("Attachment")
		at.Parent = parent
		s.joints[k] = at
		if k > 1 then
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = s.joints[k - 1], at
			beam.FaceCamera, beam.Segments = false, 3
			beam.LightInfluence, beam.LightEmission = if lane.glow > 0 then 0 else 0.4, lane.glow
			beam.ZOffset = i * 0.12
			beam.Texture, beam.TextureSpeed, beam.TextureMode = BRUSH, 0, Enum.TextureMode.Stretch
			beam.Parent = parent
			s.beams[k - 1] = beam
		end
	end
	return s, lane
end

local function drop(ribbon: Ribbon)
	for _, s in ribbon.strips do
		for _, at in s.joints do
			-- a beam without its ends draws nothing, but it would stay in the world
			at:Destroy()
		end
		for _, beam in s.beams do
			beam:Destroy()
		end
	end
end

local function draw(ribbon: Ribbon, eye: Vector3)
	local rows = ribbon.rows
	local count = #rows
	local power = ribbon.loud * BladeTrail.power
	for i in ribbon.lanes do
		local s, lane = strip(ribbon, i, count)
		local places, widths, sees, colours = {}, {}, {}, {}
		local body = shade(ribbon.hue, lane.tone)
		for k, row in rows do
			local blade = row.tip - row.guard
			local along = lane.at
			places[k] = row.guard + blade * along + row.across * (lane.side or 0)
			local old = BladePath.old(row.age, along)
			-- the tail runs out to a point
			widths[k] = blade.Magnitude * lane.wide * SOFT * (1 + 0.2 * power) * (1 - 0.7 * old)
			local see = BladePath.see(row.age, along, lane.clear)
			local near = math.clamp(((places[k] - eye).Magnitude - 2.5) / (NEAR - 2.5), 0, 1)
			sees[k] = 1 - (1 - see) * near * row.moving * ribbon.strength
			colours[k] = if lane.edge then body:Lerp(WHITE, BladePath.hot(row.age)) else body
		end
		for k, at in s.joints do
			if k > count then
				break
			end
			local way = places[math.min(k + 1, count)] - places[math.max(k - 1, 1)]
			local blade = rows[k].tip - rows[k].guard
			if way.Magnitude > 1e-3 and blade.Magnitude > 1e-3 then
				local y = blade.Unit
				local x = way - y * way:Dot(y)
				if x.Magnitude > 1e-3 then
					at.CFrame = CFrame.fromMatrix(places[k], x.Unit, y)
				end
			end
		end
		for k, beam in s.beams do
			local on = k < count and math.min(sees[k], sees[k + 1]) < 0.99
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

-- after the bodies were moved and before the picture is made
RunService.PreRender:Connect(function(dt: number)
	local eye = workspace.CurrentCamera.CFrame.Position
	for i = #live, 1, -1 do
		local ribbon = live[i]
		local rows = ribbon.rows
		local more = dt * ribbon.pace * (if ribbon.held then BladePath.HELD else 1)
		for _, row in rows do
			row.age += more
		end
		while rows[1] and rows[1].age >= BladePath.LIFE do
			table.remove(rows, 1)
		end
		local newest = rows[#rows]
		local blade = ribbon.blade
		if not blade.Parent then
			ribbon.open = false
		elseif ribbon.open and newest then
			-- the front edge sits on the blade as it is drawn, whatever pushed the body in between
			local size = blade.Size.Z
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
