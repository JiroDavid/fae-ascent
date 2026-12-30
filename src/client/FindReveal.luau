--!strict
-- a rare weapon rises out of the body it came from, floats in a soft light and flies to its finder. Show only: the
-- server has already given it, so anything may cut this short and nothing is lost. Times: Rules/FindBeat
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FindBeat = require(ReplicatedStorage:WaitForChild("Shared").Rules.FindBeat)
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Slips = require(script.Parent:WaitForChild("Slips"))

-- art/fx_textures_v2.py, white so the colour tints them
local SOFT = "rbxassetid://84454343674612"
local OWN = FindBeat.TEXTURES
local RING = if OWN.ring ~= 0 then `rbxassetid://{OWN.ring}` else "rbxassetid://123541174507342"
local FLARE = "rbxassetid://76202895184569"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local UP = CFrame.Angles(math.pi / 2, 0, 0)
-- more drops at once than this and the oldest goes
local MOST = 3

local player = Players.LocalPlayer

export type Piece = { part: BasePart, offset: CFrame, left: boolean }
export type Find = { at: Vector3, pieces: { Piece }, colour: Color3, small: boolean? }

local FindReveal = {}

local live: { () -> () } = {}

local function calm(): boolean
	return GuiService.ReducedMotionEnabled or player:GetAttribute("Effects") == false
end

local function still(part: BasePart)
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
end

local function ghost(parent: Instance, size: Vector3, at: CFrame): Part
	local part = Instance.new("Part")
	still(part)
	part.Transparency, part.Size, part.CFrame = 1, size, at
	part.Parent = parent
	return part
end

local function ground(at: Vector3): Vector3
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.RespectCanCollide = true
	local skip: { Instance } = {}
	for _, one in Players:GetPlayers() do
		if one.Character then
			table.insert(skip, one.Character)
		end
	end
	local mobs = workspace:FindFirstChild("Mobs")
	if mobs then
		table.insert(skip, mobs)
	end
	params.FilterDescendantsInstances = skip
	local hit = workspace:Raycast(at + Vector3.new(0, 5, 0), Vector3.new(0, -30, 0), params)
	return if hit then hit.Position else at
end

-- a picture lying flat on the ground, its light its own
local function flat(parent: Instance, at: Vector3, picture: string, colour: Color3): (Part, ImageLabel)
	local part = ghost(parent, Vector3.new(1, 0.05, 1), CFrame.new(at + Vector3.new(0, 0.12, 0)))
	local gui = Instance.new("SurfaceGui")
	gui.Face, gui.LightInfluence, gui.Brightness = Enum.NormalId.Top, 0, 2
	gui.SizingMode, gui.CanvasSize = Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(256, 256)
	gui.Parent = part
	local image = Instance.new("ImageLabel")
	image.BackgroundTransparency, image.Size = 1, UDim2.fromScale(1, 1)
	image.Image, image.ImageColor3, image.ImageTransparency = picture, colour, 1
	image.Parent = gui
	return part, image
end

-- one sheet of the column, turned to the camera about its own axis. Little light of its own is added, or it is lost
-- against a day sky: its colour covers
local function sheet(holder: BasePart, foot: Attachment, head: Attachment, colour: Color3, picture: number?): Beam
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = foot, head
	if picture then
		beam.Texture, beam.TextureMode =
			if picture ~= 0 then `rbxassetid://{picture}` else SOFT, Enum.TextureMode.Stretch
		beam.TextureLength, beam.TextureSpeed = 1, 0
	end
	beam.Segments, beam.FaceCamera, beam.LightInfluence = 12, true, 0
	beam.LightEmission, beam.Brightness = 0.15, 1.6
	beam.Color = ColorSequence.new(colour:Lerp(Color3.new(1, 1, 1), 0.15), colour)
	beam.Width0, beam.Width1 = 0, 0
	beam.Parent = holder
	return beam
end

-- the sheets of a column: share of its width, how much it covers, the picture (nil: plain). Without our own picture
-- thin plain sheets one in another make the soft edge
local SHEETS: { { any } } = if OWN.column ~= 0
	then { { 1.3, 0.95, OWN.column }, { 0.7, 0.8, OWN.column }, { 0.07, 0.6 } }
	else { { 1, 0.9, 0 }, { 0.75, 0.75, 0 }, { 0.55, 0.14 }, { 0.3, 0.28 }, { 0.09, 0.6 } }

local function emitter(parent: Instance, picture: string, colour: Color3): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Texture, made.Color = picture, ColorSequence.new(colour)
	made.Rate, made.LightInfluence = 0, 0
	made.Parent = parent
	return made
end

local function fade(from: number, to: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, from),
		NumberSequenceKeypoint.new(0.7, to),
		NumberSequenceKeypoint.new(1, 1),
	})
end

-- the middle of the weapon in its own space, and how far each hand's pieces stand aside
local function middle(pieces: { Piece }): number
	local low, high = math.huge, -math.huge
	for _, piece in pieces do
		local z, long = piece.offset.Position.Z, piece.part.Size.Z / 2
		low, high = math.min(low, z - long), math.max(high, z + long)
	end
	return if low < high then (low + high) / 2 else 0
end

-- shows one find. The returned function says that its card is on the screen
function FindReveal.show(find: Find): () -> ()
	local beat = if find.small then FindBeat.SMALL else FindBeat.FULL
	local quiet = calm()
	local colour = find.colour
	local foot = ground(find.at)
	local folder = Instance.new("Folder")
	folder.Name = "Find"

	local ring, ringImage = flat(folder, foot, RING, colour)
	-- a second ring stays under it, so the place is marked while it floats
	local poolPart, pool = flat(folder, foot, RING, colour)
	poolPart.Size = Vector3.new(beat.wide * 1.6, 0.05, beat.wide * 1.6)

	local holder = ghost(folder, Vector3.one * 0.2, CFrame.new(foot))
	local bottom, top = Instance.new("Attachment"), Instance.new("Attachment")
	-- the picture is faint at its ends, so it starts under the ground and the foot is soft
	bottom.Position, top.Position = Vector3.new(0, -1.5, 0), Vector3.new(0, beat.column, 0)
	bottom.Parent, top.Parent = holder, holder
	local sheets: { Beam } = {}
	for i, row in SHEETS do
		sheets[i] = sheet(holder, bottom, top, colour, row[3])
	end

	local carrier = ghost(folder, Vector3.one * 0.4, CFrame.new(foot))
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = colour, 8, 0, false
	light.Parent = carrier
	-- a lamp of its own on the side the camera sees, for this moment only
	local lamp = ghost(folder, Vector3.one * 0.2, CFrame.new(foot))
	local white = Instance.new("PointLight")
	white.Color, white.Range, white.Shadows = colour:Lerp(Color3.new(1, 1, 1), 0.7), 8, false
	white.Brightness, white.Parent = 0, lamp
	local motes = emitter(carrier, SPARK, colour:Lerp(Color3.new(1, 1, 1), 0.4))
	motes.Lifetime, motes.Speed = NumberRange.new(0.9, 1.5), NumberRange.new(0.6, 1.6)
	motes.Size = NumberSequence.new(0.42, 0)
	motes.SpreadAngle, motes.LightEmission, motes.Brightness = Vector2.new(180, 180), 0.25, 2

	local dustPart = ghost(folder, Vector3.new(2, 0.2, 2), CFrame.new(foot + Vector3.new(0, 0.3, 0)))
	local dust = emitter(dustPart, SMOKE, Color3.fromRGB(150, 135, 115))
	dust.Shape, dust.ShapeStyle = Enum.ParticleEmitterShape.Cylinder, Enum.ParticleEmitterShapeStyle.Surface
	dust.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	dust.Lifetime, dust.Speed, dust.Drag = NumberRange.new(0.5, 0.9), NumberRange.new(9, 13), 4
	dust.Size = NumberSequence.new(0.8, 2.2)
	dust.Transparency = NumberSequence.new(0.55, 1)

	local centre = middle(find.pieces)
	local model = Instance.new("Model")
	model.Parent = folder
	local low, high, broad = 0, 0, 0.5
	for _, piece in find.pieces do
		still(piece.part)
		piece.part.Parent = model
		local z, long = piece.offset.Position.Z, piece.part.Size.Z / 2
		low, high = math.min(low, z - long), math.max(high, z + long)
		broad = math.max(broad, math.min(piece.part.Size.Y, 0.9))
	end
	local rim = Instance.new("Highlight")
	rim.FillTransparency, rim.DepthMode = 1, Enum.HighlightDepthMode.Occluded
	rim.OutlineColor, rim.OutlineTransparency = colour:Lerp(Color3.new(1, 1, 1), 0.45), 0.15
	rim.Adornee, rim.Parent = model, model

	local sliver = ghost(folder, Vector3.new(0.3, broad, 0.16), CFrame.new(foot))
	sliver.Material, sliver.Color = Enum.Material.Neon, Color3.new(1, 1, 1)

	-- the catch: made now, an emitter born in the frame it bursts may show nothing
	local catch = ghost(folder, Vector3.one, CFrame.new(foot))
	catch.Shape, catch.Material, catch.Color = Enum.PartType.Ball, Enum.Material.Neon, colour
	local glint = emitter(catch, FLARE, colour:Lerp(Color3.new(1, 1, 1), 0.5))
	glint.Lifetime, glint.Speed, glint.LightEmission = NumberRange.new(beat.glint), NumberRange.new(0), 0.6
	glint.Brightness, glint.LockedToPart = 2, true
	glint.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.6),
		NumberSequenceKeypoint.new(0.25, 3.5),
		NumberSequenceKeypoint.new(1, 0),
	})

	-- out from behind the finder and to the free half of the view, unless a wall stands there
	local spot = foot
	local mine = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	local camera = workspace.CurrentCamera
	local side = camera.CFrame.RightVector * Vector3.new(1, 0, 1)
	if mine and side.Magnitude > 0.1 then
		local from, right = (mine :: BasePart).Position, side.Unit
		local x, z = FindBeat.spot(from.X, from.Z, foot.X, foot.Z, right.X, right.Z)
		local out = ground(Vector3.new(x, foot.Y, z))
		local params = RaycastParams.new()
		params.FilterType, params.RespectCanCollide = Enum.RaycastFilterType.Exclude, true
		params.FilterDescendantsInstances = { player.Character :: Instance, workspace:FindFirstChild("Mobs") or folder }
		local up = Vector3.new(0, 2, 0)
		if math.abs(out.Y - foot.Y) < 6 and not workspace:Raycast(foot + up, out - foot, params) then
			spot = out
		end
	end

	local born = os.clock()
	local card, burst = false, false
	-- walking up to it counts, standing on it at the kill does not
	local away = false
	local left: number?, from = nil :: number?, Vector3.zero
	local landed: number? = nil
	local turn = 0
	local step: RBXScriptConnection

	local function place(at: Vector3, yaw: number, scale: number, seen: boolean)
		local base = CFrame.new(at) * CFrame.Angles(0, yaw, 0) * UP * CFrame.new(0, 0, -centre * scale)
		for _, piece in find.pieces do
			local offset = piece.offset.Rotation + piece.offset.Position * scale
			-- the off hand beside the main one
			local aside = CFrame.new(0, if piece.left then -1 * scale else 0, 0)
			piece.part.CFrame = base * aside * offset
			piece.part.LocalTransparencyModifier = if seen then 0 else 1
		end
	end

	local function stop()
		if not folder.Parent then
			return
		end
		step:Disconnect()
		folder:Destroy()
		local i = table.find(live, stop)
		if i then
			table.remove(live, i)
		end
	end

	step = RunService.PreRender:Connect(function(dt: number)
		local age = os.clock() - born
		local char = player.Character
		local hand = char and (char:FindFirstChild("RightHand") or char:FindFirstChild("HumanoidRootPart"))
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local up = FindBeat.rise(beat, age)
		local bob = if quiet then 0 else math.sin(age * 2.2) * 0.12 * up
		local under = foot:Lerp(spot, if quiet then 1 else up)
		local hover = under + Vector3.new(0, 0.6 + (beat.height - 0.6) * (if quiet then 1 else up) + bob, 0)
		holder.CFrame = CFrame.new(under)
		poolPart.CFrame = CFrame.new(under + Vector3.new(0, 0.1, 0))

		if age > beat.hold and not burst then
			burst = true
			if not quiet then
				dust:Emit(beat.dust)
				motes.Rate = if find.small then 6 else 12
			end
			Sfx.play("slam", { at = foot, volume = 0.45 })
			Sfx.play("reward")
		end

		-- the ring runs out once and is gone, calm: it only lies there a moment
		local r = math.clamp((age - beat.hold) / beat.ring, 0, 1)
		local wide = if quiet then beat.wide * 2 else 1 + r * beat.wide * 3
		ring.Size = Vector3.new(wide, 0.05, wide)
		ringImage.ImageTransparency = if age < beat.hold or r >= 1 then 1 else 0.25 + 0.75 * r * r

		local shown = math.clamp((age - beat.hold) / 0.4, 0, 1)
		if left then
			shown *= 1 - math.clamp((age - left) / (beat.fly * 0.7), 0, 1)
		end
		local breath = if quiet then 1 else 1 + 0.06 * math.sin(age * 3)
		for n, beam in sheets do
			local row = SHEETS[n]
			local across = beat.wide * (row[1] :: number) * shown * breath
			beam.Width0, beam.Width1 = across, across * 0.55
			local cover = (row[2] :: number) * shown
			beam.Transparency = fade(1 - cover, 1 - cover * 0.6)
		end
		pool.ImageTransparency = 1 - 0.8 * shown

		if not quiet then
			turn += dt * 1.1
		end

		if not left then
			local near = root ~= nil and ((root :: BasePart).Position - foot).Magnitude <= FindBeat.NEAR
			away = away or (root ~= nil and not near)
			carrier.CFrame = CFrame.new(hover)
			light.Brightness = 1.4 * up
			local scale = 0.55 + 0.45 * up
			place(hover, turn, scale, age > beat.hold)
			rim.Enabled = age > beat.hold
			local toward = workspace.CurrentCamera.CFrame.Position - hover
			lamp.CFrame = CFrame.new(hover + toward.Unit * math.min(2.5, toward.Magnitude))
			white.Brightness = 2.2 * up
			-- once, from the grip to the tip, when it has come to rest
			local run = (age - beat.hold - beat.rise * 0.8) / 0.7
			sliver.Transparency = if quiet or run <= 0 or run >= 1 then 1 else 0.15 + 0.7 * math.abs(run * 2 - 1)
			local z = high + (low - high) * math.clamp(run, 0, 1)
			local base = CFrame.new(hover) * CFrame.Angles(0, turn, 0) * UP
			sliver.CFrame = base * CFrame.new(0, 0, (z - centre) * scale)
			if FindBeat.flies(beat, age, away and near, card, Slips.held()) then
				left, from = age, hover
				motes.Rate = 0
				sliver.Transparency = 1
			end
			return
		end

		-- on its way. Somebody who is gone or far off gets no flight, only the fade
		local target = hand and (hand :: BasePart).Position
		if not target or (target - from).Magnitude > 150 then
			stop()
			return
		end
		if quiet then
			if age - left > 0.3 then
				stop()
			end
			return
		end
		local t = (age - left) / beat.fly
		local share, lift = FindBeat.arc(t)
		if t < 1 then
			local at = from:Lerp(target, share) + Vector3.new(0, lift * 3, 0)
			carrier.CFrame = CFrame.new(at)
			lamp.CFrame = CFrame.new(at)
			place(at, turn + share * 5, 1 - 0.4 * share, true)
			return
		end
		-- caught: the weapon is in the hand, one burst there, one pulse of light, one sound
		if not landed then
			landed = age
			model:Destroy()
			sliver:Destroy()
			catch.CFrame = CFrame.new(target)
			glint:Emit(1)
			Sfx.play("combo_lit")
		end
		local after = (age - (landed :: number)) / beat.glint
		catch.CFrame, carrier.CFrame = CFrame.new(target), CFrame.new(target)
		catch.Size = Vector3.one * (0.6 + 2.6 * math.min(1, after))
		catch.Transparency = 0.35 + 0.65 * math.min(1, after)
		light.Range, light.Brightness = 11, 3.5 * math.max(0, 1 - after)
		white.Brightness = 0
		-- the burst lives as long as its picture
		if after >= 1.1 then
			stop()
		end
	end)

	folder.Parent = workspace
	table.insert(live, stop)
	while #live > MOST do
		live[1]()
	end
	return function()
		card = true
	end
end

return FindReveal
