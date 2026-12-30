--!strict
-- Aurel's shadow: what clings to him and to his blade, the dark he stands on, what his blows throw over the floor and
-- the black water that strikes again (docs/combat/study/AUREL_FX_ORDER.md). BossFx calls step for him. The floor
-- shapes are the blows of Data/Mobs, nothing here says where a blow hurts.
-- How it reads by day and by night: an unlit ink that does not take the light, and behind it a thin cold blue violet
-- edge that shows only where the ink ends. The violet is his alone
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BossFxData = require(Shared.Data.BossFx)
local BossSounds = require(Shared.Data.BossSounds)
local Mobs = require(Shared.Data.Mobs)
local BossFxRules = require(Shared.Rules.BossFx)
local Enemy = require(Shared.Rules.Enemy)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local player = Players.LocalPlayer

local INK = Color3.fromRGB(10, 12, 26)
local DEEP = Color3.fromRGB(24, 30, 62)
local VIOLET = Color3.fromRGB(122, 108, 196)
local TEAL = Color3.fromRGB(42, 125, 133)
local FOAM = Color3.fromRGB(168, 176, 226)
local SEEN = 140

-- an emitter on him: how many a second in the first phase and in the second
type Stream = { e: ParticleEmitter, one: number, two: number, striking: number? }
type Body = {
	folder: Model,
	streams: { Stream },
	holders: { Instance },
	trails: { Trail },
	pool: BasePart?,
	rim: BasePart?,
	floor: number,
	last: Vector3,
	imaged: number,
	reserved: number,
	spin: number,
	clip: string,
	t: number,
	second: boolean,
	-- the flames are drawn at the size of the second phase
	tall: boolean,
	-- where a blow of this clip was struck from, so the water strikes the same floor again
	foot: CFrame?,
	gone: boolean,
}

local ShadowFx = {}
local bodies: { [number]: Body } = {}

local function calm(): boolean
	return player:GetAttribute("Effects") == false
end

local function owned(name: string): string?
	local id = BossFxData.TEXTURES[name]
	return if id and id > 0 then `rbxassetid://{id}` else nil
end

local function sound(name: string, at: Vector3, wait: number?)
	for _, layer in BossSounds.SPELLS[name] or {} do
		local how = {
			bus = "World",
			at = at,
			volume = layer.volume,
			pitch = layer.pitch * (1 + (math.random() * 2 - 1) * layer.spread),
			seconds = layer.seconds,
			wait = (wait or 0) + layer.offset,
			near = 24,
			far = 150,
		}
		-- a picked file that is not there leaves its stand-in
		if not Sfx.raw(layer.ids[math.random(#layer.ids)], how) and layer.spare then
			Sfx.raw(layer.spare, how)
		end
	end
end

local function hidden(at: Vector3): BasePart
	local part = Instance.new("Part")
	part.Size = Vector3.one * 0.2
	part.CFrame = CFrame.new(at)
	part.Transparency, part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = 1, true, false, false, false
	part.Parent = workspace
	return part
end

---------------------------------------------------------------- the ink

-- unlit, so it is as dark at noon as at midnight
local function ink(e: ParticleEmitter, size: number, grow: number, clear: number)
	local torn = owned("wisp_flame_4x4")
	if torn then
		e.Texture = torn
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		e.Rotation = NumberRange.new(-20, 20)
	else
		e.Texture = Fx.TEX.wisp
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-70, 70)
	end
	e.Color = ColorSequence.new(INK, DEEP)
	e.Size = NumberSequence.new(size, size * grow)
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.5),
		NumberSequenceKeypoint.new(0.25, clear),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.LightEmission, e.LightInfluence = 0, 0
	e.ZOffset = 0.3
end

local function fringe(e: ParticleEmitter, size: number, grow: number)
	ink(e, size, grow, 0.6)
	e.Color = ColorSequence.new(VIOLET, TEAL:Lerp(VIOLET, 0.6))
	e.LightEmission = 0.55
	e.ZOffset = -0.5
end

local function emitter(parent: Instance): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Lifetime = NumberRange.new(0.6, 1.1)
	e.Speed = NumberRange.new(0.3, 1.2)
	e.SpreadAngle = Vector2.new(35, 35)
	e.LockedToPart = false
	e.Parent = parent
	return e
end

-- one burst of ink where something strikes, rising or running along the floor
local function burst(
	at: Vector3,
	count: number,
	size: number,
	speed: number,
	life: number,
	rise: number,
	edge: boolean?
)
	if calm() then
		return
	end
	local part = hidden(at)
	local e = emitter(part)
	if edge then
		fringe(e, size, 1.5)
	else
		ink(e, size, 1.5, 0.15)
	end
	e.Lifetime = NumberRange.new(life * 0.6, life)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.SpreadAngle = Vector2.new(60, 60)
	e.Acceleration = Vector3.new(0, rise, 0)
	e.Drag = 2.5
	e:Emit(count)
	Debris:AddItem(part, life + 0.2)
end

-- drops thrown up out of the floor, the pale ones are the spray one sees by day
local function spray(at: Vector3, count: number, speed: number, colour: Color3, size: number)
	if calm() then
		return
	end
	local part = hidden(at)
	local e = emitter(part)
	e.Texture = owned("drop") or Fx.TEX.spark
	e.Color = ColorSequence.new(colour)
	e.Size = NumberSequence.new(size, size * 0.4)
	e.Transparency = NumberSequence.new(0, 1)
	e.Lifetime = NumberRange.new(0.35, 0.65)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.SpreadAngle = Vector2.new(50, 50)
	e.Acceleration = Vector3.new(0, -55, 0)
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.LightEmission, e.LightInfluence = if colour == INK then 0 else 0.4, 0
	e:Emit(count)
	Debris:AddItem(part, 1)
end

local function disc(at: Vector3, wide: number, picture: string, colour: Color3, clear: number): (BasePart, Decal)
	local part = hidden(at)
	part.Size = Vector3.new(wide, 0.05, wide)
	local decal = Instance.new("Decal")
	decal.Texture, decal.Face, decal.Color3, decal.Transparency = picture, Enum.NormalId.Top, colour, clear
	decal.Parent = part
	return part, decal
end

local function poolPicture(): string
	return owned("shadow_pool") or Fx.TEX.scorch
end

-- a blot that opens, lies and dries
local function stain(at: Vector3, wide: number, stay: number)
	local lift = at + Vector3.new(0, 0.07 + math.random() * 0.03, 0)
	local part, decal = disc(lift, wide * 0.3, poolPicture(), INK, 0.05)
	part.CFrame *= CFrame.Angles(0, math.random() * 6.28, 0)
	TweenService:Create(part, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.new(wide, 0.05, wide),
	}):Play()
	TweenService:Create(decal, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, stay), {
		Transparency = 1,
	}):Play()
	Debris:AddItem(part, stay + 0.6)
end

-- a sheet of black water that stands up out of the floor along its front and falls back
local function sheet(at: Vector3, facing: Vector3, wide: number, tall: number, wait: number, stay: number)
	if calm() then
		return
	end
	local base = CFrame.lookAlong(at, facing)
	for i, look in { { colour = INK, clear = 0.08, grow = 1 }, { colour = VIOLET, clear = 0.7, grow = 1.14 } } do
		local scale = Vector3.new(wide / 2.4, tall / 1.58, wide / 2.4) * look.grow
		local made = Fx.mesh("fx2_wave", base, scale, look.colour, Enum.Material.SmoothPlastic)
		if not made then
			return
		end
		local up = made.CFrame * CFrame.new(0, 0, if i == 2 then 0.15 else 0)
		made.Transparency = 1
		made.CFrame = up - Vector3.new(0, tall, 0)
		task.delay(wait, function()
			made.Transparency = look.clear
			TweenService:Create(made, TweenInfo.new(0.13, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
				CFrame = up,
			}):Play()
			Fx.fade(made, 0.28, { CFrame = up - Vector3.new(0, tall, 0), Transparency = 1 }, stay)
		end)
		Debris:AddItem(made, wait + stay + 0.6)
	end
end

---------------------------------------------------------------- the floor shapes of his blows

-- points over a shape, and the way the blow goes at each
local function over(shape: any, foot: CFrame): { { at: Vector3, way: Vector3, far: number } }
	local out: { { at: Vector3, way: Vector3, far: number } } = {}
	local function add(x: number, z: number, way: Vector3, far: number)
		table.insert(out, { at = foot:PointToWorldSpace(Vector3.new(x, 0, z)), way = way, far = far })
	end
	local look = foot.LookVector
	if shape.kind == "strip" then
		local count = math.ceil(shape.length / 2.6)
		for i = 1, count do
			local d = (i - 0.5) * shape.length / count
			add(((i % 2) - 0.5) * shape.half * 0.6, -d, look, d / shape.length)
		end
	elseif shape.kind == "cone" then
		local half = math.rad(shape.half)
		for ring, radius in { shape.radius * 0.5, shape.radius * 0.88 } do
			local count = math.clamp(math.ceil(half * 2 * radius / 4), 2, 9)
			for i = 1, count do
				local a = -half + half * 2 * (i - 0.5) / count
				local way = CFrame.Angles(0, a, 0):VectorToWorldSpace(look)
				add(-math.sin(a) * radius, -math.cos(a) * radius, way, ring / 2)
			end
		end
	else
		local ahead = shape.ahead or 0
		local count = math.clamp(math.ceil(shape.radius * 6.283 / 4.5), 8, 16)
		for i = 1, count do
			local a = i / count * 6.283
			local way = CFrame.Angles(0, a, 0):VectorToWorldSpace(look)
			add(-math.sin(a) * shape.radius * 0.85, -ahead - math.cos(a) * shape.radius * 0.85, way, 0.85)
		end
	end
	return out
end

-- second: the black tide, taller and darker. water: the blow that strikes again, standing higher
local function strike(shape: any, foot: CFrame, second: boolean, heavy: boolean, water: boolean?)
	local points = over(shape, foot)
	local tall = if water then 4.6 elseif heavy then 3.8 elseif second then 2.6 else 1.6
	local size = if shape.kind == "strip" then shape.half * 2.2 else 3.4
	for i, point in points do
		local wait = point.far * 0.09
		if i % 2 == 1 or shape.kind == "strip" then
			stain(point.at, size * (if second then 1.3 else 1), if second then 1.5 else 0.7)
		end
		if second or heavy then
			sheet(point.at, point.way, size * 1.15, tall, wait, 0.12)
		end
		task.delay(wait, function()
			local at = point.at + Vector3.new(0, 0.4, 0)
			if i % 2 == 0 or #points <= 8 then
				burst(at, if second then 3 else 2, if second then 2.2 else 1.4, 7, 0.7, 4)
				burst(at, 1, if second then 2.6 else 1.8, 6, 0.55, 3, true)
			end
			spray(at, 3, if second then 26 else 18, FOAM, 0.55)
			if second then
				spray(at, 3, 30, INK, 0.9)
			end
		end)
	end
	if shape.kind == "circle" then
		local middle = foot:PointToWorldSpace(Vector3.new(0, 0, -(shape.ahead or 0)))
		stain(middle, shape.radius * 2.2, 1.6)
		burst(middle + Vector3.new(0, 1, 0), 10, 3.2, 14, 0.8, 8)
		spray(middle + Vector3.new(0, 0.5, 0), 20, 40, FOAM, 0.7)
	end
end

-- the ring that runs out from his landing and is jumped
local function tide(middle: Vector3, look: Vector3, speed: number, reach: number)
	for k = 1, 6 do
		local radius = reach * k / 6
		task.delay(radius / speed, function()
			local count = 14
			for i = 1, count do
				local a = (i + k * 0.5) / count * 6.283
				local way = Vector3.new(math.cos(a), 0, math.sin(a))
				local at = middle + way * radius
				if i % 2 == k % 2 then
					sheet(at, way, radius * 0.5 + 1, 1.5, 0, 0.05)
				else
					burst(at + Vector3.new(0, 0.5, 0), 1, 1.8, 3, 0.4, 2, k % 2 == 0)
				end
				spray(at + Vector3.new(0, 0.3, 0), 1, 16, FOAM, 0.45)
			end
		end)
	end
	sheet(middle, look, 5, 3.5, 0, 0.1)
end

---------------------------------------------------------------- what clings to him

local function stream(body: Body, on: Instance, one: number, two: number, set: (ParticleEmitter) -> ()): Stream
	local e = emitter(on)
	set(e)
	local made: Stream = { e = e, one = one, two = two }
	table.insert(body.streams, made)
	return made
end

-- a thin dark flame: small, short lived, running up what it sits on and held to it
local function flame(e: ParticleEmitter, size: number, edge: boolean)
	ink(e, size, 0.35, 0.05)
	if edge then
		e.Color = ColorSequence.new(VIOLET)
		e.LightEmission, e.ZOffset = 0.6, -0.4
		e.Size = NumberSequence.new(size * 1.3, size * 0.5)
		e.Transparency = NumberSequence.new(0.45, 1)
	end
	e.Rotation, e.RotSpeed = NumberRange.new(-12, 12), NumberRange.new(0)
	e.Squash = NumberSequence.new(0.7)
	e.Lifetime = NumberRange.new(0.4, 0.8)
	e.Speed, e.SpreadAngle = NumberRange.new(0, 0.6), Vector2.new(180, 180)
	e.Acceleration = Vector3.new(0, 9, 0)
	e.LockedToPart = true
end

local function dress(m: any): Body
	local pieces = m.body.pieces
	local scale: number = m.body.scale or 1
	local root = m.body.folder.Parent:GetPivot()
	local body: Body = {
		folder = m.body.folder,
		streams = {},
		holders = {},
		trails = {},
		pool = nil,
		rim = nil,
		floor = m.floor,
		last = root.Position,
		imaged = 0,
		reserved = 0,
		spin = 0,
		clip = "",
		t = 0,
		second = false,
		tall = false,
		foot = nil,
		gone = false,
	}
	-- flames on a part of him, how many a second in each phase
	local function burn(piece: string, one: number, two: number, size: number)
		local found = pieces[piece]
		if not found then
			return
		end
		stream(body, found.part, one, two, function(e)
			flame(e, size * scale, false)
		end)
		stream(body, found.part, one * 0.4, two * 0.4, function(e)
			flame(e, size * scale, true)
		end)
	end
	burn("UpperTorso", 30, 44, 1)
	burn("LeftUpperArm", 12, 16, 0.75)
	burn("RightUpperArm", 12, 16, 0.75)
	-- the cape, while he wears it
	for _, name in { "Mantle1", "Mantle2", "Mantle3", "Mantle4", "Mantle5" } do
		burn(name, 6, 0, 0.9)
	end
	burn("LowerTorso", 0, 16, 0.9)
	burn("LeftLowerLeg", 0, 10, 0.7)
	burn("RightLowerLeg", 0, 10, 0.7)
	local blade = pieces.Weapon
	if blade then
		local part = blade.part
		stream(body, part, 4, 16, function(e)
			flame(e, 0.55 * scale, false)
		end).striking = 40
		stream(body, part, 3, 8, function(e)
			flame(e, 0.55 * scale, true)
		end).striking = 16
		-- the cut he leaves in the air: an ink band over most of the blade and a violet edge at the point
		local long = part.Size.Z / 2
		local hand = pieces.RightHand and pieces.RightHand.part.Position or part.Position
		local plus, minus = part.CFrame * Vector3.new(0, 0, long), part.CFrame * Vector3.new(0, 0, -long)
		local way = if (plus - hand).Magnitude > (minus - hand).Magnitude then 1 else -1
		for i, look in
			{
				{ from = -0.5, to = 1, colour = INK, clear = 0.05, glow = 0 },
				{ from = 0.8, to = 1.25, colour = VIOLET, clear = 0.15, glow = 0.7 },
			}
		do
			local a, b = Instance.new("Attachment"), Instance.new("Attachment")
			a.Position = Vector3.new(0, 0, way * long * look.from)
			b.Position = Vector3.new(0, 0, way * long * look.to)
			a.Parent, b.Parent = part, part
			local trail = Instance.new("Trail")
			trail.Name = if i == 1 then "Ink" else "Edge"
			trail.Attachment0, trail.Attachment1 = a, b
			trail.Color = ColorSequence.new(look.colour)
			trail.Transparency = NumberSequence.new(look.clear, 1)
			trail.LightEmission, trail.LightInfluence = look.glow, 0
			trail.MinLength, trail.Enabled = 0.05, false
			trail.Parent = part
			table.insert(body.trails, trail)
			table.insert(body.holders, a)
			table.insert(body.holders, b)
			table.insert(body.holders, trail)
		end
	end
	local at = Vector3.new(root.X, m.floor + 0.06, root.Z)
	local pool, decal = disc(at, 1, poolPicture(), INK, 1)
	-- twice over, one alone is lost on a sunlit floor
	decal:Clone().Parent = pool
	body.pool = pool
	body.rim = (disc(at - Vector3.new(0, 0.02, 0), 1, poolPicture(), VIOLET, 1))
	return body
end

local function fade(part: BasePart?, clear: number, wide: number, at: CFrame, dt: number)
	if not part then
		return
	end
	local share = math.min(dt * 5, 1)
	for _, decal in part:GetChildren() do
		if decal:IsA("Decal") then
			decal.Transparency += (clear - decal.Transparency) * share
		end
	end
	local now = part.Size.X + (wide - part.Size.X) * share
	part.Size = Vector3.new(now, 0.05, now)
	part.CFrame = at
end

-- three dark shapes of him left behind a fast move
local function image(m: any)
	for name, piece in m.body.pieces do
		local part: BasePart = piece.part
		if part.Transparency > 0.5 or string.match(name, "^Tabard") or string.match(name, "^Mantle[1-4]$") then
			continue
		end
		local copy = part:Clone()
		copy:ClearAllChildren()
		if copy:IsA("MeshPart") then
			copy.TextureID = ""
		end
		copy.Color, copy.Material, copy.Transparency = DEEP, Enum.Material.SmoothPlastic, 0.45
		copy.Anchored, copy.CanCollide, copy.CanQuery, copy.CanTouch, copy.CastShadow = true, false, false, false, false
		copy.Parent = workspace
		Fx.fade(copy, 0.25, { Transparency = 1, Color = VIOLET }, 0.03)
		Debris:AddItem(copy, 0.35)
	end
end

local function crossed(at: number?, from: number, to: number): boolean
	return at ~= nil and at > from and at <= to
end

-- where he stands and which way, on the floor
local function footing(body: Body): CFrame
	local pivot = (body.folder.Parent :: Model):GetPivot()
	local look = Vector3.new(pivot.LookVector.X, 0, pivot.LookVector.Z)
	local at = Vector3.new(pivot.X, body.floor + 0.05, pivot.Z)
	return CFrame.lookAlong(at, if look.Magnitude > 0.01 then look.Unit else Vector3.new(0, 0, -1))
end

-- where the step through the dark comes out: past whoever is nearest, on the line from him
local function behind(from: Vector3, past: number): Vector3?
	local best: Vector3? = nil
	for _, one in Players:GetPlayers() do
		local at = one.Character and one.Character:GetPivot().Position
		if at and (not best or (at - from).Magnitude < (best - from).Magnitude) then
			best = at
		end
	end
	local way = best and Vector3.new(best.X - from.X, 0, best.Z - from.Z)
	return if best and way and way.Magnitude > 0.1 then best + way.Unit * past else nil
end

local function moments(body: Body, m: any, attack: string, from: number)
	local marks: { [string]: number } = m.marks
	local t: number = m.t
	local row: any = Mobs.aurel.attacks[attack]
	if not row then
		return
	end
	local foot = footing(body)
	local chest = foot.Position + Vector3.new(0, 4, 0)
	local heavy = row.blow == "heavy"
	if from < 0 then
		-- the water is drawn in to him
		if not calm() then
			local ball = hidden(chest)
			ball.Shape = Enum.PartType.Ball
			ball.Size = Vector3.one * (if body.second then 13 else 8)
			local e = emitter(ball)
			fringe(e, 0.9, 0.6)
			e.Shape = Enum.ParticleEmitterShape.Sphere
			e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
			e.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
			e.Lifetime = NumberRange.new(0.4)
			e.Speed = NumberRange.new(ball.Size.X * 0.9)
			e.Rate = if body.second then 30 else 14
			e.Enabled = true
			local release = math.max((marks.release or 0.6) - 0.3, 0.15)
			task.delay(release, function()
				e.Enabled = false
			end)
			Debris:AddItem(ball, release + 0.6)
		end
	end
	if crossed(marks.release, from, t) then
		burst(foot.Position + Vector3.new(0, 1, 0), 5, 2.4, 9, 0.8, 2)
		if body.second then
			burst(chest - foot.LookVector * 2, 4, 3, 6, 0.9, 3, true)
		end
	end
	for i, blow in Enemy.blows(row) do
		if not crossed(marks[`hit{i}`] or blow.at, from, t) then
			continue
		end
		local shape: any = blow.shape
		local strikeRow = row.strikes and row.strikes[i]
		if strikeRow and strikeRow.ring then
			local middle = foot:PointToWorldSpace(Vector3.new(0, 0, -(shape.ahead or 0)))
			tide(middle, foot.LookVector, strikeRow.ring.speed, strikeRow.ring.reach)
		elseif not (i == 2 and marks.wake1) then
			body.foot = foot
			strike(shape, foot, body.second, heavy)
			-- the two that split the floor are heard by their ground cue (client/BossVoice)
			if attack:find("^highwater") == nil and attack:find("^spring_tide") == nil then
				sound(if body.second then "shadow_hit" else "shadow_cut", foot.Position)
			end
		end
	end
	local wake = marks.wake1
	if wake and crossed(wake - 0.25, from, t) then
		local blow = Enemy.blows(row)[1]
		local struck = body.foot or foot
		for k, point in over(blow.shape, struck) do
			stain(point.at, 4.5, 0.9)
			burst(point.at + Vector3.new(0, 0.6, 0), 1, 2.4, 2, 0.6, 5, k % 2 == 0)
		end
		sound("shadow_wake", struck.Position)
	end
	if wake and crossed(marks.hit2 or wake + 0.25, from, t) then
		strike(Enemy.blows(row)[1].shape, body.foot or foot, true, true, true)
		sound("shadow_wake_hit", (body.foot or foot).Position)
	end
	if crossed(marks.vanish1, from, t) then
		stain(foot.Position, 7, 0.6)
		burst(chest - Vector3.new(0, 1, 0), 16, 3.4, 8, 0.7, -12)
		burst(chest, 8, 3.8, 6, 0.6, -8, true)
		sound("shadow_vanish", foot.Position)
	end
	-- the warning of the step: the dark opens where he will rise
	if marks.appear1 and crossed(0.55, from, t) then
		local at = behind(foot.Position, 6)
		if at then
			local floor = Vector3.new(at.X, body.floor, at.Z)
			stain(floor, 10, 0.5)
			burst(floor + Vector3.new(0, 0.5, 0), 6, 2, 3, 0.6, 6, true)
		end
	end
	if crossed(marks.appear1, from, t) then
		burst(foot.Position + Vector3.new(0, 1, 0), 14, 3.2, 12, 0.7, 10)
		spray(foot.Position + Vector3.new(0, 0.5, 0), 14, 28, FOAM, 0.6)
		sound("shadow_appear", foot.Position)
	end
end

-- the change: black water spreads to twenty studs and stands up round him
local function change(body: Body)
	local foot = footing(body)
	stain(foot.Position, 40, 3)
	for k, radius in { 6, 13, 20 } do
		for i = 1, 6 + k * 3 do
			local a = i / (6 + k * 3) * 6.283 + k
			local way = Vector3.new(math.cos(a), 0, math.sin(a))
			local at = foot.Position + way * radius
			sheet(at, way, 4 + k, 3 + k * 1.4, (k - 1) * 0.16, 0.45)
			if i % 3 == 0 then
				task.delay((k - 1) * 0.16, function()
					burst(at + Vector3.new(0, 1, 0), 3, 4, 8, 1.2, 8, i % 2 == 0)
					spray(at, 5, 40, FOAM, 0.8)
				end)
			end
		end
	end
	sound("shadow_burst", foot.Position)
end

---------------------------------------------------------------- per frame

function ShadowFx.step(m: any, spent: { BossFxRules.Spent }, fresh: boolean, from: number, dt: number)
	local body = bodies[m.id]
	if body and body.folder ~= m.body.folder then
		ShadowFx.forget(m.id)
		body = nil
	end
	local model = m.body.folder.Parent
	if not model then
		return
	end
	if not body then
		body = dress(m)
		bodies[m.id] = body
	end
	local b = body :: Body
	b.floor = m.floor
	local foot = footing(b)
	local camera = workspace.CurrentCamera
	local far = (foot.Position - camera.CFrame.Position).Magnitude > SEEN
	local torso = m.body.pieces.UpperTorso
	local unseen = torso ~= nil and torso.part.Transparency > 0.9
	local stage = model:GetAttribute("BossStage")
	local dead = string.match(m.clip, "^death") ~= nil
	local asleep = stage == "asleep" or string.match(m.clip, "^sleep") ~= nil
	local phase = model:GetAttribute("BossPhase")
	local second = phase == 2 or string.match(m.clip, "2$") ~= nil
	if m.clip == "roar2" then
		second = m.t >= (m.marks.burst1 or 1.5)
		if second and not fresh and crossed(m.marks.burst1 or 1.5, from, m.t) then
			change(b)
		end
	elseif not second then
		second = b.second and (phase == nil) and not asleep
	end
	b.second = second
	local striking = BossFxRules.striking(m.marks, m.t) and string.match(m.clip, "^attack_") ~= nil
	local off = far or unseen or dead or asleep or calm() or m.held
	local live = 0
	if second ~= b.tall then
		b.tall = second
		for _, s in b.streams do
			local grow = if second then 1.45 else 1 / 1.45
			local points = {}
			for _, point in s.e.Size.Keypoints do
				table.insert(points, NumberSequenceKeypoint.new(point.Time, point.Value * grow))
			end
			s.e.Size = NumberSequence.new(points)
		end
	end
	for _, s in b.streams do
		local rate = if second then s.two else s.one
		if striking and second and s.striking then
			rate = s.striking
		end
		s.e.Rate = rate
		s.e.Enabled = not off and rate > 0
		live += if s.e.Enabled then rate * 0.6 else 0
	end
	for _, trail in b.trails do
		trail.Lifetime = if second then 0.45 else 0.3
		trail.Enabled = striking and not off
	end
	-- what clings to him takes its share of the particles of the creature, the bursts get the rest
	if live > 0 and os.clock() >= b.reserved then
		b.reserved = os.clock() + 1
		BossFxRules.admit(spent, math.floor(live), 1, os.clock())
	end
	b.spin += dt * 0.35
	local under = Vector3.new(foot.X, m.floor + 0.08, foot.Z)
	local gone = far or unseen or asleep
	local breathe = 1 + math.sin(os.clock() * 2.1) * 0.06
	local wide = (if second then 14 else 9) * breathe
	fade(b.pool, if gone or dead then 1 else 0, wide, CFrame.new(under) * CFrame.Angles(0, b.spin, 0), dt)
	fade(
		b.rim,
		if gone or dead then 1 elseif second then 0.25 else 0.4,
		wide * 1.4,
		CFrame.new(under - Vector3.new(0, 0.02, 0)) * CFrame.Angles(0, -b.spin * 1.6, 0),
		dt
	)
	local moved = (foot.Position - b.last) * Vector3.new(1, 0, 1)
	b.last = foot.Position
	if not off and second and moved.Magnitude / math.max(dt, 1e-3) > 28 and os.clock() > b.imaged then
		b.imaged = os.clock() + 0.08
		image(m)
		burst(foot.Position + Vector3.new(0, 1, 0), 2, 2.2, 2, 0.6, 1)
	end
	if dead and fresh then
		burst(foot.Position + Vector3.new(0, 4, 0), 22, 3, 6, 1.4, 9)
		burst(foot.Position + Vector3.new(0, 3, 0), 10, 3.5, 5, 1.2, 9, true)
	end
	local attack = string.match(m.clip, "^attack_(.+)$")
	if attack and not far then
		if fresh then
			b.foot = nil
		end
		moments(b, m, attack, if fresh then -1 else from)
	end
end

function ShadowFx.forget(id: number)
	local body = bodies[id]
	if not body then
		return
	end
	bodies[id] = nil
	for _, s in body.streams do
		s.e:Destroy()
	end
	for _, holder in body.holders do
		holder:Destroy()
	end
	for _, part in { body.pool, body.rim } do
		if part then
			part:Destroy()
		end
	end
end

for _, layers in BossSounds.SPELLS do
	for _, layer in layers do
		for _, id in layer.ids do
			Sfx.load(id, "World")
		end
		if layer.spare then
			Sfx.load(layer.spare, "World")
		end
	end
end

return ShadowFx
