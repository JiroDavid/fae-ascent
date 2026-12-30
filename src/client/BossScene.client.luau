--!strict
-- what a boss fight looks like for the player, apart from the boss: the framed entrance with its name, a camera that
-- keeps it in the picture, a short way in when its stance breaks and at the finisher, and the quiet after its death.
-- Which creature it is comes from its Kind, so every boss gets all of it
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Net = require(Shared.Net)
local Creatures = require(Shared.Data.Creatures)
local Mobs = require(Shared.Data.Mobs)
local BossScene = require(Shared.Rules.BossScene)
local BossFeed = require(script.Parent:WaitForChild("BossFeed"))
local BossTitle = require(script.Parent:WaitForChild("BossTitle"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))

local player = Players.LocalPlayer
-- this far outside of its arena a boss still has something to show you
local SLACK = 20
-- its death: the slow half second is over, the voice has been heard, then the name and the quiet
local DIES, DEAD = 0.9, 2.4

type Entrance = { at: number, walked: boolean, way: Vector3 }
local entrance: Entrance? = nil
local last: { [number]: string } = {}

local function bossOf(id: number): Model?
	local mobs = workspace:FindFirstChild("Mobs")
	for _, model in if mobs then mobs:GetChildren() else {} do
		if model:IsA("Model") and model:GetAttribute("Id") == id and model:GetAttribute("BossMiddle") then
			return model
		end
	end
	return nil
end

local function parts(): (Model?, BasePart?, Humanoid?)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	return char, if root and root:IsA("BasePart") then root else nil, hum
end

-- MobService makes the root 0.9 of the standing height
local function tall(body: BasePart): number
	return body.Size.Y / 0.9
end

local function named(kind: string): (string?, string?)
	local row = Mobs[kind]
	local creature = Creatures[kind]
	return row and row.name, creature and creature.epithet
end

local function enter(model: Model, kind: string)
	local _, root, hum = parts()
	local body = model:FindFirstChild("HumanoidRootPart")
	local name, epithet = named(kind)
	if not root or not hum or not name or not body or not body:IsA("BasePart") then
		return
	end
	BossTitle.show(name, epithet, false, BossScene.ENTRANCE)
	local away = (root.Position - body.Position) * Vector3.new(1, 0, 1)
	away = if away.Magnitude > 1 then away.Unit else root.CFrame.LookVector * -1
	local high = tall(body)
	-- behind you and a little to the side, looking up at it, so both are in it
	local from = root.Position + away * 9 + Vector3.new(-away.Z, 0, away.X) * 3.5 + Vector3.new(0, 1.5 + high * 0.15, 0)
	local look = body.Position:Lerp(root.Position, 0.12) + Vector3.new(0, high * 0.05, 0)
	if ShoulderCamera.film(from, look, { root.Position + Vector3.new(0, 1.5, 0) }, BossScene.ENTRANCE, 0.6) then
		local moving = hum.MoveDirection.Magnitude > 0.1
		entrance = { at = os.clock(), walked = moving, way = hum.MoveDirection }
	end
end

local function fall(kind: string)
	local name, epithet = named(kind)
	ShoulderCamera.push(2.5, 0.5)
	if not name then
		return
	end
	task.delay(DIES, function()
		while ScreenClear.busy() do
			task.wait(0.1)
		end
		Sfx.hush(0.25, DEAD)
		BossTitle.show(name, epithet, true, DEAD)
	end)
end

Net.event("MobState").OnClientEvent:Connect(function(id: number, state: string, ...)
	local react = select(7, ...) :: string?
	local was = last[id]
	last[id] = state
	if was == state then
		return
	end
	local beat = BossScene.beat(state, react)
	local model = if beat then bossOf(id) else nil
	local _, root = parts()
	if not beat or not model or not root then
		return
	end
	local kind, middle = model:GetAttribute("Kind"), model:GetAttribute("BossMiddle")
	local arena = (model:GetAttribute("BossArena") or 0) :: number
	if
		type(kind) ~= "string"
		or ((root.Position - middle :: Vector3) * Vector3.new(1, 0, 1)).Magnitude > arena + SLACK
	then
		return
	end
	if beat == "entrance" then
		enter(model, kind)
	elseif beat == "break" then
		ShoulderCamera.push(3, 0.8)
	else
		entrance = nil
		fall(kind)
	end
end)

local wait, finishing = 0, false
local fight: BossFeed.Info? = nil
RunService.PreRender:Connect(function(dt: number)
	local char, root, hum = parts()
	wait -= dt
	if wait <= 0 then
		wait = 0.2
		fight = BossFeed.current()
	end
	local info = fight
	local body = info and info.model:FindFirstChild("HumanoidRootPart")
	if not char or not root or not hum then
		return
	end
	if info and body and body:IsA("BasePart") then
		local back, up = BossScene.frame(tall(body), (body.Position - root.Position).Magnitude)
		ShoulderCamera.boss(back, up, body)
		local now = char:GetAttribute("Finisher") ~= nil
		if now and not finishing then
			ShoulderCamera.push(2, 1.2)
		end
		finishing = now
	end
	local scene = entrance
	if scene then
		local t, move = os.clock() - scene.at, hum.MoveDirection
		local moving = move.Magnitude > 0.1
		local turned = if moving and scene.way.Magnitude > 0.1
			then math.deg(math.acos(math.clamp(move.Unit:Dot(scene.way.Unit), -1, 1)))
			else 0
		local acting = char:GetAttribute("Attacking") == true or char:GetAttribute("Blocking") == true
		if BossScene.skip(t, moving, scene.walked, turned, acting) then
			ShoulderCamera.release()
			BossTitle.hide()
			entrance = nil
		elseif t >= BossScene.ENTRANCE then
			entrance = nil
		end
		scene.walked = scene.walked and moving
	end
end)
