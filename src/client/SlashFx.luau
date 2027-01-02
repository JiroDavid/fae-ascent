--!strict
-- the shared slash and impact effects, for every weapon: layered cuts, thrusts, shockwaves, impact bursts, ground
-- cracks, afterimages and the flash on a victim. Everything is scaled by the weight of the weapon, coloured by the race
-- of who struck (pale and unlit for wood and iron) and gone within 0.3 s. Examples: docs/combat/SLASHFX.md
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Races = require(Shared.Data.Races)
local OWNED = require(Shared.Data.BossFx).TEXTURES
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local SlashFx = {}

-- the longest anything here is seen
SlashFx.MOST = 0.3
-- art/fx/night31 holds slash_torn.png and speed_line.png, not uploaded yet: put their ids here
SlashFx.TEX = { torn = Fx.TEX.brush, line = Fx.TEX.brush }

local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new()

local WEIGHTS: { [string]: number } = {
	greatsword = 1.55,
	hammer = 1.55,
	scythe = 1.35,
	light_greatsword = 1.15,
	spear = 1.05,
	umbrella = 1,
	sword_shield = 1,
	blade = 1,
	katana = 0.95,
	dual_blades = 0.8,
	fan = 0.8,
	rapier = 0.75,
	claws = 0.7,
}
local SIGNATURE: { [string]: string } = {
	cindren = "greatsword",
	forgekin = "hammer",
	noxling = "scythe",
	terran = "sword_shield",
	undra = "umbrella",
	melodin = "fan",
	umbral = "katana",
	zephyrin = "rapier",
	felyn = "claws",
}

-- 0.7 (claws) to 1.55 (greatsword and hammer); 1 is a plain sword
function SlashFx.weight(weapon: string?, race: string?): number
	return WEIGHTS[weapon or ""] or WEIGHTS[SIGNATURE[race or ""] or ""] or 1
end

-- the weight of what this body holds
function SlashFx.weightOf(char: Model?, race: string?): number
	local player = char and Players:GetPlayerFromCharacter(char)
	return SlashFx.weight(player and player:GetAttribute("WeaponType") :: string?, race)
end

export type Level = "High" | "Medium" | "Low"
function SlashFx.level(): Level
	local player = Players.LocalPlayer
	local level = player and player:GetAttribute("Graphics")
	return if level == "Low" then "Low" elseif level == "Medium" then "Medium" else "High"
end

export type Colours = { core: Color3, body: Color3, deep: Color3, rim: Color3, glow: number, elemental: boolean }

-- core, body, fringe of the races whose plain hue would not read like their element
local OWN: { [string]: { Color3 } } = {
	cindren = { Color3.fromRGB(255, 235, 170), Color3.fromRGB(255, 120, 20), Color3.fromRGB(190, 28, 10) },
}
local PLAIN: Colours = {
	core = Color3.fromRGB(248, 248, 244),
	body = Color3.fromRGB(214, 216, 220),
	deep = Color3.fromRGB(150, 150, 152),
	rim = Color3.fromRGB(58, 56, 60),
	glow = 0.05,
	elemental = false,
}

-- what a cut is drawn in: the hue of the race, deep enough to hold against a bright sky, where the lighter glow of
-- Data/Races turns white (owner, 2027-01-02: no white slashes)
local CUT: { [string]: Color3 } = {
	cindren = Color3.fromRGB(255, 96, 20),
	umbral = Color3.fromRGB(122, 58, 255),
	zephyrin = Color3.fromRGB(36, 214, 112),
	felyn = Color3.fromRGB(255, 172, 20),
	undra = Color3.fromRGB(36, 130, 255),
	noxling = Color3.fromRGB(168, 36, 236),
	melodin = Color3.fromRGB(255, 64, 164),
	terran = Color3.fromRGB(214, 122, 34),
	forgekin = Color3.fromRGB(84, 138, 216),
}

function SlashFx.hue(race: string?): Color3
	local cut = CUT[race or ""]
	if cut then
		return cut
	end
	local kin = Races[race or ""]
	local glow = kin and kin.glow
	return if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else Color3.fromRGB(150, 70, 255)
end

-- plain: the weapon has no magic in it (Rules/Imbue.plain)
function SlashFx.colours(race: string?, plain: boolean?): Colours
	if plain then
		return PLAIN
	end
	local own, hue = OWN[race or ""], SlashFx.hue(race)
	local body = if own then own[2] else hue
	local deep = if own then own[3] else hue:Lerp(BLACK, 0.4)
	return {
		core = if own then own[1] else hue:Lerp(WHITE, 0.45),
		body = body,
		deep = deep,
		rim = deep:Lerp(BLACK, 0.7),
		glow = 0.7,
		elemental = true,
	}
end

local function pace(): number
	-- never set in the main game
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

local holder: Part? = nil
local function home(): Part
	local found = holder
	if not found or not found.Parent then
		local made = Instance.new("Part")
		made.Name = "SlashFx"
		made.Anchored, made.CanCollide, made.CanQuery, made.CanTouch = true, false, false, false
		made.Transparency, made.Size, made.CFrame = 1, Vector3.one * 0.05, CFrame.identity
		made.Parent = workspace
		holder = made
		return made
	end
	return found
end

-- used instances are kept and handed out again
local free: { [string]: { any } } = {}
local function take(class: string): any
	local list = free[class]
	while list and #list > 0 do
		local made = table.remove(list) :: any
		-- one whose holder was cleared away is gone for good
		if made.Parent then
			return made
		end
	end
	local made = Instance.new(class) :: any
	made.Parent = home()
	return made
end

local function give(class: string, made: any)
	local list = free[class]
	if not list then
		list = {}
		free[class] = list
	end
	if #list < 900 then
		table.insert(list, made)
	else
		made:Destroy()
	end
end

-- one thing that changes every frame until its time is up
type Live = { age: number, time: number, show: (x: number, age: number) -> (), done: () -> () }
local live: { Live } = {}

local function start(time: number, wait: number, show: (x: number, age: number) -> (), done: () -> ())
	local one: Live = { age = -wait, time = time, show = show, done = done }
	show(0, -wait)
	table.insert(live, one)
end

RunService.PreRender:Connect(function(dt: number)
	local step = dt * pace()
	for i = #live, 1, -1 do
		local one = live[i]
		one.age += step
		if one.age >= one.time then
			one.done()
			table.remove(live, i)
		else
			one.show(math.clamp(one.age / one.time, 0, 1), one.age)
		end
	end
end)

-- off: studs across from the line, as a share of the width; wide: share of the width
type Layer = {
	off: number,
	wide: number,
	colour: Color3,
	clear: number,
	glow: number,
	torn: boolean?,
	texture: string?,
}

-- the thin dark rim outside, the bright core, the coloured body, the torn edge that trails
local function layers(c: Colours): { Layer }
	local level = SlashFx.level()
	local list: { Layer } = {
		{ off = -0.02, wide = 0.16, colour = c.core, clear = 0, glow = c.glow },
		{ off = -0.34, wide = 0.6, colour = c.body, clear = if c.elemental then 0.22 else 0.7, glow = c.glow * 0.6 },
	}
	if level ~= "Low" then
		table.insert(
			list,
			{ off = 0.11, wide = 0.09, colour = c.rim, clear = if c.elemental then 0.15 else 0.6, glow = 0 }
		)
		table.insert(list, {
			off = -0.74,
			wide = 0.4,
			colour = c.deep,
			clear = if c.elemental then 0.4 else 0.82,
			glow = c.glow * 0.3,
			torn = true,
			texture = SlashFx.TEX.torn,
		})
	end
	if level == "High" and c.elemental then
		table.insert(list, { off = 0.28, wide = 0.045, colour = c.body, clear = 0.2, glow = c.glow, torn = true })
		table.insert(list, { off = 0.46, wide = 0.028, colour = c.deep, clear = 0.4, glow = 0.4, torn = true })
	end
	return list
end

-- where the line is at x (0 its tail, 1 its head) and which way is outward there, t is the share of its life
type Shape = (x: number, t: number) -> (Vector3, Vector3)
type Strip = {
	shape: Shape,
	width: number,
	layers: { Layer },
	time: number,
	parts: number,
	wait: number?,
	face: boolean?,
	-- stands all round (a ring): no drawing on and no tail that eats it
	whole: boolean?,
}

local function strip(s: Strip)
	local parts = s.parts
	type Band = { layer: Layer, joints: { Attachment }, beams: { Beam }, tear: { number } }
	local bands: { Band } = {}
	for i, layer in s.layers do
		local band: Band = { layer = layer, joints = {}, beams = {}, tear = {} }
		for k = 0, parts do
			local at = take("Attachment") :: Attachment
			band.joints[k + 1] = at
			band.tear[k + 1] = if layer.torn then 0.25 + math.random() * 1.2 else 1
			if k > 0 then
				local beam = take("Beam") :: Beam
				beam.Attachment0, beam.Attachment1 = band.joints[k], at
				beam.FaceCamera, beam.Segments = s.face == true, 4
				beam.LightInfluence, beam.LightEmission = if layer.glow > 0 then 0 else 0.3, layer.glow
				beam.Brightness, beam.ZOffset = 1 + layer.glow, 0.3 + i * 0.05
				beam.Texture, beam.TextureSpeed = layer.texture or Fx.TEX.brush, 0
				beam.TextureMode, beam.TextureLength = Enum.TextureMode.Stretch, 1
				beam.Color, beam.Enabled = ColorSequence.new(layer.colour), false
				band.beams[k] = beam
			end
		end
		bands[i] = band
	end
	local function show(t: number, age: number)
		local out = math.clamp(age / 0.03, 0, 1)
		-- full for the first 45% of its life, then it thins and the tail runs after the head
		local fade = math.clamp((t - 0.45) / 0.55, 0, 1)
		local head = if s.whole then 1 else 0.6 + 0.4 * out
		local tail = if s.whole then 0 else head * 0.75 * fade ^ 1.5
		for _, band in bands do
			local layer = band.layer
			local points: { Vector3 }, across: { Vector3 }, widths = {}, {}, {}
			for k = 0, parts do
				local share = k / parts
				local x = tail + (head - tail) * share
				local at, way = s.shape(x, t)
				local taper = if s.whole then 1 else math.sin(math.pi * math.clamp(share, 0.02, 0.98) ^ 1.25)
				local tear = band.tear[k + 1]
				across[k + 1] = way
				widths[k + 1] = s.width * layer.wide * 1.35 * taper * tear * (1 - 0.85 * fade ^ 1.5)
				points[k + 1] = at + way * s.width * (layer.off + (if layer.torn then (tear - 0.85) * 0.14 else 0))
			end
			for k, joint in band.joints do
				local along = points[math.min(k + 1, parts + 1)] - points[math.max(k - 1, 1)]
				if along.Magnitude > 1e-4 then
					local way = along.Unit
					local y = across[k] - way * across[k]:Dot(way)
					y = if y.Magnitude > 1e-3
						then y.Unit
						else way:Cross(if math.abs(way.Y) < 0.9 then Vector3.yAxis else Vector3.xAxis).Unit
					joint.CFrame = CFrame.fromMatrix(points[k], way, y)
				end
			end
			local see = layer.clear + (1 - layer.clear) * fade ^ 1.3
			for k, beam in band.beams do
				local curve = (points[k + 1] - points[k]).Magnitude / 3
				beam.CurveSize0, beam.CurveSize1 = curve, curve
				beam.Width0, beam.Width1 = widths[k], widths[k + 1]
				-- the torn layers lose pieces before the rest is gone
				local lost = layer.torn and band.tear[k] < 0.55 and fade > 0.15
				beam.Transparency = NumberSequence.new(if lost then 1 else see)
				beam.Enabled = age >= 0
			end
		end
	end
	start(math.min(s.time, SlashFx.MOST), s.wait or 0, show, function()
		for _, band in bands do
			for _, beam in band.beams do
				beam.Enabled = false
				give("Beam", beam)
			end
			for _, joint in band.joints do
				give("Attachment", joint)
			end
		end
	end)
end

export type Look = {
	race: string?,
	plain: boolean?,
	-- SlashFx.weight, 1 when left out
	weight: number?,
	time: number?,
	wait: number?,
	-- instead of the colours of the race, for a smith's temper or an ability of another element
	colours: Colours?,
}

local function look(o: Look?): (Colours, number, Look)
	local l: Look = o or {}
	return l.colours or SlashFx.colours(l.race, l.plain), l.weight or 1, l
end

local function life(weight: number, given: number?): number
	return math.min(given or (0.2 + 0.065 * weight), SlashFx.MOST)
end

-- a layered slash through places the tip of a weapon really went (at least two, oldest first). out: for each, the way
-- from the hand to the tip
function SlashFx.path(places: { Vector3 }, out: { Vector3 }, width: number, o: Look?)
	if #places < 2 then
		return
	end
	local c, weight, l = look(o)
	local n = #places
	local function shape(x: number): (Vector3, Vector3)
		local f = math.clamp(x, 0, 1) * (n - 1)
		local i = math.min(math.floor(f) + 1, n - 1)
		local share = f - (i - 1)
		local p0, p3 = places[math.max(i - 1, 1)], places[math.min(i + 2, n)]
		local p1, p2 = places[i], places[i + 1]
		-- a curve through every place
		local s2, s3 = share * share, share * share * share
		local at = (
			p1 * 2
			+ (p2 - p0) * share
			+ (p0 * 2 - p1 * 5 + p2 * 4 - p3) * s2
			+ (p1 * 3 - p0 - p2 * 3 + p3) * s3
		) / 2
		local way = out[i]:Lerp(out[i + 1], share)
		return at, if way.Magnitude > 1e-3 then way.Unit else Vector3.yAxis
	end
	strip({
		shape = shape,
		width = width,
		layers = layers(c),
		time = life(weight, l.time),
		parts = math.clamp((n - 1) * 2, 8, 18),
		wait = l.wait,
	})
end

export type Slash = Look & {
	radius: number,
	-- degrees round -Z of cf, 0 straight ahead, positive to the right; the cut lies in the XZ plane of cf
	from: number,
	to: number,
	width: number?,
}

-- a layered arc, for a cut that no blade draws (abilities, a throw, a miss that still should read)
function SlashFx.slash(cf: CFrame, s: Slash)
	local c, weight = look(s)
	local function shape(x: number, t: number): (Vector3, Vector3)
		local turn = math.rad(s.from + (s.to - s.from) * x)
		local ray = cf:VectorToWorldSpace(Vector3.new(math.sin(turn), 0, -math.cos(turn)))
		return cf.Position + ray * s.radius * (1 + 0.07 * t), ray
	end
	strip({
		shape = shape,
		width = s.width or s.radius * (0.16 + 0.1 * weight),
		layers = layers(c),
		time = life(weight, s.time),
		parts = math.clamp(math.ceil(math.abs(s.to - s.from) / 16), 8, 20),
		wait = s.wait,
	})
end

-- a shockwave ring across -Z of cf, opening to radius. On the ground: cf = CFrame.lookAlong(floor, Vector3.yAxis)
function SlashFx.ring(cf: CFrame, radius: number, o: Look?)
	local c, weight, l = look(o)
	local turn = math.random() * 6.28
	local right, up = cf.RightVector, cf.UpVector
	local function shape(x: number, t: number): (Vector3, Vector3)
		local a = turn + x * math.pi * 2
		local ray = right * math.cos(a) + up * math.sin(a)
		return cf.Position + ray * radius * (0.25 + 0.75 * (1 - (1 - t) ^ 3)), ray
	end
	local width = math.clamp(radius * 0.16, 0.35, 1.6) * (0.6 + 0.4 * weight)
	local list: { Layer } = {
		{ off = 0, wide = 0.2, colour = c.core, clear = 0.1, glow = c.glow },
		{ off = -0.3, wide = 0.5, colour = c.body, clear = if c.elemental then 0.4 else 0.75, glow = c.glow * 0.5 },
	}
	if SlashFx.level() ~= "Low" then
		table.insert(list, { off = 0.14, wide = 0.08, colour = c.rim, clear = 0.3, glow = 0 })
	end
	strip({
		shape = shape,
		width = width,
		layers = list,
		time = life(weight, l.time) * 0.85,
		parts = if SlashFx.level() == "Low" then 14 else 22,
		wait = l.wait,
		whole = true,
	})
end

local function line(a: Vector3, b: Vector3, width: number, colour: Color3, glow: number, time: number, wait: number?)
	local way = b - a
	local side = way:Cross(Vector3.yAxis)
	side = if side.Magnitude > 1e-3 then side.Unit else Vector3.xAxis
	-- the needle picture has its own points, so it lies once along the whole line
	local needle = SlashFx.TEX.line ~= Fx.TEX.brush
	strip({
		shape = function(x: number, t: number): (Vector3, Vector3)
			return a + way * (x + 0.12 * t), side
		end,
		width = width,
		layers = { { off = 0, wide = 1, colour = colour, clear = 0.05, glow = glow, texture = SlashFx.TEX.line } },
		time = time,
		parts = if needle then 1 else 4,
		wait = wait,
		face = true,
		whole = needle,
	})
end

local function count(n: number): number
	local level = SlashFx.level()
	n = if level == "Low" then math.ceil(n / 3) elseif level == "Medium" then math.ceil(n * 2 / 3) else n
	return Fx.thin(n)
end

-- leftover streaks parallel to a cut, for heavy blows
function SlashFx.speedLines(at: Vector3, way: Vector3, o: Look?)
	local c, weight, l = look(o)
	local dir = way.Unit
	local side = dir:Cross(workspace.CurrentCamera.CFrame.LookVector)
	side = if side.Magnitude > 1e-3 then side.Unit else Vector3.yAxis
	local OFFS = { -1.2, -0.3, 0.55, 1.4, -2.1, 2.3 }
	for i = 1, count(math.floor(2 + 2.5 * weight)) do
		local off = OFFS[(i - 1) % #OFFS + 1] * weight ^ 0.5
		local long = (6 + math.random() * 6) * weight ^ 0.6
		local mid = at + side * off + dir * (math.random() * 2 - 1)
		line(
			mid - dir * long / 2,
			mid + dir * long / 2,
			(0.09 + math.random() * 0.08) * weight,
			c.body:Lerp(WHITE, 0.4),
			c.glow,
			math.min(l.time or 0.22, SlashFx.MOST),
			(l.wait or 0) + math.random() * 0.05
		)
	end
end

-- a thrust: -Z of cf is the way of the point, from the hand on. length is to where the point ends
function SlashFx.thrust(cf: CFrame, length: number, o: Look?)
	local c, weight, l = look(o)
	local way, from = cf.LookVector, cf.Position
	local time = life(weight, l.time)
	for _, side in { cf.UpVector, cf.RightVector } do
		strip({
			shape = function(x: number, t: number): (Vector3, Vector3)
				return from + way * length * (0.15 + 0.85 * x + 0.1 * t), side
			end,
			width = 0.55 * weight ^ 0.5,
			layers = {
				{ off = 0, wide = 0.28, colour = c.core, clear = 0, glow = c.glow },
				{
					off = 0.3,
					wide = 0.45,
					colour = c.body,
					clear = if c.elemental then 0.3 else 0.72,
					glow = c.glow * 0.5,
				},
				{
					off = -0.3,
					wide = 0.45,
					colour = c.body,
					clear = if c.elemental then 0.3 else 0.72,
					glow = c.glow * 0.5,
				},
				{ off = 0.6, wide = 0.08, colour = c.rim, clear = 0.35, glow = 0 },
			},
			time = time,
			parts = 8,
			wait = l.wait,
		})
	end
	local rings = if SlashFx.level() == "Low" then 1 else 2
	for i = 1, rings do
		SlashFx.ring(cf * CFrame.new(0, 0, -length * (0.35 + 0.35 * i)), (0.7 + 0.5 * i) * weight, {
			race = l.race,
			plain = l.plain,
			colours = l.colours,
			weight = weight * 0.6,
			wait = (l.wait or 0) + 0.02 * (i - 1),
		})
	end
end

-- one or two frames in which the whole picture jumps. Only for your own heavy blows, never more than twice a second
local APART = 0.5
local framedAt = -math.huge
local correction: ColorCorrectionEffect? = nil
function SlashFx.frame(frames: number?)
	local player = Players.LocalPlayer
	if SlashFx.level() == "Low" or (player and player:GetAttribute("Effects") == false) then
		return
	end
	local now = os.clock()
	if now - framedAt < APART / pace() then
		return
	end
	framedAt = now
	local made = correction
	if not made or not made.Parent then
		made = Instance.new("ColorCorrectionEffect")
		made.Name = "SlashFrame"
		made.Parent = Lighting
		correction = made
	end
	local shown = made :: ColorCorrectionEffect
	local two = (frames or 1) >= 2
	start((if two then 4 else 3) / 60, 0, function(_, age: number)
		shown.Enabled = true
		if two and age < 2 / 60 then
			shown.Contrast, shown.Saturation, shown.Brightness = 0.7, -1, 0.1
		elseif age < 2 / 60 then
			shown.Contrast, shown.Saturation, shown.Brightness = 0.22, -0.4, 0.06
		else
			shown.Contrast, shown.Saturation, shown.Brightness = 0.12, -0.2, 0.02
		end
	end, function()
		shown.Enabled = false
	end)
end

-- what flies off an elemental blow, by race
local BITS: { [string]: string } = {
	cindren = "ember",
	forgekin = "ember",
	undra = "drop",
	zephyrin = "leaf",
	terran = "chip",
	felyn = "bristle",
	melodin = "ember",
	umbral = "splinter",
	noxling = "splinter",
}

-- a blow that lands. at is on the skin of who was hit, cut the way the weapon went. far: somebody else's blow
function SlashFx.impact(at: Vector3, cut: Vector3, strength: string, far: boolean?, o: Look?)
	local c, weight, l = look(o)
	local big = strength ~= "light"
	local last = strength == "finisher"
	local scale = weight ^ 0.7 * (if last then 1.4 elseif big then 1.15 else 1)
	local dir = if cut.Magnitude > 1e-3 then cut.Unit else Vector3.xAxis
	local eye = (workspace.CurrentCamera.CFrame.Position - at).Unit
	local across = dir:Cross(eye)
	across = if across.Magnitude > 1e-3 then across.Unit else Vector3.yAxis
	local mid = at + eye * 0.4
	local long = 5.5 * scale
	line(mid - dir * long / 2, mid + dir * long / 2, 0.55 * scale, c.core, c.glow, 0.18, l.wait)
	if big and not far then
		local turned = (across * 0.95 + dir * 0.3).Unit
		line(mid - turned * long * 0.3, mid + turned * long * 0.3, 0.45 * scale, c.core, c.glow, 0.1, l.wait)
		SlashFx.ring(CFrame.lookAlong(mid, eye), 2.6 * scale, {
			colours = c,
			weight = weight * 0.7,
			wait = l.wait,
		})
	end
	-- a star of short lines that leave the place, more of them along the cut
	local spokes = count(if far then 4 elseif big then 11 else 6)
	for i = 1, spokes do
		local a = (i + math.random() * 0.7) * 6.28 / spokes
		local ray = (dir * math.cos(a) * 1.6 + across * math.sin(a)).Unit
		local from = mid + ray * (0.5 + math.random() * 0.5) * scale
		local reach = (1.2 + math.random() * 1.8) * scale
		line(
			from,
			from + ray * reach,
			(0.1 + math.random() * 0.1) * scale,
			if i % 3 == 0 then c.core else c.body,
			c.glow,
			0.12 + math.random() * 0.06,
			l.wait
		)
	end
	local way = CFrame.lookAlong(at, (dir + eye * 0.25 + Vector3.yAxis * 0.2).Unit)
	if c.elemental and not far then
		local kind = BITS[l.race or ""] or "ember"
		Fx.fling(way, kind, c.body, count(if big then 9 else 5), 4.5 * scale, 0.3 * scale, 34, 0.3)
	elseif not far then
		Fx.fling(way, "chip", c.deep, count(if big then 6 else 3), 3.5 * scale, 0.24 * scale, 40, 0.3)
	end
	if big and not far then
		SlashFx.speedLines(at, dir, { colours = c, weight = weight, wait = l.wait })
		SlashFx.frame(if last then 2 else 1)
	end
end

-- the flash of who was hit: white for 0.05 s, then the colour of the race thinning out. One Highlight a victim
local flashes: { [Instance]: { light: Highlight, run: number } } = setmetatable({}, { __mode = "k" }) :: any
function SlashFx.flash(model: Instance, o: Look?)
	local c, weight = look(o)
	-- the drawn body of a creature is its own model inside (MobBody)
	local body = model:FindFirstChild("Body") or model
	local kept = flashes[body]
	if not kept then
		local light = Instance.new("Highlight")
		light.Name = "HitFlash"
		light.OutlineTransparency, light.DepthMode = 1, Enum.HighlightDepthMode.Occluded
		kept = { light = light, run = 0 }
		flashes[body] = kept
	end
	local mine = kept :: { light: Highlight, run: number }
	mine.run += 1
	local run = mine.run
	local light = mine.light
	light.Adornee, light.Parent = body, body
	local white = 0.04 + 0.01 * weight
	local time = math.min(0.14 + 0.05 * weight, SlashFx.MOST)
	start(time, 0, function(_, age: number)
		if mine.run ~= run then
			return
		end
		if age < white then
			light.FillColor, light.FillTransparency = WHITE, 0.1
		else
			light.FillColor = c.body
			light.FillTransparency = 0.45 + 0.55 * math.clamp((age - white) / (time - white), 0, 1)
		end
	end, function()
		if mine.run == run then
			light.Parent = nil
		end
	end)
end

local ghosts: { [BasePart]: { BasePart } } = setmetatable({}, { __mode = "k" }) :: any
local function ghostOf(part: BasePart): BasePart
	local list = ghosts[part]
	if not list then
		list = {}
		ghosts[part] = list
	end
	local found = table.remove(list :: { BasePart })
	if found then
		return found
	end
	local archivable = part.Archivable
	part.Archivable = true
	local copy = part:Clone()
	part.Archivable = archivable
	for _, child in copy:GetChildren() do
		if not child:IsA("SpecialMesh") then
			child:Destroy()
		end
	end
	copy.Anchored, copy.CanCollide, copy.CanQuery, copy.CanTouch = true, false, false, false
	copy.CastShadow, copy.Material, copy.Massless = false, Enum.Material.Neon, true
	if copy:IsA("MeshPart") then
		copy.TextureID = ""
	end
	return copy
end

export type After = Look & { copies: number?, apart: number? }

-- afterimages of a body, for a dash, a dodge or a spin: copies left where it was, one after another
function SlashFx.after(char: Model, o: After?)
	local c = look(o)
	local level = SlashFx.level()
	if level == "Low" then
		return
	end
	local copies = if level == "Medium" then 2 else (o and o.copies) or 3
	local apart = (o and o.apart) or 0.05
	for i = 1, copies do
		task.delay((i - 1) * apart / pace(), function()
			local list: { { from: BasePart, ghost: BasePart } } = {}
			for _, part in char:GetDescendants() do
				if part:IsA("BasePart") and part.Transparency < 0.9 and #list < 16 then
					local ghost = ghostOf(part)
					ghost.CFrame, ghost.Size, ghost.Color = part.CFrame, part.Size, c.body
					table.insert(list, { from = part, ghost = ghost })
				end
			end
			local clear = 0.4 + 0.12 * (i - 1)
			start(0.2, 0, function(x: number)
				for _, one in list do
					one.ghost.Transparency = clear + (1 - clear) * x
					one.ghost.Parent = workspace
				end
			end, function()
				for _, one in list do
					one.ghost.Parent = nil
					local back = ghosts[one.from]
					if back and #back < 4 then
						table.insert(back, one.ghost)
					end
				end
			end)
		end)
	end
end

local EARTH = Color3.fromRGB(112, 98, 82)
local rocks: { BasePart } = {}
local marks: { BasePart } = {}

local function loose(list: { BasePart }, name: string): BasePart
	local found = table.remove(list)
	if found then
		return found
	end
	local made = Instance.new("Part")
	made.Name = name
	made.Anchored, made.CanCollide, made.CanQuery, made.CanTouch = true, false, false, false
	made.CastShadow = false
	return made
end

export type Crack = Look & {
	-- how long it all stays, at most MOST unless said
	stay: number?,
}

-- the ground split under a heavy blow, with a shockwave, rocks that jump out of it and dust. at is near the floor,
-- size about the radius in studs (4 for a heavy swing, 9 for a slam). false when there is no floor under it
function SlashFx.crack(at: Vector3, size: number, o: Crack?): boolean
	local c, weight = look(o)
	local hit = workspace:Raycast(at + Vector3.new(0, 1, 0), Vector3.new(0, -7, 0), Fx.groundOnly(nil))
	if not hit then
		return false
	end
	local floor = hit.Position
	local ground = if hit.Instance:IsA("Terrain") then EARTH else hit.Instance.Color
	local stay = (o and o.stay) or SlashFx.MOST
	local mark = loose(marks, "Crack")
	local decal = mark:FindFirstChildOfClass("Decal") or Instance.new("Decal")
	mark.Transparency, decal.Face, decal.Parent = 1, Enum.NormalId.Top, mark
	decal.Texture = `rbxassetid://{OWNED[if size < 6 then "crack_small" else "crack_mid"]}`
	decal.Color3 = ground:Lerp(BLACK, 0.72)
	mark.Size = Vector3.new(size * 1.7, 0.05, size * 1.7)
	mark.CFrame = CFrame.new(floor + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, math.random() * 6.28, 0)
	start(stay, 0, function(x: number)
		decal.Transparency = math.clamp((x - 0.55) / 0.45, 0, 1)
		mark.Parent = workspace
	end, function()
		mark.Parent = nil
		table.insert(marks, mark)
	end)
	local n = count(math.floor(5 + 4 * weight))
	for i = 1, n do
		local a = (i + math.random() * 0.6) * 6.28 / n
		local out = Vector3.new(math.cos(a), 0, math.sin(a))
		local big = (0.35 + math.random() * 0.55) * weight ^ 0.6 * math.clamp(size / 5, 0.7, 1.6)
		local rock = loose(rocks, "Rock")
		rock.Size = Vector3.new(big, big * 0.7, big * 1.2)
		rock.Color, rock.Material = ground, hit.Material
		local foot = floor + out * size * (0.4 + math.random() * 0.4)
		local tilt = CFrame.Angles(math.random() * 1.4 - 0.7, math.random() * 6.28, math.random() * 1.4 - 0.7)
		local rise = (0.5 + math.random() * 1.3) * weight
		start(stay, 0, function(x: number)
			-- up and out, then back into the ground
			local up = math.sin(math.pi * math.min(x * 1.15, 1)) * rise
			rock.CFrame = CFrame.new(foot + out * x * size * 0.25 + Vector3.new(0, up - big * 0.3, 0)) * tilt
			rock.Transparency = math.clamp((x - 0.8) / 0.2, 0, 1)
			rock.Parent = workspace
		end, function()
			rock.Parent = nil
			table.insert(rocks, rock)
		end)
	end
	SlashFx.ring(CFrame.lookAlong(floor + Vector3.new(0, 0.2, 0), Vector3.yAxis), size * 1.15, {
		colours = c,
		weight = weight,
	})
	if SlashFx.level() ~= "Low" then
		Fx.dust(floor, size * 0.7, ground:Lerp(WHITE, 0.25), 0.25, count(6))
	end
	if c.elemental then
		local way = CFrame.lookAlong(floor + Vector3.new(0, 0.3, 0), Vector3.yAxis)
		local kind = BITS[(o and o.race) or ""] or "ember"
		Fx.fling(way, kind, c.body, count(8), size * 0.8, 0.35 * weight, 55, 0.3)
	end
	return true
end

return SlashFx
