--!strict
-- the over-the-shoulder lock camera, on by default: V toggles the lock, the wheel steps through five zoom stops and
-- walls pull it in, thin things fade (CameraClear). Combat.client starts it in the lab, Explore.client in the main game.
-- Hits shake it through here: the view only turns, never moves, and the strongest shake counts (Rules/Shake).
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local CameraRules = require(Shared.Rules.CameraRules)
local Shake = require(Shared.Rules.Shake)
local CameraClear = require(script.Parent:WaitForChild("CameraClear"))

local ShoulderCamera = {}

local shake = Shake.new()

-- raises the shake to at least this much: 0.1 is a tap, 1.8 a meteor
function ShoulderCamera.kick(amount: number)
	Shake.add(shake, Shake.trauma(amount))
end
ShoulderCamera.setShake = ShoulderCamera.kick

-- the same in the terms of Rules/Shake and Rules/Impact, 0 to 1
function ShoulderCamera.trauma(amount: number)
	Shake.add(shake, amount)
end

-- the camera comes over the shoulder and closer while you aim
local aiming, aimed = false, 0
local AIM_IN = 0.2
local AIM_FOV = -10
function ShoulderCamera.aim(on: boolean)
	aiming = on
end

-- how somebody who asked for a calm picture sees it: no shake, no jolts, no zooming, no filmed moves
function ShoulderCamera.steady(): boolean
	return Players.LocalPlayer:GetAttribute("Shake") == false or GuiService.ReducedMotionEnabled
end

-- the next thing to reach on a climb: with the mouse at rest the view drifts there. nil lets go
local guide: Vector3? = nil
function ShoulderCamera.guide(point: Vector3?)
	guide = point
end

-- a look down over the edge that was just climbed, in degrees, that goes by itself
local nod, nodShown = 0, 0
function ShoulderCamera.nod(degrees: number)
	nod = degrees
end

-- the view opens up by some degrees (or closes in, less than zero) in 2 to 3 frames and eases back
local view, viewGoal, viewSaid = 0, 0, 0
function ShoulderCamera.fov(degrees: number)
	degrees = math.clamp(degrees, -10, 10)
	if math.abs(degrees) >= math.abs(viewGoal) then
		viewGoal = degrees
	end
end

-- a jolt of the camera along the blow, in degrees: up, left, clockwise. It springs back by itself
local jolt, joltSpeed = Vector3.zero, Vector3.zero
function ShoulderCamera.punch(pitch: number, yaw: number, roll: number)
	joltSpeed += Vector3.new(pitch, yaw, roll) * 26
end

-- films a big move from a fixed spot around the body (offset from the root, looking at look) and hands back.
-- When something is in the way there it tries the other side, further round, higher and closer (Rules/CameraRules);
-- with nowhere free the camera stays where it is. says whether it films
type Shot = { offset: CFrame, left: number, length: number }
local shot: Shot? = nil
local filming = RaycastParams.new()
filming.FilterType = Enum.RaycastFilterType.Exclude
filming.RespectCanCollide = true

local function open(at: Vector3, place: Vector3): boolean
	local way = place - at
	-- a little further than the place itself, or the lens would touch the wall
	return workspace:Raycast(at, way + way.Unit * 1.2, filming) == nil
end

function ShoulderCamera.hold(from: Vector3, look: Vector3, time: number): boolean
	local char = Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not char or not root or not root:IsA("BasePart") or ShoulderCamera.steady() then
		return false
	end
	filming.FilterDescendantsInstances = CameraClear.bodies(char)
	local target = root.CFrame * look
	for _, at in CameraRules.shots({ from.X, from.Y, from.Z }, { look.X, look.Y, look.Z }) do
		local offset = Vector3.new(at[1], at[2], at[3])
		local place = root.CFrame * offset
		if open(target, place) and open(root.Position + Vector3.new(0, 1, 0), place) then
			shot = { offset = CFrame.lookAt(offset, look), left = time, length = time }
			return true
		end
	end
	return false
end
function ShoulderCamera.release()
	if shot then
		shot.left = math.min(shot.left, 0.2)
	end
end
-- seconds in which a filmed shot is reached, and left again
local EASE = 0.2

local started = false
function ShoulderCamera.start()
	if started then
		return
	end
	started = true
	local player = Players.LocalPlayer
	local camera = workspace.CurrentCamera
	local SHOULDER = Vector3.new(2.2, 0.9, 0)
	-- far enough out that head, shoulder and weapon hand stand in the left part of the picture on any screen
	local AIM_UP, AIM_DISTANCE = 1.1, 6.8
	local function aimShoulder(): Vector3
		local view = camera.ViewportSize
		local wide = math.tan(math.rad(30)) * view.X / math.max(view.Y, 1)
		return Vector3.new(math.clamp(wide * AIM_DISTANCE * 0.5, 2.1, 2.9), AIM_UP, 0)
	end
	local locked = true
	local offset = Vector3.zero

	-- five fixed zoom stops: closest is right over the shoulder, default is the old distance, furthest is slightly out
	local ZOOM_STEPS = { 4.5, 6.5, 8.5, 11, 13.5 }
	local zoomIndex = 4
	local zoomDist = ZOOM_STEPS[zoomIndex]
	local clearFraction = 1

	local function applyZoom(distance: number)
		player.CameraMinZoomDistance = 0.5
		player.CameraMaxZoomDistance = distance
		player.CameraMinZoomDistance = distance
	end

	local function applyLock()
		applyZoom(zoomDist)
		if not locked then
			UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		end
	end
	applyLock()
	local context = Instance.new("InputContext")
	context.Parent = script
	local action = Instance.new("InputAction")
	action.Name = "CameraLock"
	for _, key in { Enum.KeyCode.V, Enum.KeyCode.ButtonR3 } do
		local binding = Instance.new("InputBinding")
		binding.KeyCode = key
		binding.Parent = action
	end
	action.Parent = context
	action.Pressed:Connect(function()
		locked = not locked
		applyLock()
	end)

	UserInputService.InputChanged:Connect(function(input: InputObject, processed: boolean)
		if processed or input.UserInputType ~= Enum.UserInputType.MouseWheel then
			return
		end
		local nextIndex = math.clamp(zoomIndex - math.sign(input.Position.Z), 1, #ZOOM_STEPS)
		zoomIndex = nextIndex
	end)

	local camParams = RaycastParams.new()
	camParams.FilterType = Enum.RaycastFilterType.Exclude
	-- non-collidable decor is skipped by the engine, as the loop below would skip it anyway
	camParams.RespectCanCollide = true

	-- distance from the head to the first real wall on the way to the camera. Bodies and thin things do not count
	local function clearDistance(origin: Vector3, target: Vector3, char: Model): number
		local direction = target - origin
		local total = direction.Magnitude
		if total < 0.01 then
			return total
		end
		local ignore = CameraClear.bodies(char)
		for _ = 1, 8 do
			camParams.FilterDescendantsInstances = ignore
			local hit = workspace:Raycast(origin, direction, camParams)
			if not hit then
				return total
			end
			local part = hit.Instance
			if not part:IsA("BasePart") or CameraClear.solid(part) then
				return hit.Distance
			end
			table.insert(ignore, part)
		end
		return total
	end

	-- the nearest enemy that is taller than two people, and how tall it is
	local heights: { [Instance]: number } = setmetatable({}, { __mode = "k" }) :: any
	local function giant(root: BasePart): (BasePart?, number, number)
		local best: BasePart?, tall, near = nil, 0, 44
		for _, name in { "Mobs", "Dummies" } do
			local folder = workspace:FindFirstChild(name)
			for _, model in if folder then folder:GetChildren() else {} do
				local body = model:FindFirstChild("HumanoidRootPart")
				local hum = model:FindFirstChildOfClass("Humanoid")
				if body and body:IsA("BasePart") and hum and hum.Health > 0 and model:IsA("Model") then
					local away = (body.Position - root.Position).Magnitude
					if away < near then
						local height = heights[model] or model:GetExtentsSize().Y
						heights[model] = height
						if height > 10 then
							best, tall, near = body, height, away
						end
					end
				end
			end
		end
		return best, tall, near
	end
	local more, moreGoal, lifted, liftGoal, looked = 0, 0, 0, 0, 0

	-- while climbing the view follows the body up a moment late, so a mantle is a rise and not a jerk
	local CALM = { none = true, sprint = true, dash = true, roll = true, glide = true }
	local low: number? = nil
	local lastMouse, wasMotion = 0, "none"

	-- the engine's camera carries on from the last picture, so what was turned for one frame is turned back before it runs
	local clean: CFrame? = nil
	RunService:BindToRenderStep("KairoCameraBack", Enum.RenderPriority.Camera.Value - 1, function()
		if clean then
			camera.CFrame, clean = clean, nil
		end
	end)

	RunService:BindToRenderStep("KairoCamera", Enum.RenderPriority.Camera.Value + 1, function(dt: number)
		local char = player.Character
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not (hum and root) then
			return
		end
		Shake.step(shake, dt)
		local steady = ShoulderCamera.steady()
		aimed = math.clamp(aimed + (if aiming then dt else -dt) / AIM_IN, 0, 1)
		local aim = aimed * aimed * (3 - 2 * aimed)
		local now = os.clock()
		if now - looked > 0.2 then
			looked = now
			local body, height, away = giant(root)
			moreGoal, liftGoal = 0, 0
			if body then
				local back, want = CameraRules.tall(height, away)
				local rel = body.Position + Vector3.new(0, height * 0.1, 0) - camera.CFrame.Position
				local flat = rel * Vector3.new(1, 0, 1)
				moreGoal = back * want
				if rel:Dot(camera.CFrame.LookVector) > 0 then
					local pitch = math.deg(math.asin(math.clamp(camera.CFrame.LookVector.Y, -1, 1)))
					liftGoal = CameraRules.lift(flat.Magnitude, rel.Y, pitch) * want
				end
			end
		end
		more += (moreGoal - more) * CameraRules.follow(dt, 0.5)
		lifted += ((if steady then 0 else liftGoal) - lifted) * CameraRules.follow(dt, 0.4)
		-- ease toward the chosen zoom stop; the engine's default replicates in late, so hold the limit
		local stopDist = ZOOM_STEPS[zoomIndex]
		stopDist = if aiming then AIM_DISTANCE else math.min(stopDist + more, math.max(stopDist, CameraRules.FURTHEST))
		zoomDist += (stopDist - zoomDist) * math.min(1, dt * (if aimed > 0 then 18 else 10))
		if math.abs(stopDist - zoomDist) < 0.02 then
			zoomDist = stopDist
		end
		if player.CameraMaxZoomDistance ~= zoomDist then
			applyZoom(zoomDist)
		end
		-- aiming needs the view on the crosshair, also when the lock is off
		local tied = locked or aiming
		offset = offset:Lerp(if tied then SHOULDER else Vector3.zero, math.min(1, dt * 12))
		local drift = ((player:GetAttribute("Rush") or 0) :: number) * 3.2 * (1 - aim)
		local motion = (player:GetAttribute("Motion") or "none") :: string
		local climbing = not CALM[motion] and motion ~= "fall" and motion ~= "rise"
		if wasMotion ~= motion then
			if string.find(wasMotion, "mantle", 1, true) and not steady then
				ShoulderCamera.nod(-8)
			end
			wasMotion = motion
		end
		if UserInputService:GetMouseDelta().Magnitude > 0.5 then
			lastMouse = now
		end
		local target = guide
		if target and climbing and not steady and now - lastMouse > 0.3 then
			-- turned for good, not for a frame: the engine takes its next view from here
			local focus = camera.Focus.Position
			local flat = (target - focus) * Vector3.new(1, 0, 1)
			local look = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
			if flat.Magnitude > 2 and look.Magnitude > 0.05 then
				local turn = math.atan2(look:Cross(flat).Y, look:Dot(flat))
				turn = math.clamp(turn, -math.rad(60) * dt, math.rad(60) * dt)
				camera.CFrame = CFrame.new(focus) * CFrame.Angles(0, turn, 0) * CFrame.new(-focus) * camera.CFrame
			end
		end
		-- somebody big right at the lens: over his shoulder instead of through his head
		local aside = Vector3.new(1.4, 1.8, 0) * CameraClear.crowd * (1 - aim)
		camera.CFrame *= CFrame.new(offset:Lerp(aimShoulder(), aim) + aside + Vector3.new(0, 0, drift))
		local height = root.Position.Y
		local lag = low
		if climbing and not steady then
			lag = lag or height
		end
		if lag then
			lag += (height - lag) * CameraRules.follow(dt, if climbing then 0.12 else 0.06)
			lag = math.clamp(lag, height - 1.6, height + 1.6)
			camera.CFrame += Vector3.new(0, lag - height, 0)
			if not climbing and math.abs(lag - height) < 0.02 then
				lag = nil
			end
		end
		low = lag
		-- the shoulder offset is applied after the engine's own wall check, so check again from the head
		local head = root.Position + Vector3.new(0, 1.6, 0)
		local wanted = camera.CFrame.Position
		local full = (wanted - head).Magnitude
		if full > 0.5 then
			local free = math.max(clearDistance(head, wanted, char :: Model) - 0.45, 1.2)
			local fraction = math.min(1, free / full)
			if fraction < clearFraction then
				clearFraction = fraction
			else
				clearFraction += (fraction - clearFraction) * math.min(1, dt * 6)
			end
			if clearFraction < 0.999 then
				camera.CFrame = camera.CFrame - wanted + (head + (wanted - head) * clearFraction)
			end
		end
		local alive = hum.Health > 0
		local ui = player:GetAttribute("UIOpen") == true
		hum.AutoRotate = not tied or ui
		if ui or (not tied and aimed > 0) then
			UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		elseif tied and alive then
			UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
			local look = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
			if look.Magnitude > 0.01 then
				root.CFrame = CFrame.lookAt(root.Position, root.Position + look)
			end
		end
		CameraClear.step(dt, camera.CFrame.Position, char :: Model, { head, root.Position })

		viewGoal *= math.exp(-dt * 9)
		view += (viewGoal - view) * math.min(1, dt * 40)
		local shown = if steady then 0 else math.clamp(view + AIM_FOV * aim, -12, 10)
		if math.abs(shown) < 0.02 then
			shown = 0
		end
		if shown ~= viewSaid then
			viewSaid = shown
			player:SetAttribute("FovKick", shown)
		end
		joltSpeed += (jolt * -420 - joltSpeed * 30) * math.min(dt, 1 / 30)
		jolt += joltSpeed * math.min(dt, 1 / 30)
		local film = shot
		if film then
			film.left -= dt
			if film.left <= 0 then
				shot, film = nil, nil
			end
		end
		nodShown += (nod - nodShown) * CameraRules.follow(dt, 0.12)
		nod *= math.exp(-dt * 2.4)
		local turned = Vector3.zero
		if not steady then
			local x, y, z = Shake.angles(shake)
			turned = jolt + Vector3.new(x, y, z)
			-- a blow on top of a blow is no bigger than the biggest one
			if turned.Magnitude > Shake.MAX then
				turned = turned.Unit * Shake.MAX
			end
			turned += Vector3.new(nodShown + lifted, 0, 0)
		end
		if film or turned.Magnitude > 0.01 then
			clean = camera.CFrame
			camera.CFrame *= CFrame.Angles(math.rad(turned.X), math.rad(turned.Y), math.rad(turned.Z))
			if film then
				local x = math.clamp(math.min(film.left, film.length - film.left) / EASE, 0, 1)
				camera.CFrame = camera.CFrame:Lerp(root.CFrame * film.offset, x * x * (3 - 2 * x))
			end
		end
	end)
end

return ShoulderCamera
