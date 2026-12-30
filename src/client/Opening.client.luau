--!strict
-- what the player sees of the opening (Services/OpeningService, Rules/Opening): something strikes the tower gate from
-- inside, and after the duel the doors give a hand's width: stone fingers and a lit slit, a shove, dust, quiet. All of it
-- is local, the gate of the others stays as it was
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Features = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Features"))
if not Features.OpeningMode then
	return
end
local Net = require(ReplicatedStorage.Shared.Net)
local MobClipIndex = require(ReplicatedStorage.Shared.Data.MobClipIndex)
local TowerGate = require(ReplicatedStorage.Shared.Data.TowerGate)
local Opening = require(ReplicatedStorage.Shared.Rules.Opening)
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local player = Players.LocalPlayer
local remote = Net.event("Opening")

local STONE = Color3.fromRGB(92, 90, 82)
local EYES = Color3.fromRGB(214, 136, 50)
local DUST = Color3.fromRGB(206, 193, 170)
-- how far a leaf gives when it is opened all the way: studs to the side and degrees
local SLIDE, SWING = 0.8, math.rad(6)
-- the golem behind the doors: his kind, how large, and how high his eyes are seen
local GOLEM, GOLEM_SIZE, EYES_AT = "thorn_golem_new", 0.8, 8.2
local PIP = {
	'Pip: "You saw it too? Good. I was hoping it was my breakfast."',
	'Pip: "Out of the Main Gate to the Slime Meadow. Show me that arm again."',
}
local LEFT = 'Pip: "Let him run. It is the gate that worries me."'
-- before the training in his homeland (client/Training.client)
local AWAY = 'Pip: "First you see your own people. They will show you how it is held."'

type Leaf = { part: BasePart, rest: CFrame, side: number, pivot: CFrame }
type Gate = { frame: CFrame, leaves: { Leaf }, front: number, holder: Folder, model: Instance }

local gate: Gate? = nil
local showing = 0

local function doors(): Instance?
	local lab = workspace:FindFirstChild("LabOpeningGate")
	local model = workspace:FindFirstChild("TowerGate")
	return lab or (model and model:FindFirstChild("TowerGate"))
end

local function take(frame: CFrame): Gate?
	if gate then
		return gate
	end
	local model = doors()
	local left = model and model:FindFirstChild("LeafLeft")
	local right = model and model:FindFirstChild("LeafRight")
	if not (model and left and left:IsA("BasePart") and right and right:IsA("BasePart")) then
		return nil
	end
	-- client/TowerGate keeps its hands off while this is set
	model:SetAttribute("Held", true)
	local leaves, front = {}, 0
	for side, part in { [-1] = left, [1] = right } :: { [number]: BasePart } do
		local own = frame:ToObjectSpace(part.CFrame).Position
		local built = model.Name == "TowerGate"
		local x = if built then TowerGate.hinge.x else math.abs(own.X) + part.Size.X / 2
		front = if built then TowerGate.hinge.z else own.Z - part.Size.Z / 2
		local pivot = frame * CFrame.new(side * x, 0, front)
		table.insert(leaves, { part = part, rest = part.CFrame, side = side, pivot = pivot })
	end
	local holder = Instance.new("Folder")
	holder.Name = "OpeningProps"
	holder.Parent = workspace
	gate = { frame = frame, leaves = leaves, front = front, holder = holder, model = model }
	return gate
end

local function swing(amount: number)
	local now = gate
	if not now then
		return
	end
	for _, leaf in now.leaves do
		local turned = leaf.pivot * CFrame.Angles(0, -leaf.side * SWING * amount, 0) * leaf.pivot:Inverse() * leaf.rest
		leaf.part.CFrame = turned + now.frame:VectorToWorldSpace(Vector3.new(leaf.side * SLIDE * amount, 0, 0))
	end
end

local function release()
	local now = gate
	if now then
		swing(0)
		now.model:SetAttribute("Held", nil)
		now.holder:Destroy()
		gate = nil
	end
end

local function block(now: Gate, name: string, size: Vector3, at: CFrame, colour: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.Name, part.Size, part.CFrame = name, size, now.frame * at
	part.Color, part.Material = colour, material
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
	part.Parent = now.holder
	return part
end

local function dust(now: Gate, count: number)
	local at =
		block(now, "Dust", Vector3.new(7, 0.4, 0.4), CFrame.new(0, 11.5, now.front - 0.4), DUST, Enum.Material.Air)
	at.Transparency = 1
	local motes = Instance.new("ParticleEmitter")
	motes.Texture = "rbxasset://textures/particles/smoke_main.dds"
	motes.Color = ColorSequence.new(DUST)
	motes.Size = NumberSequence.new(0.8, 2.4)
	motes.Transparency = NumberSequence.new(0.35, 1)
	motes.Lifetime = NumberRange.new(0.9, 1.8)
	motes.Speed = NumberRange.new(0.5, 2)
	motes.Acceleration = Vector3.new(0, -7, 0)
	motes.SpreadAngle = Vector2.new(40, 40)
	motes.Rate = 0
	motes.Parent = at
	motes:Emit(count)
	game:GetService("Debris"):AddItem(at, 3)
end

-- something on the other side throws itself at the doors
local function strike(now: Gate, hard: number)
	Sfx.play("slam", { at = now.frame.Position + Vector3.new(0, 5, 0), volume = 0.8 + 0.7 * hard })
	ShoulderCamera.trauma(0.18 + 0.12 * hard)
	dust(now, math.floor(18 + 20 * hard))
	local from = os.clock()
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function()
		local t = os.clock() - from
		if t >= 0.6 or gate ~= now or showing > 0 then
			link:Disconnect()
			if gate == now and showing == 0 then
				swing(0)
			end
			return
		end
		swing((0.25 + 0.3 * hard) * math.abs(math.sin(t * 34)) * (1 - t / 0.6))
	end)
end

local function begin(frame: CFrame)
	task.wait(Opening.SLAM)
	-- the gate may not have streamed in the moment he arrived
	local now = take(frame)
	if not now then
		return
	end
	strike(now, 0.3)
	task.wait(1.6)
	if gate == now then
		strike(now, 1)
	end
end

local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- one leaf jerks a hand's width, stands while he is thrown out of it, and slams
local function burst(frame: CFrame)
	release()
	local now = take(frame)
	if not now then
		return
	end
	strike(now, 0.6)
	showing += 1
	local mine = showing
	local from = os.clock()
	local link: RBXScriptConnection
	local slammed = false
	link = RunService.PreRender:Connect(function()
		local t = os.clock() - from
		if gate ~= now or showing ~= mine or t > 1.6 then
			link:Disconnect()
			if gate == now and showing == mine then
				release()
			end
			return
		end
		local wide = smooth(t / 0.18) * (1 - smooth((t - 1.25) / 0.12))
		for _, leaf in now.leaves do
			if leaf.side == 1 then
				local turn = CFrame.Angles(0, -SWING * 3 * wide, 0)
				leaf.part.CFrame = leaf.pivot * turn * leaf.pivot:Inverse() * leaf.rest
					+ now.frame:VectorToWorldSpace(Vector3.new(SLIDE * wide, 0, 0))
			end
		end
		if not slammed and t > 1.36 then
			slammed = true
			Sfx.play("slam", { at = frame.Position + Vector3.new(0, 5, 0), volume = 1 })
			dust(now, 20)
		end
	end)
end

-- behind the doors there is only dark, or the sky would show through the gap
local function darkness(now: Gate)
	local black, front = Color3.new(), now.front
	local deep = 9
	local function wall(size: Vector3, at: CFrame)
		block(now, "Dark", size, at, black, Enum.Material.Neon)
	end
	wall(Vector3.new(10, 12.4, 0.2), CFrame.new(0, 6.2, front + deep))
	wall(Vector3.new(0.2, 12.4, deep - 1.1), CFrame.new(-4.9, 6.2, front + 1.1 + (deep - 1.1) / 2))
	wall(Vector3.new(0.2, 12.4, deep - 1.1), CFrame.new(4.9, 6.2, front + 1.1 + (deep - 1.1) / 2))
	wall(Vector3.new(10, 0.1, deep - 1.1), CFrame.new(0, 0.06, front + 1.1 + (deep - 1.1) / 2))
	wall(Vector3.new(10, 0.2, deep - 1.1), CFrame.new(0, 12.4, front + 1.1 + (deep - 1.1) / 2))
end

-- how far a part reaches toward the front of the gate
local function reach(part: BasePart, frame: CFrame, at: CFrame): number
	local own = frame:ToObjectSpace(at)
	local size = part.Size
	local depth = math.abs(own.RightVector.Z) * size.X
		+ math.abs(own.UpVector.Z) * size.Y
		+ math.abs(own.LookVector.Z) * size.Z
	return own.Position.Z - depth / 2
end

type Golem = { draw: (t: number, shove: number, grip: number, lit: number) -> () }

-- the Golem himself, stood so that his eyes are in the gap and nothing of him is through the doors. Nil while his
-- meshes are not in the place, the plain blocks stand in then
local function golem(now: Gate): Golem?
	if not MobBody.ready(GOLEM) then
		return nil
	end
	local body = MobBody.new(GOLEM, now.holder, GOLEM_SIZE)
	local head, hand = body.pieces.Head, body.pieces.RightHand
	local clip = MobClipIndex.get(GOLEM, "idle")
	if not (body.jointed and head and hand and clip) then
		body.folder:Destroy()
		return nil
	end
	local frame, front = now.frame, now.front
	local slit = block(
		now,
		"Slit",
		Vector3.new(1.25, 0.17, 0.08),
		CFrame.identity,
		Color3.fromRGB(90, 236, 224),
		Enum.Material.Neon
	)
	local rest = { turns = {}, root = CFrame.identity, squash = Vector3.one }
	local function place(pose: any, lean: Vector3): ({ BasePart }, { CFrame })
		local parts: { BasePart }, places: { CFrame } = {}, {}
		MobBody.place(body, frame, pose, lean, parts, places)
		return parts, places
	end
	-- the turn of his open hand as it hangs, to be laid on its side round the edge of the door
	local parts, places = place(rest, Vector3.zero)
	local at = table.find(parts, hand.part) :: number
	local hangs = frame:ToObjectSpace(places[at]).Rotation
	local function draw(t: number, shove: number, grip: number, lit: number)
		local pose = MobBody.blend(rest, MobBody.sample(body, clip, t % clip.length), 1)
		local all, to = place(pose, Vector3.new(-0.22 - 0.1 * shove, 0, -0.12 * shove))
		local eyes = to[table.find(all, head.part) :: number]
		local hands = table.find(all, hand.part) :: number
		local front_most = math.huge
		for i, part in all do
			if i ~= hands then
				front_most = math.min(front_most, reach(part, frame, to[i]))
			end
		end
		local seen = frame:PointToObjectSpace(eyes.Position)
		-- the shoulder goes into the doors on a shove, the rest of the time he stands a little back
		local move = frame:VectorToWorldSpace(
			Vector3.new(-seen.X, EYES_AT - seen.Y, front + 1.25 + (1 - math.clamp(shove, 0, 1)) * 0.6 - front_most)
		)
		for i = 1, #to do
			to[i] += move
		end
		-- the hand comes through the gap and takes hold of the leaf from the front
		local where = Vector3.new(1.5 - (1 - grip) * 1.9, 5.6, front - 0.55 + (1 - grip) * 2)
		to[hands] = frame * CFrame.new(where) * CFrame.Angles(0, 0, math.rad(90)) * hangs
		local face = to[table.find(all, head.part) :: number]
		slit.CFrame = face * CFrame.new(0, 0.05, -head.part.Size.Z / 2 - 0.02)
		slit.Transparency = 1 - lit
		workspace:BulkMoveTo(all, to, Enum.BulkMoveMode.FireCFrameChanged)
	end
	draw(0, 0, 0, 0)
	return { draw = draw }
end

local title: TextLabel? = nil
local function words(on: boolean)
	if on and not title then
		local gui = Theme.screen("OpeningTitle", 8)
		gui.Parent = player:WaitForChild("PlayerGui")
		title = Theme.text(gui, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.78),
			Size = UDim2.fromOffset(420, 40),
			Text = "It is awake.",
			TextSize = 26,
			TextColor3 = Color3.fromRGB(236, 228, 212),
			TextStrokeTransparency = 0.3,
			TextXAlignment = Enum.TextXAlignment.Center,
		})
	elseif not on and title then
		(title.Parent :: Instance):Destroy()
		title = nil
	end
end

-- the ten seconds: the doors give, a hand, an eye, one shove, and they hold
local function show(frame: CFrame, seconds: number)
	local now = take(frame)
	if not now then
		return
	end
	showing += 1
	local mine = showing
	local front = now.front
	darkness(now)
	local real = golem(now)
	local eye: Part? = nil
	-- four fingers out of the gap, curled round the edge of the right leaf
	local fingers: { { part: Part, at: CFrame } } = {}
	if not real then
		eye = block(now, "Eyes", Vector3.new(1.5, 0.22, 0.1), CFrame.new(0, 8, front + 1.6), EYES, Enum.Material.Neon)
		block(now, "Head", Vector3.new(3.4, 4, 0.3), CFrame.new(0, 7.6, front + 1.9), STONE, Enum.Material.Slate)
		for i = 1, 4 do
			local y = 4.4 + i * 0.78
			local long = if i == 1 or i == 4 then 1.5 else 1.9
			local at = CFrame.new(0.9, y, front - 0.45) * CFrame.Angles(0, math.rad(-8), math.rad((i - 2.5) * -4))
			local size = Vector3.new(long, 0.62, 0.55)
			local part = block(now, "Finger", size, at, STONE, Enum.Material.Slate)
			part.Transparency = 1
			table.insert(fingers, { part = part, at = at * CFrame.new(long / 2 - 0.2, 0, 0) })
		end
	end

	local aim = (now.frame * CFrame.new(0, 6.4, front)).Position
	local function lens(t: number): CFrame
		-- from behind him, a small figure before a great door, then in past him to the gap
		local near = smooth(t / 3.5)
		local creep = smooth((t - 3.5) / (seconds - 3.5))
		local from = (now.frame * CFrame.new(3.2 - 2.2 * near, 6.5 - near, front - 27 + 14 * near + 2 * creep)).Position
		return CFrame.lookAt(from, aim)
	end
	local start = lens(0)
	local clear = (now.frame * CFrame.new(0, 6.4, front - 1.5)).Position
	local filmed = ShoulderCamera.film(start.Position, start.Position + start.LookVector, { clear }, seconds, 0.6, lens)
	if filmed then
		-- a finisher may still hold the screen
		while ScreenClear.busy() do
			task.wait()
		end
		ScreenClear.hide("opening", { OpeningTitle = true, MobWarnings = true, TouchGui = true })
		TopLine.step(nil)
	end

	local began = os.clock()
	local skip = false
	local function sink()
		if os.clock() - began > 0.8 then
			skip = true
		end
		return Enum.ContextActionResult.Sink
	end
	-- a press that skips must not also swing or roll
	ContextActionService:BindActionAtPriority("SkipOpening", function(_, state)
		return if state == Enum.UserInputState.Begin then sink() else Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value + 100, Enum.UserInputType.MouseButton1)
	local any = UserInputService.InputBegan:Connect(function(input)
		local kind = input.UserInputType
		if kind ~= Enum.UserInputType.MouseMovement and kind ~= Enum.UserInputType.Focus then
			sink()
		end
	end)

	local struck, shoved = false, 0
	while showing == mine and gate == now and not skip do
		local t = os.clock() - began
		if t >= seconds then
			break
		end
		if not struck and t >= 0.8 then
			struck = true
			Sfx.play("slam", { at = aim, volume = 1.2 })
			dust(now, 26)
		end
		-- open over a second, shoved twice, shut again before the end
		local wide = smooth((t - 0.8) / 1.2) * (1 - smooth((t - 6.2) / 0.8))
		local push = 0
		for i, at in { 4.2, 5.3 } do
			local d = t - at
			if d >= 0 and d < 0.5 then
				push = math.sin(d / 0.5 * math.pi) * (0.3 + 0.2 * i)
				if shoved < i then
					shoved = i
					Sfx.play("slam", { at = aim, volume = 1.5 })
					ShoulderCamera.trauma(0.2)
					dust(now, 45)
				end
			end
		end
		swing(wide + push * wide)
		local lit = smooth((t - 2) / 0.4) * (1 - smooth((t - seconds + 1.8) / 0.4))
		local grip = smooth((t - 2.6) / 0.8) * (1 - smooth((t - 5.9) / 0.5))
		if real then
			real.draw(t, push, grip, lit)
		else
			(eye :: Part).Transparency = 1 - lit
			for _, finger in fingers do
				finger.part.Transparency = if grip > 0.02 then 0 else 1
				finger.part.CFrame = now.frame * finger.at * CFrame.new(-(1 - grip) * 1.6, 0, (1 - grip) * 1.4)
			end
		end
		words(t >= seconds - 1.6)
		RunService.PreRender:Wait()
	end
	any:Disconnect()
	ContextActionService:UnbindAction("SkipOpening")
	if skip then
		ShoulderCamera.release()
		remote:FireServer()
		words(true)
		task.wait(1.2)
	end
	words(false)
	ScreenClear.show("opening")
	release()
end

local function talk(lines: { string })
	for _, line in lines do
		TopLine.say(line, nil, 4)
	end
end

remote.OnClientEvent:Connect(function(what: string, frame: CFrame, seconds: number?)
	if what == "begin" then
		-- he stands before the gate, looking at it
		ShoulderCamera.face(-frame.LookVector)
		begin(frame)
	elseif what == "runner" then
		burst(frame)
	elseif what == "show" then
		show(frame, seconds or Opening.SHOW)
	elseif what == "done" then
		talk(PIP)
		-- the Tally, once, after he has had his say (client/Book)
		task.delay(9, function()
			player:SetAttribute("OpenTally", os.clock())
		end)
	elseif what == "away" then
		talk({ if seconds == 1 then LEFT else PIP[1], AWAY })
	elseif what == "back" then
		talk({ PIP[2] })
		task.delay(6, function()
			player:SetAttribute("OpenTally", os.clock())
		end)
	elseif what == "left" then
		talk({ LEFT, PIP[2] })
	end
end)

player:GetAttributeChangedSignal("SecondWind"):Connect(function()
	TopLine.say("Second wind. Step back and watch his arm.", nil, 3)
end)
