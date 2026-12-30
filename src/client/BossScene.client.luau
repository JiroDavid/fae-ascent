--!strict
-- what a boss fight looks like for the player, apart from the boss: the entrance seen from before it with its name, a camera that
-- keeps it in the picture, a short way in when its stance breaks and at the finisher, and the quiet after its death.
-- Which creature it is comes from its Kind, so every boss gets all of it
local GuiService = game:GetService("GuiService")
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
local BossCard = require(Shared.Rules.BossCard)
local BossFight = require(Shared.Rules.BossFight)
local BossLast = require(Shared.Rules.BossLast)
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
-- from the last blow of a finisher until the body falls by itself, about
local HANDED = 0.5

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
		BossTitle.leave()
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
type Falling = {
	model: Model,
	kind: string,
	began: number,
	till: number,
	-- when the view went to it, how often it has, and when a place is looked for again
	filmed: number?,
	tries: number,
	again: number,
	place: BossLast.Place?,
	-- it died in a finisher, and falls when that lets go of it
	held: boolean,
}
local falling: Falling? = nil
-- prompts of the world wait as well
local quiet = false
-- what is drawn of the boss in the picture
local drawn: { BasePart } = {}

-- the middle of what is drawn of it, wherever it has fallen
local function lies(model: Model): Vector3?
	local sum, n = Vector3.zero, 0
	for _, part in drawn do
		-- a body still being built has its pieces at the middle of the world
		if part.Position.Magnitude > 1 and part:IsDescendantOf(model) then
			sum += part.Position
			n += 1
		end
	end
	return if n > 0 then sum / n else nil
end

-- its fall from the side, with the player in the picture and not before it (Rules/BossLast)
local function watchFall(now: Falling)
	local _, root = parts()
	local body, row = now.model:FindFirstChild("HumanoidRootPart"), Mobs[now.kind]
	if not root or not row or not body or not body:IsA("BasePart") then
		return
	end
	local camera = workspace.CurrentCamera
	local floor = body.Position.Y - row.stand
	local start = lies(now.model) or body.Position
	local others = {}
	for _, other in Players:GetPlayers() do
		local char = if other ~= player then other.Character else nil
		local at = char and char:FindFirstChild("HumanoidRootPart")
		if at and at:IsA("BasePart") and (at.Position - start).Magnitude < 60 then
			table.insert(others, { x = at.Position.X, z = at.Position.Z })
		end
	end
	local fight = (row :: any).fight
	local hall = nil
	if fight and fight.fixed then
		-- there is a wall behind it
		local face = body.CFrame.LookVector
		hall = { x = face.X, z = face.Z, past = if fight.closed then 1.2 - fight.closed.front else 2 }
	end
	local lens, view = camera.CFrame.Position, camera.ViewportSize
	local high = BossEnd.row(now.kind).high or row.height
	local places = BossLast.places({
		body = { x = start.X, z = start.Z },
		floor = floor,
		high = high,
		wide = row.radius * 2,
		player = { x = root.Position.X, z = root.Position.Z },
		lens = { x = lens.X, z = lens.Z },
		fov = camera.FieldOfView,
		aspect = view.X / math.max(view.Y, 1),
		others = others,
		hall = hall,
	})
	local points = {
		Vector3.new(start.X, floor + high * 0.3, start.Z),
		Vector3.new(start.X, floor + high * 0.7, start.Z),
		root.Position + Vector3.new(0, 1.5, 0),
	}
	local began, sinks = os.clock(), math.max(BossEnd.row(now.kind).down - (os.clock() - now.began), 0.6)
	local moved, before = Vector3.zero, os.clock()
	for _, place in places do
		local from = Vector3.new(place.x, place.y, place.z)
		local function look(): CFrame
			local t = os.clock()
			-- half of the way with it when it falls to a side
			local at = lies(now.model)
			local goal = if at then (at - start) * Vector3.new(0.5, 0, 0.5) else moved
			moved += (goal - moved) * (1 - math.exp(-(t - before) * 4))
			before = t
			local x = math.clamp((t - began) / sinks, 0, 1)
			local y = place.look.y + (place.low - place.look.y) * x * x * (3 - 2 * x)
			return CFrame.lookAt(from, Vector3.new(place.look.x, y, place.look.z) + moved)
		end
		local toward = Vector3.new(place.look.x, place.look.y, place.look.z)
		-- longer than it takes: it ends when the body is gone
		if ShoulderCamera.film(from, toward, points, now.till - began + 2, BossLast.EASE, look) then
			now.filmed, now.tries, now.place = began, now.tries + 1, place
			return
		end
	end
end

-- what the struck name has to stay off: the body as it lies, and the player, in the picture as it will be once the view
-- has come to rest. The name stands still from then on
local function onScreen(now: Falling): { BossCard.Box }
	local camera, out = workspace.CurrentCamera, {}
	local view, eye, look = camera.ViewportSize, camera.CFrame.Position, camera.CFrame.LookVector
	local place: BossLast.Place = {
		x = eye.X,
		y = eye.Y,
		z = eye.Z,
		look = { x = eye.X + look.X, y = eye.Y + look.Y, z = eye.Z + look.Z },
		low = eye.Y + look.Y,
		side = 0,
		cost = 0,
	}
	if now.filmed and now.place then
		place = now.place
	end
	local bar = GuiService:GetGuiInset().Y
	local function box(list: { Instance })
		local left, top, right, low = math.huge, math.huge, -math.huge, -math.huge
		for _, part in list do
			if part:IsA("BasePart") and part.Transparency < 1 and part.Position.Magnitude > 1 then
				local at, size = part.Position, part.Size
				local r = math.max(size.X, size.Y, size.Z) * 0.45
				local a, b, c, d = BossLast.box(
					place,
					place.low,
					camera.FieldOfView,
					view.X / math.max(view.Y, 1),
					{ x = at.X, z = at.Z },
					r,
					at.Y - r,
					at.Y + r
				)
				if a then
					left, top, right, low = math.min(left, a), math.min(top, b), math.max(right, c), math.max(low, d)
				end
			end
		end
		if right > left then
			table.insert(out, {
				x = left * view.X,
				y = top * view.Y - bar,
				w = (right - left) * view.X,
				h = (low - top) * view.Y,
			})
		end
	end
	box(drawn :: { any })
	local char = player.Character
	if char then
		box(char:GetChildren())
	end
	return out
end

local function fall(kind: string, model: Model)
	local name, epithet = named(kind)
	local plan = BossEnd.row(kind)
	local time = BossEnd.begins(kind) + BossEnd.BREAKS + 0.9
	local now: Falling = {
		model = model,
		kind = kind,
		began = os.clock(),
		till = os.clock() + time,
		filmed = nil,
		tries = 0,
		again = 0,
		place = nil,
		held = false,
	}
	falling = now
	BossFall.begin(time)
	if not name then
		return
	end
	task.delay(plan.down + DIES, function()
		if now.held then
			task.wait(HANDED)
		end
		while ScreenClear.busy() do
			task.wait(0.1)
		end
		Sfx.hush(0.25, DEAD)
		BossTitle.show(name, epithet, true, DEAD, false, onScreen(now))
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
		if dying.filmed then
			ShoulderCamera.release()
		end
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
	if dying then
		local clock, rest = os.clock(), ShoulderCamera.rest()
		local acts = hum.MoveDirection.Magnitude > 0.1
			or char:GetAttribute("Attacking") == true
			or char:GetAttribute("Blocking") == true
		local finisher = char:GetAttribute("Finisher") ~= nil
		dying.held = dying.held or finisher
		if hum.Health <= 0 then
			if dying.filmed then
				ShoulderCamera.release(BossLast.BACK)
			end
			dying.filmed, dying.tries = nil, 2
		elseif dying.filmed then
			local ends = BossLast.ends(clock - dying.filmed, rest, acts)
			if ends then
				ShoulderCamera.release(if ends == "hand" then BossLast.BACK else nil)
				dying.filmed = nil
				-- who takes it with his own hand keeps it
				dying.tries = if ends == "hand" then 2 else dying.tries
			end
		elseif clock >= dying.again then
			local left = dying.began + BossEnd.begins(dying.kind) + BossEnd.BREAKS - clock
			local busy = finisher or ShoulderCamera.filming() or ShoulderCamera.steady() or ScreenClear.busy()
			if BossLast.goes(rest, left, busy, acts, dying.tries) then
				dying.again = clock + 0.4
				watchFall(dying)
			end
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
