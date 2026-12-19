--!strict
-- townsfolk, run on each client only: the server just ships the rigs (NpcRigService) and the planned places
-- (NpcPlaces). Only the nearest few are built and animated; walkers follow routes walked once by the pathfinder
-- at plan time, timed by the server clock so every player sees the same person in the same place.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")

local Places = require(ReplicatedStorage.Shared.Data.NpcPlaces) :: any
local Cast = require(ReplicatedStorage.Shared.Data.NpcCast)
local Theme = require(script.Parent.Theme)

local player = Players.LocalPlayer
-- the server builds the rigs for several seconds after start; a timeout keeps the yield warning out of the log
local rigs = ReplicatedStorage:WaitForChild("NpcRigs", math.huge) :: Instance
while not rigs:GetAttribute("Ready") do
	rigs:GetAttributeChangedSignal("Ready"):Wait()
end
local looks = rigs:WaitForChild("Looks")
local propKit = rigs:WaitForChild("Props")

local LOW, CAP, RADIUS, KEEP, RAY_RANGE = false, 40, 120, 145, 80
local function readQuality()
	local quality = 10
	pcall(function()
		local q = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
		quality = if q == 0 then 6 else q
	end)
	-- Studio test hook: scripts cannot set the render quality, so a playtest forces the tier through this
	if RunService:IsStudio() and workspace:GetAttribute("NpcQualityTest") then
		quality = workspace:GetAttribute("NpcQualityTest")
	end
	LOW = quality <= 3
	CAP = if LOW then 16 elseif quality >= 8 then 40 else 32
	RADIUS = if LOW then 90 else 120
	KEEP = RADIUS + 25
	RAY_RANGE = if LOW then 40 else 80
end
readQuality()
workspace:GetAttributeChangedSignal("NpcQualityTest"):Connect(readQuality)
pcall(function()
	UserSettings():GetService("UserGameSettings"):GetPropertyChangedSignal("SavedQualityLevel"):Connect(readQuality)
end)

local ANIM = {
	idle = "rbxassetid://10921258489",
	walk = "rbxassetid://10921269718",
	sit = "rbxassetid://2506281703",
	hold = "rbxassetid://507768375",
	slash = "rbxassetid://522635514",
	lunge = "rbxassetid://522638767",
	wave = "rbxassetid://507770239",
	point = "rbxassetid://507770453",
}
local WALK_ANIM_SPEED = 16

local folder = Instance.new("Folder")
folder.Name = "NpcLife"
folder.Parent = workspace

type Slot = {
	kind: string,
	home: string,
	pos: Vector3,
	yaw: number,
	tag: string?,
	look: string,
	hash: number,
	route: any?,
	offset: number,
	named: Cast.Named?,
	-- live state
	model: Model?,
	root: BasePart?,
	tracks: { [string]: AnimationTrack }?,
	playing: string?,
	seat: Seat?,
	prompt: ProximityPrompt?,
	nextBeat: number,
	curYaw: number,
	y: number?,
	hip: number,
	waved: number,
	talkUntil: number,
	extras: { Instance },
}

local function hash(...: number): number
	local h = 2166136261
	for _, v in { ... } do
		h = bit32.bxor(h, math.floor(v * 100) % 4294967296)
		h = (h * 16777619) % 4294967296
	end
	return h / 4294967296
end

local function pick(home: string, kind: string, h: number, tag: string?): string?
	local pools = Cast.pools[home]
	if not pools then
		return nil
	end
	local pool = pools[kind]
	if home == "aster" and tag then
		local t = tag:lower()
		if t:find("smith") then
			pool = pools.smith
		elseif t:find("watch") or t:find("guard") or t:find("mercenary") or t:find("castle") then
			pool = pools.guard
		elseif t:find("scholar") or t:find("magic") or t:find("mapmaker") or t:find("printer") then
			pool = pools.student
		end
	end
	pool = pool or pools.idle or pools.walk
	if not pool or #pool == 0 then
		return nil
	end
	local id = pool[1 + math.floor(h * #pool) % #pool]
	return if looks:FindFirstChild(id) then id else nil
end

-- routes: per point arrival time with a dwell at each stop, one cycle per loop
type Route = { pts: { Vector3 }, t: { number }, dwell: { number }, cycle: number, speed: number, walkers: number, home: string }
local routes: { Route } = {}
for i, r in Places.routes do
	local pts = {}
	local c = r.pts
	for k = 1, #c, 3 do
		table.insert(pts, Vector3.new(c[k], c[k + 1], c[k + 2]))
	end
	local stops = {}
	for _, s in r.stops do
		stops[s] = true
	end
	local speed = 4.2 + hash(i, 7) * 1.4
	local t, dwell = {}, {}
	local now = 0
	for k = 1, #pts do
		t[k] = now
		dwell[k] = if stops[k] then 3 + hash(i, k) * 6 else 0
		if k < #pts then
			now += dwell[k] + (pts[k + 1] - pts[k]).Magnitude / speed
		else
			now += dwell[k]
		end
	end
	table.insert(routes, { pts = pts, t = t, dwell = dwell, cycle = now, speed = speed, walkers = r.walkers, home = r.home })
end

local function sample(r: Route, time: number): (Vector3, Vector3?, boolean)
	local t = time % r.cycle
	local lo, hi = 1, #r.t
	while lo < hi do
		local mid = (lo + hi + 1) // 2
		if r.t[mid] <= t then
			lo = mid
		else
			hi = mid - 1
		end
	end
	local k = lo
	local a = r.pts[k]
	if k >= #r.pts then
		return a, nil, false
	end
	local b = r.pts[k + 1]
	local leave = r.t[k] + r.dwell[k]
	local dir = b - a
	if t < leave then
		local prev = if k > 1 then a - r.pts[k - 1] else dir
		return a, prev, false
	end
	local span = r.t[k + 1] - leave
	local f = if span > 0 then (t - leave) / span else 1
	return a:Lerp(b, f), dir, true
end

local slots: { Slot } = {}
local function newSlot(kind: string, home: string, pos: Vector3, yaw: number, tag: string?, h: number): Slot?
	local look = pick(home, kind, h, tag)
	if not look then
		return nil
	end
	return {
		kind = kind,
		home = home,
		pos = pos,
		yaw = yaw,
		tag = tag,
		look = look,
		hash = h,
		offset = 0,
		nextBeat = 0,
		curYaw = yaw,
		hip = 3,
		waved = 0,
		talkUntil = 0,
		extras = {},
	}
end

for i, row in Places.slots do
	local s = newSlot(row[1], row[2], Vector3.new(row[3], row[4], row[5]), row[6], row[7], hash(row[3], row[5], i))
	if s then
		table.insert(slots, s)
	end
end
local walkers: { Slot } = {}
for i, r in routes do
	for w = 1, r.walkers do
		local h = hash(i, w, 3)
		local s = newSlot("walk", r.home, r.pts[1], 0, nil, h)
		if s then
			s.route = r
			s.offset = r.cycle * ((w - 1) / r.walkers + h * 0.2)
			table.insert(slots, s)
			table.insert(walkers, s)
		end
	end
end

-- named folk take the planned place of their kind nearest their anchor
for _, n in Cast.named do
	local best, bd = nil :: Slot?, math.huge
	for _, s in slots do
		if s.home == n.home and s.kind == n.kind and not s.named and not s.route then
			local d = (s.pos - n.near).Magnitude
			if d < bd then
				best, bd = s, d
			end
		end
	end
	if best and bd < 80 then
		best.named = n
		if n.look and looks:FindFirstChild(n.look) then
			best.look = n.look
		end
	end
end

-- static places on a 64-stud grid
local CELL = 64
local grid: { [Vector3]: { Slot } } = {}
for _, s in slots do
	if not s.route then
		local key = Vector3.new(s.pos.X // CELL, 0, s.pos.Z // CELL)
		grid[key] = grid[key] or {}
		table.insert(grid[key], s)
	end
end

local WEIGHT: { [string]: number } = {
	walk = 0.55,
	guard = 0.8,
	spar = 0.8,
	smith = 0.9,
	stall = 0.9,
	fisher = 0.9,
	gardener = 0.9,
	watcher = 0.9,
	bench = 1,
	trainee = 1,
	student = 1.1,
	keeper = 1.2,
	idle = 1.4,
	sit = 1.4,
}

local function present(s: Slot, clock: number): boolean
	if s.named then
		return true
	end
	local p = Cast.presence[s.kind] or { 1, 1 }
	local night = clock >= 20 or clock < 5.5
	local chance = if night then p[2] else p[1]
	if s.tag == "tavern" then
		chance = if night then 1 else 0.6
	end
	return s.hash < chance
end

-- pooled models per look
local pool: { [string]: { Model } } = {}
local function take(look: string): Model
	local list = pool[look]
	if list and #list > 0 then
		return table.remove(list) :: Model
	end
	local m = (looks:FindFirstChild(look) :: Model):Clone()
	local hum = m:FindFirstChildOfClass("Humanoid") :: Humanoid
	pcall(function()
		(hum :: any).EvaluateStateMachine = false
	end)
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			d.Anchored = d.Name == "HumanoidRootPart"
		elseif d:IsA("BallSocketConstraint") or d:IsA("NoCollisionConstraint") then
			d.Enabled = false
		end
	end
	if not hum:FindFirstChildOfClass("Animator") then
		Instance.new("Animator").Parent = hum
	end
	return m
end
local function give(look: string, m: Model)
	m.Parent = nil
	pool[look] = pool[look] or {}
	table.insert(pool[look], m)
end

local trackCache: { [Model]: { [string]: AnimationTrack } } = {}
local function tracksFor(m: Model): { [string]: AnimationTrack }
	local t = trackCache[m]
	if t then
		return t
	end
	t = {}
	local animator = (m:FindFirstChildOfClass("Humanoid") :: Humanoid):FindFirstChildOfClass("Animator") :: Animator
	for name, id in ANIM do
		local a = Instance.new("Animation")
		a.AnimationId = id
		local ok, track = pcall(function()
			return animator:LoadAnimation(a)
		end)
		if ok and track then
			track.Looped = name == "idle" or name == "walk" or name == "sit" or name == "hold"
			track.Priority = if name == "hold" then Enum.AnimationPriority.Movement
				elseif name == "idle" or name == "walk" or name == "sit" then Enum.AnimationPriority.Core
				else Enum.AnimationPriority.Action
			t[name] = track
		end
	end
	trackCache[m] = t
	return t
end

local function play(s: Slot, name: string, fade: number?)
	local t = s.tracks
	if not t or s.playing == name then
		return
	end
	if s.playing and t[s.playing] then
		t[s.playing]:Stop(fade or 0.25)
	end
	s.playing = name
	if t[name] then
		t[name]:Play(fade or 0.25)
	end
end

local function once(s: Slot, name: string, speed: number?)
	local t = s.tracks and s.tracks[name]
	if t then
		t:Play(0.1, 1, speed or 1)
	end
end

-- hand props: Grip welded at the right hand's grip point
-- in the grip attachment's frame +Y points out of the fist's front and +Z back up the arm
local GRIPS: { [string]: CFrame } = {
	Hammer = CFrame.new(0, 0, 0),
	Practice = CFrame.new(0, 0, 0),
	Spear = CFrame.new(0.35, 0, -0.3) * CFrame.Angles(math.rad(90), 0, 0),
	Mug = CFrame.new(0, -0.35, 0),
	Book = CFrame.new(0, -0.3, -0.35),
	Rod = CFrame.Angles(math.rad(-50), 0, 0),
	Crate = CFrame.new(-0.9, -0.2, -0.6),
	Can = CFrame.new(0, 0, 0) * CFrame.Angles(math.rad(90), 0, 0),
}
local function hold(s: Slot, m: Model, name: string)
	local kit = propKit:FindFirstChild(name) :: Model?
	local hand = m:FindFirstChild("RightHand") :: BasePart?
	if not kit or not hand then
		return
	end
	local grip = hand:FindFirstChild("RightGripAttachment") :: Attachment?
	local p = kit:Clone()
	local g = p.PrimaryPart :: BasePart
	local w = Instance.new("Weld")
	w.Part0, w.Part1 = hand, g
	w.C0 = (if grip then grip.CFrame else CFrame.new(0, -0.5, 0)) * (GRIPS[name] or CFrame.new())
	w.Parent = g
	p.Parent = m
	table.insert(s.extras, p)
end

-- the rod rests on the fisher's lap pointing out over the water, its line hanging from the tip
local function rod(s: Slot, m: Model)
	local kit = propKit:FindFirstChild("Rod") :: Model?
	local root = m:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not kit or not root then
		return
	end
	local p = kit:Clone()
	local g = p.PrimaryPart :: BasePart
	local w = Instance.new("Weld")
	w.Part0, w.Part1 = root, g
	w.C0 = CFrame.new(0.75, -0.2, -0.9) * CFrame.Angles(math.rad(-58), 0, 0)
	w.Parent = g
	p.Parent = m
	local pole = p:FindFirstChild("Pole") :: BasePart?
	local tip = pole and pole:FindFirstChild("Tip") :: Attachment?
	if pole and tip then
		local tipLocal = w.C0 * g.CFrame:ToObjectSpace(pole.CFrame) * tip.CFrame
		local float = Instance.new("Attachment")
		float.Name = "Float"
		float.Position = tipLocal.Position - Vector3.new(0, 6.5, 0)
		float.Parent = root
		local line = Instance.new("Beam")
		line.Attachment0, line.Attachment1 = tip, float
		line.Width0, line.Width1 = 0.03, 0.03
		line.FaceCamera = true
		line.Color = ColorSequence.new(Color3.fromRGB(220, 226, 236))
		line.Transparency = NumberSequence.new(0.3)
		line.Segments = 1
		line.Parent = pole
		table.insert(s.extras, float)
	end
	table.insert(s.extras, p)
end

local seatParams = OverlapParams.new()
seatParams.FilterType = Enum.RaycastFilterType.Exclude
local function seatAt(pos: Vector3): Seat?
	for _, p in workspace:GetPartBoundsInRadius(pos - Vector3.new(0, 0.2, 0), 0.6, seatParams) do
		if p:IsA("Seat") then
			return p
		end
	end
	return nil
end

-- the dialogue window
local gui = Theme.make("ScreenGui", { Name = "NpcTalk", ResetOnSpawn = false, DisplayOrder = 6, Enabled = false }, player:WaitForChild("PlayerGui"))
local box = Theme.panelFrame(gui, {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -110),
	Size = UDim2.fromOffset(460, 132),
})
Theme.fit(gui)
local nameLabel = Theme.text(box, { Position = UDim2.fromOffset(16, 10), Size = UDim2.new(1, -32, 0, 20), TextSize = 17, TextColor3 = Theme.accent })
local lineLabel = Theme.text(box, {
	Position = UDim2.fromOffset(16, 36),
	Size = UDim2.new(1, -32, 0, 56),
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
	Font = Enum.Font.Gotham,
	TextSize = 15,
})
local nextButton = Theme.make("TextButton", {
	AnchorPoint = Vector2.new(1, 1),
	Position = UDim2.new(1, -12, 1, -10),
	Size = UDim2.fromOffset(96, 26),
	BackgroundColor3 = Theme.accent,
	Font = Enum.Font.GothamBold,
	TextSize = 14,
	TextColor3 = Color3.new(1, 1, 1),
	Text = "Next",
	AutoButtonColor = true,
}, box)
Theme.make("UICorner", { CornerRadius = UDim.new(0, 4) }, nextButton)
local talking: Slot? = nil
local lineIndex = 0
local function closeTalk()
	if talking then
		talking.talkUntil = 0
	end
	talking = nil
	gui.Enabled = false
	if player:GetAttribute("UIOpen") == "npc" then
		player:SetAttribute("UIOpen", nil)
	end
end
local function showLine()
	local s = talking
	local n = s and s.named
	if not n then
		return
	end
	if lineIndex > #n.lines then
		closeTalk()
		return
	end
	nameLabel.Text = n.name .. "  -  " .. n.title
	lineLabel.Text = n.lines[lineIndex]
	nextButton.Text = if lineIndex >= #n.lines then "Farewell" else "Next"
end
nextButton.Activated:Connect(function()
	lineIndex += 1
	showLine()
end)

local function talkTo(s: Slot)
	if player:GetAttribute("UIOpen") and player:GetAttribute("UIOpen") ~= "npc" then
		return
	end
	talking = s
	lineIndex = 1
	s.talkUntil = os.clock() + 30
	player:SetAttribute("UIOpen", "npc")
	gui.Enabled = true
	showLine()
	if s.kind ~= "sit" and s.kind ~= "fisher" and s.kind ~= "smith" and s.kind ~= "spar" then
		once(s, "wave")
	end
end

local function nameTag(s: Slot, m: Model)
	local n = s.named :: Cast.Named
	local head = m:FindFirstChild("Head") :: BasePart
	local tag = Instance.new("BillboardGui")
	tag.Name = "NameTag"
	tag.Size = UDim2.fromOffset(160, 34)
	tag.StudsOffsetWorldSpace = Vector3.new(0, 2.2, 0)
	tag.MaxDistance = 26
	tag.LightInfluence = 0
	tag.AlwaysOnTop = false
	tag.Adornee = head
	Theme.text(tag, {
		Size = UDim2.new(1, 0, 0, 18),
		Text = n.name,
		TextSize = 14,
		TextXAlignment = Enum.TextXAlignment.Center,
		TextColor3 = Color3.fromRGB(250, 246, 236),
		TextStrokeTransparency = 0.45,
	})
	Theme.text(tag, {
		Position = UDim2.fromOffset(0, 17),
		Size = UDim2.new(1, 0, 0, 14),
		Text = n.title,
		TextSize = 11,
		Font = Enum.Font.Gotham,
		TextXAlignment = Enum.TextXAlignment.Center,
		TextColor3 = Color3.fromRGB(236, 214, 160),
		TextStrokeTransparency = 0.55,
	})
	tag.Parent = m
	local root = s.root :: BasePart
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "TalkPrompt"
	prompt.ActionText = "Talk"
	prompt.ObjectText = n.name
	prompt.MaxActivationDistance = 9
	prompt.RequiresLineOfSight = false
	prompt.KeyboardKeyCode, prompt.GamepadKeyCode = Enum.KeyCode.T, Enum.KeyCode.DPadUp
	prompt.Triggered:Connect(function()
		talkTo(s)
	end)
	prompt.Parent = root
	table.insert(s.extras, tag)
	table.insert(s.extras, prompt)
end

local SIT_UP = 1.5
local function rootCFrame(s: Slot, feet: Vector3, yaw: number): CFrame
	local up = if s.kind == "sit" or s.kind == "bench" or s.kind == "fisher" then SIT_UP else s.hip
	return CFrame.new(feet.X, feet.Y + up, feet.Z) * CFrame.Angles(0, yaw, 0)
end

local function spawnSlot(s: Slot)
	local m = take(s.look)
	local root = m:FindFirstChild("HumanoidRootPart") :: BasePart
	local hum = m:FindFirstChildOfClass("Humanoid") :: Humanoid
	s.model, s.root = m, root
	s.hip = hum.HipHeight + root.Size.Y / 2
	s.playing = nil
	s.y = nil
	s.extras = {}
	local kind = s.kind
	s.curYaw = s.yaw
	root.CFrame = rootCFrame(s, s.pos, s.yaw)
	m.Parent = folder
	-- tracks only load on an Animator inside the DataModel
	s.tracks = tracksFor(m)
	if kind == "sit" then
		local seat = seatAt(s.pos)
		s.seat = seat
		local prompt = seat and seat:FindFirstChild("SitPrompt") :: ProximityPrompt?
		if prompt then
			prompt.Enabled = false
			s.prompt = prompt
		end
		play(s, "sit")
		if s.tag == "tavern" or s.hash > 0.5 then
			hold(s, m, "Mug")
		end
	elseif kind == "bench" or kind == "fisher" then
		play(s, "sit")
		if kind == "fisher" then
			if s.tracks and s.tracks.hold then
				s.tracks.hold:Play(0.2)
			end
			rod(s, m)
		elseif s.hash > 0.6 then
			hold(s, m, "Mug")
		end
	elseif kind == "smith" then
		play(s, "idle")
		if s.tracks and s.tracks.hold then
			s.tracks.hold:Play(0.2)
		end
		hold(s, m, "Hammer")
		s.nextBeat = os.clock() + s.hash * 1.5
	elseif kind == "guard" then
		play(s, "idle")
		hold(s, m, if s.home == "aster" then "Spear" elseif s.home == "forge" then "Hammer" else "Spear")
	elseif kind == "spar" or kind == "trainee" then
		play(s, "idle")
		if s.tracks and s.tracks.hold then
			s.tracks.hold:Play(0.2)
		end
		hold(s, m, "Practice")
		s.nextBeat = os.clock() + s.hash * 1.2 + (if s.tag == "B" then 0.55 else 0)
	elseif kind == "student" then
		play(s, "idle")
		if s.tracks and s.tracks.hold then
			s.tracks.hold:Play(0.2)
		end
		hold(s, m, "Book")
	elseif kind == "gardener" then
		play(s, "idle")
		hold(s, m, "Can")
	elseif kind == "walk" then
		play(s, "walk")
		if s.home == "moon" and s.look == "moon_fisher" and s.tracks and s.tracks.hold then
			s.tracks.hold:Play(0.2)
			hold(s, m, "Crate")
		end
	else
		play(s, "idle")
		if kind == "idle" and s.hash > 0.75 then
			if s.tracks and s.tracks.hold then
				s.tracks.hold:Play(0.2)
			end
			hold(s, m, "Mug")
		end
	end
	if s.named then
		nameTag(s, m)
	end
end

local function despawn(s: Slot)
	local m = s.model
	if not m then
		return
	end
	if talking == s then
		closeTalk()
	end
	for _, e in s.extras do
		e:Destroy()
	end
	s.extras = {}
	if s.prompt then
		s.prompt.Enabled = true
		s.prompt = nil
	end
	s.seat = nil
	if s.tracks then
		for _, t in s.tracks do
			t:Stop(0)
		end
	end
	s.playing = nil
	s.model, s.root = nil, nil
	give(s.look, m)
end

local active: { Slot } = {}
local activeSet: { [Slot]: boolean } = {}

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
rayParams.IgnoreWater = true
rayParams.RespectCanCollide = true
local function refreshFilter()
	local list: { Instance } = { folder }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(list, p.Character)
		end
	end
	rayParams.FilterDescendantsInstances = list
end

local function focus(): Vector3
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		return root.Position
	end
	return workspace.CurrentCamera.Focus.Position
end

local function walkerPos(s: Slot, now: number): (Vector3, Vector3?, boolean)
	return sample(s.route :: Route, now + s.offset)
end

-- the scheduler: picks the nearest present places up to the cap, a few times a second
local function schedule()
	refreshFilter()
	local f = focus()
	local now = workspace:GetServerTimeNow()
	local clock = Lighting.ClockTime
	local cands: { { s: Slot, d: number } } = {}
	local cx, cz = f.X // CELL, f.Z // CELL
	local reach = math.ceil(KEEP / CELL)
	for i = -reach, reach do
		for j = -reach, reach do
			local list = grid[Vector3.new(cx + i, 0, cz + j)]
			if list then
				for _, s in list do
					local d = (s.pos - f).Magnitude
					local limit = if activeSet[s] then KEEP else RADIUS
					if d < limit and present(s, clock) then
						if not (s.kind == "sit" and not activeSet[s] and (function()
							local seat = seatAt(s.pos)
							return seat ~= nil and seat.Occupant ~= nil
						end)()) then
							table.insert(cands, { s = s, d = d })
						end
					end
				end
			end
		end
	end
	for _, s in walkers do
		local p = walkerPos(s, now)
		s.pos = p
		local d = (p - f).Magnitude
		local limit = if activeSet[s] then KEEP else RADIUS
		if d < limit and (activeSet[s] or present(s, clock)) then
			table.insert(cands, { s = s, d = d })
		end
	end
	for _, c in cands do
		-- people out on the streets matter more than those indoors; shown ones win ties so the set does not flicker
		c.d = c.d * (WEIGHT[c.s.kind] or 1) * (if c.s.tag == "inside" or c.s.tag == "home" then 1.3 else 1)
			- (if activeSet[c.s] then 15 else 0)
	end
	table.sort(cands, function(a, b)
		return a.d < b.d
	end)
	local want: { [Slot]: boolean } = {}
	for i = 1, math.min(CAP, #cands) do
		want[cands[i].s] = true
	end
	for i = #active, 1, -1 do
		local s = active[i]
		local seatTaken = s.seat and s.seat.Occupant ~= nil
		if not want[s] or seatTaken then
			despawn(s)
			activeSet[s] = nil
			table.remove(active, i)
		end
	end
	local spawned = 0
	for s in want do
		if not activeSet[s] and spawned < 6 then
			spawnSlot(s)
			activeSet[s] = true
			table.insert(active, s)
			spawned += 1
		end
	end
end

local function strike(s: Slot)
	if LOW or not s.model then
		return
	end
	local m = s.model
	local hammer = m:FindFirstChild("Hammer") :: Model?
	local g = hammer and hammer.PrimaryPart
	if not g then
		return
	end
	local e = g:FindFirstChild("Sparks") :: ParticleEmitter?
	if not e then
		local a = Instance.new("Attachment")
		a.Name = "SparkPoint"
		a.Position = Vector3.new(0, 2.2, 0)
		a.Parent = g
		local pe = Instance.new("ParticleEmitter")
		pe.Name = "Sparks"
		pe.Enabled = false
		pe.Color = ColorSequence.new(Color3.fromRGB(255, 214, 140), Color3.fromRGB(255, 110, 40))
		pe.LightEmission = 1
		pe.Size = NumberSequence.new(0.12, 0)
		pe.Lifetime = NumberRange.new(0.25, 0.5)
		pe.Speed = NumberRange.new(8, 16)
		pe.SpreadAngle = Vector2.new(70, 70)
		pe.Acceleration = Vector3.new(0, -40, 0)
		pe.Drag = 2
		pe.Parent = a
		e = pe
	end
	(e :: ParticleEmitter):Emit(10)
end

local moves: { BasePart } = {}
local frames: { CFrame } = {}
local frameCost, frameCount = 0, 0
RunService.RenderStepped:Connect(function(dt: number)
	local t0 = os.clock()
	local now = workspace:GetServerTimeNow()
	local clockNow = os.clock()
	local f = focus()
	table.clear(moves)
	table.clear(frames)
	for _, s in active do
		local root = s.root
		if not root then
			continue
		end
		if s.route then
			local p, dir, moving = walkerPos(s, now)
			local target = s.curYaw
			if dir and dir.Magnitude > 0.01 then
				local flatDir = Vector3.new(dir.X, 0, dir.Z)
				if flatDir.Magnitude > 0.01 then
					target = math.atan2(-flatDir.X, -flatDir.Z)
				end
			end
			local diff = (target - s.curYaw + math.pi) % (2 * math.pi) - math.pi
			s.curYaw += diff * math.min(1, dt * 7)
			local y = p.Y
			if (p - f).Magnitude < RAY_RANGE then
				local hit = workspace:Raycast(p + Vector3.new(0, 2.6, 0), Vector3.new(0, -6, 0), rayParams)
				if hit then
					y = hit.Position.Y
				end
			end
			s.y = if s.y then s.y + (y - s.y) * math.min(1, dt * 14) else y
			table.insert(moves, root)
			table.insert(frames, rootCFrame(s, Vector3.new(p.X, s.y :: number, p.Z), s.curYaw))
			play(s, if moving then "walk" else "idle", 0.3)
			if moving and s.tracks and s.tracks.walk then
				s.tracks.walk:AdjustSpeed((s.route :: Route).speed / WALK_ANIM_SPEED * 1.6)
			end
		else
			local kind = s.kind
			if s.talkUntil > clockNow and kind ~= "sit" and kind ~= "bench" and kind ~= "fisher" then
				-- turn to face the player while talking
				local d = f - root.Position
				local target = math.atan2(-d.X, -d.Z)
				local diff = (target - s.curYaw + math.pi) % (2 * math.pi) - math.pi
				s.curYaw += diff * math.min(1, dt * 6)
				table.insert(moves, root)
				table.insert(frames, rootCFrame(s, s.pos, s.curYaw))
				if talking ~= s or (f - root.Position).Magnitude > 16 then
					s.talkUntil = 0
					if talking == s then
						closeTalk()
					end
				end
			elseif math.abs(s.curYaw - s.yaw) > 0.01 and kind ~= "sit" and kind ~= "bench" and kind ~= "fisher" then
				local diff = (s.yaw - s.curYaw + math.pi) % (2 * math.pi) - math.pi
				s.curYaw += diff * math.min(1, dt * 3)
				table.insert(moves, root)
				table.insert(frames, rootCFrame(s, s.pos, s.curYaw))
			end
			if (kind == "smith" or kind == "spar" or (kind == "trainee" and s.hash > 0.4)) and clockNow >= s.nextBeat then
				local near = (root.Position - f).Magnitude < 70
				if kind == "smith" then
					once(s, "slash", 0.8)
					s.nextBeat = clockNow + 1.3 + s.hash * 0.6
					if near then
						task.delay(0.28, strike, s)
					end
				else
					once(s, if s.hash > 0.5 and kind == "spar" then "lunge" else "slash")
					s.nextBeat = clockNow + 1.1 + s.hash * 0.5
				end
			end
			if (kind == "keeper" or kind == "stall" or kind == "guard" or kind == "watcher" or s.named) and kind ~= "sit" then
				local d = (root.Position - f).Magnitude
				if d < 10 and clockNow - s.waved > 40 then
					s.waved = clockNow
					once(s, if kind == "guard" then "point" else "wave")
				end
			end
		end
	end
	if #moves > 0 then
		workspace:BulkMoveTo(moves, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	frameCost += os.clock() - t0
	frameCount += 1
end)

task.spawn(function()
	while true do
		local t0 = os.clock()
		schedule()
		-- local-only readouts for profiling; the server never sees them
		workspace:SetAttribute("NpcScheduleMs", math.floor((os.clock() - t0) * 100000) / 100)
		workspace:SetAttribute("NpcActive", #active)
		if frameCount > 0 then
			workspace:SetAttribute("NpcFrameMs", math.floor(frameCost / frameCount * 100000) / 100)
			frameCost, frameCount = 0, 0
		end
		task.wait(0.3)
	end
end)
