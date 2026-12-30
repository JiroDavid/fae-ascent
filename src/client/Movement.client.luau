--!strict
-- your own body's movement: Shift sprint, Space again to double jump, hold Space to glide, F dash, Left Ctrl or Z dodge
-- roll, run along walls in the air. Vaults, ledges, markers and the roll itself are in Traversal, who draws the body
-- in BodyPose; other players see it through OtherPlayers.client
-- first, before anything can wait: it has to be connected ahead of the other scripts
local Body6 = require(script.Parent:WaitForChild("Body6"))
local BodyPose = require(script.Parent:WaitForChild("BodyPose"))
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local UserInputService = game:GetService("UserInputService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local AirLook = require(Shared.Rules.AirLook)
local BodyOwner = require(Shared.Rules.BodyOwner)
local Dodge = require(Shared.Rules.Dodge)
local Knock = require(Shared.Rules.Knock)
local LowRules = require(Shared.Rules.Low)
local Status = require(Shared.Rules.Status)
local Sprint = require(Shared.Rules.Sprint)
local StaminaRules = require(Shared.Rules.Stamina)
local Traverse = require(Shared.Rules.Traverse)
local Acts = require(script.Parent:WaitForChild("Acts"))
local AirPoses = require(script.Parent:WaitForChild("AirPoses"))
local Beaten = require(script.Parent:WaitForChild("Beaten"))
require(script.Parent:WaitForChild("BodyFeet"))
require(script.Parent:WaitForChild("BodyLook"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local Finishers = require(script.Parent:WaitForChild("Finishers"))
local Knocked = require(script.Parent:WaitForChild("Knocked"))
local Ladder = require(script.Parent:WaitForChild("Ladder"))
local Locomotion = require(script.Parent:WaitForChild("Locomotion"))
local Low = require(script.Parent:WaitForChild("Low"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))
local PadKeys = require(script.Parent:WaitForChild("PadKeys"))
local Probe = require(script.Parent:WaitForChild("Probe"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local StepFx = require(script.Parent:WaitForChild("StepFx"))
local Steps = require(script.Parent:WaitForChild("Steps"))
local Traversal = require(script.Parent:WaitForChild("Traversal"))
require(script.Parent:WaitForChild("BodyLean"))
local Vitals = require(script.Parent:WaitForChild("Vitals"))
local Warp = require(script.Parent:WaitForChild("Warp"))

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local WIND = Color3.fromRGB(235, 244, 255)
local FLAT = Vector3.new(1, 0, 1)

local context = Instance.new("InputContext")
context.Parent = script
local function action(name: string, keys: { Enum.KeyCode }): InputAction
	local a = Instance.new("InputAction")
	a.Name = name
	for _, key in keys do
		local b = Instance.new("InputBinding")
		b.KeyCode = key
		b.Parent = a
	end
	a.Parent = context
	return a
end
local sprint = action("Sprint", { Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonL3 })
local jump = action("AirJump", { Enum.KeyCode.Space, Enum.KeyCode.ButtonA })
local dash = action("Dash", { Enum.KeyCode.F })
-- Z as well, because Ctrl with W or S is a shortcut of Studio
local roll = action("Roll", { Enum.KeyCode.LeftControl, Enum.KeyCode.Z })
-- a pad has no button left for both: L1 rolls, and dashes while the sprint stick is held in
local evade = action("Evade", { Enum.KeyCode.ButtonL1 })
-- a tap crouches, held it crawls. The roll key held on after a roll stays in a crouch
local crouch = action("Crouch", { Enum.KeyCode.CapsLock })

local Sfx = require(script.Parent:WaitForChild("Sfx"))
PadKeys.start()

local function neon(size: Vector3, cf: CFrame, transparency: number): Part
	local p = Instance.new("Part")
	p.Size, p.CFrame, p.Color, p.Material, p.Transparency = size, cf, WIND, Enum.Material.Neon, transparency
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Parent = workspace
	return p
end

local trails: { Trail } = {}
-- runs on spawn, when the appearance loads and after an outfit change; a limb that still has its trail keeps it
local function addTrails(char: Model)
	table.clear(trails)
	for _, name in { "LeftHand", "RightHand", "LeftFoot", "RightFoot" } do
		local part = char:WaitForChild(name, 10) :: BasePart?
		local had = part and part:FindFirstChild("MoveTrail")
		if had and had:IsA("Trail") then
			table.insert(trails, had)
		elseif part then
			local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
			a0.Name, a1.Name = "MoveA0", "MoveA1"
			a0.Position, a1.Position = Vector3.new(0.18, 0, 0), Vector3.new(-0.18, 0, 0)
			a0.Parent, a1.Parent = part, part
			local t = Instance.new("Trail")
			t.Name = "MoveTrail"
			t.Attachment0, t.Attachment1, t.Lifetime, t.LightEmission = a0, a1, 0.3, 0.8
			t.Color = ColorSequence.new(WIND)
			t.Transparency = NumberSequence.new(0.35, 1)
			t.Enabled = false
			t.Parent = part
			table.insert(trails, t)
		end
	end
end

local stamina, rest = 100, 0
local exhausted = false
-- how much of every stamina cost is left after the skill tree
local function effort(): number
	return 1 - math.min(0.6, (player:GetAttribute("Tireless") or 0) :: number)
end
local function spend(amount: number): boolean
	amount *= effort()
	if stamina < amount then
		return false
	end
	stamina -= amount
	rest = StaminaRules.REST
	return true
end
Vitals.spend = spend

local usedDouble, flip, dashTime = false, 0, 0
local dashDir, dashLocal = Vector3.zero, Vector3.new(0, 0, -1)
local DASH = 0.22
-- the dash goes ahead, which is the way its clip is drawn
local dashAhead = false
local dashReady = 0
-- jumped: the feet left the ground by a jump, not by running off an edge
local airTime, fallSpeed, phase, jumped = 0, 0, 0, false
local wallSide, wallTime = 0, 0
-- a jump pressed just before the ground
local jumpKeep = -math.huge
-- a clip that plays once in the air, on landing or when a sprint starts, stops or turns round. way: until the clip gives
-- control back the root goes the way of the clip along it, or the planted feet would slide; pace is how much of it
-- look: the clip of the block body when it is not the one of that name
type Once = { name: string, time: number, way: Vector3?, pace: number?, look: string? }
local once: Once? = nil
-- the body is turned by turn_180
local turning = false
-- the wall he pushes against on foot: where the free hand lies on it, and how much
local brace: { at: Vector3, into: Vector3 }? = nil
local braced = 0
-- seconds the stick of a phone has been pushed all the way
local pushed = 0
local HAND_ON, REACH_ON = 0.9, 1.45
-- seconds in the wall run or glide
local holdTime = 0
local rightFoot = false
-- the step before was one of a roll
local rolled = false
local state = "none"
local now: Traversal.Now? = nil

-- a blow that staggers takes the body for as long as the server said, see MobView
local function staggered(): boolean
	local at = player:GetAttribute("HurtAt") :: number?
	return at ~= nil and os.clock() - at < ((player:GetAttribute("HurtStagger") or 0) :: number)
end

-- who wants the body. Finisher is an attribute of the character that Finishers sets
local cut = false
local function claims(char: Model): BodyOwner.Claims
	local fight = BodyOwner.fight(char:GetAttribute("Attacking"), char:GetAttribute("Burden"))
	if fight ~= "recover" then
		cut = false
	elseif Traversal.busy() then
		-- the rest of that swing is not picked up again after the roll
		cut = true
	end
	local out: BodyOwner.Claims = {
		finisher = char:GetAttribute("Finisher") == true,
		knocked = Knocked.of(char) ~= nil,
		hurt = staggered(),
		recover = fight == "recover" and not cut,
		-- a raised shield counts as an attack for Combat, but whoever holds it may roll out from behind it
		attack = fight == "attack" and char:GetAttribute("Blocking") ~= true,
	}
	local mine = Traversal.owner()
	if mine then
		out[mine] = true
	end
	out.act = Acts.whole()
	if state == "dash" or state == "wall" or state == "glide" or flip > 0 then
		out.traversal = true
	elseif state == "rise" or state == "fall" or state == "land" or once then
		out.air = true
	end
	return out
end

local function touch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end
-- the jump button of a phone belongs to the engine, which holds Jump true while a finger is on it
local function jumpHeld(): boolean
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	return jump:GetState() == true or (touch() and hum ~= nil and hum.Jump)
end

local function leap(hum: Humanoid, root: BasePart)
	local speed = if hum.UseJumpPower then hum.JumpPower else math.sqrt(2 * workspace.Gravity * hum.JumpHeight)
	local v = root.AssemblyLinearVelocity
	root.AssemblyLinearVelocity = Vector3.new(v.X, speed, v.Z)
	jumped = true
end

local function takeOff()
	rightFoot = not rightFoot
	once = { name = if rightFoot then "jump_r" else "jump_l", time = 0 }
	BodyPose.cut(0.03)
	Sfx.play("jump")
end

local function pressJump()
	local at = now
	if not at or not at.char.Parent or at.hum.Health <= 0 or Finishers.busy() or Traversal.blocked() then
		return
	end
	local root, hum = at.root, at.hum
	local lying = Knocked.of(at.char)
	if lying then
		lying.wish = true
		return
	end
	if hum.Sit or Acts.whole() and not at.grounded then
		-- the engine gets him off a seat and up in the water
		return
	end
	if at.grounded and BodyOwner.committed(claims(at.char)) or not Low.rise(true) then
		return
	end
	if Traversal.jump(at) then
		if Traversal.busy() then
			dashTime, flip, once = 0, 0, nil
		end
		return
	end
	if wallSide ~= 0 then
		-- kick off the wall
		root.AssemblyLinearVelocity = -root.CFrame.RightVector * wallSide * 38
			+ Vector3.new(0, 55, 0)
			+ root.CFrame.LookVector * 20
		StepFx.kick(root.Position - Vector3.new(0, 1.5, 0), root.CFrame.RightVector * wallSide)
		wallSide, usedDouble, flip = 0, false, AirPoses.FLIP
		Traversal.send("flip")
		Sfx.play("wallkick")
		return
	end
	local press = Traverse.press({
		grounded = at.grounded,
		time = airTime,
		jumped = jumped,
		used = usedDouble,
		landing = Probe.landing(at.char, root, hum),
	})
	if press == "coyote" then
		leap(hum, root)
		takeOff()
	elseif press == "buffer" then
		jumpKeep = os.clock() + Traverse.BUFFER + 0.03
	elseif press == "double" and spend(15) then
		usedDouble, flip, once = true, AirPoses.FLIP, nil
		local v = root.AssemblyLinearVelocity
		root.AssemblyLinearVelocity = Vector3.new(v.X, 62, v.Z)
		StepFx.lift(root.Position - Vector3.new(0, 2.5, 0))
		Traversal.send("flip")
	end
end
jump.Pressed:Connect(function()
	if not PadKeys.taken(Enum.KeyCode.ButtonA) then
		pressJump()
	end
end)

-- a dash pressed at the end of an attack comes right after it
local dashKeep = -math.huge
local function startDash()
	local at = now
	if at and BodyOwner.committed(claims(at.char)) then
		dashKeep = os.clock() + Dodge.BUFFER
		return
	end
	dashKeep = -math.huge
	if
		not at
		or Knocked.of(at.char)
		or at.hum.Health <= 0
		or Traversal.busy()
		or Finishers.busy()
		or Traversal.blocked()
		or os.clock() < dashReady
		or not Low.rise()
		or not spend(25)
	then
		return
	end
	dashReady = os.clock() + 1.2
	local root, move = at.root, at.hum.MoveDirection
	dashDir = if move.Magnitude > 0.1 then move.Unit else (root.CFrame.LookVector * FLAT).Unit
	dashTime = DASH
	dashLocal = root.CFrame:VectorToObjectSpace(dashDir)
	local clip = Dodge.pick(dashLocal.X, dashLocal.Z, not at.hum.AutoRotate)
	dashAhead = (clip == "roll_f" or move.Magnitude <= 0.1) and MoveSampler.get("dash").clip ~= nil
	once = nil
	if dashAhead then
		Traversal.face(dashDir)
	end
	StepFx.dash(root, dashDir, Probe.stand(root, at.hum))
	Traversal.send("dash", nil, if dashAhead then 0 else math.atan2(-dashLocal.X, -dashLocal.Z))
end
dash.Pressed:Connect(startDash)

local function startRoll()
	local lying = now and Knocked.of(now.char)
	if lying and not Traversal.blocked() then
		lying.wish = true
	end
	if Traversal.blocked() or not Low.rise() then
		return
	end
	Traversal.roll()
end
crouch.Pressed:Connect(function()
	if not Traversal.blocked() then
		Low.press()
	end
end)
crouch.Released:Connect(Low.release)
sprint.Pressed:Connect(function()
	if Low.stance() and not Traversal.blocked() then
		Low.rise()
	end
end)
roll.Pressed:Connect(startRoll)
evade.Pressed:Connect(function()
	if PadKeys.taken(Enum.KeyCode.ButtonL1) then
		return
	end
	-- in an attack it is the way out, also with the sprint key down
	if sprint:GetState() == true and not (now and BodyOwner.committed(claims(now.char))) then
		startDash()
	else
		startRoll()
	end
end)

do
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn = "TouchDash", false
	for i, spec in { { "DASH", dash }, { "ROLL", roll } } :: { { any } } do
		local button = Instance.new("TextButton")
		button.Name = spec[1]
		button:SetAttribute("Sound", "none")
		button.Text, button.Font, button.TextSize = spec[1], Enum.Font.GothamBold, 16
		button.TextColor3, button.BackgroundColor3 = Color3.new(1, 1, 1), Color3.fromRGB(88, 50, 150)
		button.AnchorPoint = Vector2.new(1, 1)
		button.Position, button.Size = UDim2.new(1, -110 - (i - 1) * 76, 1, -110), UDim2.fromOffset(64, 64)
		button.Parent = gui
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(1, 0)
		round.Parent = button
		local binding = Instance.new("InputBinding")
		binding.UIButton = button
		binding.Parent = spec[2]
	end
	local function show()
		gui.Enabled = touch()
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(show)
	show()
	gui.Parent = player:WaitForChild("PlayerGui")
end

Traversal.spend = spend
Traversal.jumpHeld = jumpHeld
Traversal.dust = StepFx.puff
Traversal.freed = function()
	airTime, jumped, usedDouble, fallSpeed = 0.13, true, false, 0
end

local wallParams = RaycastParams.new()
wallParams.FilterType = Enum.RaycastFilterType.Exclude
wallParams.RespectCanCollide = true
local WALL_SIDES = { 1, -1 }
local lastChar: Model? = nil
-- the step before: on its way with the sprint key down, and since when the body has been at a sprint
local ran, fastTime = false, 0
local saidStamina: number? = nil
local saidOwner: string? = nil
local touchHeld = false
-- what the others were last told: wall and glide go on until something else is said
local saidHold: string? = nil

local function landed(root: BasePart, hum: Humanoid, moving: boolean)
	local hard = airTime > 0.3 and fallSpeed < -70
	if airTime > 0.12 then
		Steps.land(root, Probe.stand(root, hum), -fallSpeed, airTime > 0.3, true)
	end
	if hard then
		once = { name = "land_heavy", time = 0 }
	elseif airTime > 0.12 and not moving then
		local blocks = (root.Parent :: Instance):GetAttribute("Body6") ~= nil
		once = { name = "land", time = 0, look = if blocks then AirLook.land(fallSpeed) else nil }
	elseif airTime > 0.12 and MoveSampler.get("land_run").clip then
		-- without a drawn clip the legs start running at once, a stand-in would only make them slide
		once = { name = "land_run", time = 0 }
	else
		once = nil
	end
	if once then
		BodyPose.cut(0.04)
	end
	if os.clock() <= jumpKeep then
		jumpKeep = -math.huge
		hum:ChangeState(Enum.HumanoidStateType.Jumping)
	end
end

-- thrown to the ground: he goes where the server said and stays there until he stands or rolls out of it. True while
-- the stick has nothing to say
local lay = false
local function lies(char: Model, root: BasePart, hum: Humanoid, dt: number): boolean
	local fall, t = Knocked.of(char)
	if not fall then
		if lay then
			lay = false
			Traversal.face(nil)
		end
		return false
	end
	local fight = BodyOwner.fight(char:GetAttribute("Attacking"), char:GetAttribute("Burden"))
	if hum.MoveDirection.Magnitude > 0.1 and t >= Knock.STANDS then
		Knocked.stop(char)
	elseif fall.wish and t >= Knock.AIR and fight ~= "attack" then
		if stamina >= Dodge.COST * effort() and Traversal.rested() then
			Knocked.stop(char)
			Traversal.roll()
		end
	end
	if not Knocked.of(char) then
		lay = false
		Traversal.face(nil)
		return false
	end
	lay = true
	Traversal.face(fall.toward)
	Traversal.lockJump(hum, true)
	once, dashTime, flip, jumpKeep = nil, 0, 0, -math.huge
	local left = (fall.to - root.Position) * FLAT
	local pace = Knock.pace(left.Magnitude, t, dt)
	local way = if left.Magnitude > 0.05 then left.Unit * pace else Vector3.zero
	root.AssemblyLinearVelocity = Vector3.new(way.X, root.AssemblyLinearVelocity.Y, way.Z)
	return true
end

local function weaponNow(): string?
	return player:GetAttribute("WeaponType") :: string?
end

local function play(name: string, way: Vector3?, pace: number?)
	once = { name = name, time = 0, way = way, pace = pace }
	BodyPose.cut(0.05)
end

-- a sprint that starts from standing, stops or turns round on the ground
local function sprints(at: Traversal.Now, flat: Vector3, dt: number)
	local fast = flat.Magnitude
	local moving = at.move.Magnitude > 0.1
	local before, lasted = ran, fastTime
	ran = at.sprinting
	fastTime = if fast > Traversal.RUNS then fastTime + dt else 0
	local owner = BodyOwner.pick(at.claims)
	local stopping = owner == "air" and once ~= nil and once.name == "sprint_stop"
	if not at.grounded or at.carried or dashTime > 0 or (owner ~= "ground" and not stopping) then
		return
	end
	local look = at.root.CFrame.LookVector * FLAT
	local along = if fast > 1 then flat.Unit else look
	if at.sprinting and not before and fast < 8 then
		if at.move.Unit:Dot(look) > 0.9 and MoveSampler.get("sprint_start").clip then
			play("sprint_start", at.move.Unit, 1)
		end
	elseif at.sprinting and fast > 18 and at.move.Unit:Dot(along) < -0.7 then
		-- while the camera holds the body it runs backwards instead
		if at.hum.AutoRotate and MoveSampler.get("turn_180").clip then
			play("turn_180", along, fast / 36)
			turning = true
			Traversal.face(along)
		end
	elseif
		not moving
		and before
		and lasted > 0.15
		and along:Dot(look) > 0.9
		and MoveSampler.get("sprint_stop").clip
	then
		-- not over an edge and not into a wall
		local stand = Probe.stand(at.root, at.hum)
		local floor = Probe.floor(at.char, at.root.Position - Vector3.new(0, stand, 0) + along * 3.5)
		local level = floor and math.abs(at.root.Position.Y - stand - floor) < 1.5
		if level and Probe.room(at.char, at.root.Position, along * 4.5) > 4.4 then
			play("sprint_stop", along, fast / 36)
		end
	end
end

-- one step of the clip that plays once: its time, the way of its root, when it gives way to something else
local function playing(at: Traversal.Now, flat: Vector3, dt: number)
	local it = once
	if not it then
		return
	end
	local s = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local clip = MoveSampler.get(it.name, weaponNow())
	local open = clip.open or clip.length
	local runs = clip.next == "run"
	local fast, moving = flat.Magnitude, at.move.Magnitude > 0.1
	local glued = it.way ~= nil and it.time < open
	it.time += dt * s * (if runs and clip.speed and not glued then math.clamp(fast / clip.speed, 0.5, 1.25) else 1)
	local over = it.time >= (if it.look then Body6.length("move_" .. it.look) else clip.length)
	if it.name ~= "jump_l" and it.name ~= "jump_r" then
		if not at.grounded or at.claims.attack or at.claims.recover then
			over = true
		elseif runs then
			local slow = fast < Traversal.RUNS and it.name ~= "dash"
			-- who changes his mind while he turns round is let go at once
			local other = turning and it.way ~= nil and moving and at.move.Unit:Dot(it.way) > -0.3
			over = over or other or (it.time >= open and (slow or not moving))
		elseif moving then
			-- only the hard landing holds on to the body, the others give way to the stick at once
			over = over or it.time >= open or it.name ~= "land_heavy"
		end
	end
	local way = it.way
	if over then
		once = nil
		local rig = BodyPose.rig()
		if rig and clip.phase and moving and it.time >= clip.length then
			Locomotion.join(rig, clip.phase)
		end
		BodyPose.cut(0.08)
	elseif way and it.time < open then
		local pace = CFrame.lookAlong(Vector3.zero, way) * MoveSampler.pace(clip, it.time) * (it.pace or 1) * s
		at.root.AssemblyLinearVelocity = Vector3.new(pace.X, at.root.AssemblyLinearVelocity.Y, pace.Z)
	end
	if way and turning and once then
		local _, turned = MoveSampler.travel(clip, it.time)
		Traversal.face(CFrame.Angles(0, turned, 0) * way)
	end
end

RunService.PreSimulation:Connect(function(dt: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (char and root and hum) then
		now = nil
		return
	end
	if lastChar ~= char then
		lastChar = char
		wallParams.FilterDescendantsInstances = { char }
		Traversal.stop(nil)
		once, state, saidHold, saidOwner = nil, "none", nil, nil
		flip, dashTime, airTime, wallSide = 0, 0, 0, 0
		ran, fastTime, turning = false, 0, false
	end
	if hum.Health <= 0 then
		if Traversal.busy() then
			Traversal.stop(nil)
		end
		if hum.FloorMaterial ~= Enum.Material.Air then
			-- the server does the same a moment later, until then nothing tips him over
			root.Anchored = true
		end
		Low.reset()
		Acts.drop()
		Knocked.stop(char)
		now = nil
		return
	end
	local finishing = char:GetAttribute("Finisher") == true
	local grounded = (hum.FloorMaterial ~= Enum.Material.Air or Low.sinks()) and not Traversal.busy() and not finishing
	local lying = not finishing and lies(char, root, hum, dt)
	local velocity = root.AssemblyLinearVelocity
	local flat = velocity * FLAT
	local move = if lying then Vector3.zero else hum.MoveDirection * FLAT
	local moving = move.Magnitude > 0.1
	if stamina <= 1 then
		exhausted = true
	elseif stamina > 30 then
		exhausted = false
	end
	-- who runs against a wall stops at arm's length with a hand on it instead of running on the spot
	local wall = nil
	if grounded and moving and dashTime <= 0 and not hum.Sit and not Low.stance() then
		wall = Probe.wall(char, root, hum, move.Unit, if brace then 2.8 else 2.3)
		if wall and wall.into:Dot(move.Unit) < (if brace then HAND_ON - 0.05 else HAND_ON) then
			wall = nil
		end
	end
	if wall then
		local hand = root.Position
			+ root.CFrame.RightVector * (if weaponNow() == "lute" then 0.75 else -0.75)
			+ Vector3.new(0, 0.6, 0)
		brace = { at = hand + wall.into * (wall.at - hand):Dot(wall.into), into = wall.into }
		local fight = BodyOwner.fight(char:GetAttribute("Attacking"), char:GetAttribute("Burden"))
		if not fight then
			local pull = wall.into * math.clamp((wall.gap - REACH_ON) * 12, -12, 12)
			root.AssemblyLinearVelocity = Vector3.new(pull.X, velocity.Y, pull.Z)
		end
	end
	braced = math.clamp(braced + (if wall then dt else -dt) / 0.14, 0, 1)
	if braced <= 0 then
		brace = nil
	end
	local far = false
	pushed, far = Sprint.push(pushed, if touch() then move.Magnitude else 0, dt)
	local committed = BodyOwner.committed(claims(char))
	if not committed and os.clock() <= dashKeep then
		startDash()
	end
	local sprinting = (sprint:GetState() == true or far) and moving and not exhausted and not wall and not committed
	sprinting = sprinting and not Low.stance()
	-- a heavy swing holds you back, and so does a hard landing until its hand has left the ground
	local down = once
	local open = if down and down.name == "land_heavy" then MoveSampler.get("land_heavy", weaponNow()).open else nil
	hum.WalkSpeed = (if sprinting then 36 else Low.speed() or 18)
		* ((char:GetAttribute("Burden") or 1) :: number)
		* (1 + ((player:GetAttribute("Swift") or 0) :: number))
		* (1 + Status.value(
			char:GetAttribute("S_speed") :: number?,
			char:GetAttribute("S_speed_until") :: number?,
			workspace:GetServerTimeNow()
		))
		* (if lying or wall or Acts.still() or (down and open and down.time < open) then 0 else 1)

	if Traversal.blocked() then
		jumpKeep = -math.huge
	end
	local held = touch() and hum.Jump
	if held and not touchHeld then
		pressJump()
	end
	touchHeld = held

	local ladder = not Traversal.busy() and not finishing and Ladder.step(root, hum, dt, sprinting)
	now = {
		char = char,
		root = root,
		hum = hum,
		move = move,
		grounded = grounded or hum.FloorMaterial ~= Enum.Material.Air and Traversal.owner() == "roll",
		sprinting = sprinting,
		carried = ladder or dashTime > 0 or hum.Sit or hum.PlatformStand,
		claims = claims(char),
	}
	local at = now :: Traversal.Now
	local was = Traversal.busy() or finishing
	Traversal.step(at, dt)
	local busy = Traversal.busy() or char:GetAttribute("Finisher") == true
	-- a seat, the ferry, water or a ladder
	local owned = BodyOwner.pick(at.claims)
	local borne = Acts.step(at, busy or (owned ~= "ground" and owned ~= "air" and owned ~= "act"), ladder, dt)
	if busy and (finishing or not was) then
		once, dashTime, flip = nil, 0, 0
	end
	local keep = roll:GetState() == true or evade:GetState() == true
	if keep and rolled and not Traversal.busy() and sprint:GetState() ~= true then
		Low.keep()
	end
	rolled = Traversal.owner() == "roll"
	Low.step({
		char = char,
		root = root,
		hum = hum,
		-- not the one from before this step, in which the roll may have ended
		grounded = hum.FloorMaterial ~= Enum.Material.Air or Low.sinks(),
		may = not (busy or lying or ladder or borne or finishing or hum.Sit or hum.PlatformStand or dashTime > 0)
			and not Acts.whole(),
		strikes = char:GetAttribute("Attacking") == true or char:GetAttribute("Burden") ~= nil,
		held = keep,
	}, dt)
	if Low.stance() then
		once = nil
		Traversal.settle()
	end
	if Low.trapped() then
		-- the engine has its own jump on the same key
		Traversal.lockJump(hum, true)
	end

	if busy or was or borne then
		-- its own way: no falling is counted and the ground is new when it ends
		wallSide, wallTime = 0, 0
		if busy or borne then
			airTime, fallSpeed, usedDouble, jumped = 0, 0, false, false
		end
	elseif grounded then
		if airTime > 0 then
			landed(root, hum, moving)
		end
		airTime, usedDouble, wallSide, wallTime, fallSpeed, jumped = 0, false, 0, 0, 0, false
	else
		if airTime == 0 and velocity.Y > 20 * ((workspace:GetAttribute("LabSpeed") :: number?) or 1) then
			jumped = true
			takeOff()
			StepFx.puff(root.Position - Vector3.new(0, Probe.stand(root, hum), 0))
		end
		airTime += dt
		fallSpeed = math.min(velocity.Y, fallSpeed * 0.9)
	end

	-- wall run
	wallSide = 0
	local loose = not grounded and not busy and not ladder and not borne
	if loose and stamina > 0 and airTime > 0.15 and moving and wallTime < 1.6 and dashTime <= 0 then
		local clip = MoveSampler.get("wall_run_r")
		for _, side in WALL_SIDES do
			local hit = workspace:Raycast(root.Position, root.CFrame.RightVector * side * 3.2, wallParams)
			if hit and math.abs(hit.Normal.Y) < 0.2 then
				wallSide = side
				wallTime += dt
				usedDouble = false
				-- along the wall, whatever the camera looks at
				local out = (hit.Normal * FLAT).Unit
				local along = flat - out * flat:Dot(out)
				local way = flat
				if clip.wall then
					-- the soles are drawn on the wall, so the body is drawn in to where they reach it
					local gap = (root.Position - hit.Position):Dot(out) - clip.wall
					way = along - out * math.clamp(gap * 14, -16, 16)
				end
				root.AssemblyLinearVelocity = Vector3.new(way.X, 2 - wallTime * 6, way.Z)
				if along.Magnitude > 4 then
					Traversal.face(along.Unit)
				end
				break
			end
		end
	end
	if state == "wall" and wallSide == 0 and not busy and not (dashTime > 0 and dashAhead) then
		Traversal.face(nil)
	end

	local gliding = loose
		and stamina > 0
		and wallSide == 0
		and usedDouble
		and flip <= 0
		and jumpHeld()
		and velocity.Y < 0
	if gliding then
		local look = (camera.CFrame.LookVector * FLAT)
		if look.Magnitude > 0.01 then
			local forward = flat:Lerp(look.Unit * 52, math.min(1, dt * 3))
			root.AssemblyLinearVelocity = Vector3.new(forward.X, math.max(velocity.Y, -12), forward.Z)
		end
	end

	if dashTime > 0 then
		dashTime -= dt
		root.AssemblyLinearVelocity = dashDir * 105 + Vector3.new(0, 1, 0)
		if dashTime <= 0 then
			root.AssemblyLinearVelocity = dashDir * 24
			if dashAhead then
				Traversal.face(nil)
				if grounded then
					-- the foot that catches it, from where the clip is now
					once = { name = "dash", time = DASH }
				end
			end
		end
	end

	local drain = (if sprinting and grounded then 9 else 0)
		+ (if gliding then 14 else 0)
		+ (if wallSide ~= 0 then 18 else 0)
	if drain > 0 then
		stamina = math.max(0, stamina - drain * effort() * dt)
		rest = StaminaRules.REST
	else
		rest -= dt
		if rest <= 0 and grounded then
			local refill = StaminaRules.RATE * (if Low.stance() then LowRules.REFILL else 1)
			stamina = math.min(StaminaRules.MAX, stamina + refill * dt)
		end
	end
	if stamina ~= saidStamina then
		saidStamina = stamina
		player:SetAttribute("Stamina", stamina)
	end

	flip = math.max(0, flip - dt * ((workspace:GetAttribute("LabSpeed") :: number?) or 1))
	if not busy then
		sprints(at, flat, dt)
	end
	playing(at, flat, dt)
	if turning and not (once and once.name == "turn_180") then
		turning = false
		if not busy and wallSide == 0 then
			Traversal.face(nil)
		end
	end

	state = if busy
		then Traversal.owner() or "finisher"
		elseif dashTime > 0 then "dash"
		elseif wallSide ~= 0 then "wall"
		elseif gliding then "glide"
		elseif not grounded and airTime > 0.1 then (if velocity.Y > 0 then "rise" else "fall")
		elseif once and once.name == "land_heavy" then "land"
		elseif sprinting then "sprint"
		else "none"
	-- walking and running on the ground are drawn by Combat, see Locomotion
	if player:GetAttribute("Motion") ~= state then
		player:SetAttribute("Motion", state)
	end
	phase += dt * (if state == "wall" then 17 else 13)
	holdTime = if state == "wall"
		then holdTime + dt * math.clamp(flat.Magnitude / 36, 0.5, 1.4)
		elseif state == "glide" then holdTime + dt
		else 0

	local hold: string? = if state == "wall" or state == "glide" then state else Low.stance()
	if hold ~= saidHold then
		if hold then
			Traversal.send(hold, nil, if hold == "wall" then wallSide else nil)
		elseif not busy and dashTime <= 0 and flip <= 0 then
			Traversal.send("stop")
		end
		saidHold = hold
	end

	-- not in a sprint: arms and legs that swing on the spot draw knots of string round the body
	local fast = state == "dash" or (hold ~= nil and not Low.stance()) or state == "roll" or busy or flip > 0
	for _, t in trails do
		t.Enabled = fast
	end
end)

-- the poses that are not clips swing on springs, which gives each limb a little follow-through
local pose: { [string]: Vector3 } = {}
local speeds: { [string]: Vector3 } = {}
local function swing(name: string, dt: number)
	local goal = AirPoses.target(name, { side = wallSide, way = dashLocal, phase = phase })
	local step = math.min(dt, 1 / 30)
	for _, joint in AirPoses.JOINTS do
		local want = goal[joint] or Vector3.zero
		local x, v = pose[joint] or want, speeds[joint] or Vector3.zero
		v += ((want - x) * 260 - v * 28) * step
		pose[joint], speeds[joint] = x + v * step, v
	end
end

-- the drawn clip of a move in the air and the moment in it, nothing when the springs have to do it
local function drawn(): (string?, number)
	if state == "dash" then
		return if dashAhead then "dash" else nil, DASH - dashTime
	elseif state == "wall" then
		return if wallSide > 0 then "wall_run_r" else "wall_run_l", holdTime
	elseif state == "glide" then
		return "glide", holdTime
	end
	return if flip > 0 then "double_jump" else nil, AirPoses.FLIP - flip
end
local shownMove: string? = nil

local function draw(owner: BodyOwner.Owner, rig: Rig.Rig, dt: number): ClipPlayer.Turns?
	local root = rig.joints.Root.instance:FindFirstAncestorOfClass("Model")
	if owner == "beaten" then
		local middle = root and root:FindFirstChild("HumanoidRootPart")
		return if root and middle and middle:IsA("BasePart") then Beaten.pose(root, middle, weaponNow()) else nil
	end
	local at = now
	if not at or root ~= at.char then
		return nil
	end
	local weapon = weaponNow()
	if owner ~= "traversal" then
		shownMove = nil
	end
	swing(
		if state == "dash"
				or state == "wall"
				or state == "glide"
				or state == "rise"
				or state == "fall"
			then state
			elseif flip > 0 then "rise"
			else "none",
		dt
	)
	if owner == "finisher" then
		return Finishers.pose(at.char, rig)
	elseif owner == "knocked" then
		return Knocked.pose(at.char, weapon)
	elseif owner == "roll" or (owner == "traversal" and Traversal.owner() == "traversal") then
		return Traversal.pose(rig, at.root.CFrame)
	elseif owner == "traversal" then
		local name, time = drawn()
		local kind = name or state
		if shownMove and shownMove ~= kind then
			BodyPose.cut(BodyOwner.blend("air"))
		end
		shownMove = kind
		if name and MoveSampler.get(name, weapon).clip then
			return MoveSampler.turns(rig, name, time, weapon)
		end
		if state == "dash" then
			Body6.play(rig, AirLook.dash(math.atan2(-dashLocal.X, -dashLocal.Z)), DASH - dashTime)
		end
		return AirPoses.turns(pose, 0, if flip > 0 then 1 - flip / AirPoses.FLIP else 0)
	elseif owner == "act" then
		return Acts.pose(rig, weapon, dt)
	elseif owner == "air" then
		local mine = once
		if mine then
			local turns = MoveSampler.turns(rig, mine.name, mine.time, weapon)
			if mine.look then
				Body6.play(rig, mine.look, mine.time)
			end
			return turns
		elseif MoveSampler.get(state, weapon).clip then
			local turns = MoveSampler.turns(rig, state, airTime, weapon)
			if state == "fall" then
				Body6.play(rig, AirLook.fall(fallSpeed), airTime)
			end
			return turns
		end
		return AirPoses.turns(pose, 0, 0)
	elseif owner == "ground" and Low.pose(rig, dt) then
		return nil
	elseif owner == "ground" and brace and braced > 0 then
		-- over whatever Combat has the body do
		local turns: ClipPlayer.Turns = {}
		for name, joint in rig.joints do
			turns[name] = joint.instance.Transform
		end
		local side = if weapon == "lute" then "Right" else "Left"
		local cf = at.root.CFrame
		local x = braced * braced * (3 - 2 * braced)
		Warp.press(rig, turns, side, cf:PointToObjectSpace(brace.at), cf:VectorToObjectSpace(brace.into), x)
		return {
			[side .. "Shoulder"] = turns[side .. "Shoulder"],
			[side .. "Elbow"] = turns[side .. "Elbow"],
			[side .. "Wrist"] = turns[side .. "Wrist"],
		}
	elseif owner == "ground" then
		return Acts.over(rig, weapon, dt)
	end
	return nil
end

Finishers.start()
Acts.start()
-- of the others too, OtherPlayers draws them
Acts.hear("Knocked", Knocked.begin)
BodyPose.start(function(): BodyOwner.Claims
	local at = now
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if hum and hum.Health <= 0 then
		return { beaten = true }
	end
	if not at then
		return { ground = true }
	end
	local out = claims(at.char)
	if Traversal.holds() then
		out.attack = false
	end
	return out
end, function(owner, rig, dt)
	local at = now
	if at and saidOwner ~= owner then
		saidOwner = owner
		at.char:SetAttribute("BodyOwner", owner)
	end
	return draw(owner, rig, dt)
end)

-- field of view is held at 70 and only opens up with speed; the camera also drifts back a little
local smoothRush = 0
local saidRush: number? = nil
RunService.PreRender:Connect(function(dt: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local speed = root.AssemblyLinearVelocity.Magnitude
	local wanted = math.clamp((speed - 24) / 70, 0, 1)
	smoothRush += (wanted - smoothRush) * math.min(1, dt * (if wanted > smoothRush then 4 else 2.2))
	local rush = smoothRush
	if rush ~= saidRush then
		saidRush = rush
		player:SetAttribute("Rush", rush)
	end
	-- FovKick is a jolt from combat, see ShoulderCamera.fov
	camera.FieldOfView = 70 + rush * 13 + ((player:GetAttribute("FovKick") or 0) :: number)
	if player:GetAttribute("Effects") ~= false and rush > 0.12 and math.random() < rush then
		local angle, radius = math.random() * math.pi * 2, math.random(70, 140) / 10
		local cf = camera.CFrame * CFrame.new(math.cos(angle) * radius, math.sin(angle) * radius, -22)
		local line = neon(Vector3.new(0.05, 0.05, 6), cf, 0.55)
		TweenService:Create(line, TweenInfo.new(0.18), { CFrame = cf * CFrame.new(0, 0, 18), Transparency = 1 }):Play()
		Debris:AddItem(line, 0.18)
	end
end)

player.CharacterAdded:Connect(addTrails)
if player.Character then
	task.spawn(addTrails, player.Character)
end
player.CharacterAppearanceLoaded:Connect(function(char)
	task.wait(1)
	addTrails(char)
end)
game:GetService("ReplicatedStorage"):WaitForChild("ChangeLook")
player:GetAttributeChangedSignal("Outfit"):Connect(function()
	task.wait(3)
	if player.Character then
		addTrails(player.Character)
	end
end)
