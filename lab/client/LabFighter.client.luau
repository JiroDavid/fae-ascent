--!strict
-- lab only: plays against the nearest enemy, through the same keys as a player, so a whole fight can be filmed and seen
-- again after a change. Attributes on Workspace:
--   LabFight   true plays, false gives everything back
--   LabTurn    true only turns the camera to the enemy, as the mouse would
-- It rolls out of lunges, takes the first two blows of a string on its feet or steps back and rolls through the late
-- one, runs into a raised blade once and breaks it with a skill the next time, and hits back in every opening
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Mobs = require(Shared.Data.Mobs)
local Net = require(Shared.Net)

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local scripts = script.Parent :: Instance

local function key(owner: string, name: string): any
	local from = scripts:FindFirstChild(owner)
	local context = from and from:FindFirstChild("InputContext")
	return context and context:FindFirstChild(name)
end
local function press(owner: string, name: string)
	local action = key(owner, name)
	if action then
		action:Fire(true)
		task.delay(0.06, function()
			action:Fire(false)
		end)
	end
end
type Foe = { state: string, since: number, attack: string?, done: number }
local foes: { [number]: Foe } = {}
Net.event("MobState").OnClientEvent:Connect(function(id: number, state: string, ...: any)
	local rest = { ... }
	local known = foes[id]
	local attack = rest[5]
	-- an attack goes through several states, its clock starts with the first
	if known and known.attack == attack and attack ~= nil then
		known.state = state
		return
	end
	foes[id] = { state = state, since = os.clock(), attack = attack, done = 0 }
end)

local function nearest(p: Vector3): (Vector3?, Foe?, any)
	local mobs = workspace:FindFirstChild("Mobs")
	local best, far = nil, 60
	local at = p
	for _, model in if mobs then mobs:GetChildren() else {} do
		-- any body: a chest if it has one, else the middle of what the server moves
		local body = model:FindFirstChild("Body")
		local chest = (body and body:FindFirstChild("UpperTorso") or model:FindFirstChild("HumanoidRootPart")) :: BasePart?
		if chest and (chest.Position - p).Magnitude < far then
			best, far, at = model, (chest.Position - p).Magnitude, chest.Position
		end
	end
	if not best then
		return nil, nil, nil
	end
	local id = best:GetAttribute("Id") or best:GetAttribute("MobId")
	local kind = best:GetAttribute("Kind")
	return at, foes[id :: number], Mobs[kind :: string]
end

local strings, guards = 0, 0
local swing, side, sideTill = 0, 1, 0

RunService:BindToRenderStep("LabFighter", Enum.RenderPriority.Input.Value + 1, function()
	local char = player.Character
	local root = char and (char:FindFirstChild("HumanoidRootPart") :: BasePart?)
	if not root or not workspace:GetAttribute("LabFight") then
		return
	end
	local at, foe, data = nearest(root.Position)
	if not at or not foe or not data then
		return
	end
	local now = os.clock()
	local way = (at - root.Position) * Vector3.new(1, 0, 1)
	way = if way.Magnitude > 0.1 then way else Vector3.zAxis
	-- to the skin of a big one, not to its middle
	local far = math.max(0, way.Magnitude - math.max(0, (data.radius or 0) - 1.5))
	way = way.Unit
	local across = Vector3.new(-way.Z, 0, way.X)
	local t = now - foe.since
	-- turned to him without a step
	local move, hit = way * 0.08, false
	local attack = foe.attack and data.attacks[foe.attack]
	attack = if attack and attack.hits and #attack.hits > 0 then attack else nil
	if foe.state == "dead" or foe.state == "wary" then
		move = way * 0.08
	elseif foe.state == "pinned" then
		-- walks out of a finisher
		move = way * 0.12
	elseif foe.state == "downed" or foe.state == "rise" then
		move = if far < 9 then across * side - way * 0.3 else move
	elseif attack and foe.state ~= "recover" then
		local hits = attack.hits
		if foe.done == 0 then
			foe.done = 1
			strings += if foe.attack == "string" then 1 else 0
		end
		local last = hits[#hits]
		if foe.attack == "string" and strings % 2 == 1 and t < hits[2] + 0.1 then
			-- out of reach of the first two
			move = if far < 8.5 then -way else move
		elseif t > last + 0.12 then
			-- the opening he leaves
			if far > 5.5 then
				move = way
			else
				hit = true
			end
		elseif t > last - 0.3 then
			move = if foe.attack == "string" then across * side + way * 0.5 else across * side
			if foe.done == 1 then
				foe.done = 2
				press("Movement", "Roll")
			end
		end
	elseif foe.state == "recover" or foe.state == "stagger" or foe.state == "kneel" then
		if far > 5.5 then
			move = way
		else
			hit = true
		end
	elseif foe.state == "guard" then
		if foe.done == 0 then
			guards += 1
			foe.done = 1
		end
		if far > 6 then
			move = way
		elseif guards % 2 == 1 then
			hit = t > 0.4
		elseif foe.done == 1 and t > 0.35 then
			foe.done = 2
			press("Combat", "Q")
		end
	else
		if now > sideTill then
			side, sideTill = -side, now + 1.6
		end
		if far > 11 then
			move = way
		elseif far < 6 then
			move = across * side - way * 0.4
		else
			move = across * side * 0.6
		end
	end
	if hit and now > swing then
		swing = now + 0.32
		press("Combat", "Attack")
	end
	player:Move(move, false)
end)

RunService:BindToRenderStep("LabTurn", Enum.RenderPriority.Camera.Value + 1, function(dt: number)
	local char = player.Character
	-- also while another camera films (LabView): what stands between this one and you is faded out
	if not char or not (workspace:GetAttribute("LabFight") or workspace:GetAttribute("LabTurn")) then
		return
	end
	local at = nearest(char:GetPivot().Position)
	if not at then
		return
	end
	local focus = camera.Focus.Position
	local way = (at - focus) * Vector3.new(1, 0, 1)
	if way.Magnitude < 1 then
		return
	end
	local look = camera.CFrame.LookVector
	local yaw, want = math.atan2(-look.X, -look.Z), math.atan2(-way.X, -way.Z) - math.rad(27)
	local off = (want - yaw + math.pi) % (2 * math.pi) - math.pi
	local turned = CFrame.Angles(0, yaw + off * math.min(1, dt * 4), 0) * CFrame.Angles(math.rad(-19), 0, 0)
	local distance = (camera.CFrame.Position - focus).Magnitude
	camera.CFrame = CFrame.new(focus) * turned * CFrame.new(0, 0, distance)
end)
