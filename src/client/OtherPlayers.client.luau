--!strict
-- other players stand, walk and run the way their race does, worked out here from where they are going
-- the server says who rolls, climbs, hops or glides (the Traverse remote) and the same clip is played here.
-- with combat on they also show their moves: the server says who began what (the Cast remote) and Casts draws it
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Features = require(Shared:WaitForChild("Features"))
local Net = require(Shared.Net)
local Act = require(Shared.Rules.Act)
local Aim = require(Shared.Rules.Aim)
local AirLook = require(Shared.Rules.AirLook)
local Clip = require(Shared.Rules.Clip)
local Knock = require(Shared.Rules.Knock)
local Lunge = require(Shared.Rules.Lunge)
local MoveWire = require(Shared.Rules.MoveWire)
local Remote = require(Shared.Rules.Remote)
local Stance = require(Shared.Rules.Stance)
local Traverse = require(Shared.Rules.Traverse)
local ActBody = require(script.Parent:WaitForChild("ActBody"))
local AirPoses = require(script.Parent:WaitForChild("AirPoses"))
local Body6 = require(script.Parent:WaitForChild("Body6"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local Finishers = require(script.Parent:WaitForChild("Finishers"))
local Locomotion = require(script.Parent:WaitForChild("Locomotion"))
local Low = require(script.Parent:WaitForChild("Low"))
local Knocked = require(script.Parent:WaitForChild("Knocked"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))
local Rig = require(script.Parent:WaitForChild("Rig"))
local Warp = require(script.Parent:WaitForChild("Warp"))

local FAR = 140
-- how long the moves without a clip of their own last
local DASH, DASH_SPEED = 0.22, 105
local CLIPS = { dash = "dash", flip = "double_jump", glide = "glide" }
-- one move of somebody else: what, how far into it, the lip or marker, and the number that came with it
type Move = {
	id: string,
	clip: string?,
	time: number,
	at: Vector3?,
	value: number,
	length: number?,
	follow: Remote.Follow?,
	-- seconds the body has not done what the pose says
	wrong: number,
}
-- something he said that his body has not done yet
type Said = { id: string, at: Vector3?, value: number, waited: number, before: Remote.Speed, kick: Remote.Speed? }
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
	said: { Said },
	-- how far his body comes after his word, and how far beside its root it is drawn
	lag: number,
	aside: { number },
	place: Vector3,
	-- the way of an attack he is drawn on
	lunge: Remote.Lunge?,
	-- what the root joint was set to with aside in it, and what of it was aside
	wrote: CFrame?,
	shift: Vector3,
	-- blends whatever comes from what the body looked like when it changed
	from: ClipPlayer.Turns?,
	age: number,
	-- seconds in the air, how fast he goes up or down there, the leg he jumped off, and the landing he is in
	air: number,
	drop: number,
	-- seconds the server says he is low and he has not been drawn that way
	unheard: number,
	right: boolean,
	land: { name: string, look: string, since: number }?,
	finishing: boolean,
	lying: boolean?,
	knocked: boolean?,
	-- what he does outside a fight, when he last said so, and how that looks on him
	act: ActBody.Playing?,
	heard: number,
	looks: ActBody.Body,
}
-- players, and in the lab the performer that shows moves off
local bodies: { [Instance]: Body } = {}
local me = Players.LocalPlayer
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local StepFx = require(script.Parent:WaitForChild("StepFx"))
local Beaten = require(script.Parent:WaitForChild("Beaten"))
local Casts: any = nil
if Features.Combat then
	Casts = require(script.Parent:WaitForChild("Casts"))
end

Players.PlayerRemoving:Connect(function(player)
	bodies[player] = nil
end)

local BLEND = 0.08
local function near(a: CFrame, b: CFrame): boolean
	return (a.Position - b.Position).Magnitude < 1e-3
end
local function change(body: Body)
	local rig = body.rig
	if not rig then
		return
	end
	local from: ClipPlayer.Turns = {}
	for _, name in Clip.JOINTS do
		from[name] = rig.joints[name].instance.Transform
	end
	-- aside goes on top of the blend, it must not be in it as well
	if body.wrote and near(from.Root, body.wrote) then
		from.Root -= body.shift
	end
	body.from, body.age = from, 0
end

-- seconds without a word after which something that goes on is taken for over
local SILENT = 10
-- who runs does not dig any more, even when the word about it was lost
local RUNS = 9
local function endAct(body: Body)
	if body.act then
		change(body)
		body.act = nil
	end
end

-- the act he is in, one step further
local function acting(body: Body, velocity: Vector3, weapon: string?, dt: number)
	local it = body.act
	if it then
		local spec = Act.SPECS[it.name]
		it.time += dt * (((workspace:GetAttribute("LabSpeed") :: number?) or 1) * ActBody.rate(it.name, velocity))
		local loop = Act.loops(it.name)
		local far = (velocity * Vector3.new(1, 0, 1)).Magnitude > RUNS and spec.part == "body" and not spec.carried
		local over = if loop then os.clock() - body.heard > SILENT else it.time >= ActBody.clip(it.name).length
		if over or (far and not spec.still) then
			endAct(body)
		end
	end
	ActBody.hands(body.looks, body.act, weapon)
end

-- carries the drawn body to where his attack ends
local function carry(body: Body, root: BasePart, to: Vector3, over: number, soft: boolean?)
	local at = root.Position
	body.lunge = Remote.lunge(at.X + body.aside[1], at.Z + body.aside[3], to.X, to.Z, over, soft)
end

local solid = RaycastParams.new()
solid.FilterType, solid.RespectCanCollide = Enum.RaycastFilterType.Exclude, true
local function blocked(body: Body, root: BasePart, to: Vector3): boolean
	-- how near somebody stands is already in the length of the step
	solid.FilterDescendantsInstances =
		{ body.char, workspace:FindFirstChild("Dummies") :: any, workspace:FindFirstChild("Mobs") :: any }
	local from = root.Position + Vector3.new(body.aside[1], 0, body.aside[3])
	local way = (to - from) * Vector3.new(1, 0, 1)
	return way.Magnitude < 0.05 or workspace:Raycast(from, way + way.Unit, solid) ~= nil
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

local function airborne(body: Body): boolean
	local hum = body.char:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.FloorMaterial == Enum.Material.Air
end

local function wayOf(name: string, weapon: string?): Remote.Way
	local move = MoveSampler.get(name, weapon)
	return { length = move.length, travel = move.travel, feet = move.feet }
end

-- the speed a move sets off with, to see it in the body. Nothing for a move that begins slowly
local function kickOf(id: string, value: number, at: Vector3?, from: Vector3, weapon: string?): Remote.Speed?
	if id == "dash" then
		return { flat = DASH_SPEED, up = 0 }
	elseif id == "flip" then
		return { flat = 0, up = 50 }
	elseif id == "hop" and at then
		local way = at - from
		return {
			flat = (way * Vector3.new(1, 0, 1)).Magnitude / value,
			up = way.Y / value + workspace.Gravity * value / 2,
		}
	elseif id == "roll_f" or id == "roll_b" or id == "wall_up" then
		local gone = MoveSampler.travel(MoveSampler.get(id, weapon), 0.05)
		return { flat = Vector3.new(gone.X, 0, gone.Z).Magnitude / 0.05, up = gone.Y / 0.05 }
	end
	return nil
end

-- his body has begun what he said
local function begin(body: Body, said: Said, root: BasePart, weapon: string?)
	change(body)
	local id, at, number = said.id, said.at, said.value
	if id == "stop" then
		body.move = nil
		return
	end
	body.lunge = nil
	endAct(body)
	-- up at once with a roll
	Knocked.stop(body.char)
	body.knocked = false
	-- the rest of a swing is not picked up again after the roll that cut it short
	if body.cast then
		Casts.stop(body.cast)
		body.cast = nil
	end
	local clip = if id == "roll_f" and number ~= 0
		then (if number < 0 then "roll_l" else "roll_r")
		elseif id == "hop" and at then Traverse.hop(at.X, at.Z, (at - root.Position).Magnitude)
		else nil
	local place = body.place
	-- a dash, a flight and what is held have no way of their own to be compared with
	local follows = not MoveWire.MOVES[id].hold and id ~= "dash" and id ~= "flip" and id ~= "hop"
	body.move = {
		id = id,
		clip = clip,
		time = 0,
		at = at,
		value = number,
		length = lengthOf(id, number, weapon),
		follow = if follows
			then Remote.follow(wayOf(clip or id, weapon), place.X, place.Y, place.Z, body.aside)
			else nil,
		wrong = 0,
	} :: Move
end

local function listen(body: Body, root: BasePart, weapon: string?, seen: Remote.Speed, dt: number)
	local said = body.said[1]
	for _, one in body.said do
		one.waited += dt
	end
	if said and Remote.ready(said.waited, body.lag, said.before, seen, said.kick) then
		if said.kick and said.waited < body.lag + 0.1 then
			body.lag = Remote.learn(body.lag, said.waited)
		end
		table.remove(body.said, 1)
		begin(body, said, root, weapon)
	end
end

-- the pose of the move somebody else makes, nothing when it is over
local function moving(body: Body, rig: Rig.Rig, root: BasePart, weapon: string?, dt: number): ClipPlayer.Turns?
	local move = body.move :: Move
	local at = root.Position
	local velocity = root.AssemblyLinearVelocity
	local slow = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local follow = move.follow
	if follow then
		local _, turned = MoveSampler.travel(MoveSampler.get(move.clip or move.id, weapon), move.time)
		local _, yaw = root.CFrame:ToEulerAnglesYXZ()
		local paced = move.id == "roll_f" or move.id == "roll_b" or move.id == "wall_up"
		Remote.step(follow, dt * slow, at.X, at.Y, at.Z, yaw - turned, paced)
		move.time = follow.time
	else
		move.time += dt * slow
		Remote.home(body.aside, dt)
	end
	local flat = (velocity * Vector3.new(1, 0, 1)).Magnitude
	local wrong = Remote.wrong(move.id, {
		flat = flat,
		up = velocity.Y,
		air = airborne(body),
		away = if move.at then (move.at - at).Magnitude else nil,
	})
	move.wrong = if wrong then move.wrong + dt else 0
	if move.wrong > Remote.patience(move.id) then
		body.move = nil
		change(body)
		return nil
	end
	local length = move.length
	if length and move.time >= length then
		body.move = nil
		change(body)
		-- a hop lands on its feet, and who stays there after a roll or on a ledge gets up again
		local name = if move.id == "hop"
			then "hop_land"
			elseif move.id == "roll_f" or move.id == "roll_b" or move.id == "mantle" then "crouch_up"
			else nil
		if not name or flat >= 6 then
			return nil
		end
		move = {
			id = name,
			time = 0,
			value = 0,
			length = MoveSampler.get(name, weapon).length,
			follow = Remote.follow(wayOf(name, weapon), at.X, at.Y, at.Z, body.aside),
			wrong = 0,
		} :: Move
		body.move = move
	end
	local id, t = move.id, move.time
	if id == "crouch" or id == "crawl" then
		return if Low.show(rig, body.char, root, id, dt) then {} else nil
	end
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
		if id == "dash" then
			Body6.play(rig, AirLook.dash(move.value), t)
		end
		local target = AirPoses.target(if id == "flip" then "rise" else id, look)
		return AirPoses.turns(target, 0, if id == "flip" then t / AirPoses.FLIP else 0)
	end
	local lip = if move.at then CFrame.lookAlong(move.at, root.CFrame.LookVector) else nil
	-- the hands hold the edge from where the body is drawn
	local drawnAt = root.CFrame + Vector3.new(body.aside[1], body.aside[2], body.aside[3])
	if id == "hang" then
		local reach = MoveSampler.get("hang_in", weapon).length
		return if t < reach
			then Warp.pose(rig, "hang_in", t, drawnAt, lip, weapon)
			else Warp.pose(rig, "hang_idle", t - reach, drawnAt, lip, weapon)
	elseif id == "hop" then
		return MoveSampler.turns(
			rig,
			move.clip or id,
			t / move.value * MoveSampler.get(move.clip or id, weapon).length,
			weapon
		)
	end
	return Warp.pose(rig, move.clip or id, t, drawnAt, lip, weapon)
end

-- the arm that lifts a cup, over whatever the legs do
local function lift(body: Body, rig: Rig.Rig, weapon: string?, dt: number)
	for name, cf in ActBody.over(body.looks, rig, body.act, nil, weapon, dt) or {} do
		rig.joints[name].instance.Transform = cf
	end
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
			drop = 0,
			unheard = 0,
			right = false,
			finishing = false,
			heard = 0,
			looks = ActBody.new(char),
			said = {},
			lag = Remote.LAG,
			aside = { 0, 0, 0 },
			place = root.Position,
			shift = Vector3.zero,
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
		style = Stance.style(weapon),
		guard = Stance.guard(weapon),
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
	listen(body, root, weapon, { flat = speed, up = velocity.Y }, dt)
	-- who comes by while he lies there has not heard him say so
	local low = char:GetAttribute("Low")
	body.unheard = if low
			and not (body.move or body.cast or #body.said > 0)
			and speed < 24
		then body.unheard + dt
		else 0
	if low and body.unheard > 0.6 then
		body.unheard = 0
		table.insert(body.said, { id = low, value = 0, waited = 1, before = { flat = speed, up = 0 } })
	end
	body.place = root.Position
	acting(body, velocity, weapon, dt)
	local finisher = Finishers.pose(char, rig, true)
	if (finisher ~= nil) ~= body.finishing then
		body.finishing = finisher ~= nil
		change(body)
		body.lunge = nil
		if body.cast then
			Casts.stop(body.cast)
			body.cast = nil
		end
	end
	if finisher then
		body.move, body.act = nil, nil
		table.clear(body.said)
		Remote.home(body.aside, dt)
		for name, cf in finisher do
			rig.joints[name].instance.Transform = cf
		end
		return
	end
	local thrown, since = Knocked.of(char)
	if thrown and since >= Knock.STANDS and speed > 4 then
		Knocked.stop(char)
	end
	local fall = Knocked.pose(char, weapon)
	if (fall ~= nil) ~= (body.knocked == true) then
		body.knocked = fall ~= nil
		change(body)
		body.lunge, body.move, body.act = nil, nil, nil
		if body.cast then
			Casts.stop(body.cast)
			body.cast = nil
		end
	end
	if fall then
		Remote.home(body.aside, dt)
		for name, cf in fall do
			rig.joints[name].instance.Transform = cf
		end
		body.air = 0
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
	local lunge, at = body.lunge, root.Position
	if lunge then
		local slow = (workspace:GetAttribute("LabSpeed") :: number?) or 1
		if not Remote.lunged(lunge, body.aside, dt * slow, at.X, at.Z, speed) then
			body.lunge = nil
		end
	elseif speed > 2 or not Remote.still(body.aside) then
		-- who stands is not pushed the last bit over the ground
		Remote.home(body.aside, dt)
	end
	if body.cast then
		-- the faster he is carried, the sooner his legs have to run along
		body.planted = Remote.planted(body.planted, speed, dt)
		body.cast.stands = Remote.stands(body.cast.stands, speed, body.cast.age, dt)
		if Casts.step(body.cast, rig, body.worn, if weight > 0 then goal else nil, body.planted, dt) then
			return
		end
		body.cast = nil
	end
	local it = body.act
	if it and Act.SPECS[it.name].part == "body" then
		for name, cf in ActBody.over(body.looks, rig, it, ActBody.sample(it, weapon), weapon, dt) :: ClipPlayer.Turns do
			rig.joints[name].instance.Transform = cf
		end
		body.air = 0
		return
	end
	-- up and down through the air
	local flying = state == Enum.HumanoidStateType.Freefall or state == Enum.HumanoidStateType.Jumping
	local before = body.air
	body.air = if flying or math.abs(velocity.Y) > 20 then body.air + dt else 0
	if (before > 0.1) ~= (body.air > 0.1) then
		change(body)
		body.right = not body.right
		-- the top of a jump may look like the ground, but he does not come down on it
		if before > 0.1 and body.drop < -25 and Body6.is(rig) then
			local name = if body.drop < -70 then "land_heavy" elseif speed > 4 then "land_run" else "land"
			body.land =
				{ name = name, look = if name == "land" then AirLook.land(body.drop) else name, since = os.clock() }
		end
	end
	if body.air > 0 then
		body.drop = velocity.Y
	end
	local land = body.land
	if land then
		local move, time = MoveSampler.get(land.name, weapon), os.clock() - land.since
		local on = land.name == "land_run" or speed < 4 or (land.name == "land_heavy" and time < (move.open or 0))
		if body.air > 0 or not on or time >= Body6.length("move_" .. land.look) then
			body.land = nil
		else
			local out = MoveSampler.turns(rig, land.name, time, weapon)
			Body6.play(rig, land.look, time)
			for name, cf in out do
				rig.joints[name].instance.Transform = cf
			end
			return
		end
	end
	if body.air > 0.1 and state ~= Enum.HumanoidStateType.Climbing then
		local way = if velocity.Y > 0 then "rise" else "fall"
		local out = if MoveSampler.get(way, weapon).clip
			then MoveSampler.turns(rig, way, body.air, weapon)
			else AirPoses.turns(AirPoses.target(way, { side = 0, way = Vector3.zero, phase = 0 }), 0, 0)
		if way == "fall" then
			Body6.play(rig, AirLook.fall(velocity.Y), body.air)
		elseif body.air < 0.3 then
			Body6.play(rig, if body.right then "jump_r" else "jump_l", body.air)
		end
		for name, cf in out do
			rig.joints[name].instance.Transform = cf
		end
		return
	end
	if weight <= 0 then
		lift(body, rig, weapon, dt)
		return
	end
	Body6.ground(rig)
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
	lift(body, rig, weapon, dt)
end

local function blend(body: Body, rig: Rig.Rig, dt: number)
	local from = body.from
	if not from then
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

local function pose(player: Instance, char: Model, root: BasePart, hum: Humanoid, dt: number)
	local known = bodies[player]
	local joints = known and known.char == char and known.rig
	if joints and known.wrote then
		-- some poses are blended with what stands in the joints
		local joint = joints.joints.Root.instance
		if near(joint.Transform, known.wrote) then
			joint.Transform -= known.shift
		end
		known.wrote = nil
	end
	draw(player, char, root, hum, dt)
	local body = bodies[player]
	if body.rig then
		blend(body, body.rig, dt)
		local aside = body.aside
		local shift = root.CFrame:VectorToObjectSpace(Vector3.new(aside[1], aside[2], aside[3]))
		if shift.Magnitude > 1e-3 then
			local joint = body.rig.joints.Root.instance
			joint.Transform += shift
			body.wrote, body.shift = joint.Transform, shift
		end
	end
end

-- he is beaten: whatever he did ends in this
local function lie(player: Player, body: Body, rig: Rig.Rig, root: BasePart, dt: number)
	if not body.lying then
		body.lying = true
		change(body)
		if body.cast then
			Casts.stop(body.cast)
		end
		body.cast, body.move, body.lunge, body.act = nil, nil, nil, nil
		ActBody.hands(body.looks, nil, nil)
		table.move({ 0, 0, 0 }, 1, 3, 1, body.aside)
		table.clear(body.said)
	end
	for name, cf in Beaten.pose(body.char, root, player:GetAttribute("WeaponType") :: string?) do
		rig.joints[name].instance.Transform = cf
	end
	blend(body, rig, dt)
end

Net.event("Traverse").OnClientEvent:Connect(function(char: Model?, id: string, at: Vector3?, value: number?)
	local owner = char and Players:GetPlayerFromCharacter(char)
	local body = owner and bodies[owner]
	if not owner or owner == me or not body or body.char ~= char or not MoveWire.MOVES[id] then
		return
	end
	local root = body.char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local act = MoveWire.MOVES[id].act
	if act then
		body.heard = os.clock()
		if act == "" then
			endAct(body)
		elseif not (body.act and body.act.name == act and Act.loops(act)) then
			change(body)
			body.act = { name = act, time = 0, rate = 1 }
		end
		return
	end
	Sfx.move(id, root.Position)
	StepFx.move(id, root, value)
	local velocity, number = root.AssemblyLinearVelocity, value or 0
	table.insert(body.said, {
		id = id,
		at = at,
		value = number,
		waited = 0,
		before = { flat = (velocity * Vector3.new(1, 0, 1)).Magnitude, up = velocity.Y },
		kick = kickOf(id, number, at, root.Position, owner:GetAttribute("WeaponType") :: string?),
	})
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
		body.lunge = nil
		endAct(body)
		local root = char:FindFirstChild("HumanoidRootPart") :: BasePart?
		body.cast =
			Casts.start(char, id, owner:GetAttribute("WeaponType") :: string?, owner:GetAttribute("Race") :: string?, {
				pace = pace,
				-- the move began a moment ago on the server; more than this would skip the wind up
				late = math.clamp(workspace:GetServerTimeNow() - since, 0, 0.12) * pace,
				worn = body.worn,
				aside = body.aside,
				-- the performer of the lab stands still
				onDash = if owner:IsA("Player") and root
					then function(to: Vector3, over: number, step: boolean?)
						-- in the air a push is not a step, and a wall ends it
						if not step or not (airborne(body) or blocked(body, root, to)) then
							carry(body, root, to, over, step)
						end
					end
					else nil,
			})
		if body.cast and root and (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude > 6 then
			body.cast.stands, body.planted = 0, 0
		end
	end)
	Net.event("Lunge").OnClientEvent
		:Connect(function(char: Model?, id: string, index: number, to: Vector3, start: number)
			local owner = char and Players:GetPlayerFromCharacter(char)
			local body = owner and bodies[owner]
			-- who came in the middle has no move to go with it: he sees the root go there by itself
			if not body or owner == me or body.char ~= char or not body.cast or body.cast.id ~= id then
				return
			end
			if workspace:GetServerTimeNow() - start < Lunge.OLD then
				Casts.way(body.cast, index, to)
			end
		end)
	-- a shadow strike: the server names the enemy, the way ends an arm in front of him
	task.spawn(function()
		Net.event("AimSeen").OnClientEvent:Connect(function(char: Model?, kind: string, model: Model?)
			local owner = char and Players:GetPlayerFromCharacter(char)
			local body = owner and bodies[owner]
			local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
			local victim = model and model:FindFirstChild("HumanoidRootPart") :: BasePart?
			if kind ~= "strike" or owner == me or not body or body.char ~= char or not root or not victim then
				return
			end
			local way = (victim.Position - root.Position) * Vector3.new(1, 0, 1)
			if way.Magnitude > 0.1 then
				local to = root.Position + way.Unit * Aim.path(way.Magnitude)
				carry(body, root, to, Aim.WAYS.strike.delay / Casts.speed(), true)
			end
		end)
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
		elseif
			char
			and (not bodies[player] or bodies[player].char ~= char)
			and hum
			and hum.Health <= 0
			and root
			and root:IsA("BasePart")
			and char:GetAttribute("Body6")
			and (root.Position - eye).Magnitude < FAR
		then
			-- he was beaten before anybody here had seen him
			Beaten.pose(char, root, player:GetAttribute("WeaponType") :: string?)
		elseif bodies[player] then
			-- dead, gone or too far to be drawn: nothing of it is picked up again later
			local body = bodies[player]
			local rig = body.rig
			local lying = char == body.char and hum ~= nil and hum.Health <= 0
			if lying and rig and root and root:IsA("BasePart") and (root.Position - eye).Magnitude < FAR then
				lie(player, body, rig, root, dt)
				continue
			end
			if body.cast then
				Casts.stop(body.cast)
			end
			body.cast, body.move, body.from, body.lunge = nil, nil, nil, nil
			if body.act then
				body.act = nil
				ActBody.hands(body.looks, nil, nil)
			end
			table.move({ 0, 0, 0 }, 1, 3, 1, body.aside)
			table.clear(body.said)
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
