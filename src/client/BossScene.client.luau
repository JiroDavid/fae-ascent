--!strict
-- what a boss fight looks like for the player, apart from the boss: the entrance seen from before it with its name, a camera that
-- keeps it in the picture, a short way in when its stance breaks and at the finisher, and the quiet after its death.
-- Which creature it is comes from its Kind, so every boss gets all of it
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Net = require(Shared.Net)
local Bosses = require(Shared.Data.Bosses)
local Creatures = require(Shared.Data.Creatures)
local Mobs = require(Shared.Data.Mobs)
local BossEnd = require(Shared.Rules.BossEnd)
local BossFight = require(Shared.Rules.BossFight)
local BossScene = require(Shared.Rules.BossScene)
local CameraClear = require(script.Parent:WaitForChild("CameraClear"))
local BossFall = require(script.Parent:WaitForChild("BossFall"))
local BossFeed = require(script.Parent:WaitForChild("BossFeed"))
local BossTitle = require(script.Parent:WaitForChild("BossTitle"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))

local player = Players.LocalPlayer
-- this far outside of its arena a boss still has something to show you
local SLACK = 20
-- its death: it has come down and lies there, then the name and the quiet
local DIES, DEAD = 0.65, 2.4
-- the view on its fall gives the control back to whoever moves after this
local HOLDS = 0.8

type Entrance = {
	model: Model,
	kind: string,
	-- when the view goes to it, and for how long
	at: number,
	hold: number,
	framed: boolean,
	walked: boolean,
	way: Vector3,
}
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

-- your own body stands between the lens and it, or in front of it: unseen while the view is on the boss
local HIDE = "BossEntranceHide"
local function hideSelf(on: boolean)
	RunService:UnbindFromRenderStep(HIDE)
	local function set(to: number)
		local char = player.Character
		for _, part in if char then char:GetDescendants() else {} do
			if part:IsA("BasePart") then
				part.LocalTransparencyModifier = to
			end
		end
	end
	if on then
		RunService:BindToRenderStep(HIDE, Enum.RenderPriority.Camera.Value + 4, function()
			set(1)
		end)
	else
		set(0)
	end
end

local function finish()
	local scene = entrance
	entrance = nil
	if scene and scene.framed then
		ShoulderCamera.release()
		BossTitle.hide()
		ScreenClear.show("entrance")
		hideSelf(false)
	end
end

-- what stays on the screen while the view is on it
local STAY = { BossTitle = true, MobWarnings = true, DamageNumbers = true, HurtWash = true, TouchGui = true }
-- ways round it that are tried until no wall is between
local SIDES = { 0, 30, -30, 60, -60 }

local function frame(scene: Entrance)
	local _, root, hum = parts()
	local body = scene.model:FindFirstChild("HumanoidRootPart")
	local row = Mobs[scene.kind]
	local name, epithet = named(scene.kind)
	epithet = BossFight.billing(row and (row :: any).fight, epithet)
	if not root or not hum or not row or not name or not body or not body:IsA("BasePart") then
		entrance = nil
		return
	end
	local high, wide = row.height, row.radius * 2
	local floor = body.Position - Vector3.new(0, row.stand, 0)
	local toward = (root.Position - body.Position) * Vector3.new(1, 0, 1)
	toward = if toward.Magnitude > 1 then toward.Unit else body.CFrame.LookVector
	local face = body.CFrame.LookVector * Vector3.new(1, 0, 1)
	-- its own front when that is on your side, so it is seen in the face
	local front = if face.Magnitude > 0.5 and face.Unit:Dot(toward) > 0.3 then face.Unit else toward
	local middle = floor + Vector3.new(0, high * 0.52, 0)
	local far = BossScene.distance(high, wide, workspace.CurrentCamera.FieldOfView)
	local head = floor + Vector3.new(0, high * 0.8, 0)
	local moving = hum.MoveDirection.Magnitude > 0.1
	for _, near in { 1, 0.75 } do
		for _, side in SIDES do
			local function lens(elapsed: number): CFrame
				local angle, share = BossScene.orbit(elapsed / scene.hold)
				local way = CFrame.Angles(0, math.rad(side) + angle, 0):VectorToWorldSpace(front)
				local from = floor + way * (far * near * share) + Vector3.new(0, math.max(high * 0.22, 1.2), 0)
				-- looking past its left puts it right of the middle, the name stands on the other side
				local right = CFrame.lookAt(from, middle).RightVector
				return CFrame.lookAt(from, middle - right * (far * near * 0.3))
			end
			local start = lens(0)
			if
				ShoulderCamera.film(
					start.Position,
					start.Position + start.LookVector,
					{ head, middle },
					scene.hold,
					0.6,
					lens
				)
			then
				scene.framed, scene.walked, scene.way, scene.at = true, moving, hum.MoveDirection, os.clock()
				ScreenClear.hide("entrance", STAY)
				hideSelf(true)
				BossTitle.show(name, epithet, false, scene.hold, true)
				return
			end
		end
	end
	-- no room for a view, or somebody who wants a calm picture: the name alone
	entrance = nil
	BossTitle.show(name, epithet, false, 3)
end

local function enter(model: Model, kind: string)
	finish()
	local boss = Bosses[kind]
	local begin, hold = BossScene.window(if boss then boss.wake else 3)
	entrance = {
		model = model,
		kind = kind,
		at = os.clock() + begin,
		hold = hold,
		framed = false,
		walked = false,
		way = Vector3.zero,
	}
end

-- the body stays in the picture until it is gone
type Falling = { model: Model, till: number, filmed: number?, length: number }
local falling: Falling? = nil
-- prompts of the world wait as well
local quiet = false

-- its fall from the side the player already sees it from, far enough off for all of it
local function watchFall(now: Falling, kind: string)
	local char = parts()
	local body, row = now.model:FindFirstChild("HumanoidRootPart"), Mobs[kind]
	if not char or char:GetAttribute("Finisher") or not row or not body or not body:IsA("BasePart") then
		return
	end
	local camera = workspace.CurrentCamera
	local high = row.height
	local floor = body.Position - Vector3.new(0, row.stand, 0)
	local toward = (camera.CFrame.Position - body.Position) * Vector3.new(1, 0, 1)
	local fight = (row :: any).fight
	if fight and fight.fixed then
		-- there is a wall behind it
		toward = body.CFrame.LookVector * Vector3.new(1, 0, 1)
	end
	toward = if toward.Magnitude > 0.9 then toward.Unit else -camera.CFrame.LookVector * Vector3.new(1, 0, 1)
	if toward.Magnitude < 0.05 then
		return
	end
	local far = BossScene.distance(high * 1.15, row.radius * 2, camera.FieldOfView)
	local middle, head = floor + Vector3.new(0, high * 0.4, 0), floor + Vector3.new(0, high * 0.7, 0)
	local hold = BossEnd.row(kind).down + 1.2
	for _, side in { 22, -22, 45, -45 } do
		local way = CFrame.Angles(0, math.rad(side), 0):VectorToWorldSpace(toward.Unit)
		local function lens(elapsed: number): CFrame
			local x = math.clamp(elapsed / hold, 0, 1)
			local from = floor + way * far * (1.06 - 0.1 * x) + Vector3.new(0, math.max(high * 0.35, 2.4), 0)
			-- down with it as it falls
			return CFrame.lookAt(from, middle - Vector3.new(0, high * 0.2 * x, 0))
		end
		local start = lens(0)
		if
			ShoulderCamera.film(start.Position, start.Position + start.LookVector, { head, middle }, hold, 0.55, lens)
		then
			now.filmed, now.length = os.clock(), hold
			return
		end
	end
end

local function fall(kind: string, model: Model)
	local name, epithet = named(kind)
	local plan = BossEnd.row(kind)
	local time = BossEnd.begins(kind, false) + BossEnd.BREAKS + 0.4
	local now: Falling = { model = model, till = os.clock() + time, filmed = nil, length = 0 }
	falling = now
	BossFall.begin(time)
	watchFall(now, kind)
	if not name then
		return
	end
	task.delay(plan.down + DIES, function()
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
		finish()
		fall(kind, model)
	end
end)

local wait, finishing = 0, false
local drawn: { BasePart } = {}
local function fixed(model: Instance): boolean
	local kind = model:GetAttribute("Kind")
	local row = if type(kind) == "string" then (Mobs :: any)[kind] else nil
	return row ~= nil and row.fight ~= nil and row.fight.fixed == true
end
local function heads(model: Instance): BasePart?
	for _, part in drawn do
		-- a body still being built has its pieces at the middle of the world
		if part.Name == "Head" and part:IsDescendantOf(model) and part.Position.Magnitude > 1 then
			return part
		end
	end
	return nil
end
local measure, measured, size = 0, nil :: Model?, Vector3.zero
local fight: BossFeed.Info? = nil
RunService.PreRender:Connect(function(dt: number)
	local char, root, hum = parts()
	wait -= dt
	if wait <= 0 then
		wait = 0.2
		fight = BossFeed.current()
	end
	local dying = falling
	if dying and (os.clock() > dying.till or not BossFall.busy() or not dying.model.Parent) then
		falling, dying = nil, nil
	end
	if quiet ~= BossFall.busy() then
		quiet = not quiet
		ProximityPromptService.Enabled = not quiet
	end
	local seen = if dying then dying.model elseif fight then fight.model else nil
	local body = seen and seen:FindFirstChild("HumanoidRootPart")
	if not char or not root or not hum then
		return
	end
	if seen and body and body:IsA("BasePart") then
		local back, up = BossScene.frame(tall(body), (body.Position - root.Position).Magnitude)
		-- the body as it is posed: somebody who stands up from his throne gets taller, his root does not
		measure -= dt
		if measure <= 0 or measured ~= seen then
			measure, measured = 0.25, seen
			drawn = {}
			for _, part in seen:GetDescendants() do
				if part:IsA("BasePart") and part ~= body then
					table.insert(drawn, part)
				end
			end
			size = CameraClear.sizeOf(body, drawn)
		end
		local away = ((body.Position - root.Position) * Vector3.new(1, 0, 1)).Magnitude
		local factor, higher, tilt = BossScene.giant(size.Y, math.max(size.X, size.Z), away)
		-- one that sits against a wall is seen from the hall, with its head and the player in every picture
		local hall: ShoulderCamera.Hall? = nil
		local skull = if fixed(seen) then heads(seen) else nil
		if skull then
			local doing = last[(seen:GetAttribute("Id") or 0) :: number]
			local top = skull.Position + Vector3.new(0, 1.5, 0)
			hall = { over = top, coming = doing == "telegraph" or doing == "strike" }
			higher = math.max(higher, BossScene.HALL.up)
		end
		ShoulderCamera.boss(back, math.max(up, higher), body, factor, tilt, drawn, hall)
		local now = char:GetAttribute("Finisher") ~= nil
		if now and not finishing then
			ShoulderCamera.push(2, 1.2)
		end
		finishing = now
	end
	if dying and dying.filmed then
		local t = os.clock() - dying.filmed
		local acts = hum.MoveDirection.Magnitude > 0.1
			or char:GetAttribute("Attacking") == true
			or char:GetAttribute("Blocking") == true
			or hum.Health <= 0
		if t > dying.length or (t > HOLDS and acts) then
			dying.filmed = nil
			ShoulderCamera.release()
		end
	end
	local scene = entrance
	if not scene then
		return
	end
	local hurt = (player:GetAttribute("HurtAt") or -1) :: number
	local acting = char:GetAttribute("Attacking") == true
		or char:GetAttribute("Blocking") == true
		or os.clock() - hurt < 0.2
	if not scene.model.Parent then
		finish()
	elseif not scene.framed then
		if acting then
			entrance = nil
		elseif os.clock() >= scene.at then
			frame(scene)
		end
	else
		local t, move = os.clock() - scene.at, hum.MoveDirection
		local moving = move.Magnitude > 0.1
		local turned = if moving and scene.way.Magnitude > 0.1
			then math.deg(math.acos(math.clamp(move.Unit:Dot(scene.way.Unit), -1, 1)))
			else 0
		if BossScene.skip(t, moving, scene.walked, turned, acting) or t >= scene.hold then
			finish()
		end
		scene.walked = scene.walked and moving
	end
end)
