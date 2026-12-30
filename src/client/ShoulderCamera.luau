--!strict
-- the over-the-shoulder lock camera, on by default: V toggles the lock, the wheel steps through five zoom stops, one
-- step closer is first person (FirstPerson), and walls pull it in, thin things fade (CameraClear). Combat.client starts it in the lab, Explore.client in the main game.
-- Hits shake it through here: the view only turns, never moves, and the strongest shake counts (Rules/Shake).
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local BossScene = require(Shared.Rules.BossScene)
local CameraRules = require(Shared.Rules.CameraRules)
local FinisherForce = require(Shared.Rules.FinisherForce)
local Shake = require(Shared.Rules.Shake)
local CameraClear = require(script.Parent:WaitForChild("CameraClear"))
local FirstPerson = require(script.Parent:WaitForChild("FirstPerson"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local StaminaBar = require(script.Parent:WaitForChild("StaminaBar"))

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
local aiming, aimed, aimSpeed = false, 0, 0
local AIM_FOV = -10
function ShoulderCamera.aim(on: boolean)
	aiming = on
end

-- how somebody who asked for a calm picture sees it: no shake, no jolts, no zooming, no filmed moves
function ShoulderCamera.steady(): boolean
	return Players.LocalPlayer:GetAttribute("Shake") == false or GuiService.ReducedMotionEnabled
end

-- 0 over the shoulder, 1 in first person, and the way between
local first, firstSpeed = 0, 0
function ShoulderCamera.first(): number
	return first
end

-- how quickly each thing arrives (Rules/CameraRules.spring): the lock and the aim in 0.2 s, a zoom step in 0.35 s, the body
-- in the look 0.15 s after the lock came on. From then on it turns with the mouse in the same frame
local LOCK_RATE, AIM_RATE, ZOOM_RATE, FIRST_RATE, TURN_RATE = 24, 24, 14, 20, 32
-- the picture comes after the height of the body: how quickly, and how many studs it may be behind
type Late = { rate: number, band: number }
local CLIMB: Late, WALK: Late, FIGHT: Late =
	{ rate = 17, band = 1.6 }, { rate = 22, band = 0.9 }, { rate = 45, band = 0.25 }
-- a fight goes on for this long after the last blow
local FIGHTS = 2

-- the next thing to reach on a climb: with the mouse at rest the view drifts there. nil lets go
local guide: Vector3? = nil
function ShoulderCamera.guide(point: Vector3?)
	guide = point
end

-- the server has put him somewhere else: the view looks along this way at once, and the body with it. Without it the lens
-- keeps the way it had and turns the body straight back
local facing: Vector3? = nil
function ShoulderCamera.face(way: Vector3)
	local flat = way * Vector3.new(1, 0, 1)
	facing = if flat.Magnitude > 0.01 then flat.Unit else nil
end

-- who is low is seen from further down, or the view would start in the ceiling over him (client/Low)
local sinkGoal, sunk = 0, 0
function ShoulderCamera.sink(studs: number)
	sinkGoal = studs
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

-- the last blow of a finisher: the view closes in and is shoved along the blow, in and out within a sixth of a second. It is
-- the only jolt that also reaches a filmed shot
local thump = { along = Vector3.zero, fov = 0, age = math.huge }
function ShoulderCamera.thump(along: Vector3, share: number)
	thump.along = if along.Magnitude > 1e-3 then along.Unit * FinisherForce.SHOVE * share else Vector3.zero
	thump.fov, thump.age = FinisherForce.FOV * share, 0
end

-- films a big move from a fixed place in the world and hands back. Whoever asks has chosen the place
-- (Rules/FinisherShot); says no when a wall is between it and one of the points, or somebody wants a calm picture
type Shot = {
	place: CFrame,
	left: number,
	length: number,
	ease: number,
	-- where the lens is this many seconds in, for a shot that moves
	move: ((number) -> CFrame)?,
}
-- seconds in which a filmed shot is reached, and left again, when nobody asks otherwise
local EASE = 0.2
local shot: Shot? = nil
local filming = RaycastParams.new()
filming.FilterType = Enum.RaycastFilterType.Exclude
filming.RespectCanCollide = true

function ShoulderCamera.film(
	from: Vector3,
	look: Vector3,
	points: { Vector3 },
	time: number,
	ease: number?,
	move: ((number) -> CFrame)?
): boolean
	local char = Players.LocalPlayer.Character
	if not char or ShoulderCamera.steady() then
		return false
	end
	filming.FilterDescendantsInstances = CameraClear.bodies(char)
	for _, point in points do
		local way = from - point
		-- a little further than the place itself, or the lens would touch the wall
		if workspace:Raycast(point, way + way.Unit * 1.2, filming) then
			return false
		end
	end
	shot = { place = CFrame.lookAt(from, look), left = time, length = time, ease = ease or EASE, move = move }
	return true
end
-- within: seconds, when it has to be quicker than it came
function ShoulderCamera.release(within: number?)
	if shot then
		-- out from where it is, also when it has not arrived yet
		shot.left = math.min(shot.left, shot.length - shot.left, shot.ease)
		if within then
			shot.left *= within / shot.ease
			shot.ease = within
		end
	end
end

-- true while a film has the picture, also on its way out
function ShoulderCamera.filming(): boolean
	return shot ~= nil
end

-- seconds since the player himself turned the view, with whatever he turns it. A filmed shot does not count
local hand = { rest = 0, sum = 0, pitch = 0 }
function ShoulderCamera.rest(): number
	return hand.rest
end

-- a boss to keep in the picture (client/BossScene): further back and higher. It lets go by itself when nobody asks again
-- factor: times the chosen distance, tilt: degrees looked further up (a giant)
-- body: what is drawn of it, the lens stays out of these. hall: only for one that sits against a wall. over: the top of
-- its head, which stays in the picture together with the player, and whether a blow of it is coming
export type Hall = { over: Vector3, coming: boolean }
local hall: Hall? = nil
local VAST_BACK, VAST_UP, VAST_TILT = 30, 6, 12
local boss = { back = 0, up = 0, factor = 1, tilt = 0, at = nil :: BasePart?, body = {} :: { BasePart }, till = 0 }
function ShoulderCamera.boss(
	back: number,
	up: number,
	at: BasePart,
	factor: number,
	tilt: number,
	body: { BasePart },
	seat: Hall?
)
	hall = seat
	boss.back, boss.up, boss.at, boss.till, boss.body = back, up, at, os.clock() + 0.5, body
	boss.factor, boss.tilt = factor, tilt
end

-- a short way in along the look and back out again
local pushTo, pushTill = 0, 0
function ShoulderCamera.push(studs: number, seconds: number)
	pushTo, pushTill = studs, os.clock() + seconds
end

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
	local offset, offsetSpeed = Vector3.zero, Vector3.zero
	-- how far the body still has to turn into the look
	local rest, restSpeed, wasTied = 0, 0, false

	-- five fixed zoom stops: closest is right over the shoulder, default is the old distance, furthest is slightly out
	local ZOOM_STEPS = { 4.5, 6.5, 8.5, 11, 13.5 }
	local zoomIndex, zoomed = 4, 0
	local zoomDist, zoomSpeed = ZOOM_STEPS[zoomIndex], 0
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
		-- in first person the body always looks where he looks
		if zoomIndex == 0 then
			return
		end
		locked = not locked
		applyLock()
	end)

	UserInputService.InputChanged:Connect(function(input: InputObject, processed: boolean)
		if processed or input.UserInputType ~= Enum.UserInputType.MouseWheel then
			return
		end
		local nextIndex = math.clamp(zoomIndex - math.sign(input.Position.Z), 0, #ZOOM_STEPS)
		local now = os.clock()
		-- one long turn of the wheel ends over the shoulder, first person is a step of its own
		if nextIndex == zoomIndex or (nextIndex == 0 and now - zoomed < 0.15) then
			if nextIndex ~= zoomIndex then
				zoomed = now
			end
			return
		end
		zoomIndex, zoomed = nextIndex, now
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
						-- MobService makes the root 0.9 of the standing height, whatever pose the body is in
						local height = body.Size.Y / 0.9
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
	local lowSpeed, lowRate, lowBand, fought = 0, WALK.rate, WALK.band, -math.huge
	-- the picture over the body, how much of it is filmed, and whether Roblox faded the body at a wall
	local late, filmed, faded = 0, 0, false
	local raised, pushed, playerYaw, rested, tilted = 0, 0, 0, 0, 0
	-- in a boss fight: how much further aside the lens stands, and the share of its way that is free of the boss
	local beside, kept, keptGoal = 0, 1, 1
	-- how much the lens keeps to the hall side of a seated giant, and the degrees that bring both into the picture
	local seated, level = 0, 0
	local lastMouse, wasMotion = 0, "none"

	-- the engine's camera carries on from the last picture, so what was turned for one frame is turned back before it runs
	local clean: CFrame? = nil
	RunService:BindToRenderStep("KairoCameraBack", Enum.RenderPriority.Camera.Value - 1, function()
		if clean then
			camera.CFrame, clean = clean, nil
		end
		-- a film has the lens for itself, he is turned after it
		if facing and not shot then
			local at = camera.CFrame.Position
			camera.CFrame = CFrame.lookAt(at, at + facing - Vector3.new(0, 0.15, 0))
			facing = nil
		end
	end)

	RunService:BindToRenderStep("KairoCamera", Enum.RenderPriority.Camera.Value + 1, function(dt: number)
		local char = player.Character
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not (char and hum and root) then
			low, wasTied = nil, false
			return
		end
		Shake.step(shake, dt)
		local steady = ShoulderCamera.steady()
		faded = (camera.Focus.Position - camera.CFrame.Position).Magnitude < 2.1
		local alive = hum.Health > 0
		aimed, aimSpeed = CameraRules.spring(aimed, aimSpeed, if aiming then 1 else 0, AIM_RATE, dt)
		if not aiming and aimed < 0.003 then
			aimed, aimSpeed = 0, 0
		end
		local aim = math.clamp(aimed, 0, 1)
		-- a film, a finisher and the last fall are seen from outside
		local owner = char:GetAttribute("BodyOwner")
		local inside = zoomIndex == 0
			and alive
			and not (shot and shot.left > shot.ease)
			and owner ~= "finisher"
			and owner ~= "beaten"
			and not ScreenClear.busy()
		first, firstSpeed = CameraRules.spring(first, firstSpeed, if inside then 1 else 0, FIRST_RATE, dt)
		if not inside and first < 0.003 then
			first, firstSpeed = 0, 0
		end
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
		local framed = if now < boss.till then boss.at else nil
		local roomy = if framed
			then math.max(moreGoal, boss.back, ZOOM_STEPS[math.max(zoomIndex, 1)] * (boss.factor - 1))
			else moreGoal
		-- the vast tier: one that fights with its own hands (MobHands) stands five times as high as a player, so the lens
		-- goes far back, stays up and looks up at it
		local vast = framed ~= nil and framed.Parent ~= nil and framed.Parent:GetAttribute("HandsAt") ~= nil
		if vast then
			roomy = math.max(roomy, VAST_BACK - ZOOM_STEPS[math.max(zoomIndex, 1)])
		end
		local seat = if framed then hall else nil
		if seat then
			roomy = math.max(roomy, BossScene.HALL.back - ZOOM_STEPS[math.max(zoomIndex, 1)])
		end
		more += (roomy - more) * CameraRules.follow(dt, 0.5)
		tilted += ((if vast then math.max(boss.tilt, VAST_TILT) elseif framed then boss.tilt else 0) - tilted) * CameraRules.follow(
			dt,
			0.5
		)
		raised += ((if vast then math.max(boss.up, VAST_UP) elseif framed then boss.up else 0) - raised) * CameraRules.follow(
			dt,
			0.5
		)
		local screen = camera.ViewportSize
		local sideways = if framed
			then BossScene.shoulder(zoomDist, screen.X / math.max(screen.Y, 1)) - SHOULDER.X
			else 0
		beside += (sideways - beside) * CameraRules.follow(dt, 0.5)
		local goIn = if steady or now >= pushTill then 0 else pushTo
		pushed += (goIn - pushed) * math.min(1, dt * (if goIn > pushed then 14 else 6))
		lifted += ((if steady then 0 else liftGoal) - lifted) * CameraRules.follow(dt, 0.4)
		-- ease toward the chosen zoom stop; the engine's default replicates in late, so hold the limit
		local stopDist = ZOOM_STEPS[math.max(zoomIndex, 1)]
		stopDist = if aiming
			then AIM_DISTANCE
			else math.min(
				stopDist + more,
				math.max(
					stopDist,
					CameraRules.FURTHEST
						+ (
							if vast
								then VAST_BACK - CameraRules.FURTHEST
								elseif framed then (if boss.factor > 1 then 10 else 3)
								else 0
						)
				)
			)
		zoomDist, zoomSpeed =
			CameraRules.spring(zoomDist, zoomSpeed, stopDist, if aimed > 0 then AIM_RATE else ZOOM_RATE, dt)
		if math.abs(stopDist - zoomDist) < 0.01 and math.abs(zoomSpeed) < 0.1 then
			zoomDist, zoomSpeed = stopDist, 0
		end
		if player.CameraMaxZoomDistance ~= zoomDist then
			applyZoom(zoomDist)
		end
		-- aiming needs the view on the crosshair, also when the lock is off
		local tied = locked or aiming or first > 0
		offset, offsetSpeed =
			CameraRules.spring(offset, offsetSpeed, if locked or aiming then SHOULDER else Vector3.zero, LOCK_RATE, dt)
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
		if target and climbing and not steady and first == 0 and now - lastMouse > 0.3 then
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
		-- a boss at the side of a resting view is turned to, gently (Rules/BossScene)
		local way = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
		if way.Magnitude > 0.05 then
			local yaw = math.atan2(-way.X, -way.Z)
			local moved = math.abs(CameraRules.turn(yaw, playerYaw))
			rested = if moved > math.rad(0.15) then 0 else rested + dt
			-- a slow hand counts too, the trembling of a hand that lies on the mouse does not
			local pitch = math.asin(math.clamp(camera.CFrame.LookVector.Y, -1, 1))
			hand.sum = math.min(hand.sum * math.exp(-dt * 5) + moved + math.abs(pitch - hand.pitch), math.rad(0.8))
			hand.pitch = pitch
			hand.rest = if hand.sum > math.rad(0.4) then 0 else hand.rest + dt
			playerYaw = yaw
			if
				framed
				and tied
				and not (
					steady
					or aiming
					or shot
					or first > 0
					or (char:GetAttribute("Attacking") and not (seat and seat.coming))
				)
			then
				local to = (framed.Position - root.Position) * Vector3.new(1, 0, 1)
				if to.Magnitude > 4 then
					local off = math.atan2(way:Cross(to).Y, way:Dot(to))
					local turn = if seat and seat.coming
						then BossScene.face(off, rested, dt)
						else BossScene.drift(off, rested, dt)
					if turn ~= 0 then
						local focus = camera.Focus.Position
						camera.CFrame = CFrame.new(focus)
							* CFrame.Angles(0, turn, 0)
							* CFrame.new(-focus)
							* camera.CFrame
						playerYaw += turn
					end
				end
			end
		end
		-- somebody big right at the lens: over his shoulder instead of through his head
		local aside = Vector3.new(1.4, 1.8, 0) * CameraClear.crowd * (1 - aim)
		camera.CFrame *= CFrame.new(offset:Lerp(aimShoulder(), aim) + aside + Vector3.new(0, 0, drift))
		-- who is beaten may roll away from his root (Ragdoll6), the engine looks at his head then
		local skull = if alive then nil else char:FindFirstChild("Head")
		local middle = if skull and skull:IsA("BasePart") then skull.Position - Vector3.yAxis else root.Position
		local height = middle.Y
		-- steps and landings are soft, in a fight the picture is with him at once
		if aiming or char:GetAttribute("Attacking") == true or char:GetAttribute("Blocking") == true then
			fought = now
		end
		local how = if climbing then CLIMB elseif now - fought < FIGHTS then FIGHT else WALK
		local ease = CameraRules.follow(dt, 0.12)
		lowRate += (how.rate - lowRate) * ease
		lowBand += (how.band - lowBand) * ease
		if steady then
			low, lowSpeed, late = nil, 0, 0
		else
			local at, speed = CameraRules.trail(low or height, lowSpeed, height, lowRate, lowBand, dt)
			low, lowSpeed, late = at, speed, at - height
			camera.CFrame += Vector3.new(0, late, 0)
		end
		sunk += (sinkGoal - sunk) * CameraRules.follow(dt, 0.12)
		camera.CFrame -= Vector3.new(0, sunk, 0)
		-- before the wall check, so neither of the two can end up inside the scenery
		local outside = (1 - first) * (1 - aim)
		camera.CFrame += (Vector3.new(0, raised, 0) + camera.CFrame.LookVector * pushed) * outside
		if locked then
			camera.CFrame *= CFrame.new(beside * outside, 0, 0)
		end
		local head = middle + Vector3.new(0, 1.6 - sinkGoal, 0)
		-- never in the body of a boss: nearer or further on the same line, so the aim stays where it is
		local reach = camera.CFrame.Position - head
		seated += ((if seat then outside else 0) - seated) * CameraRules.follow(dt, 0.4)
		if seated > 0.001 then
			local flat = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
			if flat.Magnitude > 0.01 then
				local along = -reach:Dot(flat.Unit)
				local far, high = BossScene.lower(along, reach.Y)
				local move = (flat.Unit * (along - far) + Vector3.new(0, high - reach.Y, 0)) * seated
				camera.CFrame += move
				reach += move
			end
		end
		keptGoal = if framed and outside > 0.5
			then BossScene.keep(keptGoal, function(share: number)
				return CameraClear.within(boss.body, head + reach * share)
			end)
			else 1
		kept += (keptGoal - kept) * CameraRules.follow(dt, if keptGoal == 1 then 0.45 else 0.15)
		if math.abs(kept - 1) > 0.002 then
			camera.CFrame += reach * (kept - 1)
		end
		-- the shoulder offset is applied after the engine's own wall check, so check again from the head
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
		local ui = player:GetAttribute("UIOpen") == true
		hum.AutoRotate = not tied or ui
		if ui or (not tied and (aimed > 0 or wasTied)) then
			UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		elseif tied and alive then
			UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
			local look = camera.CFrame.LookVector * Vector3.new(1, 0, 1)
			if look.Magnitude > 0.01 then
				local yaw = math.atan2(-look.X, -look.Z)
				if not wasTied then
					local was = root.CFrame.LookVector
					rest, restSpeed = CameraRules.turn(yaw, math.atan2(-was.X, -was.Z)), 0
				end
				-- only what was left of the turn is eased, the mouse is in the picture and the body in the same frame
				rest, restSpeed = CameraRules.spring(rest, restSpeed, 0, TURN_RATE, dt)
				if math.abs(rest) < 0.002 then
					rest, restSpeed = 0, 0
				end
				root.CFrame = CFrame.new(root.Position) * CFrame.Angles(0, yaw + rest, 0)
			end
		end
		wasTied = tied and alive and not ui
		viewGoal *= math.exp(-dt * 9)
		view += (viewGoal - view) * math.min(1, dt * 40)
		thump.age += dt
		local hard = if steady then 0 else FinisherForce.punch(thump.age)
		local shown = if steady then 0 else math.clamp(view + AIM_FOV * aim + thump.fov * hard, -12, 10)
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
		local levelGoal = 0
		if seat then
			local lens = camera.CFrame
			local flat = lens.LookVector * Vector3.new(1, 0, 1)
			if flat.Magnitude > 0.01 then
				local function seen(at: Vector3): number
					local to = at - lens.Position
					return math.deg(math.atan2(to.Y, to:Dot(flat.Unit)))
				end
				local pitch = math.deg(math.asin(math.clamp(lens.LookVector.Y, -1, 1)))
				local below = seen(middle - Vector3.yAxis)
				levelGoal = BossScene.both(seen(seat.over), below, pitch, camera.FieldOfView / 2) * outside
			end
		end
		level += (levelGoal - level) * CameraRules.follow(dt, 0.12)
		local turned = Vector3.zero
		if not steady then
			local x, y, z = Shake.angles(shake)
			turned = jolt + Vector3.new(x, y, z)
			-- a blow on top of a blow is no bigger than the biggest one
			if turned.Magnitude > Shake.MAX then
				turned = turned.Unit * Shake.MAX
			end
			turned = turned * (1 - 0.4 * first)
				+ Vector3.new(
					(nodShown + (if seat then 0 else math.max(lifted, tilted * (1 - aim)))) * (1 - first),
					0,
					0
				)
		end
		if math.abs(level) > 0.01 then
			turned += Vector3.new(level, 0, 0)
		end
		filmed = 0
		if film or turned.Magnitude > 0.01 then
			clean = camera.CFrame
			camera.CFrame *= CFrame.Angles(math.rad(turned.X), math.rad(turned.Y), math.rad(turned.Z))
			if film then
				local x = math.clamp(math.min(film.left, film.length - film.left) / film.ease, 0, 1)
				filmed = x * x * (3 - 2 * x)
				if film.move then
					film.place = film.move(film.length - film.left)
				end
				camera.CFrame = camera.CFrame:Lerp(film.place, filmed) + thump.along * hard
			end
		end
		-- from where it is really seen, a filmed shot has other things in its way
		-- a moving shot looks at an enemy, which must not be made see-through as one that stands in the way
		if first > 0.5 or (film and film.move) then
			CameraClear.step(dt, head, char, { head, root.Position }, true)
		else
			CameraClear.step(dt, camera.CFrame.Position, char, { head, root.Position })
		end
	end)

	-- after Traversal, which may turn the body once more: the eyes are where the head really is
	RunService:BindToRenderStep("KairoEyes", Enum.RenderPriority.Camera.Value + 3, function(dt: number)
		local char = player.Character
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		local steady = ShoulderCamera.steady()
		if char and root and first > 0 then
			FirstPerson.step(dt, char, root, camera, {
				share = math.clamp(first, 0, 1) * (1 - filmed),
				late = late * 0.5,
				steady = steady,
				faded = faded,
				free = clearDistance,
			})
		else
			FirstPerson.leave()
		end
		local away = first > 0.5 or filmed > 0 or ScreenClear.busy() or not hum or hum.Health <= 0
		StaminaBar.step(dt, root, camera, steady, away)
	end)
end

return ShoulderCamera
