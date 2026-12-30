--!strict
-- the moves in which your body goes a way of its own: the dodge roll, vaults, ledges and hops between markers.
-- Movement.client runs step once per physics step and asks what the keys do; BodyPose asks for the pose.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Net = require(Shared.Net)
local BodyOwner = require(Shared.Rules.BodyOwner)
local Dodge = require(Shared.Rules.Dodge)
local Traverse = require(Shared.Rules.Traverse)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local BodyPose = require(script.Parent:WaitForChild("BodyPose"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local Locomotion = require(script.Parent:WaitForChild("Locomotion"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))
local Probe = require(script.Parent:WaitForChild("Probe"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local Warp = require(script.Parent:WaitForChild("Warp"))

local Traversal = {}

local player = Players.LocalPlayer
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local remote = Net.event("Traverse")
local UP, FLAT = Vector3.yAxis, Vector3.new(1, 0, 1)
local State = Enum.HumanoidStateType

-- how often it feels for walls and looks for markers
local SCAN, LOOK = 1 / 15, 1 / 10
-- seconds before the end of a move from which the next jump is kept
local KEEP = 0.25
-- after letting go of a ledge it is not taken again at once
local LET_GO = 0.4
-- running up a wall: what it costs, how near the wall has to be ahead, and the seconds before the next time
local UP_COST, HEAD_ON, UP_AGAIN = 8, 0.85, 0.9
local PUSH_BACK, PUSH_UP = 24, 50
-- seconds in which the body turns into the way of a move, and back to the camera after it
local TURN_IN, TURN_BACK = 0.07, 0.12
-- slower than this over the ground a clip that ends in a run is left early, its steps would be too long
Traversal.RUNS = 27

-- what Movement.client knows about this step
export type Now = {
	char: Model,
	root: BasePart,
	hum: Humanoid,
	-- the way of the stick, flat, zero at rest
	move: Vector3,
	grounded: boolean,
	sprinting: boolean,
	-- on a ladder or in a dash
	carried: boolean,
	claims: BodyOwner.Claims,
}

type Roll = { clip: string, time: number, way: Vector3, from: Vector3, face: Vector3 }
-- since is the moment of hang_in at which it began
type Hang = { lip: CFrame, at: CFrame, into: Vector3, depth: number, part: Instance, time: number, since: number }

local run: Warp.Run? = nil
local after: ((Now) -> ())? = nil
local hang: Hang? = nil
local roll: Roll? = nil
-- a pose that plays on while the body is free again
local tail: { name: string, time: number }? = nil
local marker: Probe.Marker? = nil

local rolls = Dodge.new()
local rollKeep, jumpKeep = -math.huge, -math.huge
local noGrab, pushed = 0, -math.huge
local noRun = 0
local scanned, looked = 0, 0
local leftFoot = false
local jumpLocked = false
-- pushed off a wall the body keeps looking away from it until it lands
local away = false
-- what the camera was last told to drift to
local guided: Vector3? = nil

-- Movement.client fills these in
Traversal.spend = function(_: number): boolean
	return false
end
Traversal.jumpHeld = function(): boolean
	return false
end
-- the body is in the air again with a fresh second jump
Traversal.freed = function() end
Traversal.dust = function(_: Vector3) end

local function speed(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

local function weapon(): string?
	return player:GetAttribute("WeaponType") :: string?
end

local function send(id: string, at: Vector3?, value: number?)
	remote:FireServer(id, at, value)
	Sfx.move(id)
end
Traversal.send = send

-- the camera turns the body to where it looks on every frame. During a move it faces its way instead, and turns back
-- in a moment once the move is over
local facing: Vector3? = nil
local shown: CFrame? = nil
local facingOver = math.huge
local turnedFrom, turned = CFrame.identity, 0
function Traversal.face(way: Vector3?)
	if way then
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not facing and root then
			turnedFrom, turned = root.CFrame.Rotation, 0
		end
		facing = way
		shown = CFrame.lookAlong(Vector3.zero, way)
	elseif facing then
		facing, facingOver = nil, 0
	end
end
RunService:BindToRenderStep("MoveFacing", Enum.RenderPriority.Camera.Value + 2, function(dt: number)
	local want = shown
	if not want or (not facing and facingOver >= TURN_BACK) then
		return
	end
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	if facing then
		turned += dt * speed()
		local x = math.clamp(turned / TURN_IN, 0, 1)
		root.CFrame = turnedFrom:Lerp(want, x * x * (3 - 2 * x)) + root.Position
	else
		facingOver += dt
		local x = math.clamp(facingOver / TURN_BACK, 0, 1)
		root.CFrame = want:Lerp(root.CFrame.Rotation, x * x * (3 - 2 * x)) + root.Position
	end
end)

-- with a window open no key starts a move, what already runs goes on. Some windows set their name instead of true
function Traversal.blocked(): boolean
	local open = player:GetAttribute("UIOpen")
	return open ~= nil and open ~= false
end

local function lockJump(hum: Humanoid, on: boolean)
	if jumpLocked ~= on or hum:GetStateEnabled(State.Jumping) == on then
		jumpLocked = on
		hum:SetStateEnabled(State.Jumping, not on)
	end
end

-- no jump of the engine; Traversal.step gives it back once the key is up
Traversal.lockJump = lockJump

-- a new life, or the body belongs to somebody else (a finisher, a blow): whatever was going on is over
local function guide(point: Vector3?)
	if guided ~= point then
		guided = point
		ShoulderCamera.guide(point)
	end
end

function Traversal.stop(hum: Humanoid?)
	local held = run ~= nil or hang ~= nil
	if held or roll then
		send("stop")
	end
	run, after, hang, roll, tail, marker = nil, nil, nil, nil, nil, nil
	rollKeep, jumpKeep = -math.huge, -math.huge
	away = false
	guide(nil)
	Traversal.face(nil)
	if hum then
		lockJump(hum, false)
		if held then
			hum:ChangeState(State.Freefall)
		end
	else
		jumpLocked = false
	end
end

-- the body is being moved: nothing else may set its speed
function Traversal.busy(): boolean
	return run ~= nil or hang ~= nil or roll ~= nil
end

function Traversal.owner(): BodyOwner.Owner?
	return if roll then "roll" elseif run or hang or tail then "traversal" else nil
end

-- an attack pressed early in a roll waits for its way out
function Traversal.holds(): boolean
	return roll ~= nil and roll.time < Dodge.EXIT
end

function Traversal.name(): string?
	local r, m, t = roll, run, tail
	return if r then r.clip elseif m then m.name elseif hang then "hang_idle" elseif t then t.name else nil
end

function Traversal.pose(rig: Rig.Rig, root: CFrame): ClipPlayer.Turns?
	local r, m, h, t = roll, run, hang, tail
	if r then
		Body6.roll(rig, r.clip, r.time)
		return MoveSampler.turns(
			rig,
			r.clip,
			r.time / Dodge.LENGTH * MoveSampler.get(r.clip, weapon()).length,
			weapon()
		)
	elseif m then
		return Warp.pose(rig, m.name, m.time / m.stretch, root, m.lip, m.weapon)
	elseif h then
		local t0, reach = h.since + h.time, MoveSampler.get("hang_in", weapon())
		if t0 < reach.length then
			return Warp.pose(rig, "hang_in", t0, root, h.lip, weapon())
		end
		return Warp.pose(rig, "hang_idle", t0 - reach.length, root, h.lip, weapon())
	elseif t then
		return MoveSampler.turns(rig, t.name, t.time, weapon())
	end
	return nil
end

local function begin(
	now: Now,
	name: string,
	face: Vector3,
	targets: { [string]: CFrame },
	arc: Traverse.Arc?,
	done: (Now) -> ()
)
	hang, tail, away = nil, nil, false
	now.hum:ChangeState(State.Physics)
	lockJump(now.hum, true)
	run = Warp.start({
		name = name,
		root = now.root,
		rig = BodyPose.rig(),
		weapon = weapon(),
		targets = targets,
		face = face,
		speed = speed(),
		arc = arc,
		way = face,
	})
	after = done
	marker, looked = nil, 0
	Traversal.face((run :: Warp.Run).face.LookVector)
	BodyPose.cut(BodyOwner.blend("traversal"))
end

-- hands the body back to the engine
local function free(now: Now, state: Enum.HumanoidStateType, velocity: Vector3)
	Traversal.face(nil)
	now.hum:ChangeState(state)
	now.root.AssemblyLinearVelocity = velocity * speed()
end

local function lookFor(now: Now, from: Vector3)
	local current = marker
	marker = Probe.marker(
		now.char,
		from,
		Probe.stand(now.root, now.hum),
		now.move,
		workspace.Gravity / speed() ^ 2,
		if current then current.perch else nil
	)
end

local hop: (Now) -> boolean

-- the rest of a clip, or the clip that follows it, for as long as nothing else is asked of the body
local function playOn(name: string?, time: number)
	tail = if name and MoveSampler.get(name, weapon()).length > time then { name = name, time = time } else nil
end

-- the clips that stand still give way to the stick, the ones that end in a run hand their legs over to it
local function tailing(now: Now, t: { name: string, time: number }, dt: number)
	local move = MoveSampler.get(t.name, weapon())
	local fast = (now.root.AssemblyLinearVelocity * FLAT).Magnitude
	local runs = move.next == "run"
	t.time += dt * speed() * (if runs and move.speed then math.clamp(fast / move.speed, 0.5, 1.25) else 1)
	local open = move.open or move.length
	local moving = now.move.Magnitude > 0.1
	if now.claims.attack then
		tail = nil
	elseif runs then
		if t.time >= (if fast < Traversal.RUNS then open else move.length) then
			tail = nil
			local rig = BodyPose.rig()
			if rig and move.phase and fast >= Traversal.RUNS then
				Locomotion.join(rig, move.phase)
			end
			BodyPose.cut(0.08)
		end
	elseif t.time >= move.length or (moving and now.grounded and t.time >= open) then
		tail = nil
		BodyPose.cut(BodyOwner.blend("ground"))
	end
end

-- on its feet on top of something, still going where the stick points
local function stand(now: Now, clip: string?)
	if os.clock() <= jumpKeep then
		jumpKeep = -math.huge
		if hop(now) then
			return
		end
		free(now, State.Running, now.move * now.hum.WalkSpeed)
		lockJump(now.hum, false)
		now.hum:ChangeState(State.Jumping)
		return
	end
	free(now, State.Running, now.move * now.hum.WalkSpeed)
	if now.move.Magnitude > 0.1 then
		-- nobody lands standing who goes on running
		clip = if clip == "hop_land" and MoveSampler.get("land_run").clip then "land_run" else nil
	end
	playOn(clip, 0)
	if tail then
		BodyPose.cut(0.04)
	end
end

-- to the marker that is meant, false when there is none in reach
function hop(now: Now): boolean
	if Traversal.blocked() then
		return false
	end
	lookFor(now, now.root.Position)
	local to = marker
	if not to then
		return false
	end
	Traversal.dust(now.root.Position - UP * Probe.stand(now.root, now.hum))
	send("hop", to.at, to.arc.time)
	local name = Traverse.hop(to.at.X, to.at.Z, (to.at - now.root.Position).Magnitude)
	begin(now, name, to.way, { foot = CFrame.lookAlong(to.at, to.way) }, to.arc, function(later)
		Traversal.dust(to.at)
		stand(later, "hop_land")
	end)
	return true
end

local function mantle(now: Now, lip: CFrame, into: Vector3, depth: number)
	local top = lip.Position + into * math.clamp(depth / 2, 0.8, 1.2)
	send("mantle", lip.Position)
	begin(now, "mantle", into, { hand = lip, foot = CFrame.lookAlong(top, into) }, nil, function(later)
		stand(later, "crouch_up")
		if not ShoulderCamera.steady() then
			ShoulderCamera.nod(-8)
		end
	end)
end

local function vault(now: Now, edge: Probe.Ledge)
	leftFoot = not leftFoot
	local name = if leftFoot then "vault_l" else "vault_r"
	local fast = math.max((now.root.AssemblyLinearVelocity * FLAT).Magnitude / speed(), 18)
	local thin = edge.depth < Traverse.DEPTH
	-- as far as it would have run in that time, but onto the top or clear of the far side
	local least = if thin then edge.depth + 1.3 else 1.2
	local most = if thin then edge.depth + 3 else math.max(1.2, edge.depth - 0.4)
	local move = MoveSampler.get(name, weapon())
	local open = move.open or move.length
	local far = math.clamp(fast * open - edge.gap, least, most)
	local foot = CFrame.lookAlong(edge.lip.Position + edge.into * far + UP * 0.05, edge.into)
	send(name, edge.lip.Position)
	begin(now, name, edge.into, { hand = edge.lip, foot = foot }, nil, function(later)
		if thin then
			free(later, State.Freefall, edge.into * fast)
			Traversal.freed()
		elseif os.clock() <= jumpKeep then
			stand(later, nil)
		else
			free(later, State.Running, edge.into * fast)
			playOn(name, open)
		end
	end)
end

local function grab(now: Now, edge: Probe.Ledge)
	send("hang", edge.lip.Position)
	local reach = MoveSampler.get("hang_in", weapon())
	begin(now, "hang_in", edge.into, { hand = edge.lip }, nil, function(later)
		hang = {
			lip = edge.lip,
			at = later.root.CFrame,
			into = edge.into,
			depth = edge.depth,
			part = edge.part,
			time = 0,
			since = reach.open or reach.length,
		}
	end)
end

local function letGo(now: Now, velocity: Vector3)
	hang, noGrab = nil, os.clock() + LET_GO
	free(now, State.Freefall, velocity)
	Traversal.freed()
end

-- kicks off the wall and turns round in the air, false when there is no room behind
local function pushOff(now: Now, h: Hang): boolean
	local move = MoveSampler.get("push_off", weapon())
	if not move.travel then
		return false
	end
	local face = CFrame.lookAlong(Vector3.zero, h.into)
	local far = MoveSampler.travel(move, move.length)
	local from = now.root.Position
	if not Probe.free(now.char, from + h.into * -0.6, from + face * far) then
		return false
	end
	send("push_off")
	noGrab = os.clock() + LET_GO
	local mine: Warp.Run? = nil
	begin(now, "push_off", h.into, {}, nil, function(later)
		local done = mine :: Warp.Run
		free(later, State.Freefall, Warp.leaving(done))
		Traversal.face(-h.into)
		away, noGrab = true, os.clock() + LET_GO
		playOn("push_off", done.length)
		Traversal.freed()
	end)
	mine = run
	return true
end

-- straight up a wall out of a sprint: over the edge when there is one in reach, else as far as the legs carry
local function runUp(now: Now, way: Vector3, reach: number, near: Probe.Ledge?): boolean
	local move = MoveSampler.get("wall_up", weapon())
	if not move.clip or not move.wall or os.clock() < noRun then
		return false
	end
	local wall = Probe.wall(now.char, now.root, now.hum, way, reach)
	if not wall or wall.closed or wall.into:Dot(way) < HEAD_ON then
		return false
	end
	local most = MoveSampler.travel(move, move.length).Y
	local edge = near or Probe.ledge(now.char, now.root, now.hum, way, reach, true, 3)
	if edge and edge.kind ~= "mantle" then
		edge = nil
	end
	local rise = most
	if edge then
		rise = edge.lip.Position.Y - 1.9 - now.root.Position.Y
		if rise < 0.6 then
			mantle(now, edge.lip, edge.into, edge.depth)
			return true
		elseif rise > most + 0.1 then
			edge, rise = nil, most
		end
	end
	local close = now.root.Position + wall.into * (wall.gap - move.wall)
	rise = math.min(rise, Probe.room(now.char, close, UP * (rise + 2.5)) - 2.5)
	if rise < 1.5 and not edge or not Traversal.spend(UP_COST) then
		return false
	end
	send("wall_up")
	begin(now, "wall_up", wall.into, {}, nil, function(later)
		noRun = os.clock() + UP_AGAIN
		if edge and later.move:Dot(edge.into) > 0.5 then
			mantle(later, edge.lip, edge.into, edge.depth)
		elseif edge then
			grab(later, edge)
		else
			letGo(later, wall.into * -4)
			send("stop")
		end
	end)
	local mine = run :: Warp.Run
	table.insert(mine.bends, { from = 0, to = 0.1, rise = 0.1, cross = 0, error = wall.into * (wall.gap - move.wall) })
	-- only as long as it takes to have the edge in reach
	local t = 0
	while t < move.length and MoveSampler.travel(move, t).Y < rise do
		t += 1 / 240
	end
	mine.length = math.min(t, move.length)
	return true
end

local function startRoll(now: Now): boolean
	local clock = os.clock()
	Dodge.readable(now.char:GetAttribute("Body6") ~= nil)
	if not Dodge.ready(rolls, clock) or not Traversal.spend(Dodge.COST) then
		return false
	end
	Dodge.begin(rolls, clock)
	rollKeep = -math.huge
	local look = (now.root.CFrame.LookVector * FLAT).Unit
	local push = now.root.CFrame:VectorToObjectSpace(now.move)
	-- the camera turns the body itself then, see ShoulderCamera
	local clip, turn = Dodge.pick(push.X, push.Z, not now.hum.AutoRotate)
	local way = if now.move.Magnitude > 0.1 then now.move.Unit else -look
	local face = CFrame.Angles(0, turn, 0):VectorToWorldSpace(look)
	tail, away = nil, false
	roll = { clip = clip, time = 0, way = way, from = now.root.Position, face = face }
	lockJump(now.hum, true)
	Traversal.face(face)
	Traversal.dust(now.root.Position - UP * Probe.stand(now.root, now.hum))
	BodyPose.cut(BodyOwner.blend("roll"))
	-- for Combat.client: when a swing may start (os.clock), and that the recovery of the last one is cut short
	now.char:SetAttribute("AttackFrom", clock + Dodge.EXIT / speed())
	now.char:SetAttribute("MoveCut", clock)
	if clip == "roll_b" then
		send(clip)
	else
		send("roll_f", nil, if clip == "roll_l" then -1 elseif clip == "roll_r" then 1 else 0)
	end
	return true
end

-- could a roll begin now, as far as its pause goes
function Traversal.rested(): boolean
	return Dodge.ready(rolls, os.clock())
end

-- the roll key. Too early it is kept for a moment
function Traversal.roll()
	if not Traversal.blocked() then
		rollKeep = os.clock() + Dodge.BUFFER
	end
end

-- the end of a landing is not shown, he stays down (client/Low)
function Traversal.settle()
	tail = nil
end

-- the roll key was pressed a moment ago
function Traversal.wants(): boolean
	return os.clock() <= rollKeep
end

-- the jump key, true when it was one of these moves
function Traversal.jump(now: Now): boolean
	local clock = os.clock()
	if hang then
		if not hop(now) and not pushOff(now, hang :: Hang) then
			local into = (hang :: Hang).into
			letGo(now, UP * PUSH_UP - into * PUSH_BACK)
			tail = { name = "push_off", time = 0 }
			BodyPose.cut(0.05)
			send("push_off")
		end
		return true
	end
	local m = run
	if m and m.name == "wall_up" then
		run, after = nil, nil
		noRun = clock + UP_AGAIN
		letGo(now, UP * PUSH_UP - m.face.LookVector * PUSH_BACK)
		playOn("push_off", MoveSampler.get("push_off").open or 0)
		BodyPose.cut(0.05)
		send("push_off")
		return true
	elseif m then
		if m.length - m.time <= KEEP then
			jumpKeep = clock + KEEP * 1.5 / speed()
		end
		return true
	end
	if roll then
		if (roll :: Roll).time > Dodge.LENGTH - Traverse.BUFFER then
			jumpKeep = clock + Traverse.BUFFER * 1.5 / speed()
		end
		return true
	end
	if now.carried or not BodyOwner.allows(now.claims, "traversal") then
		return false
	end
	if hop(now) then
		return true
	end
	if now.grounded and now.move.Magnitude > 0.1 then
		local edge = Probe.ledge(now.char, now.root, now.hum, now.move.Unit, 2.5, true)
		if edge and edge.kind == "vault" then
			vault(now, edge)
			return true
		end
	end
	return false
end

local function rolling(now: Now, r: Roll, dt: number)
	local s = speed()
	-- a swing pressed in the first part has waited for this, and so has the next step or jump
	local moving = now.move.Magnitude > 0.1
	local over = r.time >= Dodge.LENGTH
	if over or (r.time >= Dodge.EXIT and (now.claims.attack or moving or os.clock() <= jumpKeep)) then
		roll = nil
		Traversal.face(nil)
		lockJump(now.hum, false)
		local v = now.root.AssemblyLinearVelocity
		now.root.AssemblyLinearVelocity = now.move * now.hum.WalkSpeed * s + UP * v.Y
		if os.clock() <= jumpKeep and now.grounded then
			jumpKeep = -math.huge
			now.hum:ChangeState(State.Jumping)
		elseif over and not moving and now.grounded and not now.claims.attack then
			playOn("crouch_up", 0)
			BodyPose.cut(0.04)
		end
		return
	end
	r.time += dt * s
	-- the speed that makes up for whatever friction or a slope took in the step before, but no burst out of a corner
	local come = ((now.root.Position - r.from) * FLAT):Dot(r.way)
	local want = Dodge.travelled(r.time, r.clip)
	local usual = (want - Dodge.travelled(r.time - dt * s, r.clip)) / dt
	local fast = math.clamp((want - come) / dt, 0, usual * 1.5)
	now.root.AssemblyLinearVelocity = r.way * fast + UP * now.root.AssemblyLinearVelocity.Y
end

local function hanging(now: Now, h: Hang, dt: number)
	h.time += dt * speed()
	-- the weight sinks into the arms, a drawn clip does that by itself
	local sunk = if MoveSampler.get("hang_idle").clip then 0 else 0.3 * Traverse.ease(h.time, 0, 0.1)
	now.root.CFrame = h.at - UP * sunk
	now.root.AssemblyLinearVelocity = UP * workspace.Gravity * dt / 2
	now.root.AssemblyAngularVelocity = Vector3.zero
	local part = h.part :: BasePart
	local towards = now.move:Dot(h.into)
	if not part:IsDescendantOf(workspace) or now.claims.attack or towards < -0.5 then
		letGo(now, h.into * -4)
		send("stop")
	elseif towards > 0.5 then
		mantle(now, h.lip, h.into, h.depth)
	end
end

-- walls ahead: a sprint goes over low ones by itself, in the air every edge in reach is taken
local function feel(now: Now)
	local moving = now.move.Magnitude > 0.1
	local velocity = now.root.AssemblyLinearVelocity
	if now.grounded and not (now.sprinting and moving) then
		return
	end
	local way = if moving then now.move.Unit else (now.root.CFrame.LookVector * FLAT).Unit
	local reach = if now.grounded then 2.5 + (velocity * FLAT).Magnitude * 0.06 else 2.5
	local edge = Probe.ledge(now.char, now.root, now.hum, way, reach, moving)
	if now.grounded and (not edge or edge.kind == "mantle") then
		if (velocity * FLAT):Dot(way) > Traversal.RUNS * 0.8 * speed() and runUp(now, way, reach, edge) then
			return
		end
	end
	if not edge then
		return
	end
	if edge.kind == "vault" then
		if moving then
			vault(now, edge)
		end
	elseif now.grounded then
		return
	elseif edge.kind == "mantle" then
		mantle(now, edge.lip, edge.into, edge.depth)
	elseif edge.kind == "hang" and (os.clock() - pushed < 0.35 or velocity:Dot(way) > 4) then
		-- nobody who only falls past a wall is caught by it
		grab(now, edge)
	end
end

function Traversal.step(now: Now, dt: number)
	local clock = os.clock()
	local blocked = Traversal.blocked()
	if blocked then
		-- nor does a key from just before it opened
		rollKeep, jumpKeep = -math.huge, -math.huge
	end
	if now.move.Magnitude > 0.1 then
		pushed = clock
	end
	if now.claims.finisher or now.claims.knocked or now.claims.hurt then
		if Traversal.busy() then
			Traversal.stop(now.hum)
		end
		-- a finisher has its own way to face, so stop is not for the end of a landing
		tail, marker, away = nil, nil, false
		guide(nil)
		return
	end
	if tail then
		tailing(now, tail :: any, dt)
	end
	if away and (now.grounded or now.carried or now.claims.attack) then
		away = false
		Traversal.face(nil)
	end
	if not run and not hang and not roll then
		if clock <= rollKeep and now.grounded and not now.carried and BodyOwner.allows(now.claims, "roll") then
			startRoll(now)
		end
		-- a held key must not jump right after a hop has landed
		if blocked or (now.grounded and BodyOwner.committed(now.claims)) then
			-- the engine has its own jump on the same key
			lockJump(now.hum, true)
		elseif jumpLocked and not roll and not Traversal.jumpHeld() then
			lockJump(now.hum, false)
		end
	end

	if roll then
		rolling(now, roll :: Roll, dt)
	elseif run then
		local m = run :: Warp.Run
		if m.name == "wall_up" and (now.claims.attack or now.move:Dot(m.face.LookVector) < 0.2) then
			-- nobody is kept on the wall against his will
			run, after = nil, nil
			noRun = clock + UP_AGAIN
			letGo(now, m.face.LookVector * -4)
			send("stop")
		elseif not Warp.step(m, dt) then
			local done = after
			run, after = nil, nil
			if done then
				done(now)
			end
			-- straight on into the next move, without a step in which nothing happens
			local following = run :: Warp.Run?
			if following then
				Warp.step(following, dt)
			end
		elseif not m.arc then
			Traversal.face(Warp.facing(m))
		end
	elseif hang then
		hanging(now, hang :: Hang, dt)
	elseif
		not now.carried
		and not blocked
		and clock >= noGrab
		and clock - scanned >= (if now.sprinting then SCAN / 2 else SCAN)
		and BodyOwner.allows(now.claims, "traversal")
	then
		scanned = clock
		feel(now)
	end

	if clock - looked >= LOOK then
		looked = clock
		local m = run
		if Traversal.blocked() or now.carried or (m and not m.arc) then
			marker = nil
		else
			-- in flight it already shows where to go from the landing
			lookFor(now, if m then Warp.at(m, m.length).Position else now.root.Position)
		end
	end
	local to = marker
	guide(if to and (run or hang) then to.at else nil)
end

-- one small diamond on the marker that the jump key would take
do
	local gui = Instance.new("BillboardGui")
	gui.Name, gui.ResetOnSpawn = "PerchMarker", false
	gui.Size, gui.AlwaysOnTop, gui.LightInfluence = UDim2.fromOffset(26, 26), true, 0
	gui.StudsOffsetWorldSpace = Vector3.new(0, 1.2, 0)
	gui.Enabled = false
	local diamond = Instance.new("Frame")
	diamond.AnchorPoint, diamond.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	diamond.Size, diamond.Rotation = UDim2.fromOffset(13, 13), 45
	diamond.BackgroundColor3, diamond.BorderSizePixel = Color3.fromRGB(246, 243, 232), 0
	diamond.Parent = gui
	local edge = Instance.new("UIStroke")
	edge.Color, edge.Thickness, edge.Transparency = Color3.fromRGB(40, 44, 58), 1.5, 0.25
	edge.Parent = diamond
	task.spawn(function()
		gui.Parent = player:WaitForChild("PlayerGui")
	end)
	RunService.PreRender:Connect(function()
		local to = marker
		local perch = if to and to.perch.Parent then to.perch else nil
		if gui.Adornee ~= perch then
			gui.Adornee = perch :: any
		end
		if gui.Enabled ~= (perch ~= nil) then
			gui.Enabled = perch ~= nil
		end
	end)
end

return Traversal
