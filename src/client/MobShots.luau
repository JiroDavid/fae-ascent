--!strict
-- what enemies throw: arrows, stones, thorn seeds, globs and barbs. The server says where one started and how fast;
-- this draws the same flight, leaves something behind it and breaks it where it ends. MobView calls fire for the
-- message and step once a frame. Sounds are in Data/BossSounds.SHOTS and play without BossSoundMode: before them a
-- spit made no sound at all
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BossFxData = require(Shared.Data.BossFx)
local BossSounds = require(Shared.Data.BossSounds)
local MobClipIndex = require(Shared.Data.MobClipIndex)
local Mobs = require(Shared.Data.Mobs)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local MobBeats = require(script.Parent:WaitForChild("MobBeats"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local player = Players.LocalPlayer

type Piece = { part: BasePart, offset: CFrame }
type Shot = {
	-- arrow, stone, seed, glob or barb
	look: string,
	pieces: { Piece },
	from: Vector3,
	velocity: Vector3,
	start: number,
	til: number,
	last: Vector3,
	-- a stone starts in the hand that threw it and comes onto its way from there
	off: Vector3,
	seen: number,
	-- studs a second squared it falls
	drop: number,
	-- one that is thrown high goes past bodies on the way
	lob: boolean,
	emitters: { ParticleEmitter },
}

local MobShots = {}
local shots: { Shot } = {}

local BARK, THORN = Color3.fromRGB(92, 70, 46), Color3.fromRGB(56, 42, 32)
local SAP, PALE_SAP = Color3.fromRGB(152, 158, 66), Color3.fromRGB(214, 222, 146)
local MIRE = Color3.fromRGB(88, 104, 52)
local LEAF = Color3.fromRGB(94, 118, 70)
local DUSTY = Color3.fromRGB(150, 140, 120)
local ARROW_TRAIL = Color3.fromRGB(176, 168, 150)
-- studs from the ground under an end in which it counts as having struck the ground
local LOW = 3.5

local function calm(): boolean
	return player:GetAttribute("Effects") == false
end

local function owned(name: string): string?
	local id = BossFxData.TEXTURES[name]
	return if id and id > 0 then `rbxassetid://{id}` else nil
end

local function sound(layers: { BossSounds.Layer }?, at: Vector3, wait: number?)
	for _, layer in layers or {} do
		local how = {
			bus = "World",
			at = at,
			volume = layer.volume,
			pitch = layer.pitch * (1 + (math.random() * 2 - 1) * layer.spread),
			seconds = layer.seconds,
			wait = (wait or 0) + layer.offset,
			near = 18,
			far = 130,
		}
		-- a picked file that is not there leaves its stand-in
		if not Sfx.raw(layer.ids[math.random(#layer.ids)], how) and layer.spare then
			Sfx.raw(layer.spare, how)
		end
	end
end

-- the first spit must not be the silent one
for _, spec in BossSounds.SHOTS do
	for _, layers in spec do
		for _, layer in layers do
			for _, id in layer.ids do
				Sfx.load(id, "World")
			end
			if layer.spare then
				Sfx.load(layer.spare, "World")
			end
		end
	end
end

local function plain(part: BasePart)
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = true, false, false, false, false
	part.Parent = workspace
end

-- a piece of the thing, offset from its middle: our mesh, or a shaped part where the meshes are not in the place
local function piece(mesh: string, offset: CFrame, scale: Vector3, colour: Color3, round: boolean): Piece
	local made: BasePart? = Fx.mesh(mesh, offset, scale, colour, Enum.Material.Wood)
	if made then
		return { part = made, offset = made.CFrame }
	end
	local part: BasePart
	if round then
		local ball = Instance.new("Part")
		ball.Size = scale
		local shape = Instance.new("SpecialMesh")
		shape.MeshType = Enum.MeshType.Sphere
		shape.Parent = ball
		part = ball
	else
		local wedge = Instance.new("WedgePart")
		wedge.Size = Vector3.new(0.14, scale.Y, 0.3)
		part = wedge
		offset *= CFrame.new(0, scale.Y / 2, 0)
	end
	part.Color, part.Material = colour, Enum.Material.Wood
	plain(part)
	return { part = part, offset = offset }
end

-- thorns standing out of a middle, swept back along the flight (which is -Z)
local function spikes(out: { Piece }, count: number, tall: number, at: number, colour: Color3)
	for i = 1, count do
		local round = i / count * 2 * math.pi
		local z = ((i % 2) - 0.5) * at
		local stands = CFrame.new(0, 0, z)
			* CFrame.Angles(0, 0, round)
			* CFrame.new(0, 0.28, 0)
			* CFrame.Angles(math.rad(38), 0, 0)
		local size = tall * (if i % 2 == 0 then 1 else 0.75)
		table.insert(out, piece("fx2_thorn", stands, Vector3.new(size * 1.1, size / 1.346, size * 0.8), colour, false))
	end
end

local BUILD: { [string]: (number) -> { Piece } } = {
	-- a seed pod of dry bark, barbed
	seed = function(across)
		local out = { piece("fx2_boulder", CFrame.identity, Vector3.new(0.6, 0.6, 1) * across * 0.7, BARK, true) }
		spikes(out, 5, across * 0.75, across * 0.5, THORN)
		table.insert(
			out,
			piece(
				"fx2_thorn",
				CFrame.new(0, 0, -across * 0.5) * CFrame.Angles(math.rad(-90), 0, 0),
				Vector3.new(1.1, 0.8, 1.1),
				THORN,
				false
			)
		)
		return out
	end,
	-- a knot of bramble flung hard
	barb = function(across)
		local out = {
			piece(
				"fx2_thorn",
				CFrame.Angles(math.rad(-90), 0, 0) * CFrame.new(0, -across * 0.7, 0),
				Vector3.new(1.3, 1.2, 1.3) * across * 0.8,
				BARK,
				false
			),
		}
		spikes(out, 4, across * 0.7, across * 0.6, THORN)
		return out
	end,
	-- a heavy drop of bog, longer than it is thick
	glob = function(across)
		local core = piece(
			"fx2_drop",
			CFrame.new(0, 0, -across * 0.7) * CFrame.Angles(math.rad(90), 0, 0),
			Vector3.one * across * 0.9,
			MIRE,
			true
		)
		core.part.Material = Enum.Material.Glass
		core.part.Transparency = 0.1
		return { core }
	end,
}

local function trail(part: BasePart, wide: number, life: number, from: Color3, to: Color3, clear: number, glow: number)
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	-- across the way it goes, whichever way the part itself is turned
	a.WorldPosition = part.Position + Vector3.new(0, wide / 2, 0)
	b.WorldPosition = part.Position - Vector3.new(0, wide / 2, 0)
	a.Parent, b.Parent = part, part
	local t = Instance.new("Trail")
	t.Attachment0, t.Attachment1, t.Lifetime = a, b, life
	t.Color, t.FaceCamera = ColorSequence.new(from, to), true
	t.Transparency = NumberSequence.new(clear, 1)
	t.WidthScale = NumberSequence.new(1, 0.15)
	t.LightEmission, t.LightInfluence = glow, if glow > 0.2 then 0.3 else 1
	t.Texture, t.TextureMode = Fx.TEX.brush, Enum.TextureMode.Stretch
	t.Parent = part
end

-- what comes off it on the way
local function shed(
	shot: { ParticleEmitter },
	part: BasePart,
	picture: string,
	colour: Color3,
	rate: number,
	size: number,
	life: number,
	fall: number,
	glow: number
)
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = picture, ColorSequence.new(colour)
	e.Rate, e.Lifetime = rate, NumberRange.new(life * 0.6, life)
	e.Size = NumberSequence.new(size, size * 0.3)
	e.Transparency = NumberSequence.new(0, 1)
	e.Speed, e.SpreadAngle = NumberRange.new(0.5, 3), Vector2.new(180, 180)
	e.Acceleration = Vector3.new(0, -fall, 0)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-260, 260)
	e.LightEmission, e.LightInfluence = glow, if glow > 0.2 then 0.2 else 1
	e.Parent = part
	table.insert(shot, e)
end

local function dress(look: string, core: BasePart, across: number): { ParticleEmitter }
	local out: { ParticleEmitter } = {}
	local drop = owned("drop") or Fx.TEX.spark
	local leaf = owned("leaf") or Fx.TEX.wisp
	if look == "seed" or look == "barb" then
		trail(core, across * 0.8, 0.14, THORN, BARK, 0.25, 0)
		trail(core, across * 0.28, 0.24, PALE_SAP, SAP, 0.35, 0.35)
		if not calm() then
			shed(out, core, leaf, LEAF, 14, 0.5, 0.6, 6, 0)
			shed(out, core, drop, SAP, 16, 0.34, 0.45, 26, 0.15)
			shed(out, core, drop, PALE_SAP, 8, 0.22, 0.3, 12, 0.35)
		end
	elseif look == "glob" then
		trail(core, across * 0.9, 0.16, SAP, MIRE, 0.3, 0.1)
		if not calm() then
			shed(out, core, drop, MIRE, 24, 0.42, 0.45, 30, 0.1)
			shed(out, core, drop, PALE_SAP, 6, 0.2, 0.3, 14, 0.3)
		end
	elseif look == "arrow" then
		trail(core, across * 0.5, 0.18, ARROW_TRAIL, ARROW_TRAIL, 0.75, 0)
	else
		trail(core, across * 0.9, 0.18, MobBeats.STONE, MobBeats.STONE, 0.35, 0)
		if not calm() then
			shed(out, core, owned("chip_2x2") or Fx.TEX.spark, MobBeats.STONE, 12, 0.3, 0.5, 30, 0)
		end
	end
	return out
end

-- the bowman's own arrow, or a shaft of plain wood where his mesh is not in the place
local function arrowPart(): BasePart
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local mobs = meshes and meshes:FindFirstChild("Mobs")
	local found = mobs and mobs:FindFirstChild("bandits_bowman_Arrow")
	local part: BasePart
	if found and found:IsA("MeshPart") then
		part = found:Clone()
	else
		part = Instance.new("Part")
		part.Size, part.Color = Vector3.new(0.14, 0.14, 3.4), Color3.fromRGB(96, 70, 48)
		part.Material = Enum.Material.Wood
	end
	plain(part)
	return part
end

local function lookOf(kind: string, stone: boolean): string
	if kind == "road_bowman" then
		return "arrow"
	elseif stone then
		return "stone"
	elseif kind == "spitter" or kind == "briar_lurker" then
		return "seed"
	elseif string.sub(kind, 1, 10) == "mire_slime" or kind == "slime" then
		return "glob"
	end
	return "barb"
end

-- an arrow and a stone are turned about their pivot, the pieces of the others were measured from their parts
local function place(shot: Shot, frame: CFrame)
	local pivot = shot.look == "arrow" or shot.look == "stone"
	for _, one in shot.pieces do
		if pivot then
			one.part:PivotTo(frame * one.offset)
		else
			one.part.CFrame = frame * one.offset
		end
	end
end

-- what leaves the mouth
local function launch(look: string, from: Vector3, velocity: Vector3)
	local way = CFrame.lookAlong(from, velocity)
	if look == "seed" or look == "barb" then
		Fx.smokeAt(from, SAP, 1.6, 0.3)
		Fx.fling(way, "drop", SAP, 10, 3.5, 0.4, 28, 0.4)
		Fx.fling(way, "leaf", LEAF, 4, 3, 0.55, 40, 0.5)
		Fx.fling(way, "splinter", BARK, 3, 2.5, 0.5, 30, 0.35)
	elseif look == "glob" then
		Fx.fling(way, "drop", MIRE, 9, 3, 0.45, 35, 0.4)
	end
end

function MobShots.fire(id: number, kind: string, attack: string, from: Vector3, velocity: Vector3, start: number)
	local spec = Mobs[kind] and Mobs[kind].attacks[attack]
	local shot = spec and spec.shot
	if not shot then
		return
	end
	local clip = MobClipIndex.get(kind, `attack_{attack}`)
	local stone = clip ~= nil and clip.marks.grab ~= nil
	local look = lookOf(kind, stone)
	local across, now = shot.radius * 1.1, workspace:GetServerTimeNow()
	local held = MobBeats.throw(id)
	local pieces: { Piece }
	if held then
		pieces = { { part = held, offset = CFrame.identity } }
	elseif look == "arrow" then
		-- the arrow's middle is behind its point, which is what flies
		pieces = { { part = arrowPart(), offset = CFrame.new(0, 0, 1.7) } }
	elseif look == "stone" then
		pieces = { { part = MobBeats.stone(CFrame.new(from), across), offset = CFrame.identity } }
	else
		pieces = BUILD[look](across)
	end
	local at = from + velocity * math.max(now - start, 0)
	local one: Shot = {
		look = look,
		pieces = pieces,
		from = from,
		velocity = velocity,
		start = start,
		til = start + shot.life,
		last = from,
		off = if held then held:GetPivot().Position - at else Vector3.zero,
		seen = now,
		drop = shot.drop or 0,
		lob = shot.lob ~= nil,
		emitters = {},
	}
	place(one, CFrame.lookAlong(if held then held:GetPivot().Position else at, velocity))
	one.emitters = dress(look, pieces[1].part, across)
	table.insert(shots, one)
	local sounds = BossSounds.SHOTS[look]
	if not sounds then
		return
	end
	sound(sounds.launch, from)
	launch(look, from, velocity)
	-- the pass is heard where it comes closest, when it is there
	local ear = workspace.CurrentCamera.CFrame.Position
	local share = math.clamp((ear - from):Dot(velocity) / math.max(velocity:Dot(velocity), 1), 0, shot.life)
	sound(sounds.travel, from + velocity * share, math.max(share - 0.35, 0.05))
end

local solid = RaycastParams.new()
solid.FilterType = Enum.RaycastFilterType.Exclude
solid.RespectCanCollide = true

-- splinters standing in the floor where it broke, and what ran out of it
local function stain(at: Vector3, look: string)
	local picture = owned("splat_ground") or owned("crack_small")
	if picture then
		local part = Instance.new("Part")
		part.Size = Vector3.new(3.4, 0.05, 3.4)
		part.CFrame = CFrame.new(at + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, at.X * 2.3 + at.Z, 0)
		part.Transparency = 1
		plain(part)
		local decal = Instance.new("Decal")
		decal.Texture, decal.Face, decal.Transparency = picture, Enum.NormalId.Top, 0.2
		decal.Color3 = if look == "glob" then MIRE else Color3.fromRGB(96, 100, 44)
		decal.Parent = part
		game:GetService("TweenService")
			:Create(decal, TweenInfo.new(0.6, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, 0, false, 1.6), {
				Transparency = 1,
			})
			:Play()
		Debris:AddItem(part, 2.3)
	end
	if look == "glob" or calm() then
		return
	end
	for i = 1, 6 do
		local round = i * 2.4 + at.X
		local far = 0.3 + 0.22 * i
		local foot = at + Vector3.new(math.cos(round) * far, -0.1, math.sin(round) * far)
		local lean = CFrame.Angles(math.rad(20 + 7 * i), 0, 0)
		local tall = 0.5 + 0.12 * (i % 3)
		local one = piece("fx2_thorn", CFrame.identity, Vector3.new(tall, tall, tall), THORN, false)
		one.part.CFrame = CFrame.new(foot) * CFrame.Angles(0, -round + math.pi / 2, 0) * lean * one.offset
		Fx.fade(one.part, 0.5, {}, 1.4 + 0.05 * i)
	end
end

local function burst(shot: Shot, at: Vector3, way: Vector3, struck: boolean)
	if shot.look == "stone" then
		MobBeats.puff(at, 4.5, 14)
		Sfx.play("slam", { at = at, volume = 0.8 })
		Fx.fling(CFrame.lookAlong(at, Vector3.yAxis), "chip", MobBeats.STONE, 12, 6, 0.6, 70, 0.6)
		return
	end
	local sounds = BossSounds.SHOTS[shot.look]
	if not struck then
		-- it ran out of flight: it falls apart, no blow is heard
		sound(sounds and sounds.fizzle, at)
		Fx.smokeAt(at, DUSTY, 1.4, 0.35)
		Fx.fling(CFrame.lookAlong(at, -Vector3.yAxis), "leaf", LEAF, 4, 2, 0.45, 60, 0.6)
		return
	end
	sound(sounds and sounds.impact, at)
	local back = if way.Magnitude > 0.1 then -way.Unit else Vector3.yAxis
	local out = CFrame.lookAlong(at, (back + Vector3.yAxis).Unit)
	local juice = if shot.look == "glob" then MIRE else SAP
	Fx.splash(at, juice:Lerp(Color3.new(1, 1, 1), 0.12), 3, 0.32)
	Fx.fling(out, "drop", juice, 14, 5, 0.5, 65, 0.55)
	Fx.fling(out, "drop", PALE_SAP, 6, 3.5, 0.3, 50, 0.4)
	if shot.look ~= "glob" then
		Fx.fling(out, "splinter", BARK, 9, 6, 0.75, 70, 0.6)
		Fx.fling(out, "leaf", LEAF, 5, 3.5, 0.6, 80, 0.7)
		Fx.smokeAt(at, DUSTY, 1.8, 0.4)
	end
	solid.FilterType = Enum.RaycastFilterType.Exclude
	local ground = workspace:Raycast(at + Vector3.new(0, 0.5, 0), Vector3.new(0, -LOW - 0.5, 0), solid)
	if ground and ground.Normal.Y > 0.7 then
		stain(ground.Position, shot.look)
	end
end

local function finish(shot: Shot, stays: number)
	for _, e in shot.emitters do
		e.Enabled = false
	end
	for i, one in shot.pieces do
		if stays <= 0 then
			one.part.Transparency = 1
		end
		Debris:AddItem(one.part, if stays > 0 then stays else if i == 1 then 0.5 else 0)
	end
end

-- folder: what the enemies stand in, a shot goes through them
function MobShots.step(now: number, folder: Instance?)
	if #shots == 0 then
		return
	end
	local filter: { Instance } = {}
	if folder then
		table.insert(filter, folder)
	end
	local bodies: { Vector3 } = {}
	for _, one in Players:GetPlayers() do
		if one.Character then
			table.insert(filter, one.Character)
			table.insert(bodies, one.Character:GetPivot().Position)
		end
	end
	solid.FilterDescendantsInstances = filter
	for i = #shots, 1, -1 do
		local shot = shots[i]
		local old = shot.last
		local flown = math.max(now - shot.start, 0)
		local at = shot.from + shot.velocity * flown - Vector3.new(0, shot.drop * flown * flown / 2, 0)
		local way = shot.velocity - Vector3.new(0, shot.drop * flown, 0)
		local wall = workspace:Raycast(old, at - old, solid)
		local met = false
		for _, body in if shot.lob then {} else bodies do
			met = met or (body - at).Magnitude < 2.6
		end
		shot.last = at
		local spot = if wall then wall.Position else at + shot.off * math.max(1 - (now - shot.seen) / 0.2, 0)
		local turn = CFrame.identity
		if shot.look == "stone" then
			turn = CFrame.Angles(-flown * 7, 0, 0)
		elseif shot.look == "seed" then
			turn = CFrame.Angles(0, 0, flown * 14) * CFrame.Angles(math.sin(flown * 19) * 0.12, 0, 0)
		elseif shot.look == "barb" then
			turn = CFrame.Angles(0, 0, flown * 18)
		elseif shot.look == "glob" then
			turn = CFrame.Angles(math.sin(flown * 22) * 0.1, math.cos(flown * 17) * 0.1, 0)
		end
		place(shot, CFrame.lookAlong(spot, way) * turn)
		if wall or met or now > shot.til then
			if shot.look == "arrow" then
				if wall then
					-- it stands in what it struck
					shot.pieces[1].offset = CFrame.new(0, 0, 1.2)
					place(shot, CFrame.lookAlong(spot, way))
					finish(shot, 1.6)
				else
					Fx.sparks(spot, ARROW_TRAIL, 8, 14)
					finish(shot, 0)
				end
			else
				burst(shot, spot, way, wall ~= nil or met)
				finish(shot, 0)
			end
			table.remove(shots, i)
		end
	end
end

return MobShots
