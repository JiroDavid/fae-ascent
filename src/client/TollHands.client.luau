--!strict
-- draws the hands of a boss that fights with them (Rules/Hands): the game places them in the world, so they are not
-- posed with the body. Also the warnings of their blows, laid where the server placed them, and what a landing does
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Hands = require(Shared.Rules.Hands)
local WarnShape = require(Shared.Rules.WarnShape)
local Mobs = require(Shared.Data.Mobs)
local MobRigIndex = require(Shared.Data.MobRigIndex)
local Net = require(Shared.Net)
local GroundMark = require(script.Parent:WaitForChild("GroundMark"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local GiantFx = require(script.Parent:WaitForChild("GiantFx"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))

-- as the meshes were built (art/mobs/clips_drowned_toll.py): where the fingers point and the palm looks, and the axis
-- each finger closes about
local BUILT = {
	L = {
		fingers = Vector3.new(-0.0815, -0.9848, -0.1533),
		palm = Vector3.new(0.4623, -0.1736, 0.8695),
		Thumb = Vector3.new(-0.7738, -0.5579, 0.3),
		Index = Vector3.new(-0.8857, -0.1365, 0.4437),
		Middle = Vector3.new(-0.8844, -0.0197, 0.4663),
		Ring = Vector3.new(-0.8721, 0.0883, 0.4813),
		Little = Vector3.new(-0.8448, 0.2116, 0.4914),
	},
	R = {
		fingers = Vector3.new(0.0815, -0.9848, -0.1533),
		palm = Vector3.new(-0.4623, -0.1736, 0.8695),
		Thumb = Vector3.new(-0.7738, 0.5579, -0.3),
		Index = Vector3.new(-0.8857, 0.1365, -0.4437),
		Middle = Vector3.new(-0.8844, 0.0197, -0.4663),
		Ring = Vector3.new(-0.8721, -0.0883, -0.4813),
		Little = Vector3.new(-0.8448, -0.2116, -0.4914),
	},
}
local FINGERS = { "Thumb", "Index", "Middle", "Ring", "Little" }
-- degrees a finger is closed when the hand is a fist
local CLOSED = { Thumb = 40, Index = 70, Middle = 80, Ring = 82, Little = 78 }
local DUST = Color3.fromRGB(150, 156, 160)
-- studs a second: how long the sound of a landing is on its way
local SOUND, HEARD = 250, 260

type Finger = { part: BasePart, from: BasePart, c0: CFrame, c1: CFrame, name: string }
type Drawn = { part: BasePart, from: BasePart, fingers: { Finger } }
type Sent = Hands.Move & { attack: string, index: number }
type Mark = { mark: GroundMark.Mark, foot: CFrame, show: number, blow: number }
type View = {
	body: Instance?,
	folder: Folder?,
	hands: { [string]: Drawn },
	moves: { Sent },
	marks: { [string]: Mark },
	landed: { [string]: boolean },
	at: Vector3?,
	yaw: number,
}

local views: { [Model]: View } = {}
-- what was told about a boss before its model was here
local told: { [number]: { Sent } } = {}

local holder = Instance.new("Folder")
holder.Name = "MobWarnings"
holder.Parent = workspace

local function basis(fingers: Vector3, palm: Vector3): CFrame
	local f = fingers.Unit
	local p = (palm - f * palm:Dot(f)).Unit
	return CFrame.fromMatrix(Vector3.zero, f, p, f:Cross(p))
end
local UNBUILT =
	{ L = basis(BUILT.L.fingers, BUILT.L.palm):Inverse(), R = basis(BUILT.R.fingers, BUILT.R.palm):Inverse() }

local function turned(pose: Hands.Pose, side: string): CFrame
	local pitch, yaw = math.rad(pose.pitch), CFrame.Angles(0, pose.yaw, 0)
	local fingers = yaw:VectorToWorldSpace(Vector3.new(0, -math.sin(pitch), -math.cos(pitch)))
	local palm = yaw:VectorToWorldSpace(Vector3.new(0, -math.cos(pitch), math.sin(pitch)))
	palm = CFrame.fromAxisAngle(fingers, math.rad(pose.roll)):VectorToWorldSpace(palm)
	return basis(fingers, palm) * (UNBUILT :: any)[side]
end

local function drop(view: View)
	if view.folder then
		view.folder:Destroy()
	end
	view.folder, view.body, view.hands = nil, nil, {}
end

-- copies of the hands of the drawn body, which is hidden in their place
local function make(view: View, model: Model, body: Instance, kind: string)
	local rig = MobRigIndex[kind]
	local scale = rig.scale or 1
	local function vector(v: { number }): Vector3
		return Vector3.new(v[1], v[2], v[3]) * scale
	end
	local folder = Instance.new("Folder")
	folder.Name = "Hands"
	for _, side in { "L", "R" } do
		local from = body:FindFirstChild("Hand" .. side)
		if not from or not from:IsA("BasePart") then
			folder:Destroy()
			return
		end
		local function copy(source: BasePart): BasePart
			local part = source:Clone()
			part.LocalTransparencyModifier = 0
			part.Parent = folder
			return part
		end
		local one: Drawn = { part = copy(from), from = from, fingers = {} }
		for _, name in FINGERS do
			local source = body:FindFirstChild(name .. side)
			if not source or not source:IsA("BasePart") then
				continue
			end
			for _, joint in rig.joints do
				if joint.name == name .. side then
					table.insert(one.fingers, {
						part = copy(source),
						from = source,
						c0 = CFrame.new(vector(joint.c0)),
						c1 = CFrame.new(vector(joint.c1)),
						name = name,
					})
				end
			end
		end
		view.hands[side] = one
	end
	folder.Parent = model
	view.folder, view.body = folder, body
end

local function clearMarks(view: View)
	for key, one in view.marks do
		GroundMark.remove(one.mark)
		view.marks[key] = nil
	end
end

local function forget(model: Model)
	local view = views[model]
	if view then
		clearMarks(view)
		drop(view)
		views[model] = nil
	end
end

-- the same drawing as every other warning, at the place the server chose
local function warn(view: View, move: Sent, kind: string, floor: number, now: number)
	local key = `{move.attack}/{move.index}/{math.floor(move.blow * 10)}`
	if view.marks[key] or move.path == "sweep" or now >= move.blow then
		return
	end
	local attack = Mobs[kind].attacks[move.attack]
	if not attack then
		return
	end
	local form = WarnShape.form(attack, move.index)
	-- a slam that rings may be jumped, but its own ground is an area: the ring brings its band itself (MobHazard)
	if form == "jump" then
		form = "roll"
	end
	local inner = if form == "out"
		then WarnShape.loops(attack, move.index, 0, WarnShape.double(attack, move.index))
		else nil
	local mark = GroundMark.new(
		holder,
		WarnShape.loops(attack, move.index, 0),
		WarnShape.faces(attack, move.index, 0),
		form,
		inner
	)
	local foot = CFrame.new(move.x, floor, move.z) * CFrame.Angles(0, move.yaw, 0)
	view.marks[key] = { mark = mark, foot = foot, show = move.show, blow = move.blow }
end

local function land(at: Vector3, both: boolean)
	local away = (at - workspace.CurrentCamera.CFrame.Position).Magnitude
	-- white spray over its water, the grey cloud only on a dry floor
	if not GiantFx.splashdown(at, if both then 16 else 11) then
		Fx.dust(at, if both then 30 else 22, DUST, 1.2, if both then 14 else 9)
	end
	task.delay(away / SOUND, function()
		local near = math.clamp(1 - away / HEARD, 0, 1)
		Sfx.play("slam", { at = at, volume = 1.5, pitch = if both then 0.5 else 0.62 })
		if near > 0 then
			ShoulderCamera.kick((if both then 1.4 else 0.9) * near)
		end
	end)
end

local function draw(model: Model, view: View, kind: string, now: number, dt: number)
	local at = model:GetAttribute("HandsAt") :: Vector3?
	local body = model:FindFirstChild("Body")
	if not at then
		return
	end
	view.at = if view.at then view.at:Lerp(at, math.min(1, dt * 8)) else at
	local yaw = (model:GetAttribute("HandsYaw") or 0) :: number
	view.yaw += ((yaw - view.yaw + math.pi) % (2 * math.pi) - math.pi) * math.min(1, dt * 8)
	local floor = at.Y

	for _, move in view.moves do
		warn(view, move, kind, floor, now)
		local key = `{move.side}/{math.floor(move.blow * 10)}`
		if now >= move.blow and now < move.blow + 0.25 and not view.landed[key] then
			view.landed[key] = true
			-- two hands at once are one landing
			if move.off == 0 or move.side == "L" then
				local x, z = move.x, move.z
				if move.path == "sweep" then
					local hand = Hands.pose(view.moves :: any, move.side, { x = at.X, z = at.Z, yaw = view.yaw }, now)
					x, z = hand.x, hand.z
				end
				land(Vector3.new(x, floor, z), move.off ~= 0 or move.path == "clap")
			end
		end
	end
	for key, one in view.marks do
		local share = math.clamp((now - one.show) / math.max(one.blow - one.show, 0.1), 0, 1)
		local shown = math.clamp((now - one.show) / 0.12, 0, 1) * math.clamp(1 - (now - one.blow) / 0.15, 0, 1)
		if shown <= 0 and now > one.blow then
			GroundMark.remove(one.mark)
			view.marks[key] = nil
		else
			GroundMark.place(one.mark, one.foot, share, shown)
		end
	end

	if body ~= view.body or not view.folder or view.folder.Parent ~= model then
		drop(view)
		if body and body:FindFirstChild("HandL") then
			make(view, model, body, kind)
		end
	end
	local boss = { x = view.at.X, z = view.at.Z, yaw = view.yaw }
	for side, drawn in view.hands do
		local til = (model:GetAttribute("Limp" .. side) or 0) :: number
		local pose = if now < til
			then Hands.lie(side :: Hands.Side, boss)
			else Hands.pose(view.moves :: any, side :: Hands.Side, boss, now)
		local cf = CFrame.new(pose.x, floor + pose.y, pose.z) * turned(pose, side)
		drawn.from.LocalTransparencyModifier = 1
		drawn.part.Transparency = drawn.from.Transparency
		drawn.part.CFrame = cf
		for _, finger in drawn.fingers do
			local axis = (BUILT :: any)[side][finger.name] :: Vector3
			local bend = math.rad((CLOSED :: any)[finger.name] * pose.curl)
			finger.from.LocalTransparencyModifier = 1
			finger.part.Transparency = finger.from.Transparency
			finger.part.CFrame = cf * finger.c0 * CFrame.fromAxisAngle(axis.Unit, bend) * finger.c1
		end
	end
end

Net.event("MobHazard").OnClientEvent:Connect(function(kind: string, id: number, moves: { Sent })
	if kind == "hands" then
		told[id] = moves
		for model, view in views do
			if model:GetAttribute("Id") == id then
				view.moves = moves
				-- a blow that was called back takes its mark with it
				local now = workspace:GetServerTimeNow()
				for key, one in view.marks do
					local kept = false
					for _, move in moves do
						kept = kept or math.abs(move.blow - one.blow) < 0.05
					end
					if not kept and now < one.blow then
						GroundMark.remove(one.mark)
						view.marks[key] = nil
					end
				end
			end
		end
	end
end)

-- after the bodies are posed (MobView), which this only hides the hands of
RunService.PreRender:Connect(function(dt)
	local folder = workspace:FindFirstChild("Mobs")
	if not folder or not Players.LocalPlayer then
		return
	end
	local now = workspace:GetServerTimeNow()
	for model in views do
		if model.Parent ~= folder then
			forget(model)
		end
	end
	for _, model in folder:GetChildren() do
		local kind = model:GetAttribute("Kind") :: string?
		if not model:IsA("Model") or not kind or not model:GetAttribute("HandsAt") or not Mobs[kind] then
			continue
		end
		local view = views[model]
		if not view then
			view = {
				hands = {},
				moves = told[model:GetAttribute("Id") :: number] or {},
				marks = {},
				landed = {},
				yaw = (model:GetAttribute("HandsYaw") or 0) :: number,
			}
			views[model] = view :: View
		end
		draw(model, view :: View, kind, now, dt)
	end
end)
