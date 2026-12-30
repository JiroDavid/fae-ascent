--!strict
-- first person with the own body: the lens stands at the head block, and what sits on the head is hidden for this camera
-- only. The camera of Roblox knows nothing of it and stays at its closest distance, so it neither fades the body nor
-- changes the mouse. ShoulderCamera decides when, turns the view and calls step after everybody has turned the body.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local CameraRules = require(Shared.Rules.CameraRules)
local EyeView = require(Shared.Rules.EyeView)

local FirstPerson = {}

export type View = {
	-- 0 over the shoulder, 1 in his eyes
	share: number,
	-- how far the picture is behind the height of the body
	late: number,
	steady: boolean,
	-- the engine has faded the body, its own camera stands against a wall
	faded: boolean,
	-- studs that are free on the way from one point to another
	free: (from: Vector3, to: Vector3, char: Model) -> number,
}

local REST = Vector3.new(0, EyeView.REST, 0)
local OUT = Vector3.new(0, EyeView.OUT[1], EyeView.OUT[2])
-- the eyes come after the head, for a calm picture later still
local RATE, CALM_RATE = 26, 12
-- closer than this the lens would be in the head
local NEAR = 1.7
-- in a roll and head over heels the picture only ducks
local DUCK, FLIP = Vector3.new(0, -1.1, 0), Vector3.new(0, -0.2, 0)
-- the lens keeps this away from walls and ceilings
local WALL = 0.4

local whose: Model? = nil
local links: { RBXScriptConnection } = {}
local stale, since = true, 0
local worn: { any } = {}
local body: { BasePart } = {}
local headless, bodiless = false, false
local moved, speed = Vector3.zero, Vector3.zero
local fresh = true

local function show(list: { any }, clear: number)
	for _, part in list do
		if part.LocalTransparencyModifier ~= clear then
			part.LocalTransparencyModifier = clear
		end
	end
end

local function sides(joint: Instance): (Instance?, Instance?)
	if joint:IsA("Weld") or joint:IsA("ManualWeld") or joint:IsA("WeldConstraint") then
		return joint.Part0, joint.Part1
	elseif joint:IsA("RigidConstraint") then
		local a, b = joint.Attachment0, joint.Attachment1
		return a and a.Parent, b and b.Parent
	end
	return nil, nil
end

-- what is fixed to the head or stands round the neck, and all the rest
local function sort(char: Model)
	local head, chest = char:FindFirstChild("Head"), char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	local fixed: { [Instance]: { Instance } } = {}
	local parts: { BasePart } = {}
	for _, d in char:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(parts, d)
			continue
		end
		local a, b = sides(d)
		if a and b then
			fixed[a], fixed[b] = fixed[a] or {}, fixed[b] or {}
			table.insert(fixed[a], b)
			table.insert(fixed[b], a)
		end
	end
	local off: { [Instance]: boolean } = {}
	local function take(part: Instance)
		if off[part] or part == chest then
			return
		end
		off[part] = true
		for _, other in fixed[part] or {} do
			take(other)
		end
	end
	if head then
		take(head)
	end
	if chest and chest:IsA("BasePart") then
		for _, piece in fixed[chest] or {} do
			if piece:IsA("BasePart") and piece.Name ~= "HumanoidRootPart" then
				local at, half = chest.CFrame:ToObjectSpace(piece.CFrame), piece.Size / 2
				local tall = math.abs(at.RightVector.Y) * half.X
					+ math.abs(at.UpVector.Y) * half.Y
					+ math.abs(at.LookVector.Y) * half.Z
				if EyeView.collar(at.X, at.Z, at.Y + tall, chest.Size.Y / 2) then
					off[piece] = true
				end
			end
		end
	end
	table.clear(worn)
	table.clear(body)
	for _, part in parts do
		if off[part] then
			table.insert(worn, part)
			for _, d in part:GetChildren() do
				if d:IsA("Decal") then
					table.insert(worn, d)
				end
			end
		else
			table.insert(body, part)
		end
	end
end

-- back to how everybody else sees him
function FirstPerson.leave()
	if headless then
		show(worn, 0)
	end
	if bodiless then
		show(body, 0)
	end
	headless, bodiless, fresh = false, false, true
end

local function follow(char: Model)
	if whose == char then
		return
	end
	FirstPerson.leave()
	for _, link in links do
		link:Disconnect()
	end
	whose, stale, since = char, true, math.huge
	table.clear(worn)
	table.clear(body)
	local function changed()
		stale = true
	end
	links = { char.DescendantAdded:Connect(changed), char.DescendantRemoving:Connect(changed) }
end

local function dress(char: Model, near: boolean, hide: boolean, faded: boolean, dt: number)
	since += dt
	if stale and since > 0.25 then
		-- clothes come and go piece by piece
		FirstPerson.leave()
		fresh = false
		sort(char)
		stale, since = false, 0
	end
	if near then
		show(worn, 1)
	elseif headless then
		show(worn, 0)
	end
	headless = near
	if hide then
		show(body, 1)
	elseif bodiless or (near and faded) then
		show(body, 0)
	end
	bodiless = hide
end

-- after the body has been turned for this frame
function FirstPerson.step(dt: number, char: Model, root: BasePart, camera: Camera, view: View)
	follow(char)
	local head = char:FindFirstChild("Head")
	local chest = char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso")
	if not (head and head:IsA("BasePart") and chest and chest:IsA("BasePart")) then
		FirstPerson.leave()
		return
	end
	local rolls = char:GetAttribute("BodyOwner") == "roll"
	local tumbles = rolls or root.CFrame:VectorToObjectSpace(chest.CFrame.UpVector).Y < -0.05
	local goal: Vector3
	if tumbles then
		goal = if view.steady then Vector3.zero elseif rolls then DUCK else FLIP
	else
		goal = root.CFrame:PointToObjectSpace(head.Position) - REST
		goal *= EyeView.share(goal.Magnitude, view.steady)
	end
	if fresh then
		moved, speed, fresh = goal, Vector3.zero, false
	end
	moved, speed = CameraRules.spring(moved, speed, goal, if view.steady then CALM_RATE else RATE, dt)

	local look = camera.CFrame.LookVector
	local flat = look * Vector3.new(1, 0, 1)
	-- looking straight down the upper edge of the picture still says which way is ahead
	flat = if flat.Magnitude > 0.05 then flat.Unit else (camera.CFrame.UpVector * Vector3.new(1, 0, 1)).Unit
	local eye = root.CFrame * (REST + moved) + Vector3.new(0, EyeView.UP + view.late, 0) + flat * EyeView.front(-look.Y)
	if not tumbles then
		local at, half = chest.CFrame:PointToObjectSpace(eye), chest.Size / 2 + Vector3.one * EyeView.MARGIN
		local out = EyeView.clear(at.X, at.Y, at.Z, half.X, half.Y, half.Z)
		if out > 0 then
			eye += chest.CFrame:VectorToWorldSpace(OUT * out)
		end
	end
	-- a ceiling first, then a wall, both seen from the middle of the body
	local middle = root.Position
	local high = eye.Y - middle.Y
	if high > 0 then
		high = math.min(high, view.free(middle, middle + Vector3.new(0, high + WALL, 0), char) - WALL)
	end
	local neck = middle + Vector3.new(0, high, 0)
	local ahead = (eye - middle) * Vector3.new(1, 0, 1)
	local far = ahead.Magnitude
	if far > 0.01 then
		far = math.clamp(view.free(neck, neck + ahead.Unit * (far + WALL), char) - WALL, 0, far)
		eye = neck + ahead.Unit * far
	else
		eye = neck
	end

	local from = camera.CFrame
	local at = from.Position:Lerp(eye, view.share)
	camera.CFrame = from.Rotation + at
	local near = (at - eye).Magnitude < NEAR
	dress(char, near, near and tumbles, view.faded, dt)
end

return FirstPerson
