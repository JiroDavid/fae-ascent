--!strict
-- what goes on behind the bars of the tower gate (Data/TowerGate): dim mist, and while "The Shadow at the Gate" is told
-- the golem as a shape in it, who breathes and now and then leans on the doors. Everybody sees the gate of their own
-- story (Rules/GateState), so all of it is local. Without the gate in the world nothing here does anything
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Data = require(Shared.Data.TowerGate)
local Features = require(Shared.Features)
local Mobs = require(Shared.Data.Mobs)
local GateState = require(Shared.Rules.GateState)
local ItemModel = require(Shared.ItemModel)
local MobClipIndex = require(Shared.Data.MobClipIndex)
local MobBeats = require(script.Parent:WaitForChild("MobBeats"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local TowerGate = {}

-- he is drawn from here on and gone a little further out
local SEEN, GONE = 110, 130
local EVERY = 0.5
-- seconds between two times he leans on the doors
local REST_LEAST, REST_MOST = 9, 17
-- how much of his clip shows: upright he fills the arch, bent as in his court he would not fit in the room
local BENT = 0.35
local LEAN = Vector3.new(-0.12, 0, 0)
local SLIT = { 90, 236, 224 }
local AJAR = math.rad(1.5)
-- the eyes as art/mobs/thorn_golem.py has them, from the middle of the head and before his scale
local EYE, EYE_WIDE = Vector3.new(0.215, 0.29, -0.641), 0.085
local LIES = 4

local HOME = CFrame.new(Data.at[1], Data.at[2], Data.at[3]) * CFrame.Angles(0, math.rad(Data.yaw), 0)

type Shape = { body: MobBody.Body, eyes: { Part } }
type Built = { holder: Model, mist: ParticleEmitter, dust: ParticleEmitter, shape: Shape?, shard: MeshPart? }

local state = GateState.of(nil)
local told = false
local built: Built? = nil
local pieces: { [string]: BasePart } = {}
local colour: Color3? = nil
-- when he began to lean and when he will again, when the shard began to fall
local leaning, nextLean = -math.huge, 0
local dropped: number? = nil
local landed = false
local atRest = false

local function rgb(c: { number }): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end

local function vector(v: { number }): Vector3
	return Vector3.new(v[1], v[2], v[3])
end

local function plain(name: string, size: Vector3, at: CFrame, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
	part.Size, part.CFrame, part.Transparency = size, at, 1
	part.Parent = parent
	return part
end

-- the gate comes and goes with streaming, and comes back as the server has it
local function find(): boolean
	local model = workspace:FindFirstChild("TowerGate")
	local kit = model and model:FindFirstChild("TowerGate")
	table.clear(pieces)
	if not kit then
		return false
	end
	for _, name in { "LeafLeft", "LeafRight", "Bolt", "Lock", "Mist" } do
		local part = kit:FindFirstChild(name)
		if not part or not part:IsA("BasePart") then
			return false
		end
		pieces[name] = part
	end
	return true
end

local function rest(part: BasePart): CFrame
	local at = part:GetAttribute("Rest")
	return if typeof(at) == "CFrame" then at else part.CFrame
end

local function build(): Built
	local holder = Instance.new("Model")
	holder.Name = "TowerGateMist"
	local room = plain("Room", vector(Data.mist.size), HOME * CFrame.new(vector(Data.mist.at)), holder)
	local mist = Instance.new("ParticleEmitter")
	mist.Texture = "rbxasset://textures/particles/smoke_main.dds"
	mist.Color = ColorSequence.new(rgb(Data.colour.mist))
	mist.LightEmission, mist.LightInfluence = 0.1, 0
	mist.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1.6),
		NumberSequenceKeypoint.new(1, 2.8),
	})
	mist.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.35, 0.8),
		NumberSequenceKeypoint.new(1, 1),
	})
	mist.Lifetime, mist.Rate = NumberRange.new(4, 6), 6
	mist.Speed, mist.SpreadAngle = NumberRange.new(0.15, 0.4), Vector2.new(35, 35)
	mist.Rotation, mist.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-8, 8)
	mist.Enabled = false
	mist.Parent = room
	local edge = plain("Dust", vector(Data.dust.size), HOME * CFrame.new(vector(Data.dust.at)), holder)
	local dust = Instance.new("ParticleEmitter")
	dust.Texture = "rbxasset://textures/particles/smoke_main.dds"
	dust.Color = ColorSequence.new(rgb(Data.colour.dust))
	dust.LightInfluence = 1
	dust.Size = NumberSequence.new(0.16, 0.7)
	dust.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
	dust.Lifetime = NumberRange.new(0.9, 1.5)
	dust.Speed, dust.EmissionDirection = NumberRange.new(0.5, 2), Enum.NormalId.Bottom
	dust.SpreadAngle, dust.Acceleration = Vector2.new(20, 20), Vector3.new(0, -9, 0)
	dust.Enabled = false
	dust.Parent = edge
	holder.Parent = workspace
	return { holder = holder, mist = mist, dust = dust, shape = nil, shard = nil }
end

-- only his outline: no picture, no shadow, the same dark all over
local function blacken(body: MobBody.Body)
	local dark = rgb(Data.colour.golem)
	for _, piece in body.pieces do
		local part = piece.part
		if part:IsA("MeshPart") then
			part.TextureID = ""
		end
		part.Color, part.Material, part.CastShadow = dark, Enum.Material.SmoothPlastic, false
	end
end

local function shape(gate: Built): Shape?
	-- the new body where the new enemies are on, the old one while its meshes are missing
	local kind = if Features.NewMobs and MobBody.ready("thorn_golem_new") then "thorn_golem_new" else "thorn_golem"
	if not MobBody.ready(kind) then
		return nil
	end
	-- the same height in the arch, whichever of the two
	local body = MobBody.new(kind, gate.holder, Data.golem.size * Mobs.thorn_golem.height / Mobs[kind].height)
	blacken(body)
	local eyes = {}
	-- the new one has one slit across, the old one two points
	for i = 1, if kind == "thorn_golem_new" then 1 else 2 do
		local size = if kind == "thorn_golem_new"
			then Vector3.new(1.25, 0.17, 0.08) * (body.scale / 0.8)
			else Vector3.one * EYE_WIDE * 2 * body.scale
		local eye = plain("Eye", size, HOME, body.folder)
		eye.Material, eye.Transparency = Enum.Material.Neon, 0
		eye.Shape = if kind == "thorn_golem_new" then Enum.PartType.Block else Enum.PartType.Ball
		eye.Color = rgb(if kind == "thorn_golem_new" then SLIT else Data.colour.eyes)
		eyes[i] = eye
	end
	return { body = body, eyes = eyes }
end

local function drawGolem(one: Shape, t: number, lean: number)
	local clip = MobClipIndex.get(one.body.kind, "idle")
	if not clip then
		return
	end
	local body = one.body
	local bent = MobBody.sample(body, clip, t % clip.length)
	local pose = MobBody.blend({ turns = {}, root = CFrame.identity, squash = Vector3.one }, bent, BENT)
	local foot = HOME * CFrame.new(0, 0, Data.golem.z)
	local parts: { BasePart }, places: { CFrame } = {}, {}
	MobBody.place(body, foot, pose, LEAN * lean, parts, places)
	local head = table.find(parts, body.pieces.Head.part)
	if head then
		for i, eye in one.eyes do
			local side = if i == 1 then 1 else -1
			table.insert(parts, eye)
			local at = if body.kind == "thorn_golem_new"
				then Vector3.new(0, 0.05, -body.pieces.Head.part.Size.Z / 2 - 0.02)
				else EYE * Vector3.new(side, 1, 1) * body.scale
			table.insert(places, places[head] * CFrame.new(at))
		end
	end
	workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
end

-- the leaves give a little towards whoever stands in front, the bolt goes with them and the lock swings
local function drawDoors(lean: number, now: number)
	-- the opening has them (client/Opening)
	local kit = pieces.LeafLeft.Parent
	if kit and kit:GetAttribute("Held") then
		return
	end
	local give = lean * (1 + 0.12 * math.sin(now * 31) + 0.08 * math.sin(now * 47))
	for _, side in { -1, 1 } do
		local leaf = if side < 0 then pieces.LeafLeft else pieces.LeafRight
		-- in the game the left leaf of the drawing is at -x
		local pin = HOME * CFrame.new(side * Data.hinge.x, 0, Data.hinge.z)
		leaf.CFrame = pin * CFrame.Angles(0, -side * AJAR * give, 0) * pin:Inverse() * rest(leaf)
	end
	pieces.Bolt.CFrame = HOME * CFrame.new(0, 0, -0.06 * give) * HOME:Inverse() * rest(pieces.Bolt)
	local hook = HOME * CFrame.new(0, Data.chain.y, Data.chain.z)
	local swing = math.rad(1.6) * lean * math.sin(now * 9)
	pieces.Lock.CFrame = hook
		* CFrame.new(0, 0, -0.05 * give)
		* CFrame.Angles(swing, 0, 0)
		* hook:Inverse()
		* rest(pieces.Lock)
end

local function drawShard(gate: Built, now: number, calm: boolean)
	local since = if dropped then now - dropped else nil
	local gone = not state.shard and (since == nil or calm or since > LIES)
	if gone then
		if gate.shard then
			gate.shard:Destroy()
			gate.shard = nil
		end
		dropped = nil
		return
	end
	local shard = gate.shard
	if not shard then
		shard = ItemModel.prop("gate_shard")
		if not shard then
			return
		end
		shard.Anchored, shard.CanCollide, shard.CanTouch, shard.CanQuery = true, false, false, false
		shard.Size *= Data.shard.size
		shard.Parent = gate.holder
		gate.shard = shard
	end
	local one = shard :: MeshPart
	local from, to = vector(Data.shard.from), vector(Data.shard.to)
	local turn = CFrame.Angles(0, 0, math.rad(Data.shard.turn))
	if since == nil or since <= 0 then
		one.CFrame = HOME * CFrame.new(from) * turn
		return
	end
	local along, high, lies = GateState.fall(since, from.Y - to.Y)
	local flat = from:Lerp(to, along)
	local tumble = CFrame.Angles(-math.pi / 2 * along - (if lies then 0 else math.sin(along * math.pi) * 1.5), 0, 0)
	one.CFrame = HOME * CFrame.new(flat.X, to.Y + high, flat.Z) * tumble * turn
	if since > GateState.FALL and not landed then
		landed = true
		Sfx.play("hop", { at = one.Position, volume = 0.8, pitch = 0.8 })
		-- it is as pale as the paving, the dust shows where it fell
		MobBeats.puff(one.Position, 1.6, 7)
	end
	-- it goes into the bag of whoever was given it
	one.Transparency = math.clamp((since - LIES + 0.6) / 0.6, 0, 1)
end

local function clear()
	local gate = built
	if gate then
		gate.holder:Destroy()
		built = nil
	end
	dropped = nil
	colour = nil
end

local function push(now: number)
	leaning = now
	nextLean = now + GateState.LEAN + REST_LEAST + math.random() * (REST_MOST - REST_LEAST)
	Sfx.play(
		"voice_attack",
		{ at = HOME.Position + Vector3.new(0, 7, 0), kind = "thorn_golem", volume = 0.35, pitch = 0.6 }
	)
end

local since, puffed = math.huge, 0
-- he breathes slowly: this often is enough, and out of sight not at all
local DRAW = 1 / 30
local drawn = 0
local there = false

local function step(dt: number)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = HOME:PointToObjectSpace(camera.CFrame.Position)
	since += dt
	if since > EVERY then
		since = 0
		local far = eye.Magnitude
		there = far < (if built then GONE else SEEN) and find()
		if not there then
			clear()
		elseif built and built.shape then
			-- the meshes with fewer triangles come when they have loaded
			if MobBody.lite(built.shape.body, true) then
				blacken(built.shape.body)
			end
		end
	end
	if not there then
		return
	end
	-- a part that streamed out in the last half second
	for _, part in pieces do
		if not part.Parent then
			return
		end
	end
	local gate = built or build()
	built = gate
	local calm, now = Theme.calm(), os.clock()

	local curtain = pieces.Mist
	local goal = rgb(
		if state.mist == "moving"
			then Data.colour.moving
			elseif state.mist == "still" then Data.colour.still
			else Data.colour.closed
	)
	local shown = (colour or goal):Lerp(goal, math.min(dt * 1.5, 1))
	colour = shown
	local breath = if calm or state.mist ~= "moving" then 0 else 0.08 + 0.08 * math.sin(now * 0.7)
	curtain.Color = shown:Lerp(Color3.new(), breath)
	local drifts = state.mist == "moving" and not calm
	if gate.mist.Enabled ~= drifts then
		gate.mist.Enabled = drifts
		if calm then
			gate.mist:Clear()
		end
	end

	drawShard(gate, now, calm)
	-- nobody sees the bars from behind
	if eye.Z > 0 then
		return
	end
	if state.golem and not gate.shape then
		gate.shape = shape(gate)
		nextLean = now + 3
	elseif not state.golem and gate.shape then
		gate.shape.body.folder:Destroy()
		gate.shape = nil
	end
	local lean = 0
	local golem = gate.shape
	if golem then
		if not calm and now > nextLean then
			push(now)
			puffed = 0
		end
		lean = if calm then 0 else GateState.lean(now - leaning)
		if puffed == 0 and now - leaning > 0.9 and lean > 0 then
			puffed = 1
			gate.dust:Emit(16)
		elseif puffed == 1 and now - leaning > 2.7 then
			puffed = 2
			gate.dust:Emit(7)
			Sfx.play("footfall", { at = HOME.Position, volume = 0.25, pitch = 1.3 })
		end
		local _, seen = camera:WorldToViewportPoint(HOME.Position + Vector3.new(0, 6, 0))
		if now - drawn > DRAW and (seen or eye.Magnitude < 24) then
			drawn = now
			drawGolem(golem, if calm then 0 else now * 0.8, lean)
		end
	end
	-- the last step puts them back to where they belong
	if lean > 0 or not atRest then
		drawDoors(lean, now)
		atRest = lean == 0
	end
end

-- how far the story of this player is. The first word is about what was before, nothing falls then
function TowerGate.tell(quests: { active: { [string]: number }, done: { [string]: boolean } })
	local before = state
	state = GateState.of(quests)
	if told and built and before.golem and state.golem and before.shard and not state.shard and not Theme.calm() then
		-- "that shard fell when it breathed"
		local now = os.clock()
		push(now)
		puffed, landed = 0, false
		dropped = now + 1
	end
	if not told then
		told = true
		RunService.Heartbeat:Connect(step)
	end
end

return TowerGate
