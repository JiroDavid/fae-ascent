--!strict
-- draws the effects of the new bosses, boars and ordinary enemies. Nothing it shows is a block: particles, decals,
-- beams and the blade ribbon of BladeTrail only, and what has no picture yet is left out. MobBeats calls step once a frame for everybody MobView has drawn,
-- after the parts moved; what happens when is in Rules/BossFx, what it looks like in Data/BossFx. Off without LabMode
-- or the BoolValue BossFxMode in ReplicatedStorage. With the Effects setting off only the answer of an attack is shown;
-- the shapes on the floor are MobWarn's and are not touched here
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BossFxData = require(Shared.Data.BossFx)
local Features = require(Shared.Features)
local MobClipIndex = require(Shared.Data.MobClipIndex)
local BossVoiceRules = require(Shared.Rules.BossVoice)
local Rules = require(Shared.Rules.BossFx)
local BladeTrail = require(script.Parent:WaitForChild("BladeTrail"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local SpellFx = require(script.Parent:WaitForChild("SpellFx"))
local ShadowFx = require(script.Parent:WaitForChild("ShadowFx"))
local GiantFx = require(script.Parent:WaitForChild("GiantFx"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local player = Players.LocalPlayer

-- studs from the camera past which nothing is drawn, and from the player in which a blow is felt
local SEEN, FELT = 130, 40
local HOSTS, BEAMS, FLOORS = 40, 24, 16
-- studs a second under which a limb leaves no trail: a held pose must not smear
local MOVING = 9
-- seconds of the clip between two looks at a striking limb, 7 a frame at 60 and 13 at 30
local SUB = 1 / 400
-- the leaf card of Elderwood, until the single leaf has an id
local LEAF_CARD = "rbxassetid://98514387800402"

type Limb = {
	name: string,
	part: BasePart,
	far: Vector3,
	held: boolean,
	last: Vector3,
	speed: number,
	way: Vector3,
	ribbon: BladeTrail.Ribbon?,
	-- where the body stood and where the tip was at the last sample
	foot: CFrame?,
	point: Vector3?,
}
type Heated = { part: BasePart, color: Color3, strength: number?, applied: number }
type Body = {
	id: number,
	marks: { [string]: number },
	black: boolean?,
	kind: string,
	spec: BossFxData.Creature,
	body: any,
	clip: string,
	t: number,
	floor: number,
	spent: { Rules.Spent },
	limbs: { [string]: Limb },
	-- where the tip was when the limb began to strike
	began: Vector3?,
	striking: boolean,
	heat: number,
	-- which way the blow goes along the floor, while one is being drawn
	blow: Vector3?,
	ground: Color3?,
	heated: { Heated },
	breath: number,
	vent: number,
}

type Host = { at: Attachment, emitter: ParticleEmitter, til: number }
type Floor = { part: Part, decal: Decal, born: number, life: number }
type Lamp = { at: Attachment, light: PointLight, born: number, life: number, peak: number, owner: any }
type Later = { when: number, run: () -> () }
type Strip = { a0: Attachment, a1: Attachment, beam: Beam, born: number, life: number }

local BossFx = {}
local bodies: { [number]: Body } = {}
local hosts: { Host } = {}
local floors: { Floor } = {}
local lamps: { Lamp } = {}
local later: { Later } = {}
local strips: { Strip } = {}
local random = Random.new()
local folder: Folder? = nil

-- also here: a test place may run the bosses without the player's effects being warmed
task.spawn(function()
	local list = {}
	for _, id in BossFxData.TEXTURES do
		local decal = Instance.new("Decal")
		decal.Texture = `rbxassetid://{id}`
		table.insert(list, decal)
	end
	-- a preview without the engine has no such call
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(list)
	end)
	for _, decal in list do
		decal:Destroy()
	end
end)

local switch = ReplicatedStorage:FindFirstChild("BossFxMode")
local on = Rules.on(Features.Lab, switch ~= nil and switch:IsA("BoolValue") and switch.Value)

-- creatures whose whole set is drawn here, so MobBeats and MobSteel leave theirs out
function BossFx.covers(kind: string): boolean
	return on and BossFxData.CREATURES[kind] ~= nil
end

-- our picture of that name, nil until it has an id
local function texture(name: string): string?
	local id = BossFxData.TEXTURES[name]
	return if id and id > 0 then `rbxassetid://{id}` else nil
end
BossFx.texture = texture

local function calm(): boolean
	return player:GetAttribute("Effects") == false
end

local function rgb(c: BossFxData.Rgb): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end

local function home(): Folder
	local found = folder
	if not found or not found.Parent then
		local made = Instance.new("Folder")
		made.Name = "BossFx"
		made.Parent = workspace
		folder = made
		return made
	end
	return found
end

---------------------------------------------------------------- particles

local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new()

local function seq(...: number): NumberSequence
	local values = { ... }
	local points = {}
	for i, v in values do
		table.insert(points, NumberSequenceKeypoint.new((i - 1) / (#values - 1), v))
	end
	return NumberSequence.new(points)
end

-- a host whose particles are all dead, so changing its look changes nothing that is still in the air
local function host(now: number): Host
	local oldest: Host? = nil
	for _, one in hosts do
		if one.til <= now then
			return one
		end
		if not oldest or one.til < (oldest :: Host).til then
			oldest = one
		end
	end
	if #hosts < HOSTS then
		local at = Instance.new("Attachment")
		at.Parent = workspace.Terrain
		local emitter = Instance.new("ParticleEmitter")
		emitter.Rate = 0
		emitter.Parent = at
		local made = { at = at, emitter = emitter, til = 0 }
		table.insert(hosts, made)
		return made
	end
	return oldest :: Host
end

-- one burst, out of the creature's share. kind: puff, mist, motes, ring, dustring, glint, flare, splash, slash.
-- way turns a puff to roll along the floor that way
local function burst(
	body: Body,
	kind: string,
	at: Vector3,
	colour: Color3,
	n: number,
	size: number,
	life: number,
	speed: number,
	picture: string?,
	turn: number?,
	way: Vector3?
): ParticleEmitter?
	local now = os.clock()
	-- dust scales and spores hang, so they count for as long as they are there
	local hangs = kind == "motes" and speed < 12
	local lasts = if hangs then life * 3 else life
	local count = Rules.admit(body.spent, n, lasts, now)
	if count == 0 then
		return nil
	end
	local one = host(now)
	one.til = now + lasts
	one.at.WorldCFrame = if way then CFrame.lookAlong(at, way) else CFrame.new(at)
	local e = one.emitter
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.None
	e.FlipbookStartRandom = false
	e.Orientation = Enum.ParticleOrientation.FacingCamera
	e.EmissionDirection = Enum.NormalId.Top
	e.Lifetime = NumberRange.new(life * 0.7, life)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-30, 30)
	e.Acceleration, e.Drag = Vector3.zero, 0
	e.Squash = NumberSequence.new(0)
	e.Brightness, e.ZOffset = 1, 0
	e.LightEmission, e.LightInfluence = 0, 1
	e.Color = ColorSequence.new(colour)
	if kind == "puff" then
		e.Texture = Fx.TEX.puff
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		-- large, soft and low: dust is what the floor gives off, not a ball
		e.Size = seq(size * 0.4, size * 0.9, size * 1.25)
		e.Transparency = seq(0.62, 0.76, 1)
		e.Squash = NumberSequence.new(-0.4)
		e.Drag, e.Acceleration = 4, Vector3.new(0, 0.6, 0)
		e.ZOffset = -0.5
		e.SpreadAngle = Vector2.new(84, 180)
		if way then
			e.EmissionDirection = Enum.NormalId.Front
			e.SpreadAngle = Vector2.new(10, 55)
		end
		local own = texture("smoke_puff_4x4")
		if own then
			-- lit from above on the left, so it is hardly turned
			e.Texture = own
			e.Rotation, e.RotSpeed = NumberRange.new(-10, 10), NumberRange.new(-4, 4)
			e.Transparency = seq(0.45, 0.62, 1)
		end
	elseif kind == "splash" then
		e.Texture = picture :: string
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		e.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
		e.Speed, e.Lifetime = NumberRange.new(0.01), NumberRange.new(life)
		e.Rotation, e.RotSpeed = NumberRange.new(0), NumberRange.new(0)
		e.Size = NumberSequence.new(size)
		e.Transparency = seq(0.35, 0.5, 0.9)
		e.LightEmission, e.LightInfluence = 0, 1
	elseif kind == "slash" then
		e.Texture = picture :: string
		e.Speed, e.Lifetime = NumberRange.new(0), NumberRange.new(life)
		e.Rotation, e.RotSpeed = NumberRange.new(turn or 0), NumberRange.new(0)
		e.Size = seq(size * 0.85, size, size * 1.08)
		e.Transparency = seq(0.5, 0.65, 1)
		e.LightEmission, e.LightInfluence, e.ZOffset = 0.2, 0.3, 0.5
		if body.spec.shadow then
			e.Lifetime = NumberRange.new(0.2)
			e.Transparency = seq(0, 0, 1)
			e.Size = seq(size * 0.95, size, size * 1.04)
			e.LightEmission, e.LightInfluence = 0, 0
			-- the dark core lies over the violet one, which shows round it as the edge
			e.ZOffset = if colour.R < 0.2 then 0.7 else 0.4
		end
	elseif kind == "mist" then
		e.Texture = Fx.TEX.wisp
		e.Size = seq(size * 0.4, size * 0.9, size * 1.1)
		e.Transparency = seq(0.62, 0.76, 1)
		e.LightEmission, e.LightInfluence = 0.2, 0.6
		e.Drag, e.Acceleration = 2, Vector3.new(0, 1.2, 0)
	elseif kind == "motes" then
		e.Texture = Fx.TEX.spark
		e.LightEmission, e.LightInfluence = 0.8, 0
		e.Brightness = 1.4
		e.Transparency = seq(0, 0.1, 1)
		if speed >= 12 then
			e.Size = seq(0.45, 0.25, 0)
			e.Orientation = Enum.ParticleOrientation.VelocityParallel
			e.Squash = NumberSequence.new(1.2)
			e.Rotation, e.RotSpeed = NumberRange.new(0), NumberRange.new(0)
			e.SpreadAngle = Vector2.new(75, 75)
			e.Drag, e.Acceleration = 2, Vector3.new(0, -40, 0)
		else
			-- dust scales and spores hang and sink
			e.Size = seq(0.3, 0.24, 0)
			local own = body.spec.motes and texture(body.spec.motes)
			if own then
				e.Texture = own
				e.Size = seq(0.5, 0.4, 0)
				e.LightEmission, e.Brightness = 0.35, 1.1
				e.RotSpeed = NumberRange.new(-90, 90)
			end
			e.Lifetime = NumberRange.new(life * 2, lasts)
			e.Drag, e.Acceleration = 1.5, Vector3.new(0, -0.8, 0)
		end
		-- embers are round, so the stretch of a spark is left off them
		if picture then
			e.Texture = picture
			e.Orientation = Enum.ParticleOrientation.FacingCamera
			e.Squash = NumberSequence.new(0)
			e.Size = seq(0.5, 0.3, 0)
		end
	elseif kind == "ring" or kind == "dustring" then
		e.Texture = picture or Fx.TEX.ring
		e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
		e.Speed, e.SpreadAngle = NumberRange.new(0.01), Vector2.zero
		e.Lifetime, e.RotSpeed = NumberRange.new(life), NumberRange.new(0)
		if kind == "dustring" then
			e.Size = seq(size * 0.3, size * 0.85, size)
			e.Transparency = seq(0.3, 0.6, 1)
		else
			e.Size = seq(size * 0.3, size * 1.1, size * 1.6)
			-- thin and low in light: a warning under it has to show through
			e.Transparency = seq(0.55, 0.8, 1)
			e.LightEmission, e.LightInfluence = 0.25, 0.4
		end
	else
		e.Texture = if kind == "flare" then Fx.TEX.flare else Fx.TEX.burst
		e.Color = ColorSequence.new(colour:Lerp(WHITE, 0.6), colour)
		e.Speed, e.Lifetime = NumberRange.new(0), NumberRange.new(life)
		e.Rotation, e.RotSpeed = NumberRange.new(-20, 20), NumberRange.new(-60, 60)
		e.Size = seq(size * 0.4, size, size * 0.15)
		e.Transparency = seq(0, 0.1, 1)
		e.LightEmission, e.LightInfluence = 1, 0
		e.Brightness, e.ZOffset = 1.5, 1.5
	end
	e:Emit(count)
	return e
end

type Thrown = {
	picture: string,
	-- cells a side of its picture
	grid: number?,
	moving: boolean?,
	size: number,
	life: number,
	gravity: number,
	drag: number,
	spin: number,
	most: number,
	-- shown with this while its own picture has no id
	before: string?,
}
local THROWN: { [string]: Thrown } = {
	chip = { picture = "chip_2x2", grid = 2, size = 0.42, life = 0.9, gravity = 48, drag = 0.5, spin = 260, most = 10 },
	splinter = {
		picture = "splinter_2x2",
		grid = 2,
		size = 0.8,
		life = 0.9,
		gravity = 40,
		drag = 1,
		spin = 300,
		most = 12,
	},
	-- leaves shaken loose, that come down slowly
	drift = {
		picture = "leaf",
		size = 0.45,
		life = 2,
		gravity = 3,
		drag = 1.8,
		spin = 140,
		most = 8,
		before = LEAF_CARD,
	},
	bark = { picture = "splinter_2x2", grid = 2, size = 0.9, life = 1, gravity = 36, drag = 1, spin = 180, most = 8 },
	bristle = {
		picture = "bristle_2x2",
		grid = 2,
		size = 0.6,
		life = 0.8,
		gravity = 28,
		drag = 2,
		spin = 220,
		most = 6,
	},
	coin = { picture = "coin", size = 0.45, life = 1, gravity = 48, drag = 0.3, spin = 320, most = 12 },
	drop = { picture = "drop", size = 0.34, life = 0.7, gravity = 46, drag = 0.3, spin = 0, most = 10 },
	leaf = {
		picture = "leaf",
		size = 0.45,
		life = 0.6,
		gravity = 8,
		drag = 2.5,
		spin = 260,
		most = 6,
		before = LEAF_CARD,
	},
	cloth = {
		picture = "cloth_4x4",
		grid = 4,
		moving = true,
		size = 2.1,
		life = 1,
		gravity = 9,
		drag = 2.5,
		spin = 60,
		most = 5,
	},
}

-- small things flung out, as pictures. Without the picture nothing is flung
local function fling(body: Body, shape: string, at: Vector3, colour: Color3, n: number, speed: number, way: Vector3?)
	local thrown = THROWN[shape]
	local picture = texture(thrown.picture) or thrown.before
	if not picture then
		return
	end
	local now = os.clock()
	local count = Rules.admit(body.spent, math.min(n, thrown.most), thrown.life, now)
	if count == 0 then
		return
	end
	local one = host(now)
	one.til = now + thrown.life
	one.at.WorldCFrame = if way then CFrame.lookAlong(at, (way + Vector3.new(0, 0.7, 0)).Unit) else CFrame.new(at)
	local e = one.emitter
	e.Texture = picture
	local grid = thrown.grid
	e.FlipbookLayout = if grid == 4
		then Enum.ParticleFlipbookLayout.Grid4x4
		elseif grid == 2 then Enum.ParticleFlipbookLayout.Grid2x2
		else Enum.ParticleFlipbookLayout.None
	if grid then
		e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
		e.FlipbookFramerate = NumberRange.new(if thrown.moving then 18 else 0)
	end
	e.FlipbookStartRandom = grid ~= nil
	e.Orientation = Enum.ParticleOrientation.FacingCamera
	e.EmissionDirection = if way then Enum.NormalId.Front else Enum.NormalId.Top
	e.SpreadAngle = if way then Vector2.new(38, 38) else Vector2.new(70, 70)
	e.Speed = NumberRange.new(speed * 0.35, speed)
	e.Lifetime = NumberRange.new(thrown.life * 0.7, thrown.life)
	e.Rotation = if thrown.spin == 0 then NumberRange.new(0) else NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-thrown.spin, thrown.spin)
	e.Acceleration, e.Drag = Vector3.new(0, -thrown.gravity, 0), thrown.drag
	e.Size = seq(thrown.size, thrown.size, thrown.size * 0.7)
	e.Transparency = seq(0, 0, 0.15, 1)
	e.Squash = NumberSequence.new(0)
	e.Color = ColorSequence.new(colour, colour:Lerp(BLACK, 0.2))
	e.LightEmission, e.LightInfluence = 0, 1
	e.Brightness, e.ZOffset = 1, 0
	e:Emit(count)
end

---------------------------------------------------------------- lights

local function lamp(owner: any, now: number): Lamp?
	local free: Lamp? = nil
	for _, one in lamps do
		if one.owner == owner and owner ~= nil then
			return one
		end
		if now >= one.born + one.life then
			free = free or one
		end
	end
	if free then
		return free
	end
	if #lamps >= BossFxData.LIGHTS then
		return nil
	end
	local at = Instance.new("Attachment")
	at.Parent = workspace.Terrain
	local light = Instance.new("PointLight")
	light.Shadows, light.Enabled = false, false
	light.Parent = at
	local made: Lamp = { at = at, light = light, born = 0, life = 0, peak = 0, owner = nil }
	table.insert(lamps, made)
	return made
end

local function flash(at: Vector3, colour: Color3, range: number, peak: number, life: number, owner: any)
	local now = os.clock()
	local one = lamp(owner, now)
	if not one then
		return
	end
	one.at.WorldPosition = at
	one.light.Color, one.light.Range = colour, math.min(range, 16)
	one.light.Brightness, one.light.Enabled = peak, true
	one.born, one.life, one.peak, one.owner = now, life, peak, owner
end

---------------------------------------------------------------- the floor and lines

local function between(a: number, b: number): number
	return random:NextNumber(a, b)
end

local function after(wait: number, run: () -> ())
	table.insert(later, { when = os.clock() + wait, run = run })
end

-- a picture along a line. flat lies on the floor, otherwise it turns to the camera
local function strip(a: Vector3, b: Vector3, wide: number, colour: Color3, picture: string, flat: boolean, life: number)
	if (b - a).Magnitude < 0.05 then
		return
	end
	local now = os.clock()
	local one: Strip? = nil
	for _, s in strips do
		if now >= s.born + s.life then
			one = s
			break
		end
	end
	if not one then
		if #strips >= BEAMS then
			return
		end
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Parent, a1.Parent = workspace.Terrain, workspace.Terrain
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = a0, a1
		beam.TextureMode, beam.TextureLength, beam.TextureSpeed = Enum.TextureMode.Stretch, 1, 0
		beam.Segments, beam.LightInfluence = 1, 0.8
		beam.Parent = a0
		local made: Strip = { a0 = a0, a1 = a1, beam = beam, born = 0, life = 0 }
		table.insert(strips, made)
		one = made
	end
	local s = one :: Strip
	local way = (b - a).Unit
	local side = way:Cross(Vector3.yAxis)
	side = if side.Magnitude > 0.01 then side.Unit else Vector3.xAxis
	s.a0.WorldCFrame = CFrame.fromMatrix(a, way, side)
	s.a1.WorldCFrame = CFrame.fromMatrix(b, way, side)
	s.beam.Texture, s.beam.Color = picture, ColorSequence.new(colour)
	s.beam.Width0, s.beam.Width1, s.beam.FaceCamera = wide, wide * 0.6, not flat
	s.beam.Transparency, s.beam.Enabled = NumberSequence.new(0.35), true
	s.born, s.life = now, life
end

-- a flat picture on the floor: the part that holds the decal is never seen
local function floorSlot(now: number): Floor
	local oldest: Floor? = nil
	for _, one in floors do
		if now >= one.born + one.life then
			return one
		end
		if not oldest or one.born < (oldest :: Floor).born then
			oldest = one
		end
	end
	if #floors >= FLOORS then
		return oldest :: Floor
	end
	local part = Instance.new("Part")
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Transparency = 1
	part.Parent = home()
	local decal = Instance.new("Decal")
	decal.Face = Enum.NormalId.Top
	decal.Parent = part
	local made: Floor = { part = part, decal = decal, born = 0, life = 0 }
	table.insert(floors, made)
	return made
end

-- the crack in the floor, side studs across. A wide one tears open first
local function crack(at: Vector3, side: number, colour: Color3, life: number)
	local name = if side <= 6.5 then "crack_small" elseif side <= 8 then "crack_mid" else "crack_large"
	local picture = texture(name)
	if not picture then
		return
	end
	local now = os.clock()
	local one = floorSlot(now)
	one.born, one.life = now, life
	local part, decal = one.part, one.decal
	part.Size = Vector3.new(side, 0.02, side)
	part.CFrame = CFrame.new(at + Vector3.new(0, 0.03, 0)) * CFrame.Angles(0, between(0, math.pi * 2), 0)
	decal.Texture, decal.Color3, decal.Transparency = picture, colour, 0.05
	local opening = if name == "crack_large" then texture("crack_open_4x4") else nil
	if not opening then
		return
	end
	-- one cell of the sixteen at a time: a tile four times the part, pushed along
	decal.Transparency = 1
	local frames = Instance.new("Texture")
	frames.Texture, frames.Face, frames.Color3 = opening, Enum.NormalId.Top, colour
	frames.StudsPerTileU, frames.StudsPerTileV = side * 4, side * 4
	frames.Parent = part
	for i = 1, 15 do
		after(i * 0.01, function()
			frames.OffsetStudsU, frames.OffsetStudsV = (i % 4) * side, math.floor(i / 4) * side
		end)
	end
	after(0.17, function()
		frames:Destroy()
		if one.born == now then
			decal.Transparency = 0.05
		end
	end)
end

---------------------------------------------------------------- the creature

local function position(body: Body, name: string): Vector3?
	local piece = body.body.pieces[name]
	return if piece then piece.part.Position else nil
end

local function centre(body: Body): Vector3
	local at = position(body, body.spec.body)
	if at then
		return at
	end
	local _, first: any = next(body.body.pieces)
	-- a body that has just been taken away has no parts left
	return if first then first.part.Position else body.body.folder:GetPivot().Position
end

local function ahead(body: Body): Vector3
	local piece = body.body.pieces[body.spec.body]
	return if piece then piece.part.CFrame.LookVector else Vector3.new(0, 0, -1)
end

-- the far end of a limb, seen from what holds it
local function limb(body: Body, name: string): Limb?
	local found = body.limbs[name]
	if found then
		return found
	end
	local piece = body.body.pieces[name]
	if not piece then
		return nil
	end
	local part: BasePart = piece.part
	local size = part.Size
	local axis = if size.X >= size.Y and size.X >= size.Z
		then Vector3.xAxis
		elseif size.Y >= size.Z then Vector3.yAxis
		else Vector3.zAxis
	local half = axis * (axis:Dot(size) / 2)
	local holder = body.spec.holders and (body.spec.holders :: any)[name]
	local from = holder and position(body, holder)
	-- without a holder the far end is the lower or the front one
	local sign = -1
	if from then
		sign = if part.CFrame:PointToObjectSpace(from):Dot(axis) > 0 then -1 else 1
	end
	local far = half * sign * 0.95
	local made: Limb = {
		name = name,
		part = part,
		far = far,
		held = from ~= nil,
		last = part.CFrame:PointToWorldSpace(far),
		speed = 0,
		way = Vector3.zero,
		ribbon = nil,
		foot = nil,
		point = nil,
	}
	body.limbs[name] = made
	return made
end

local function partsOf(body: Body, attack: BossFxData.Attack?): { string }
	return (attack and attack.parts) or body.spec.parts
end

-- where the strike is: the lowest of the far ends that carry it
local function tip(body: Body, attack: BossFxData.Attack?): Vector3
	local best: Vector3? = nil
	for _, name in partsOf(body, attack) do
		local l = limb(body, name)
		if l then
			local at = l.part.CFrame:PointToWorldSpace(l.far)
			if not best or at.Y < best.Y then
				best = at
			end
		end
	end
	return best or centre(body)
end

local function place(body: Body, bit: BossFxData.Bit, attack: BossFxData.Attack?): Vector3?
	local where = bit.at or "floor"
	local floor = body.floor
	if where == "tip" then
		return tip(body, attack)
	elseif where == "floor" then
		local at = tip(body, attack)
		-- a blade that passes high over the ground breaks none of it; a heavy head is deeper than its middle
		if at.Y - floor > 2.5 + 2.5 * body.spec.weight then
			return nil
		end
		return Vector3.new(at.X, floor, at.Z)
	elseif where == "feet" then
		local at = centre(body)
		return Vector3.new(at.X, floor, at.Z)
	elseif where == "body" then
		return centre(body)
	elseif where == "front" then
		local head = body.body.pieces.Head
		if head then
			local part: BasePart = head.part
			return part.Position + ahead(body) * (part.Size.Z / 2)
		end
		return centre(body) + ahead(body) * 2
	end
	local piece = body.body.pieces[where]
	if not piece then
		return nil
	end
	local part: BasePart = piece.part
	local cf, size = part.CFrame, part.Size / 2
	local up = math.abs(cf.RightVector.Y) * size.X
		+ math.abs(cf.UpVector.Y) * size.Y
		+ math.abs(cf.LookVector.Y) * size.Z
	return part.Position + Vector3.new(0, up, 0)
end

-- the colour of what it stands on, so chips and dust are of that stone
local function ground(body: Body): Color3
	local found = body.ground
	if found then
		return found
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { home(), body.body.folder }
	params.RespectCanCollide = true
	local at = centre(body)
	local hit = workspace:Raycast(at, Vector3.new(0, body.floor - at.Y - 4, 0), params)
	local colour = rgb(body.spec.palette.dust)
	if hit then
		colour = if hit.Instance == workspace.Terrain
			then workspace.Terrain:GetMaterialColor(hit.Material)
			else (hit.Instance :: BasePart).Color
	end
	body.ground = colour
	return colour
end

local function draw(body: Body, bit: BossFxData.Bit, attack: BossFxData.Attack?)
	local at = place(body, bit, attack)
	if not at then
		return
	end
	local palette = body.spec.palette
	local c = palette[bit.colour or "dust"] or palette.dust
	local colour = rgb(c)
	local fx, floor = bit.fx, body.floor
	local n, size = bit.n or 6, bit.size or 2
	local began, ahead_ = body.began, ahead(body)
	local way = body.blow
	local function run()
		local point = at :: Vector3
		if fx == "puff" then
			local dusty = if bit.colour == nil or bit.colour == "dust" then ground(body):Lerp(colour, 0.65) else colour
			local low = point + Vector3.new(0, size * 0.12, 0)
			burst(body, "puff", low, dusty, math.min(n, 12), size, 0.9, size * 2.4, nil, nil, way)
		elseif fx == "mist" then
			burst(body, "mist", point, colour, n, size, bit.life or 1.1, 1.6)
		elseif fx == "motes" then
			local ember = if body.spec.embers and bit.colour == "glow" then texture("ember") else nil
			burst(body, "motes", point, colour, n, size, bit.life or 0.5, bit.speed or 16, ember)
		elseif fx == "dustring" then
			local ring = texture("dust_ring")
			if ring then
				local dusty = ground(body):Lerp(colour, 0.65)
				burst(body, "dustring", point + Vector3.new(0, 0.15, 0), dusty, 1, size, bit.life or 0.6, 0, ring)
			end
		elseif fx == "ring" then
			burst(body, "ring", point + Vector3.new(0, 0.12, 0), colour, 1, size, bit.life or 0.5, 0)
		elseif fx == "glint" then
			burst(body, "glint", point, colour, 1, size, bit.life or 0.16, 0)
		elseif fx == "light" then
			flash(point + Vector3.new(0, 0.6, 0), colour, size, 1.6, bit.life or 0.4, nil)
		elseif fx == "pieces" then
			local shape = bit.shape or "chip"
			-- the grain is drawn light, so it is tinted a step under the floor to come out as the floor
			local tone = if shape == "chip" then ground(body):Lerp(BLACK, 0.2) else colour
			-- what a blow breaks flies away from the one who struck
			local out = (point - centre(body)) * Vector3.new(1, 0, 1)
			local thrown = if way and out.Magnitude > 0.5 then out.Unit else way
			fling(body, shape, point + Vector3.new(0, 0.25, 0), tone, n, bit.speed or 16, thrown)
			local splash = if shape == "drop" then texture("water_splash_4x4") else nil
			if splash then
				local wide = 1.5 + math.min(n, 10) * 0.22
				-- the floor line of the picture is a third below its middle
				local foot = Vector3.new(point.X, floor + wide * 0.32, point.Z)
				burst(body, "splash", foot, colour:Lerp(WHITE, 0.35), 1, wide, 0.6, 0, splash)
			end
		elseif fx == "crack" then
			local side = if body.spec.boss then math.clamp(size * 1.5, 6, 9) else math.clamp(size * 1.2, 3, 6)
			-- the tint of the floor itself: the picture's break is dark under it and its lip light
			crack(point, side, ground(body):Lerp(WHITE, 0.55), 2)
		elseif fx == "rays" then
			local forward = Vector3.new(ahead_.X, 0, ahead_.Z)
			forward = if forward.Magnitude > 0.01 then forward.Unit else Vector3.new(0, 0, -1)
			for i = 1, n do
				local spread = if n == 1 then 0 elseif n <= 3 then (i - (n + 1) / 2) * 34 else (i - 1) * 360 / n
				local along = CFrame.Angles(0, math.rad(spread), 0):VectorToWorldSpace(forward)
				local from = point + Vector3.new(0, 0.06, 0)
				local picture = texture("chalk_stroke") or Fx.TEX.brush
				strip(from, from + along * size, 1.8, colour, picture, true, bit.life or 2)
			end
		elseif fx == "thread" then
			local silk = texture("silk_strand")
			for _ = 1, n do
				local turn = between(0, math.pi * 2)
				local far = between(0.3, 1) * (bit.size or 3)
				local foot = Vector3.new(point.X + math.cos(turn) * far, floor + 0.05, point.Z + math.sin(turn) * far)
				local sag = point:Lerp(foot, 0.55) - Vector3.new(0, math.min(1.2, (point.Y - floor) * 0.25), 0)
				-- the strands take a quarter of their picture's height, the brush all of it
				local picture, wide = silk or Fx.TEX.brush, if silk then 0.6 else 0.07
				strip(point, sag, wide, colour, picture, false, bit.life or 1.8)
				strip(sag, foot, wide, colour, picture, false, bit.life or 1.8)
			end
		elseif fx == "streak" then
			local from = began
			if not from then
				return
			end
			local to = point
			-- the next cut of the same swing starts where this one ended
			body.began = to
			-- the ribbon follows the blade, a straight line beside it never touched it. The cut opens a moment later
			after(0.22, function()
				local middle = from:Lerp(to, 0.8)
				burst(body, "glint", middle, colour, 1, 2, 0.1, 0)
				burst(body, "motes", middle, colour, 6, 1, 0.3, 14)
			end)
		end
	end
	if bit.wait then
		after(bit.wait, run)
	else
		run()
	end
end

-- the sight of the answer: the same on every creature, and there with the Effects setting off
local function answer(body: Body, event: Rules.Event, attack: BossFxData.Attack?)
	local what = event.answer
	if what == "parry" then
		local at = tip(body, attack)
		burst(body, "glint", at, rgb(BossFxData.ANSWERS.parry), 1, 3.6, 0.2, 0)
	elseif what == "dodge" then
		local at = tip(body, attack)
		burst(body, "flare", at, rgb(BossFxData.ANSWERS.dodge), 1, 4, 0.3, 0)
		flash(at, rgb(BossFxData.ANSWERS.dodge), 8, 1.4, 0.3, nil)
	end
	-- a jump is told by the band on the ground alone (MobWarn): rings of light round it looked like more of them
end

local function felt(body: Body, share: number)
	local char = player.Character
	if not char then
		return
	end
	local near = 1 - (char:GetPivot().Position - centre(body)).Magnitude / FELT
	if near > 0 then
		ShoulderCamera.trauma(share * body.spec.weight * math.sqrt(near))
	end
end

-- the ink stroke of a heavy blow, turned the way the limb was going. The picture's heavy end goes down on the screen
local function slash(body: Body, attack: BossFxData.Attack?)
	local picture = texture("slash_arc")
	if not picture or (body.spec.weight < 0.7 and not body.spec.shadow) or (attack and attack.still) then
		return
	end
	local best: Limb? = nil
	for _, name in partsOf(body, attack) do
		local l = limb(body, name)
		if l and (not best or l.speed > (best :: Limb).speed) then
			best = l
		end
	end
	if not best or best.speed <= MOVING then
		return
	end
	local way = workspace.CurrentCamera.CFrame:VectorToObjectSpace(best.way)
	local turn = math.deg(math.atan2(-way.Y, way.X)) - 90
	local colour = rgb(body.spec.palette[body.spec.trail])
	local size = 9 * body.spec.weight
	if body.spec.shadow then
		-- his sword is too fast for the ribbon alone: a dark crescent along the plane of the swing
		burst(body, "slash", tip(body, attack), Color3.fromRGB(126, 96, 214), 1, 8.8, 0.2, 0, picture, turn)
		colour, size = Color3.fromRGB(12, 10, 26), 8
	end
	burst(body, "slash", tip(body, attack), colour, 1, size, 0.18, 0, picture, turn)
end

-- which way along the floor the strike was going
local function push(body: Body, attack: BossFxData.Attack?): Vector3
	local best: Vector3 = Vector3.zero
	for _, name in partsOf(body, attack) do
		local l = limb(body, name)
		if l and l.way.Magnitude > best.Magnitude then
			best = l.way
		end
	end
	local flat = Vector3.new(best.X, 0, best.Z)
	if flat.Magnitude < 4 then
		local forward = ahead(body)
		flat = Vector3.new(forward.X, 0, forward.Z)
	end
	return if flat.Magnitude > 0.01 then flat.Unit else Vector3.new(0, 0, -1)
end

-- what a heavy blow adds where it lands: a short light and a ring of dust running out along the floor
local function slam(body: Body, attack: BossFxData.Attack?)
	local at = place(body, { fx = "puff", at = "floor" }, attack)
	if not at then
		return
	end
	local weight = body.spec.weight
	flash(at + Vector3.new(0, 1.2, 0), Color3.fromRGB(255, 232, 204), 8 + 8 * weight, 2.2, 0.14, nil)
	local dusty = ground(body):Lerp(rgb(body.spec.palette.dust), 0.65)
	local ring = texture("dust_ring")
	if ring then
		burst(body, "dustring", at + Vector3.new(0, 0.15, 0), dusty, 1, 9 + 7 * weight, 0.45, 0, ring)
		return
	end
	for i = 1, 10 do
		local turn = i * math.pi / 5 + between(-0.2, 0.2)
		local out = Vector3.new(math.cos(turn), 0, math.sin(turn))
		burst(body, "puff", at + out * 1.2 + Vector3.new(0, 0.2, 0), dusty, 1, 1.8, 0.5, 30, nil, nil, out)
	end
end

-- the moments of a creature whose spells fill their area
local function spell(body: Body, event: Rules.Event)
	local name = event.attack or string.match(body.clip, "^attack_(.+)$") or ""
	if name == "" and event.cue ~= "join" then
		return
	end
	local forward = ahead(body)
	forward = Vector3.new(forward.X, 0, forward.Z)
	local cast: SpellFx.Cast = {
		id = body.id,
		kind = body.kind,
		at = centre(body),
		floor = body.floor,
		look = if forward.Magnitude > 0.01 then forward.Unit else Vector3.new(0, 0, -1),
		spent = body.spent,
		parts = {},
	}
	-- what she casts with, for the charge at its head
	local staff = body.body.pieces.Staff
	if staff then
		cast.parts[1] = staff.part
	end
	if event.cue == "join" then
		SpellFx.join(cast)
	elseif event.cue == "gather" then
		SpellFx.gather(cast, name, body.marks.release or 0.8)
	elseif event.cue == "release" then
		SpellFx.release(cast, name)
	elseif event.cue == "hit" and (event.index or 1) == 1 then
		SpellFx.hit(cast, name)
	end
end

local function fire(body: Body, event: Rules.Event)
	local attack = if event.attack then body.spec.attacks[event.attack] else nil
	if event.cue == "glint" then
		answer(body, event, attack)
		return
	end
	-- also with the Effects setting off: what stands in an area is how one knows it
	if body.spec.spells then
		spell(body, event)
	end
	if calm() then
		return
	end
	-- after a hit the marks of the same clip belong to the same strike
	if not attack and event.cue == "mark" then
		local name = string.match(body.clip, "^attack_(.+)$")
		if name then
			attack = Rules.attack(body.spec, name)
		end
	end
	body.blow = if event.cue == "hit" then push(body, attack) else nil
	for _, bit in Rules.bits(body.spec, event) do
		draw(body, bit, attack)
	end
	body.blow = nil
	if event.cue == "hit" and BossFx.covers(body.kind) then
		slash(body, attack)
		if body.spec.weight >= 0.5 and not (attack and attack.still) then
			slam(body, attack)
		end
		felt(body, 0.55)
	elseif event.cue == "entrance" or event.cue == "phase" then
		felt(body, 0.55)
		body.heat = 1
	end
end

---------------------------------------------------------------- trails and heat

local function ribbon(body: Body, l: Limb): BladeTrail.Ribbon
	local found = l.ribbon
	if found then
		return found
	end
	local palette = body.spec.palette
	local main = rgb(palette[body.spec.trail])
	local blush = body.spec.blush and rgb(palette[body.spec.blush])
	local inner = if blush then main:Lerp(blush, 0.55) else main
	local lanes = {
		-- they overlap, so they are one ribbon and not two bands
		{ at = 0.82, wide = 0.2, clear = 0.8, tone = 0, glow = 0, colour = inner },
		{ at = 0.95, wide = 0.07, clear = 0.52, tone = 0, glow = 0.15, colour = main:Lerp(WHITE, 0.15) },
	}
	-- Aurel's is nearly nothing
	if body.spec.weight <= 0.3 then
		lanes = { { at = 0.94, wide = 0.05, clear = 0.45, tone = 0, glow = 0.2, colour = main } }
	end
	-- Aurel: a slash over the outer third, an ink core with a thin cold blue violet rim, no white. The second phase
	-- cuts a little broader
	if body.spec.shadow then
		local wide = if body.black then 0.26 else 0.2
		lanes = {
			{ at = 0.8, wide = wide, clear = 0, tone = 0, glow = 0, colour = Color3.fromRGB(10, 12, 26) },
			{ at = 0.97, wide = 0.05, clear = 0.05, tone = 0, glow = 0.35, colour = Color3.fromRGB(122, 108, 196) },
		}
		main = Color3.fromRGB(122, 108, 196)
	end
	local made = BladeTrail.custom(l.part, lanes, main)
	l.ribbon, l.foot, l.point = made, nil, nil
	return made
end

local function shut(l: Limb)
	if l.ribbon then
		BladeTrail.shut(l.ribbon)
		l.ribbon = nil
	end
end

-- lays the ribbon along where the clip had the limb since the last frame, so a cut of 500 studs a second is a curve.
-- Where the body stands is read back from the part as it is drawn
local function sweepLimb(body: Body, l: Limb, clip: any, marks: { [string]: number }, from: number, to: number)
	local piece = body.body.pieces[l.name]
	local turn = piece.turn or CFrame.identity
	local function placed(t: number): CFrame
		local pose = MobBody.sample(body.body, clip, t)
		return MobBody.whereis(body.body, CFrame.identity, pose, l.name) * turn
	end
	local now = l.part.CFrame * placed(to):Inverse()
	-- a pose that is being blended into does not say where it stands
	if now.UpVector.Y < 0.85 then
		shut(l)
		return
	end
	local before = l.foot or now
	l.foot = now
	local trail = ribbon(body, l)
	local count = math.clamp(math.ceil((to - from) / SUB), 1, 40)
	local near = l.far * (if l.held then -0.45 else 0.1)
	for i = 1, count do
		local t = from + (to - from) * i / count
		if not Rules.striking(marks, t) then
			continue
		end
		local cf = before:Lerp(now, i / count) * placed(t)
		local tipAt, base = cf:PointToWorldSpace(l.far), cf:PointToWorldSpace(near)
		local last = l.point
		local speed = if last then (tipAt - last).Magnitude / math.max((to - from) / count, 1e-4) else 0
		l.point = tipAt
		if speed > MOVING and (tipAt - base).Magnitude > 0.1 then
			-- the ribbon leaves out what moves like a slow blade, a heavy limb is slower than that
			local at = CFrame.lookAt(base:Lerp(tipAt, 0.5), tipAt)
			BladeTrail.add(trail, at, (tipAt - base).Magnitude, to - t, speed + 25)
		end
	end
	-- the front edge is the blade as it is drawn, also where the cut slows down or ends
	local tipAt, base = l.part.CFrame:PointToWorldSpace(l.far), l.part.CFrame:PointToWorldSpace(near)
	if (tipAt - base).Magnitude > 0.1 then
		BladeTrail.add(trail, CFrame.lookAt(base:Lerp(tipAt, 0.5), tipAt), (tipAt - base).Magnitude, 0, 60)
		l.point = tipAt
	end
	-- and it is drawn in this frame: left to the next one it stands a swing's frame behind
	BladeTrail.flush(trail)
end

local function limbs(body: Body, m: any, from: number, dt: number)
	local name = string.match(m.clip, "^attack_(.+)$")
	local attack = if name then Rules.attack(body.spec, name) else nil
	local striking = name ~= nil and not m.held and not (attack and attack.still) and Rules.striking(m.marks, m.t)
	if striking and not body.striking then
		body.began = tip(body, attack)
	end
	local was = body.striking
	body.striking = striking
	local wanted: { [string]: boolean } = {}
	if name and not (attack and attack.still) then
		for _, part in partsOf(body, attack) do
			local l = limb(body, part)
			if l then
				wanted[part] = true
			end
		end
	end
	local clip = MobClipIndex.get(body.kind, m.clip)
	for part, l in body.limbs do
		local now = l.part.CFrame:PointToWorldSpace(l.far)
		l.way = (now - l.last) / math.max(dt, 1e-3)
		l.speed = l.way.Magnitude
		l.last = now
		-- also in the frame the strike ends, or its last piece is missing
		if wanted[part] and clip and not calm() and not m.held and (striking or was) and m.t > from then
			sweepLimb(body, l, clip, m.marks, from, m.t)
		end
		if not striking then
			shut(l)
			l.foot, l.point = nil, nil
		end
	end
end

-- a glow mask brightens with EmissiveStrength where a script may write it (to be tried in a running game); a part
-- without one takes the colour. Neither uses neon
local function tint(h: Heated, colour: Color3, level: number)
	local look = h.part:FindFirstChildOfClass("SurfaceAppearance")
	if look then
		pcall(function()
			local plain = look :: any
			h.strength = h.strength or plain.EmissiveStrength
			plain.EmissiveStrength = (h.strength :: number) * (1 + 2.2 * level)
		end)
	else
		h.part.Color = h.color:Lerp(colour, level * 0.85)
	end
	h.applied = level
end

local function glow(body: Body, m: any, dt: number)
	local spec = body.spec.glow
	if not spec then
		return
	end
	local name = string.match(m.clip, "^attack_(.+)$")
	local attack = if name then Rules.attack(body.spec, name) else nil
	local cooled = body.heat * math.exp(-dt / spec.cooling)
	local goal = if attack and attack.heat and not m.held then Rules.heat(m.marks, m.t, spec.cooling) else 0
	local steam = body.spec.steam
	if steam and m.clip == steam.clip then
		goal = 1
	end
	local level = math.max(cooled, goal)
	if calm() or string.sub(m.clip, 1, 5) == "death" then
		level = 0
	end
	body.heat = level
	if #body.heated == 0 then
		for _, part in spec.parts do
			local piece = body.body.pieces[part]
			if piece then
				table.insert(body.heated, { part = piece.part, color = piece.part.Color, strength = nil, applied = 0 })
			end
		end
	end
	local colour = rgb(body.spec.palette[spec.colour])
	for i, h in body.heated do
		if math.abs(level - h.applied) > 0.04 or (level < 0.02 and h.applied > 0) then
			tint(h, colour, if level < 0.02 then 0 else level)
		end
		if i == 1 and level > 0.35 then
			flash(h.part.Position, colour, 7, 1.3 * level, 0.15, body)
		end
	end
end

local function drop(body: Body)
	for _, l in body.limbs do
		shut(l)
	end
	for _, h in body.heated do
		if h.applied > 0 and h.part.Parent then
			tint(h, h.color, 0)
			h.part.Color = h.color
		end
	end
end

-- m is a MobBeats.Moment
function BossFx.step(m: any, now: number, dt: number)
	local kind = m.body.kind
	local spec = if on then Rules.creature(kind) else nil
	if not spec then
		return
	end
	local body = bodies[m.id]
	if not body or body.body ~= m.body then
		if body then
			drop(body)
		end
		body = {
			id = m.id,
			marks = m.marks,
			kind = kind,
			spec = spec,
			body = m.body,
			clip = "",
			t = 0,
			floor = m.floor,
			spent = {},
			limbs = {},
			began = nil,
			striking = false,
			heat = 0,
			blow = nil,
			ground = nil,
			heated = {},
			vent = 0,
			breath = now + random:NextNumber(1, 3),
		}
		bodies[m.id] = body
		if spec.spells then
			spell(body, { cue = "join" })
		end
	end
	local b = body :: Body
	local fresh = b.clip ~= m.clip or m.t < b.t - 0.1
	local from = b.t
	b.clip, b.t, b.floor, b.marks = m.clip, m.t, m.floor, m.marks
	local camera = workspace.CurrentCamera
	if (centre(b) - camera.CFrame.Position).Magnitude > SEEN then
		for _, l in b.limbs do
			shut(l)
		end
		return
	end
	if fresh and b.spec.spells and not string.match(m.clip, "^attack_") then
		SpellFx.broken(m.id)
	end
	if b.spec.spells then
		local forward = ahead(b)
		SpellFx.float({
			id = b.id,
			kind = b.kind,
			at = centre(b),
			floor = b.floor,
			look = Vector3.new(forward.X, 0, forward.Z),
			spent = b.spent,
			parts = {},
		}, m.clip, fresh, dt)
	end
	if b.spec.shadow then
		-- his second phase cuts black, so the ribbon is laid anew when it begins
		local model = m.body.folder.Parent
		b.black = (model ~= nil and model:GetAttribute("BossPhase") == 2) or string.match(m.clip, "2$") ~= nil
		ShadowFx.step(m, b.spent, fresh, from, dt)
	end
	if b.spec.weighty then
		GiantFx.step(m, fresh, from)
		-- a giant's own body is hidden where its effects would be, its water is all in GiantFx
		if b.spec.weighty == "own" then
			return
		end
	end
	limbs(b, m, if fresh then m.t else from, dt)
	glow(b, m, dt)
	if m.held then
		return
	end
	for _, event in Rules.events(kind, m.clip, m.marks, m.length, from, m.t, fresh) do
		fire(b, event)
	end
	local steam = b.spec.steam
	if steam and m.clip == steam.clip and now >= b.vent then
		b.vent = now + steam.every
		if not calm() then
			for _, bit in steam.bits do
				draw(b, bit, nil)
			end
		end
	end
	local breath = b.spec.breath
	if breath and BossVoiceRules.breathes(m.clip) and now >= b.breath then
		b.breath = now + random:NextNumber(breath.every[1], breath.every[2])
		if not calm() then
			for _, bit in breath.bits do
				draw(b, bit, nil)
			end
		end
	end
end

function BossFx.forget(id: number)
	local body = bodies[id]
	if body then
		drop(body)
		SpellFx.forget(id)
		ShadowFx.forget(id)
		GiantFx.forget(id)
		bodies[id] = nil
	end
end

local function sweep()
	local now = os.clock()
	for i = #later, 1, -1 do
		if now >= later[i].when then
			table.remove(later, i).run()
		end
	end
	for _, one in lamps do
		if one.light.Enabled then
			local left = 1 - (now - one.born) / math.max(one.life, 1e-3)
			if left <= 0 then
				one.light.Enabled, one.owner = false, nil
				one.life = 0
			else
				one.light.Brightness = one.peak * left
			end
		end
	end
	for _, s in strips do
		if s.beam.Enabled then
			local going = (now - s.born) / math.max(s.life, 1e-3)
			if going >= 1 then
				s.beam.Enabled, s.life = false, 0
			elseif going > 0.7 then
				s.beam.Transparency = NumberSequence.new(0.35 + 0.65 * (going - 0.7) / 0.3)
			end
		end
	end
	for _, one in floors do
		if one.born > 0 then
			local going = (now - one.born) / math.max(one.life, 1e-3)
			if going >= 1 then
				one.decal.Transparency, one.born, one.life = 1, 0, 0
			elseif going > 0.55 then
				one.decal.Transparency = 0.05 + 0.95 * (going - 0.55) / 0.45
			end
		end
	end
end

if on then
	RunService.Heartbeat:Connect(sweep)
end

return BossFx
