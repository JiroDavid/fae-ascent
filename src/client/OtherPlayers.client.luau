--!strict
-- other players stand, walk and run the way their race does, worked out here from where they are going
-- the server says who rolls, climbs, hops or glides (the Traverse remote) and the same clip is played here.
-- with combat on they also show their moves: the server says who began what (the Cast remote) and Casts draws it
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Features = require(Shared:WaitForChild("Features"))
local Net = require(Shared.Net)
local Clip = require(Shared.Rules.Clip)
local MoveWire = require(Shared.Rules.MoveWire)
local Stance = require(Shared.Rules.Stance)
local Traverse = require(Shared.Rules.Traverse)
local AirPoses = require(script.Parent:WaitForChild("AirPoses"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local Finishers = require(script.Parent:WaitForChild("Finishers"))
local Locomotion = require(script.Parent:WaitForChild("Locomotion"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local Warp = require(script.Parent:WaitForChild("Warp"))

local FAR = 140
-- how long the moves without a clip of their own last
local DASH = 0.22
local CLIPS = { dash = "dash", flip = "double_jump", glide = "glide" }
-- one move of somebody else: what, how far into it, the lip or marker, and the number that came with it
type Move = { id: string, clip: string?, time: number, at: Vector3?, value: number, length: number? }
type Body = {
	char: Model,
	mover: Locomotion.Mover,
	rig: Rig.Rig?,
	retry: number,
	-- only used with combat on: the running move, what the joints were last set to, when the last fight was
	cast: any,
	worn: any,
	fought: number,
	planted: number,
	move: Move?,
	-- blends whatever comes from what the body looked like when it changed
	from: ClipPlayer.Turns?,
	age: number,
	-- seconds in the air
	air: number,
	finishing: boolean,
}
-- players, and in the lab the performer that shows moves off
local bodies: { [Instance]: Body } = {}
local me = Players.LocalPlayer
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Casts: any = nil
if Features.Combat then
	Casts = require(script.Parent:WaitForChild("Casts"))
end

Players.PlayerRemoving:Connect(function(player)
	bodies[player] = nil
end)

local BLEND = 0.08
local function change(body: Body)
	local rig = body.rig
	if not rig then
		return
	end
	local from: ClipPlayer.Turns = {}
	for _, name in Clip.JOINTS do
		from[name] = rig.joints[name].instance.Transform
	end
	body.from, body.age = from, 0
end

local function lengthOf(id: string, value: number, weapon: string?): number?
	if MoveWire.MOVES[id].hold then
		return nil
	elseif id == "dash" then
		return DASH
	elseif id == "flip" then
		return AirPoses.FLIP
	elseif id == "hop" then
		return value
	end
	return MoveSampler.get(id, weapon).length
end

-- the pose of the move somebody else makes, nothing when it is over
local function moving(body: Body, rig: Rig.Rig, root: BasePart, weapon: string?, dt: number): ClipPlayer.Turns?
	local move = body.move :: Move
	move.time += dt * ((workspace:GetAttribute("LabSpeed") :: number?) or 1)
	local length = move.length
	if length and move.time >= length then
		body.move = nil
		change(body)
		-- a hop lands on its feet, and who stays there after a roll or on a ledge gets up again
		local name = if move.id == "hop"
			then "hop_land"
			elseif move.id == "roll_f" or move.id == "roll_b" or move.id == "mantle" then "crouch_up"
			else nil
		local slow = (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude < 6
		if not name or (name == "crouch_up" and not slow) then
			return nil
		end
		move = { id = name, time = 0, value = 0, length = MoveSampler.get(name, weapon).length } :: Move
		body.move = move
	end
	local id, t = move.id, move.time
	local drawn = if id == "wall" then (if move.value > 0 then "wall_run_r" else "wall_run_l") else CLIPS[id]
	-- the clip of a dash goes ahead, to the side and back it leans on the springs
	if drawn and MoveSampler.get(drawn, weapon).clip and (id ~= "dash" or math.abs(move.value) < 0.1) then
		return MoveSampler.turns(rig, drawn, t, weapon)
	elseif id == "wall" or id == "glide" or id == "dash" or id == "flip" then
		local look = {
			side = if id == "wall" then move.value else 0,
			way = CFrame.Angles(0, move.value, 0).LookVector,
			phase = t * 17,
		}
		local target = AirPoses.target(if id == "flip" then "rise" else id, look)
		return AirPoses.turns(target, 0, if id == "flip" then t / AirPoses.FLIP else 0)
	end
	local lip = if move.at then CFrame.lookAlong(move.at, root.CFrame.LookVector) else nil
	if id == "hang" then
		local reach = MoveSampler.get("hang_in", weapon).length
		return if t < reach
			then Warp.pose(rig, "hang_in", t, root.CFrame, lip, weapon)
			else Warp.pose(rig, "hang_idle", t - reach, root.CFrame, lip, weapon)
	elseif id == "hop" then
		return MoveSampler.turns(
			rig,
			move.clip or id,
			t / move.value * MoveSampler.get(move.clip or id, weapon).length,
			weapon
		)
	end
	return Warp.pose(rig, move.clip or id, t, root.CFrame, lip, weapon)
end

local function draw(player: Instance, char: Model, root: BasePart, hum: Humanoid, dt: number)
	local body = bodies[player]
	if not body or body.char ~= char then
		if body and body.cast then
			Casts.stop(body.cast)
		end
		body = {
			char = char,
			mover = Locomotion.new(),
			retry = 0,
			worn = ClipPlayer and ClipPlayer.worn(),
			fought = -math.huge,
			planted = 1,
			age = 0,
			air = 0,
			finishing = false,
		}
		bodies[player] = body
		char.DescendantAdded:Connect(function(d)
			if d:IsA("Attachment") or d:IsA("AnimationConstraint") or d:IsA("Motor6D") then
				body.rig = nil
			end
		end)
	end
	if not body.rig then
		body.retry -= dt
		if body.retry <= 0 then
			body.rig, body.retry = Rig.new(char), 0.5
		end
	end
	local rig = body.rig
	if not rig then
		return
	end
	local weapon = player:GetAttribute("WeaponType") :: string?
	local race = player:GetAttribute("Race") :: string?
	local velocity = root.AssemblyLinearVelocity
	local flat = velocity * Vector3.new(1, 0, 1)
	local speed = flat.Magnitude
	local state = hum:GetState()
	local goal, weight = body.mover:update(rig, {
		style = Stance.style(weapon, race),
		guard = Stance.guard(weapon, race),
		way = if speed > 1.5 then root.CFrame:VectorToObjectSpace(flat.Unit) else Vector3.zero,
		speed = speed,
		sprint = speed > 27,
		grounded = math.abs(velocity.Y) < 14
			and state ~= Enum.HumanoidStateType.Freefall
			and state ~= Enum.HumanoidStateType.Jumping
			and state ~= Enum.HumanoidStateType.Climbing
			and speed < 60,
		calm = os.clock() - body.fought > 3.5,
	}, dt)
	local finisher = Finishers.pose(char, rig, true)
	if (finisher ~= nil) ~= body.finishing then
		body.finishing = finisher ~= nil
		change(body)
		if body.cast then
			Casts.stop(body.cast)
			body.cast = nil
		end
	end
	if finisher then
		body.move = nil
		for name, cf in finisher do
			rig.joints[name].instance.Transform = cf
		end
		return
	end
	if body.move then
		local out = moving(body, rig, root, weapon, dt)
		if out then
			for name, cf in out do
				rig.joints[name].instance.Transform = cf
			end
			return
		end
	end
	if body.cast then
		body.planted = math.clamp(body.planted + (if speed > 1.5 then -dt else dt) * 7, 0, 1)
		if Casts.step(body.cast, rig, body.worn, if weight > 0 then goal else nil, body.planted, dt) then
			return
		end
		body.cast = nil
	end
	-- up and down through the air
	local flying = state == Enum.HumanoidStateType.Freefall or state == Enum.HumanoidStateType.Jumping
	local before = body.air
	body.air = if flying or math.abs(velocity.Y) > 20 then body.air + dt else 0
	if (before > 0.1) ~= (body.air > 0.1) then
		change(body)
	end
	if body.air > 0.1 and state ~= Enum.HumanoidStateType.Climbing then
		local way = if velocity.Y > 0 then "rise" else "fall"
		local out = if MoveSampler.get(way, weapon).clip
			then MoveSampler.turns(rig, way, body.air, weapon)
			else AirPoses.turns(AirPoses.target(way, { side = 0, way = Vector3.zero, phase = 0 }), 0, 0)
		for name, cf in out do
			rig.joints[name].instance.Transform = cf
		end
		return
	end
	if weight <= 0 then
		return
	end
	for name, cf in Rig.solve(rig, goal) do
		local joint = rig.joints[name].instance
		joint.Transform = if weight >= 1 then cf else joint.Transform:Lerp(cf, weight)
		if body.worn then
			body.worn.turns[name] = cf
		end
	end
	if body.worn then
		body.worn.at = os.clock()
	end
end

local function pose(player: Instance, char: Model, root: BasePart, hum: Humanoid, dt: number)
	draw(player, char, root, hum, dt)
	local body = bodies[player]
	local from, rig = body.from, body.rig
	if not from or not rig then
		return
	end
	body.age += dt
	local x = math.clamp(body.age / BLEND, 0, 1)
	if x >= 1 then
		body.from = nil
		return
	end
	x = x * x * (3 - 2 * x)
	for name, before in from do
		local joint = rig.joints[name].instance
		joint.Transform = before:Lerp(joint.Transform, x)
	end
end

Net.event("Traverse").OnClientEvent
	:Connect(function(char: Model?, id: string, at: Vector3?, value: number?, since: number)
		local owner = char and Players:GetPlayerFromCharacter(char)
		local body = owner and bodies[owner]
		if not owner or owner == me or not body or body.char ~= char or not MoveWire.MOVES[id] then
			return
		end
		change(body)
		Sfx.move(id, (char :: Model):GetPivot().Position)
		if id == "stop" then
			body.move = nil
			return
		end
		-- the rest of a swing is not picked up again after the roll that cut it short
		if body.cast then
			Casts.stop(body.cast)
			body.cast = nil
		end
		local number = value or 0
		local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
		body.move = {
			id = id,
			clip = if id == "roll_f" and number ~= 0
				then (if number < 0 then "roll_l" else "roll_r")
				elseif id == "hop" and at and root then Traverse.hop(at.X, at.Z, (at - root.Position).Magnitude)
				else nil,
			-- it began a moment ago; skipping more than this would lose the start of it
			time = math.clamp(workspace:GetServerTimeNow() - since, 0, 0.08),
			at = at,
			value = number,
			length = lengthOf(id, number, owner:GetAttribute("WeaponType") :: string?),
		}
	end)

if Casts then
	local Combat = require(Shared.Rules.Combat)
	Net.event("Cast").OnClientEvent:Connect(function(char: Model?, id: string, pace: number, since: number)
		if not char or not char.Parent then
			return
		end
		local owner: Instance = Players:GetPlayerFromCharacter(char) or char
		local body = bodies[owner]
		-- too far away to be posed at all
		if owner == me or not body or body.char ~= char or not Combat.move(id) then
			return
		end
		if body.cast then
			Casts.stop(body.cast)
		end
		if body.move then
			change(body)
			body.move = nil
		end
		body.fought = os.clock()
		body.cast =
			Casts.start(char, id, owner:GetAttribute("WeaponType") :: string?, owner:GetAttribute("Race") :: string?, {
				pace = pace,
				-- the move began a moment ago on the server; more than this would skip the wind up
				late = math.clamp(workspace:GetServerTimeNow() - since, 0, 0.12) * pace,
				worn = body.worn,
			})
	end)
end

RunService.PreSimulation:Connect(function(dt: number)
	local eye = workspace.CurrentCamera.CFrame.Position
	for _, player in Players:GetPlayers() do
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		if
			player ~= me
			and char
			and hum
			and hum.Health > 0
			and root
			and root:IsA("BasePart")
			and (root.Position - eye).Magnitude < FAR
		then
			pose(player, char, root, hum, dt)
		end
	end
	local performer = Casts and workspace:FindFirstChild("Performer")
	if performer and performer:IsA("Model") then
		local root = performer:FindFirstChild("HumanoidRootPart")
		local hum = performer:FindFirstChildOfClass("Humanoid")
		if root and root:IsA("BasePart") and hum then
			pose(performer, performer, root, hum, dt)
		end
	end
end)
