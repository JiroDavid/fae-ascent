--!strict
-- ladders: walk into one and he takes hold of it. Then ahead is up and back is down, wherever the camera looks, and with
-- nothing pressed he rests on a rung; the sprint key climbs faster, jump lets go. At the top he goes over the edge, and
-- who walks out over it from up there turns round and climbs down. The numbers are in Rules/Climb.
-- A ladder is an invisible part with the tag Ladder; Rung and First (attributes) say how far apart its rungs are and how
-- high one of them is over the middle of the part
local CollectionService = game:GetService("CollectionService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Climb = require(Shared.Rules.Climb)
local Knocked = require(script.Parent:WaitForChild("Knocked"))
local Probe = require(script.Parent:WaitForChild("Probe"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Traversal = require(script.Parent:WaitForChild("Traversal"))

local Ladder = {}

local UP, FLAT = Vector3.yAxis, Vector3.new(1, 0, 1)
-- how quickly he comes in to the rungs, gets up to speed and settles on a rung
local COME, SPEEDS, SETTLE = 13, 16, 11
-- seconds before he takes hold again after letting go
local AGAIN = 0.55
-- a jump off it, up and away
local OFF, AWAY = 34, 24
-- something else has thrown him: a dash, a blow
local THROWN = 45

local ladders: { [Instance]: boolean } = {}
CollectionService:GetInstanceAddedSignal("Ladder"):Connect(function(ladder)
	ladders[ladder] = true
end)
CollectionService:GetInstanceRemovedSignal("Ladder"):Connect(function(ladder)
	ladders[ladder] = nil
end)
for _, ladder in CollectionService:GetTagged("Ladder") do
	ladders[ladder] = true
end

-- over the edge, or down from it
type Over = { from: Vector3, to: Vector3, time: number, down: boolean }
type On = {
	ladder: BasePart,
	root: BasePart,
	-- the way he looks, and which side of the part he is on
	into: Vector3,
	side: number,
	-- where he is, as the ladder sees it
	at: Vector3,
	speed: number,
	-- the height he settles at, once nothing is pressed
	rest: number?,
	latch: Climb.Latch?,
	jump: boolean,
	over: Over?,
	seen: number,
	looked: number,
	lip: number?,
	heard: number,
}
local on: On? = nil
local ready = 0

local function rungs(ladder: BasePart): (number, number)
	local rung = ladder:GetAttribute("Rung")
	local first = ladder:GetAttribute("First")
	-- the lookout of the kit has them 1.4 apart, the lowest 5.2 over the end of the part
	return if type(rung) == "number" and rung > 0.1 then rung else Climb.RUNG,
		if type(first) == "number" then first else 5.2 - ladder.Size.Y / 2
end

-- what the clip of a body here shows: the moment of the cycle, and which hand is up when it rests
function Ladder.phase(at: Vector3): number?
	for tagged in ladders do
		local ladder = tagged :: BasePart
		local rel = ladder.CFrame:PointToObjectSpace(at)
		if math.abs(rel.X) < 4 and math.abs(rel.Z) < 4 and math.abs(rel.Y) < ladder.Size.Y / 2 + 5 then
			local rung, first = rungs(ladder)
			return Climb.phase(rel.Y, first, rung)
		end
	end
	return nil
end

-- the act of the edge while he goes over it
function Ladder.over(): string?
	local mine = on
	local over = mine and mine.over
	return if over then (if over.down then "climb_down" else "climb_top") else nil
end

local function letGo(wait: number)
	if on then
		on = nil
		ready = os.clock() + wait
		if not Traversal.busy() then
			Traversal.face(nil)
		end
	end
end

-- the stick as the camera sees it: to the right, ahead
local function stick(move: Vector3): (number, number)
	local cf = workspace.CurrentCamera.CFrame
	local look = cf.LookVector * FLAT
	-- straight down the top of the picture is ahead
	look = if look.Magnitude > 0.05 then look.Unit else (cf.UpVector * FLAT).Unit
	return move:Dot(look:Cross(UP)), move:Dot(look)
end

-- the floor he can step onto at the top, where there is one
local function lipOf(char: Model, mine: On): number?
	local ladder = mine.ladder
	local top = ladder.Size.Y / 2
	local spot = ladder.CFrame * Vector3.new(0, top, 0) + mine.into * (Climb.AHEAD - Climb.HOLD)
	local floor = Probe.floor(char, spot)
	return if floor and math.abs(floor - spot.Y) < 5 then floor else nil
end

local function take(char: Model, root: BasePart, hum: Humanoid, sprinting: boolean): On?
	for tagged in ladders do
		local ladder = tagged :: BasePart
		local at = ladder.CFrame:PointToObjectSpace(root.Position)
		if math.abs(at.X) > 2.2 or math.abs(at.Z) > 2.5 or math.abs(at.Y) > ladder.Size.Y / 2 + 3 then
			continue
		end
		local side = if at.Z < 0 then -1 else 1
		local toward = (ladder.CFrame.LookVector * FLAT).Unit * side
		local move = hum.MoveDirection
		local x, y = stick(move)
		local size = math.max(math.sqrt(x * x + y * y), 0.01)
		local mine: On = {
			ladder = ladder,
			root = root,
			into = toward,
			side = side,
			at = at,
			speed = 0,
			latch = { x = x / size, y = y / size, way = 1 },
			jump = false,
			seen = os.clock(),
			looked = 0,
			heard = 0,
		}
		local above = at.Y > ladder.Size.Y / 2 - 1 and hum.FloorMaterial ~= Enum.Material.Air
		if above then
			-- he stands up there and walks out over the edge. Whoever runs means to jump
			if sprinting or math.abs(at.Z) > 1.9 or move:Dot(toward) < 0.6 then
				continue
			end
			mine.into, mine.side = -toward, -side;
			(mine.latch :: Climb.Latch).way = -1
			local floor = lipOf(char, mine)
			if not floor then
				continue
			end
			local edge = ladder.CFrame:PointToObjectSpace(Vector3.new(0, floor - Climb.UNDER, 0)).Y
			local to = ladder.CFrame * Vector3.new(0, edge, mine.side * Climb.HOLD)
			mine.over = { from = to, to = root.Position, time = 0, down = true }
		elseif move:Dot(toward) <= 0.3 then
			continue
		else
			mine.speed = math.clamp(root.AssemblyLinearVelocity.Y, -Climb.SPEED, Climb.SPEED)
		end
		return mine
	end
	return nil
end

local function carry(mine: On, hum: Humanoid, to: Vector3, velocity: Vector3)
	local root = mine.root
	root.CFrame = root.CFrame.Rotation + to
	root.AssemblyLinearVelocity = velocity
	hum:ChangeState(Enum.HumanoidStateType.Climbing)
end

-- over the edge, true while it lasts
local function across(mine: On, hum: Humanoid, over: Over, dt: number): boolean
	over.time += dt
	local share = math.min(1, over.time / Climb.OVER)
	local up, ahead = Climb.over(if over.down then 1 - share else share)
	local way = over.to - over.from
	local to = over.from + way * FLAT * ahead + UP * (way.Y * up)
	carry(mine, hum, to, (to - mine.root.Position) / math.max(dt, 1 / 240))
	if share < 1 then
		return true
	end
	mine.over = nil
	if over.down then
		mine.at = mine.ladder.CFrame:PointToObjectSpace(to)
		return true
	end
	local pace = if hum.MoveDirection.Magnitude > 0.1 then hum.WalkSpeed * 0.7 else 0
	mine.root.AssemblyLinearVelocity = mine.into * pace
	hum:ChangeState(Enum.HumanoidStateType.Running)
	letGo(0.25)
	return false
end

-- once a step of the simulation. True while a ladder carries the body
function Ladder.step(root: BasePart, hum: Humanoid, dt: number, sprinting: boolean?): boolean
	local char = hum.Parent :: Model
	local clock = os.clock()
	local mine = on
	if
		mine
		and (
			mine.root ~= root
			or not mine.ladder:IsDescendantOf(workspace)
			-- a roll or a finisher had him in between
			or clock - mine.seen > 0.25
			or hum.Sit
			or Knocked.of(char) ~= nil
			or (not mine.over and (root.AssemblyLinearVelocity * FLAT).Magnitude > THROWN)
		)
	then
		letGo(AGAIN)
		return false
	end
	if not mine then
		if hum.MoveDirection.Magnitude < 0.1 or clock < ready or hum.Sit or Knocked.of(char) then
			return false
		end
		mine = take(char, root, hum, sprinting == true)
		if not mine then
			return false
		end
		on = mine
		Traversal.face(mine.into)
		Sfx.play("grab", { volume = 0.7 })
	end
	local now = mine :: On
	now.seen = clock
	if now.over then
		return across(now, hum, now.over, dt)
	end

	-- a jump that was still held when he took hold is not a jump off it
	if not hum.Jump then
		now.jump = true
	elseif now.jump then
		hum.Jump = false
		letGo(AGAIN)
		root.AssemblyLinearVelocity = UP * OFF - now.into * AWAY
		hum:ChangeState(Enum.HumanoidStateType.Freefall)
		return false
	end

	local x, y = stick(hum.MoveDirection)
	local way
	way, now.latch = Climb.way(x, y, now.latch)
	local ladder = now.ladder
	local rung, first = rungs(ladder)
	local high = ladder.Size.Y / 2 - Climb.REACH
	local at, before = now.at, now.at.Y
	local height = before
	if way ~= 0 then
		now.rest = nil
		local goal = way * (if sprinting then Climb.FAST else Climb.SPEED)
		now.speed += (goal - now.speed) * (1 - math.exp(-SPEEDS * dt))
		height += now.speed * dt
	else
		local rest = now.rest or math.min(Climb.rest(before + now.speed * 0.05, first, rung), high)
		now.rest = rest
		height += (rest - before) * (1 - math.exp(-SETTLE * dt))
		now.speed = (height - before) / math.max(dt, 1 / 240)
	end

	if way > 0 and height > high - 6 then
		if not now.lip and clock - now.looked > 0.3 then
			now.looked, now.lip = clock, lipOf(char, now)
		end
		local lip = now.lip
		local world = ladder.CFrame * Vector3.new(0, height, now.side * Climb.HOLD)
		if lip and world.Y >= lip - Climb.UNDER then
			local spot = ladder.CFrame * Vector3.new(0, 0, now.side * Climb.HOLD) + now.into * Climb.AHEAD
			local to = Vector3.new(spot.X, lip + Probe.stand(root, hum), spot.Z)
			local over: Over = { from = root.Position, to = to, time = 0, down = false }
			now.over = over
			Sfx.play("mantle")
			return across(now, hum, over, dt)
		elseif not lip and height > high then
			height, now.speed = math.max(high, before), 0
		end
	elseif way < 0 then
		local feet = root.Position - UP * Probe.stand(root, hum)
		local floor = Probe.floor(char, feet)
		if height < -ladder.Size.Y / 2 or (floor and floor < feet.Y + 1 and feet.Y - floor < 0.2) then
			letGo(0.3)
			hum:ChangeState(Enum.HumanoidStateType.Running)
			return false
		end
	end

	local come = 1 - math.exp(-COME * dt)
	at = Vector3.new(at.X * (1 - come), height, at.Z + (now.side * Climb.HOLD - at.Z) * come)
	now.at = at
	carry(now, hum, ladder.CFrame * at, UP * now.speed)

	-- a hand on a rung, every second rung of the way
	local step = math.floor((height + Climb.REACH - first) / (rung * 2))
	if step ~= now.heard then
		if now.heard ~= 0 then
			Sfx.play("ladder")
		end
		now.heard = step
	end
	return true
end

return Ladder
