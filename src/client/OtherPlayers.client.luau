--!strict
-- other players stand, walk and run the way their race does, worked out here from where they are going
-- with combat on they also show their moves: the server says who began what (the Cast remote) and Casts draws it
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Features = require(Shared:WaitForChild("Features"))
local Gaits = require(Shared.Data.Gaits)
local Swings = require(Shared.Data.Swings)
local Locomotion = require(script.Parent:WaitForChild("Locomotion"))
local Rig = require(script.Parent:WaitForChild("Rig"))

local FAR = 140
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
}
-- players, and in the lab the performer that shows moves off
local bodies: { [Instance]: Body } = {}
local me = Players.LocalPlayer
local Casts: any = nil
local ClipPlayer: any = nil
if Features.Combat then
	Casts = require(script.Parent:WaitForChild("Casts"))
	ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
end

Players.PlayerRemoving:Connect(function(player)
	bodies[player] = nil
end)

local function pose(player: Instance, char: Model, root: BasePart, hum: Humanoid, dt: number)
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
	local velocity = root.AssemblyLinearVelocity
	local flat = velocity * Vector3.new(1, 0, 1)
	local speed = flat.Magnitude
	local state = hum:GetState()
	local goal, weight = body.mover:update(rig, {
		style = Gaits.of(weapon, player:GetAttribute("Race") :: string?),
		guard = Swings.guards[weapon or "blade"] or Swings.guards.blade,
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
	if body.cast then
		body.planted = math.clamp(body.planted + (if speed > 1.5 then -dt else dt) * 7, 0, 1)
		if Casts.step(body.cast, rig, body.worn, if weight > 0 then goal else nil, body.planted, dt) then
			return
		end
		body.cast = nil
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

if Casts then
	local Net = require(Shared.Net)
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
