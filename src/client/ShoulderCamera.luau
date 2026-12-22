--!strict
-- the over-the-shoulder lock camera, on by default: V toggles the lock, the wheel steps through five zoom stops and
-- walls pull it in. Combat.client starts it in the lab, Explore.client in the main game; hits shake it through here.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local ShoulderCamera = {}

local shake = 0

-- raises the shake to at least this much
function ShoulderCamera.kick(amount: number)
	shake = math.max(shake, amount)
end

function ShoulderCamera.setShake(amount: number)
	shake = amount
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

-- films a big move from a fixed spot around the body (offset from the root, looking at look) and hands back
type Shot = { offset: CFrame, left: number, length: number }
local shot: Shot? = nil
function ShoulderCamera.hold(from: Vector3, look: Vector3, time: number)
	shot = { offset = CFrame.lookAt(from, look), left = time, length = time }
end
function ShoulderCamera.release()
	if shot then
		shot.left = math.min(shot.left, 0.25)
	end
end
local EASE = 0.25

local started = false
function ShoulderCamera.start()
	if started then
		return
	end
	started = true
	local player = Players.LocalPlayer
	local camera = workspace.CurrentCamera
	local SHOULDER = Vector3.new(2.2, 0.9, 0)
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

	-- distance from the head to the first solid thing on the way to the camera, so walls pull the camera in
	local function clearDistance(origin: Vector3, target: Vector3, char: Model): number
		local direction = target - origin
		local total = direction.Magnitude
		if total < 0.01 then
			return total
		end
		local ignore: { Instance } = { char }
		local npcs = workspace:FindFirstChild("Npcs")
		if npcs then
			table.insert(ignore, npcs)
		end
		for _ = 1, 6 do
			camParams.FilterDescendantsInstances = ignore
			local hit = workspace:Raycast(origin, direction, camParams)
			if not hit then
				return total
			end
			local part = hit.Instance
			if part:IsA("Terrain") or (part.CanCollide and part.Transparency < 0.9) then
				return hit.Distance
			end
			table.insert(ignore, part)
		end
		return total
	end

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
		shake = math.max(0, shake - dt * 3.5)
		-- ease toward the chosen zoom stop; the engine's default replicates in late, so hold the limit
		local stopDist = ZOOM_STEPS[zoomIndex]
		zoomDist += (stopDist - zoomDist) * math.min(1, dt * 10)
		if math.abs(stopDist - zoomDist) < 0.02 then
			zoomDist = stopDist
		end
		if player.CameraMaxZoomDistance ~= zoomDist then
			applyZoom(zoomDist)
		end
		offset = offset:Lerp(if locked then SHOULDER else Vector3.zero, math.min(1, dt * 12))
		local rattle = if player:GetAttribute("Shake") == false then 0 else shake
		local drift = ((player:GetAttribute("Rush") or 0) :: number) * 3.2
		camera.CFrame *= CFrame.new(
			offset
				+ Vector3.new(math.random() - 0.5, math.random() - 0.5, drift * 0) * rattle
				+ Vector3.new(0, 0, drift)
		)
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
		hum.AutoRotate = not locked or ui
		if ui then
			UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		elseif locked and alive then
			UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
			local look = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
			if look.Magnitude > 0.01 then
				root.CFrame = CFrame.lookAt(root.Position, root.Position + look)
			end
		end

		local steady = player:GetAttribute("Shake") == false or GuiService.ReducedMotionEnabled
		viewGoal *= math.exp(-dt * 9)
		view += (viewGoal - view) * math.min(1, dt * 40)
		local shown = if steady or math.abs(view) < 0.02 then 0 else view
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
		if film or (not steady and jolt.Magnitude > 0.01) then
			clean = camera.CFrame
			if not steady then
				camera.CFrame *= CFrame.Angles(math.rad(jolt.X), math.rad(jolt.Y), math.rad(jolt.Z))
			end
			if film then
				local x = math.clamp(math.min(film.left, film.length - film.left) / EASE, 0, 1)
				camera.CFrame = camera.CFrame:Lerp(root.CFrame * film.offset, x * x * (3 - 2 * x))
			end
		end
	end)
end

return ShoulderCamera
