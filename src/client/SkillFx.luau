--!strict
-- everything a move throws into the world: slashes, sparks, fire and runes
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local FxMesh = require(Shared.FxMesh)
local Moves = require(Shared.Data.Moves)

local FEET = 2.8
local EMBER = Color3.fromRGB(255, 112, 36)
local GOLD = Color3.fromRGB(255, 206, 110)
local CHAR = Color3.fromRGB(52, 34, 30)
-- flat strokes of the runes burned into the ground: x, z, width, length, turn
local RUNES = {
	{ { 0, 0, 0.3, 2.6, 0 }, { 0.5, -0.5, 0.3, 1.5, -45 }, { 0.5, 0.5, 0.3, 1.5, 45 } },
	{ { -0.5, 0, 0.3, 2.6, 0 }, { 0.5, 0, 0.3, 2.6, 0 }, { 0, 0, 0.3, 1.6, 45 } },
	{ { 0, 0, 0.3, 2.6, 0 }, { 0, -0.7, 1.7, 0.3, 0 }, { 0, 0.4, 1.1, 0.3, 0 } },
}

local Fx = {}
Fx.PALE = Color3.fromRGB(230, 215, 255)
-- effect textures v2, white so the emitter colour tints them (art/fx_textures_v2.py, ids in art/out/ids_weapons_v2.json)
Fx.TEX = {
	streak = "rbxassetid://76010056895175",
	spark = "rbxassetid://99095404172095",
	flare = "rbxassetid://76202895184569",
	wisp = "rbxassetid://84454343674612",
	ring = "rbxassetid://123541174507342",
	-- v4 (art/fx_fire_v4.py): the first three are 4x4 moving pictures, blast and flame carry their own colours
	blast = "rbxassetid://94210030034105",
	flame = "rbxassetid://124691413836035",
	puff = "rbxassetid://80829920443928",
	burst = "rbxassetid://85969908578469",
	scorch = "rbxassetid://137877100226130",
	-- hairs across a beam, the same all along it (art/fx_trail_v4.py)
	brush = "rbxassetid://136086340894632",
}

function Fx.neon(size: Vector3, cf: CFrame, color: Color3, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	if shape then
		p.Shape = shape
	end
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = Enum.Material.Neon
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Parent = workspace
	return p
end

-- a ray that looks for the ground and goes through everybody who stands on it
function Fx.groundOnly(caster: Model?): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.RespectCanCollide = true
	local through: { Instance } = if caster then { caster } else {}
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(through, player.Character)
		end
	end
	for _, name in { "Dummies", "Mobs", "Npcs", "Fields", "Performer" } do
		local found = workspace:FindFirstChild(name)
		if found then
			table.insert(through, found)
		end
	end
	params.FilterDescendantsInstances = through
	return params
end

-- after is the wait before it starts; both follow the lab's slow motion here, so do not divide them by c.speed
function Fx.fade(p: BasePart, time: number, goal: { [string]: any }, after: number?)
	goal.Transparency = 1
	-- never set in the main game
	local speed = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local wait = (after or 0) / speed
	time /= speed
	local info = TweenInfo.new(time, Enum.EasingStyle.Quart, Enum.EasingDirection.Out, 0, false, wait)
	TweenService:Create(p, info, goal):Play()
	Debris:AddItem(p, time + wait)
end

function Fx.sparks(position: Vector3, color: Color3, count: number, speed: number)
	local anchor = Fx.neon(Vector3.one * 0.2, CFrame.new(position), color)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = Fx.TEX.spark
	e.Color = ColorSequence.new(Fx.PALE, color)
	e.LightEmission = 1
	e.Size = NumberSequence.new(1.4, 0)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.Lifetime = NumberRange.new(0.25, 0.6)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Drag = 4
	e.Rate = 0
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, 1)
end

-- a Blender mesh in the world, or nil when the meshes are not in this place
function Fx.mesh(name: string, cf: CFrame, scale: Vector3 | number, color: Color3, material: Enum.Material?): MeshPart?
	return FxMesh.make(name, cf, scale, color, material)
end

-- tweens a mesh so its own origin ends at cf with the given scale, and fades it out
function Fx.morph(p: BasePart, name: string, cf: CFrame, scale: Vector3 | number, time: number, after: number?)
	local at, size = FxMesh.fit(name, cf, scale)
	Fx.fade(p, time, { CFrame = at, Size = size }, after)
end

Fx.fit = FxMesh.fit
Fx.has = FxMesh.has

-- one short burst from a hidden anchor; every v2 effect below is built from this, a handful of particles each
local function emit(
	at: CFrame,
	texture: string,
	color: ColorSequence,
	count: number,
	size: NumberSequence,
	life: number,
	speed: number,
	setup: ((ParticleEmitter) -> ())?
)
	local anchor = Fx.neon(Vector3.one * 0.2, at, Color3.new(1, 1, 1))
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = texture
	e.Color = color
	e.LightEmission = 1
	e.LightInfluence = 0
	e.Size = size
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.6, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(life * 0.8, life)
	e.Speed = NumberRange.new(speed * 0.5, speed)
	e.Rotation = NumberRange.new(0, 360)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rate = 0
	if setup then
		setup(e)
	end
	-- never set in the main game
	local pace = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	e.TimeScale = pace
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, life / pace + 0.2)
end

-- the star of the sword-and-star motif blooming for a moment
-- the engine draws a particle about twice as wide as its Size. Above this a bigger number adds only a little, or the
-- light of one blow covers the bodies it stands between
local function tame(size: number, from: number): number
	return if size > from then from + (size - from) * 0.2 else size
end

function Fx.flare(position: Vector3, color: Color3, size: number, time: number)
	size = tame(size, 3)
	emit(
		CFrame.new(position),
		Fx.TEX.flare,
		ColorSequence.new(Color3.new(1, 1, 1), color),
		1,
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.3),
			NumberSequenceKeypoint.new(0.2, size),
			NumberSequenceKeypoint.new(1, size * 0.5),
		}),
		time,
		0,
		function(e)
			e.Rotation = NumberRange.new(-12, 12)
			e.RotSpeed = NumberRange.new(-40, 40)
			e.ZOffset = 1
		end
	)
end

-- soft smoke wisps drifting up and out
function Fx.wisps(position: Vector3, color: Color3, count: number, size: number, rise: number)
	size = tame(size, 2)
	emit(
		CFrame.new(position),
		Fx.TEX.wisp,
		ColorSequence.new(color),
		count,
		NumberSequence.new(size * 0.6, size * 1.4),
		0.9,
		rise,
		function(e)
			e.LightEmission = 0.3
			e.Drag = 3
			-- a dozen of them lie on top of each other, and who stands behind has to stay readable
			e.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.45),
				NumberSequenceKeypoint.new(0.4, 0.62),
				NumberSequenceKeypoint.new(1, 1),
			})
			e.RotSpeed = NumberRange.new(-60, 60)
			e.SpreadAngle = Vector2.new(70, 70)
			e.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.4),
				NumberSequenceKeypoint.new(0.5, 0.6),
				NumberSequenceKeypoint.new(1, 1),
			})
		end
	)
end

-- a flat shock ring texture growing over the ground
function Fx.shockDecal(position: Vector3, color: Color3, size: number, time: number)
	emit(
		CFrame.new(position + Vector3.new(0, 0.25, 0)),
		Fx.TEX.ring,
		ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.35), color),
		1,
		NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.2), NumberSequenceKeypoint.new(1, size * 2) }),
		time,
		0.01,
		function(e)
			-- lying flat: it faces along its (upward) velocity
			e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
			e.SpreadAngle = Vector2.zero
			-- it lies over the warnings of the enemies: they must show through, so it hardly adds light
			e.LightEmission = 0.35
			e.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.45),
				NumberSequenceKeypoint.new(0.5, 0.65),
				NumberSequenceKeypoint.new(1, 1),
			})
			e.EmissionDirection = Enum.NormalId.Top
			e.Rotation = NumberRange.new(0, 360)
		end
	)
end

local WHITE = Color3.new(1, 1, 1)

-- a moving picture: 4x4 frames that play once over the life of each particle
local function moving(e: ParticleEmitter)
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	e.FlipbookStartRandom = false
end

local function steady(clear: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, clear),
		NumberSequenceKeypoint.new(0.8, clear),
		NumberSequenceKeypoint.new(1, 1),
	})
end

-- an explosion: white hot, then rolling fire, then soot. size is how wide it gets in studs
function Fx.blast(position: Vector3, size: number, time: number, count: number?)
	local n = count or 1
	emit(
		CFrame.new(position),
		Fx.TEX.blast,
		ColorSequence.new(WHITE),
		n,
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.42),
			NumberSequenceKeypoint.new(0.15, size * 0.56),
			NumberSequenceKeypoint.new(1, size * 0.66),
		}),
		time,
		if n > 1 then size * 1.1 else 0.01,
		function(e)
			moving(e)
			e.Transparency = steady(0)
			e.LightEmission = 0.15
			e.Drag = 6
			e.RotSpeed = NumberRange.new(-14, 14)
		end
	)
end

-- makes an emitter that is on all the time throw the same flames
function Fx.asFlame(e: ParticleEmitter, size: number)
	moving(e)
	e.Texture, e.Color = Fx.TEX.flame, ColorSequence.new(WHITE)
	e.Size =
		NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.6), NumberSequenceKeypoint.new(1, size * 0.8) })
	e.Transparency = steady(0.08)
	e.LightEmission, e.LightInfluence = 0.45, 0
	e.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
	e.Rotation, e.RotSpeed = NumberRange.new(-14, 14), NumberRange.new(0)
end

-- a flame that stands on a point and licks upward; count of them side by side make a fire. high is in studs
function Fx.flames(position: Vector3, high: number, time: number, count: number?, width: number?)
	local n = count or 1
	for i = 1, n do
		-- no two alike, and the smaller ones lean out: together they are one fire
		local tall = high * (if i == 1 then 1 else 0.5 + math.random() * 0.4)
		local a, r = math.random() * 6.28, if i == 1 then 0 else (width or high * 0.4) * 0.5
		emit(
			CFrame.new(position + Vector3.new(math.cos(a) * r, tall * 0.36, math.sin(a) * r)),
			Fx.TEX.flame,
			ColorSequence.new(WHITE),
			1,
			NumberSequence.new({ NumberSequenceKeypoint.new(0, tall * 0.5), NumberSequenceKeypoint.new(1, tall * 0.62) }),
			time * (0.75 + math.random() * 0.45),
			tall * 0.4,
			function(e)
				moving(e)
				e.Transparency = steady(0.04)
				e.LightEmission = 0.45
				e.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
				e.Rotation = NumberRange.new(-16, 16)
				e.EmissionDirection = Enum.NormalId.Top
				e.SpreadAngle = Vector2.new(12, 12)
			end
		)
	end
end

-- fire thrown along -Z of cf, like out of a nozzle
function Fx.jet(cf: CFrame, count: number, size: number, speed: number, spread: number, time: number)
	emit(
		cf,
		Fx.TEX.blast,
		ColorSequence.new(WHITE),
		count,
		NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.25), NumberSequenceKeypoint.new(1, size * 0.62) }),
		time,
		speed,
		function(e)
			moving(e)
			e.Transparency = steady(0.05)
			e.LightEmission = 0.3
			e.EmissionDirection = Enum.NormalId.Front
			e.SpreadAngle = Vector2.new(spread, spread)
			e.Drag = 5
		end
	)
end

-- dust that rolls away over the ground on all sides: the push of a blow, without drawing a circle
function Fx.dust(position: Vector3, size: number, color: Color3, time: number, count: number)
	for i = 1, count do
		local out = CFrame.new(position + Vector3.new(0, size * 0.05, 0))
			* CFrame.Angles(0, (i + math.random() * 0.8) * 6.28 / count, 0)
			* CFrame.Angles(0.12 + math.random() * 0.2, 0, 0)
			* CFrame.new(0, 0, -size * 0.12)
		-- wide and thin, so the clouds run into each other: small and solid they are cotton balls
		local s = size * (0.24 + math.random() * 0.16)
		emit(
			out,
			Fx.TEX.puff,
			ColorSequence.new(color:Lerp(WHITE, 0.05), color:Lerp(Color3.new(), 0.12)),
			1,
			NumberSequence.new({
				NumberSequenceKeypoint.new(0, s * 0.5),
				NumberSequenceKeypoint.new(0.3, s),
				NumberSequenceKeypoint.new(1, s * 1.3),
			}),
			time * (0.8 + math.random() * 0.4),
			size * 3.6,
			function(e)
				moving(e)
				e.Transparency = steady(0.62)
				e.LightEmission, e.LightInfluence = 0, 0.9
				e.Squash = NumberSequence.new(-0.35)
				e.EmissionDirection = Enum.NormalId.Front
				e.SpreadAngle = Vector2.zero
				e.Rotation = NumberRange.new(-30, 30)
				e.RotSpeed = NumberRange.new(-20, 20)
				e.Drag = 5
			end
		)
	end
end

-- slow smoke that climbs away from a place
function Fx.plume(position: Vector3, size: number, color: Color3, time: number, count: number, width: number)
	for _ = 1, count do
		local a, r = math.random() * 6.28, math.sqrt(math.random()) * width * 0.5
		emit(
			CFrame.new(position + Vector3.new(math.cos(a) * r, size * 0.2, math.sin(a) * r)),
			Fx.TEX.puff,
			ColorSequence.new(color:Lerp(WHITE, 0.1), color),
			1,
			NumberSequence.new(size * 0.35, size * 0.75),
			time * (0.7 + math.random() * 0.5),
			size * 1.6,
			function(e)
				moving(e)
				e.Transparency = steady(0.55)
				e.LightEmission, e.LightInfluence = 0, 0.9
				e.EmissionDirection = Enum.NormalId.Top
				e.SpreadAngle = Vector2.new(18, 18)
				e.Rotation = NumberRange.new(-40, 40)
				e.RotSpeed = NumberRange.new(-15, 15)
				e.Drag = 1.6
			end
		)
	end
end

-- the white splintered star of a blow that lands: there for a blink, never the same way round
function Fx.burstStar(position: Vector3, size: number, color: Color3, time: number)
	emit(
		CFrame.new(position),
		Fx.TEX.burst,
		ColorSequence.new(WHITE, color),
		1,
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.35),
			NumberSequenceKeypoint.new(0.25, size * 0.6),
			NumberSequenceKeypoint.new(1, size * 0.3),
		}),
		time,
		0,
		function(e)
			e.ZOffset = 1.5
			e.Transparency = steady(0)
		end
	)
end

-- a mark burnt into the ground. glow above 0 makes it hot instead of black
function Fx.scorch(position: Vector3, size: number, color: Color3, time: number, glow: number?)
	emit(
		CFrame.new(position + Vector3.new(0, 0.12, 0)),
		Fx.TEX.scorch,
		ColorSequence.new(color),
		1,
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.35),
			NumberSequenceKeypoint.new(0.06, size * 0.7),
			NumberSequenceKeypoint.new(1, size * 0.72),
		}),
		time,
		0.01,
		function(e)
			e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
			e.EmissionDirection = Enum.NormalId.Top
			e.SpreadAngle = Vector2.zero
			e.LightEmission, e.LightInfluence = glow or 0, if glow then 0 else 1
			e.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.1),
				NumberSequenceKeypoint.new(0.6, 0.25),
				NumberSequenceKeypoint.new(1, 1),
			})
		end
	)
end

-- streaks of light thrown along a direction, for slashes
function Fx.streaks(cf: CFrame, color: Color3, count: number, length: number)
	-- the star pressed flat along its way. TEX.streak is a wide crescent, a few of those are a white blot
	local size = length * 0.22
	emit(
		cf,
		Fx.TEX.spark,
		ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.5), color),
		count,
		NumberSequence.new({ NumberSequenceKeypoint.new(0, size), NumberSequenceKeypoint.new(1, size * 0.3) }),
		0.3,
		length * 10,
		function(e)
			e.Orientation = Enum.ParticleOrientation.VelocityParallel
			e.EmissionDirection = Enum.NormalId.Front
			e.Rotation = NumberRange.new(0)
			e.Squash = NumberSequence.new(1.8)
			e.LightEmission = 0.5
			e.SpreadAngle = Vector2.new(35, 35)
			e.Drag = 6
		end
	)
end

-- a hit that lands: a four-point star pops toward the camera and a flare blooms behind it
function Fx.hitStar(position: Vector3, color: Color3, big: boolean?)
	local s = if big then 1.25 else 0.8
	Fx.flare(position, color, if big then 9 else 6, 0.22)
	local camera = workspace.CurrentCamera
	if not (camera and FxMesh.has("fx2_star4")) then
		return
	end
	local facing = CFrame.lookAt(position, camera.CFrame.Position) * CFrame.Angles(0, 0, math.random() * 0.8 - 0.4)
	local p = FxMesh.make("fx2_star4", facing, s * 0.35, Color3.new(1, 1, 1))
	if p then
		p.Transparency = 0.05
		Fx.morph(p, "fx2_star4", facing * CFrame.Angles(0, 0, 0.6), s, 0.2)
	end
end

-- a ground shock: the v2 ring mesh with its shards, and the flat ring texture under it
function Fx.shock(position: Vector3, size: number, color: Color3, time: number): boolean
	Fx.shockDecal(position, color, size, time)
	Fx.wave(position, size, color:Lerp(Color3.new(), 0.5), color, color:Lerp(Color3.new(1, 1, 1), 0.7), time)
	return true
end

-- one swept blade of light: the outer edge in colour, a pale core inside, sweeping across as it fades
-- one plain cut in the colour of the move; tilt rolls the plane it lies in
function Fx.arc(
	cf: CFrame,
	radius: number,
	tilt: number,
	color: Color3,
	thickness: number,
	travel: Vector3?,
	time: number,
	inside: Color3?
)
	Fx.slash(cf * CFrame.Angles(0, 0, math.rad(tilt)), {
		radius = radius,
		width = radius * 0.12 + thickness * 0.35,
		from = 88,
		to = -80,
		deep = color:Lerp(Color3.new(), 0.45),
		body = color,
		edge = inside or Fx.PALE,
		time = time,
		stay = time * 0.25,
		travel = travel,
	})
end

-- a cut drawn into the air: a thin bright edge with the colour thinning out behind it, pointed at both ends. It runs
-- with the blade from one angle to the other, stands a moment and is then wiped off from its beginning.
-- -Z of cf is angle 0, X is 90 degrees, the cut lies in the XZ plane
export type Slash = {
	radius: number,
	width: number,
	from: number,
	to: number,
	-- the far edge, the body and the thin line in front
	deep: Color3,
	body: Color3,
	edge: Color3,
	time: number,
	-- seconds until it is drawn and seconds it stands; both are part of time
	draw: number?,
	stay: number?,
	-- how much it is see-through, 0 to 1, and how much it glows
	clear: number?,
	glow: number?,
	-- how far the band leans out of its plane in degrees, so it can be seen from the side as well
	lean: number?,
	-- how much it grows until it is gone, 0.05 is five percent
	grow: number?,
	travel: Vector3?,
	-- the share of the radius it starts from when it opens like a wave, 1 when left out
	open: number?,
}
local STROKES = {
	-- width, transparency, glow, in front by
	{ 1, 0.74, 0.35, 0 },
	{ 0.76, 0.62, 0.45, 0.15 },
	{ 0.52, 0.42, 0.6, 0.3 },
	{ 0.2, 0.08, 0.8, 0.5 },
}
-- one piece for so many degrees: longer ones show their corners
local PIECE = 15
-- effects that run with a blade whose own ribbon is drawn (BladeTrail): their cut stands back behind it, or one blow
-- would have two shapes. Casts sets it for the thread an effect starts in
Fx.traced = setmetatable({}, { __mode = "k" }) :: { [thread]: boolean }
local BEHIND = 0.45

type Joint = { at: Attachment, width: number }
type Band = { joints: { Joint }, beams: { Beam }, look: { number } }

-- the brush fades out at both sides, so a stroke is laid on wider than it looks
local SOFT = 1.35

function Fx.slash(cf: CFrame, s: Slash)
	local anchor = Fx.neon(Vector3.one * 0.05, cf, s.body)
	anchor.Transparency, anchor.Name = 1, "Slash"
	local bands: { Band } = {}
	local PARTS = math.clamp(math.ceil(math.abs(s.to - s.from) / PIECE), 7, 18)
	local glow, clear = s.glow or 1, s.clear or 0
	-- rings, waves and what flies off are shapes of their own
	local back = Fx.traced[coroutine.running()] == true and not s.open and not s.travel
	if back then
		glow, clear = glow * 0.6, math.max(clear, BEHIND)
	end
	for i, look in STROKES do
		if back and i == #STROKES then
			break
		end
		local band: Band = { joints = {}, beams = {}, look = look }
		local colour = if i == 1 then s.deep elseif i < #STROKES then s.body else s.edge
		for k = 0, PARTS do
			local at = Instance.new("Attachment")
			at.Parent = anchor
			band.joints[k + 1] = { at = at, width = 0 }
			if k > 0 then
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = band.joints[k].at, at
				beam.FaceCamera, beam.Segments = false, 5
				beam.LightInfluence, beam.LightEmission = 0, look[3] * (if i == #STROKES then 1 else glow)
				beam.Color, beam.ZOffset = ColorSequence.new(colour), look[4]
				beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
				beam.Parent = anchor
				band.beams[k] = beam
			end
		end
		bands[i] = band
	end
	local pace = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local draw, stay = s.draw or 0.05, s.stay or 0.06
	local gone = math.max(s.time - draw - stay, 0.05)
	local lean = math.rad(s.lean or 32)
	local passed = 0
	local function place()
		local out = math.clamp(passed / draw, 0, 1)
		local fade = math.clamp((passed - draw - stay) / gone, 0, 1)
		-- the first picture already shows most of it, a blow is over in two frames
		local head = s.from + (s.to - s.from) * (0.55 + 0.45 * out)
		local tail = s.from + (s.to - s.from) * 0.8 * fade ^ 1.5
		local radius = s.radius * (1 + (s.grow or 0.06) * (1 - (1 - fade) ^ 2))
		if s.open then
			radius = s.radius * (s.open + (1 - s.open) * (1 - (1 - math.min(passed / s.time, 1)) ^ 3))
		end
		local thin = 1 - 0.75 * fade
		local step = math.rad(head - tail) / PARTS
		if s.travel then
			anchor.CFrame = cf + s.travel * (passed / s.time)
		end
		for _, band in bands do
			local points, across = {}, {}
			for k = 0, PARTS do
				local angle = math.rad(tail) + step * k
				local ray = Vector3.new(math.sin(angle), 0, -math.cos(angle))
				local width = s.width * band.look[1] * SOFT * thin * math.sin(math.pi * (k / PARTS) ^ 1.25)
				band.joints[k + 1].width = width
				across[k + 1] = ray * math.cos(lean) + Vector3.yAxis * math.sin(lean)
				-- the outer edge stays on the circle, whatever the width
				points[k + 1] = ray * radius - across[k + 1] * width / 2
			end
			for k, joint in band.joints do
				local along = points[math.min(k + 1, PARTS + 1)] - points[math.max(k - 1, 1)]
				if along.Magnitude > 1e-4 then
					joint.at.CFrame = CFrame.fromMatrix(points[k], along.Unit, across[k])
				end
			end
			local see = clear + (1 - clear) * band.look[2]
			see = see + (1 - see) * fade ^ 1.6
			for k, beam in band.beams do
				local curve = (points[k + 1] - points[k]).Magnitude * 0.34
				beam.Width0, beam.Width1 = band.joints[k].width, band.joints[k + 1].width
				beam.CurveSize0, beam.CurveSize1 = curve, curve
				beam.Transparency = NumberSequence.new(see)
			end
		end
	end
	place()
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * pace
		if passed >= s.time or not anchor.Parent then
			link:Disconnect()
			anchor:Destroy()
			return
		end
		place()
	end)
end

-- a wave that runs out over the ground: two low arcs that follow each other round, open and thin
function Fx.wave(at: Vector3, size: number, deep: Color3, body: Color3, edge: Color3, time: number)
	local turn = math.random() * 360
	for i = 0, 1 do
		local from = turn + i * 180
		Fx.slash(CFrame.new(at + Vector3.new(0, 0.12, 0)), {
			radius = size * (1 - i * 0.04),
			width = math.clamp(size * 0.16, 0.7, 2),
			from = from,
			to = from + 225,
			deep = deep,
			body = body,
			edge = edge,
			time = time,
			stay = time * 0.25,
			clear = 0.15,
			lean = 14,
			open = 0.3,
		})
	end
end

-- a thin circle of light across cf, not quite closed. open says how wide it starts, above 1 it falls shut
function Fx.halo(cf: CFrame, radius: number, width: number, colour: Color3, time: number, open: number, wait: number?)
	local turn = math.random() * 360
	Fx.slash(cf, {
		radius = radius,
		width = width,
		from = turn,
		to = turn + 340,
		deep = colour:Lerp(Color3.new(), 0.45),
		body = colour,
		edge = colour:Lerp(Color3.new(1, 1, 1), 0.7),
		time = time + (wait or 0),
		stay = time * 0.35 + (wait or 0),
		lean = 40,
		open = open,
	})
end

-- a feather of light: it leaves root along way and bends away from over. looks are the far edge, the body, the near edge
function Fx.feather(
	root: Vector3,
	way: Vector3,
	over: Vector3,
	long: number,
	wide: number,
	time: number,
	looks: { Color3 }
)
	local bend = long * 0.95
	Fx.slash(CFrame.fromMatrix(root - over * bend, way, (-over):Cross(way), -over), {
		radius = bend,
		width = wide,
		from = 0,
		to = 62,
		deep = looks[1],
		body = looks[2],
		edge = looks[3],
		time = time,
		draw = 0.1,
		stay = 0.16,
		lean = 8,
		grow = 0.12,
		travel = Vector3.yAxis * 1.4,
	})
end

-- where a burn bites: a lick of fire on the body, small, it comes every second
function Fx.lick(position: Vector3)
	Fx.flames(position - Vector3.new(0, 0.6, 0), 3, 0.5, 2, 1.4)
end

function Fx.ring(position: Vector3, size: number, color: Color3, time: number)
	Fx.wave(position, size, color:Lerp(Color3.new(), 0.4), color, color:Lerp(Color3.new(1, 1, 1), 0.6), time)
end

local function flame(parent: Instance, size: number, rise: number, rate: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = "Flame"
	Fx.asFlame(e, size)
	e.Lifetime = NumberRange.new(0.4, 0.75)
	e.Speed = NumberRange.new(rise * 0.15, rise * 0.35)
	e.SpreadAngle = Vector2.new(14, 14)
	e.EmissionDirection = Enum.NormalId.Top
	e.Rate = rate
	e.Parent = parent
	return e
end

-- fire that flares up on the ground, burns for a moment and goes out
local function blaze(position: Vector3, size: number, burst: number, time: number)
	local anchor = Fx.neon(Vector3.new(1.5, 0.2, 1.5), CFrame.new(position), EMBER)
	anchor.Transparency = 1
	local e = flame(anchor, size, 9, 14)
	e:Emit(burst)
	task.delay(time, function()
		e.Enabled = false
	end)
	Debris:AddItem(anchor, time + 0.8)
end

local function smoke(position: Vector3, count: number, size: number)
	Fx.plume(position, size, Color3.fromRGB(96, 82, 76), 1.2, math.ceil(count * 0.5), 4)
end

local function flash(position: Vector3, range: number, time: number)
	local anchor = Fx.neon(Vector3.one * 0.2, CFrame.new(position), EMBER)
	anchor.Transparency = 1
	local light = Instance.new("PointLight")
	-- kept short and soft so a burst lights the caster's spot, not the street (no overwhelming lights)
	light.Color, light.Range, light.Brightness = EMBER, math.min(range, 20), 3.5
	light.Parent = anchor
	TweenService:Create(light, TweenInfo.new(time), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time)
end

local function rune(at: CFrame, strokes: { { number } }, scale: number, time: number)
	for _, s in strokes do
		local cf = at * CFrame.new(s[1] * scale, 0, s[2] * scale) * CFrame.Angles(0, math.rad(s[5]), 0)
		local p = Fx.neon(Vector3.new(s[3] * scale, 0.12, s[4] * scale), cf, GOLD)
		Fx.fade(p, 0.6, { Color = EMBER }, time)
	end
end

-- the sweep runs right to left with the blade and leaves a half circle of fire as wide as the real hit
local function emberCleave(root: BasePart, reach: number)
	local radius = Moves.emberCleave.range * reach
	local cf = root.CFrame
	local waist = cf * CFrame.new(0, -0.2, 0)
	Fx.arc(waist, radius * 0.72, 4, EMBER, 4.2, nil, 0.45, GOLD)
	Fx.arc(waist * CFrame.new(0, -0.8, 0), radius * 0.5, -3, Color3.fromRGB(214, 56, 20), 2.6, nil, 0.4, EMBER)
	flash((cf * CFrame.new(0, 0, -radius * 0.5)).Position, radius * 2.2, 0.5)
	local steps = 16
	for i = 0, steps do
		local turn = CFrame.Angles(0, math.rad(-88 + 176 * i / steps), 0)
		task.delay(i * 0.009, function()
			local line = cf * turn
			blaze((line * CFrame.new(0, -FEET, -radius * 0.9)).Position, 3.4, 5, 0.7)
			if i % 2 == 0 then
				blaze((line * CFrame.new(0, -FEET, -radius * 0.55)).Position, 2.4, 3, 0.35)
			end
		end)
	end
end

-- a spear of fire that flies the full length of the hit
local function flarebrand(root: BasePart, reach: number)
	local shape = Moves.flarebrand.shape
	local length = (if shape.kind == "line" then shape.front else Moves.flarebrand.range) * reach
	local cf = root.CFrame * CFrame.new(0, 0.6, 0)
	local time = 0.22
	local from, to = cf * CFrame.new(0, 0, -4), cf * CFrame.new(0, 0, -length + 2)
	local travel = TweenInfo.new(time, Enum.EasingStyle.Linear)
	for _, layer in { { 1.1, 9, GOLD, 0 }, { 2.2, 7, EMBER, 0.45 } } :: { any } do
		local spear = Fx.neon(Vector3.new(layer[1], layer[1], layer[2]), from, layer[3], Enum.PartType.Block)
		local tip = Instance.new("SpecialMesh")
		tip.MeshType = Enum.MeshType.Sphere
		tip.Parent = spear
		spear.Transparency = layer[4]
		TweenService:Create(spear, travel, { CFrame = to }):Play()
		if layer[3] == EMBER then
			flame(spear, 3.6, 5, 220)
			local light = Instance.new("PointLight")
			light.Color, light.Range, light.Brightness = EMBER, 12, 2.5
			light.Parent = spear
		end
		task.delay(time, function()
			for _, d in spear:GetChildren() do
				if d:IsA("ParticleEmitter") then
					d.Enabled = false
				end
			end
			spear.Transparency = 1
		end)
		Debris:AddItem(spear, time + 0.8)
	end
	Fx.ring((cf * CFrame.new(0, -FEET, -2)).Position, 5, EMBER, 0.3)
	local steps = 9
	for i = 1, steps do
		task.delay(time * i / steps, function()
			blaze((cf * CFrame.new(0, -FEET - 0.6, -length * i / steps)).Position, 2.8, 5, 0.6)
		end)
	end
	task.delay(time, function()
		Fx.sparks(to.Position, EMBER, 50, 34)
		flash(to.Position, 20, 0.35)
	end)
end

-- the slam burns a circle of runes into the ground; a bigger blast wakes a second circle
local function cinderfall(root: BasePart, reach: number)
	local radius = Moves.cinderfall.range * reach
	local floor = root.CFrame * CFrame.new(0, -FEET, 0)
	local at = floor.Position
	flash(at + Vector3.new(0, 4, 0), radius * 2.5, 0.8)
	Fx.ring(at, radius, EMBER, 0.6)
	task.delay(0.07, Fx.ring, at, radius * 0.75, GOLD, 0.5)
	local ball = Fx.neon(Vector3.one * 3, CFrame.new(at), GOLD, Enum.PartType.Ball)
	Fx.fade(ball, 0.45, { Size = Vector3.one * radius * 1.1, Color = EMBER })
	blaze(at, 7, 45, 0.9)
	smoke(at, 16, 9)
	Fx.sparks(at + Vector3.yAxis, EMBER, 110, 55)

	local circles = if reach > 1 then { { 0.5, 8 }, { 0.8, 14 } } else { { 0.6, 9 } }
	for c, circle in circles do
		for i = 1, circle[2] do
			local out = floor * CFrame.Angles(0, math.rad(360 * i / circle[2]), 0)
			rune(out * CFrame.new(0, 0.1, -radius * circle[1]), RUNES[(i + c) % #RUNES + 1], 1, 0.9)
		end
	end
	-- the same unbroken ember ring from 24 wider ticks instead of 40 (the busiest cast, kept modest)
	for i = 1, 24 do
		local out = floor * CFrame.Angles(0, math.rad(15 * i), 0) * CFrame.new(0, 0.08, -radius * 0.95)
		Fx.fade(Fx.neon(Vector3.new(radius * 0.26, 0.12, 0.3), out, EMBER), 0.6, {}, 0.8)
	end
	for i = 1, 14 do
		local out = floor * CFrame.Angles(0, math.rad(i * 360 / 14), 0)
		task.delay(0.05 + (i % 3) * 0.05, function()
			blaze((out * CFrame.new(0, 0, -radius * 0.9)).Position, 4.2, 8, 0.8)
		end)
		local rock = Fx.neon(
			Vector3.one * math.random(7, 17) / 10,
			out * CFrame.new(0, 0, -math.random(4, 8)),
			if i % 2 == 0 then EMBER else CHAR
		)
		rock.Material = if i % 2 == 0 then Enum.Material.Neon else Enum.Material.Slate
		Fx.fade(rock, 0.9, { CFrame = rock.CFrame * CFrame.new(0, math.random(4, 10), -5) * CFrame.Angles(3, 2, 1) })
	end
end

-- reach is the full size, 1 is normal and 1.2 is 20% bigger
Fx.skills = {
	EmberCleave = emberCleave,
	Flarebrand = flarebrand,
	Cinderfall = cinderfall,
} :: { [string]: (BasePart, number) -> () }

-- lights the blade while a fire skill is being swung
function Fx.lightBlade(char: Model, on: boolean)
	local blade = char:FindFirstChild("Blade")
	if not blade then
		return
	end
	local fire = blade:FindFirstChild("Flame") :: ParticleEmitter?
	if on and not fire then
		local made = flame(blade, 1.5, 3, 44)
		-- short, or a fast swing leaves flames standing in the air
		made.Lifetime = NumberRange.new(0.14, 0.26)
		fire = made
	end
	if fire then
		fire.Enabled = on
	end
end

-- flames on somebody who is burning; returns what to clean up
function Fx.burn(model: Model): { Instance }
	local root = model:FindFirstChild("HumanoidRootPart")
	if not root then
		return {}
	end
	local body = flame(root, 3, 7, 16)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = Color3.fromRGB(255, 160, 84), 9, 1.1
	light.Parent = root
	return { body, light }
end

return Fx
