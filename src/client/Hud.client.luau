--!strict
-- the sword that holds health, mana and stamina, the minimap, the dot cursor, the guide trail and the screen edges
-- how it looks and why: docs/UI_STYLE.md
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared.Net)
local Features = require(Shared.Features)
local Map = require(Shared.Data.MapLayout)
local Races = require(Shared.Data.Races)
local Guide = require(Shared.Rules.Guide)
local HudLayout = require(Shared.Rules.HudLayout)
local Marks = require(Shared.Rules.Marks)
local Flinch = require(Shared.Rules.Flinch)
local Place = require(Shared.Rules.Place)
local Route = require(Shared.Rules.Route)
local Progression = require(Shared.Rules.Progression)
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local MapImage = require(script.Parent:WaitForChild("MapImage"))
local MapStamp = require(script.Parent:WaitForChild("MapStamp"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local player = Players.LocalPlayer
local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)

-- the sword: the stone in its pommel is your race and holds your level, the blade is your health, and mana and
-- stamina are the two bevels under it. Each is shorter than the one above, so together they taper to an edge
local swordGui = Theme.screen("Vitals", 3, { ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets })
local sword = make("Frame", { Name = "Sword", BackgroundTransparency = 1 }, swordGui)
local swordScale = make("UIScale", {}, sword)
local LONG = 300
local GRIP = 46
-- under this share of health the blade is chipped and red
local LOW = 0.3

local function edge(name: string, y: number, height: number, length: number, colour: Color3, hold: boolean?)
	local steel = Theme.strip(sword, {
		Name = name,
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = Theme.steel,
		Position = UDim2.fromOffset(GRIP - 2, y),
		Size = UDim2.new(1, -(LONG - length) - GRIP, 0, height + 3),
	})
	local track = Theme.strip(steel, {
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = Theme.deep,
		Position = UDim2.fromScale(0, 0.5),
		Size = UDim2.new(1, 0, 0, height),
		ZIndex = 2,
	})
	-- the pale part shows what was just lost
	local lag = Theme.strip(track, { BackgroundColor3 = Theme.white, Size = UDim2.fromScale(1, 1), ZIndex = 2 })
	local fill = Theme.strip(track, { BackgroundColor3 = colour, Size = UDim2.fromScale(1, 1), ZIndex = 3 })
	if height > 5 then
		-- the light that runs along the back of a blade
		make("Frame", {
			BackgroundColor3 = Theme.white,
			BackgroundTransparency = 0.62,
			BorderSizePixel = 0,
			Size = UDim2.fromScale(1, 0.34),
			ZIndex = 2,
		}, fill)
	end
	local shown, drawn, lagged, before = 1, -1, -1, 1
	local from, since = 1, 0
	local function set(strip: Frame, ratio: number)
		strip.Visible = ratio > 0.004
		strip.Size = UDim2.fromScale(ratio, 1)
	end
	return function(ratio: number, dt: number)
		ratio = math.clamp(ratio, 0, 1)
		if ratio < before - 0.002 then
			from, since = shown, 0
		end
		before = ratio
		since += dt
		if ratio >= shown then
			shown = ratio
		elseif hold then
			-- the lost piece stands still for a moment before it runs out, or a quick look would miss it
			shown = ratio + math.max(0, from - ratio) * Flinch.chunk(since)
		else
			shown = math.max(ratio, shown - dt * 0.7)
		end
		if ratio ~= drawn then
			drawn = ratio
			set(fill, ratio)
		end
		if shown ~= lagged then
			lagged = shown
			set(lag, shown)
		end
	end,
		fill,
		steel,
		track
end
local setHealth, healthFill, healthSteel, healthTrack = edge("Health", 12, 17, LONG, Theme.health, true)
-- mana only pays for skills, which are in the lab while the main game has no combat
local setMana = if Features.Combat then edge("Mana", 26, 7, LONG - 34, Theme.mana) else nil
local setStamina, staminaFill = edge("Stamina", if Features.Combat then 34 else 27, 4, LONG - 62, Theme.stamina)

local healthText = Theme.text(healthSteel, {
	Position = UDim2.fromOffset(10, 0),
	Size = UDim2.new(1, -20, 1, 0),
	TextColor3 = Theme.white,
	TextSize = 15,
	ZIndex = 5,
})
Theme.outline(healthText)
-- chips in the steel: low health reads without its colour too
local chips: { Frame } = {}
for i, at in { 0.34, 0.52, 0.71, 0.86 } do
	chips[i] = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundColor3 = Theme.deep,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(at, if i % 2 == 0 then 0 else 1),
		Rotation = 45,
		Size = UDim2.fromOffset(8, 8),
		Visible = false,
		ZIndex = 4,
	}, healthTrack)
end
-- what the last blows took, at the place where the blade broke off
local lost = Theme.text(healthTrack, {
	Name = "Lost",
	AnchorPoint = Vector2.new(0.5, 1),
	Size = UDim2.fromOffset(80, 24),
	TextColor3 = Color3.fromRGB(255, 122, 104),
	TextSize = 21,
	TextXAlignment = Enum.TextXAlignment.Center,
	Visible = false,
	ZIndex = 6,
})
Theme.outline(lost, 2)

-- the guard, with a point at both ends like the ones on the notice boards of Aster
local guard = make("Frame", {
	AnchorPoint = CENTRE,
	BackgroundColor3 = Theme.steel,
	BorderSizePixel = 0,
	Position = UDim2.fromOffset(GRIP - 3, 21),
	Size = UDim2.fromOffset(4, 34),
	ZIndex = 4,
}, sword)
Theme.diamond(guard, UDim2.fromScale(0.5, 0), 7, Theme.steel)
Theme.diamond(guard, UDim2.fromScale(0.5, 1), 7, Theme.steel)
local gem = Theme.diamond(sword, UDim2.fromOffset(21, 21), 40, Theme.chart, 5)
Theme.border(gem, Theme.steel, 2)
local gemLine = make("Frame", {
	AnchorPoint = CENTRE,
	BackgroundTransparency = 1,
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.new(1, -7, 1, -7),
}, gem)
Theme.border(gemLine, Theme.white, 1).Transparency = 0.55
local levelText = Theme.text(sword, {
	AnchorPoint = CENTRE,
	Position = UDim2.fromOffset(21, 21),
	Size = UDim2.fromOffset(40, 24),
	Text = "1",
	TextColor3 = Theme.white,
	TextSize = 18,
	TextXAlignment = Enum.TextXAlignment.Center,
	ZIndex = 6,
})
Theme.outline(levelText)
-- experience is a hairline under the grip side of the blade, it matters between fights and not in them
local xpFill = make("Frame", {
	Name = "Xp",
	BackgroundColor3 = Theme.gold,
	BorderSizePixel = 0,
	Position = UDim2.fromOffset(GRIP + 4, if Features.Combat then 40 else 33),
	Size = UDim2.fromOffset(0, 2),
}, sword)

local function raceStone()
	local race = Races[(player:GetAttribute("Race") or "") :: string]
	local c = race and race.colour
	gem.BackgroundColor3 = if c then Color3.fromRGB(c[1], c[2], c[3]) else Theme.chart
end
player:GetAttributeChangedSignal("Race"):Connect(raceStone)
raceStone()

-- minimap, a cut corner of the survey sheet: double frame, north mark, the name of the place on a strip
local gui = Theme.screen("Hud", 3)
local SIZE, VIEW = HudLayout.MAP, 130 -- pixels across, studs from centre to edge
local SCALE = SIZE / (VIEW * 2)
local chart = make("Frame", { Name = "Minimap", BackgroundTransparency = 1, Size = UDim2.fromOffset(SIZE, SIZE) }, gui)
local chartScale = make("UIScale", {}, chart)
local clip = make("Frame", {
	Size = UDim2.fromScale(1, 1),
	BackgroundColor3 = Theme.night,
	BorderSizePixel = 0,
	ClipsDescendants = true,
}, chart)
Theme.border(clip, Theme.night, 3)
local rim = make("Frame", {
	BackgroundTransparency = 1,
	Position = UDim2.fromOffset(3, 3),
	Size = UDim2.new(1, -6, 1, -6),
	ZIndex = 3,
}, chart)
Theme.border(rim, Theme.panel, 1.2)
local scroll = MapImage.minimap(clip, SCALE, SIZE)
-- fields, ferries and camps. They move as one, so a step costs a single write
local marks = make("Frame", { Name = "Marks", BackgroundTransparency = 1, ZIndex = 2 }, clip)
local signs: { { mark: Marks.Mark, reach: number, frame: Frame } } = {}
for _, mark in Marks.places do
	local at = UDim2.fromOffset(mark.x * SCALE, mark.z * SCALE)
	local across = if mark.r then mark.r * 2 * SCALE else 18
	local frame = if mark.r
		then MapStamp.field(marks, mark.kind, at, across, 1)
		else MapStamp.sign(marks, mark.kind, at, across, 2)
	if frame then
		frame.Visible = false
		table.insert(signs, { mark = mark, reach = VIEW + across / SCALE / 2, frame = frame })
	end
end
-- the gold sign lies over the dark one when it is where you are sent
local goalSign: Frame? = nil
local goalMark: Marks.Mark? = nil
local givers: { Marks.Giver } = {}
local giverStones: { Frame } = {}
local north = Theme.diamond(chart, UDim2.new(0.5, 0, 0, 2), 22, Theme.night, 4)
Theme.border(north, Theme.panel, 1.2)
local northLetter = Theme.text(chart, {
	AnchorPoint = CENTRE,
	Position = UDim2.new(0.5, 0, 0, 2),
	Size = UDim2.fromOffset(20, 16),
	Text = "N",
	TextColor3 = Theme.white,
	TextSize = 13,
	TextXAlignment = Enum.TextXAlignment.Center,
	ZIndex = 5,
})
local place = Theme.text(gui, {
	Name = "Place",
	Size = UDim2.fromOffset(240, 18),
	TextColor3 = Theme.white,
	TextSize = 15,
	TextTruncate = Enum.TextTruncate.AtEnd,
})
Theme.outline(place)

local function dot(colour: Color3, size: number, z: number, square: boolean?): Frame
	local d = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundColor3 = colour,
		BorderSizePixel = 0,
		Rotation = if square then 45 else 0,
		Size = UDim2.fromOffset(size, size),
		Visible = false,
		ZIndex = z,
	}, chart)
	if not square then
		make("UICorner", { CornerRadius = UDim.new(1, 0) }, d)
	end
	make("UIStroke", { Color = Theme.deep, Thickness = 1 }, d)
	return d
end
local pools: { [string]: { Frame } } = { mob = {}, npc = {}, player = {} }
-- enemies are square, people are round, so the two can be told apart without the colour
local STYLE: { [string]: { any } } = {
	mob = { Theme.danger, 7, true },
	npc = { Theme.panel, 7, false },
	player = { Theme.mana, 8, false },
}
-- you: a small blade that points where you look
local me = make("Frame", {
	AnchorPoint = CENTRE,
	BackgroundTransparency = 1,
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(20, 20),
	ZIndex = 5,
}, chart)
for _, layer in { { 4, Theme.deep }, { 0, Theme.white } } :: { any } do
	local grow, tone = layer[1], layer[2]
	Theme.diamond(me, UDim2.fromOffset(10, 6), 11 + grow, tone)
	make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0),
		BackgroundColor3 = tone,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(10, 6),
		Size = UDim2.fromOffset(4 + grow / 2, 11 + grow / 2),
	}, me)
end
local goalDot = dot(Theme.gold, 10, 4, true)

local function arrange()
	local compact, touch = Theme.phone(), Theme.touch()
	swordScale.Scale = if compact then 1 else Theme.hudScale() * 0.95
	-- the menu takes 275 px at the right edge of a phone, the blade starts at 180 and its point needs 9
	local short = math.clamp(Theme.view().X - 275 - 180 - 13 - GRIP, 110, 162)
	sword.Size = UDim2.fromOffset((if compact then short else LONG) + GRIP, 44)
	place.Size = UDim2.fromOffset(240, 18)
	if compact then
		-- beside Roblox's own buttons, which end 164 px from the left
		sword.AnchorPoint, sword.Position = Vector2.zero, UDim2.fromOffset(180, 8)
		chart.AnchorPoint, chart.Position = Vector2.zero, UDim2.fromOffset(6, 10)
		chartScale.Scale = 66 / SIZE
		place.AnchorPoint, place.Position = Vector2.zero, UDim2.fromOffset(6, 80)
		place.TextXAlignment = Enum.TextXAlignment.Left
	elseif touch then
		-- the thumbs hold the lower corners of a tablet
		sword.AnchorPoint, sword.Position = Vector2.new(0.5, 1), UDim2.new(0.5, 0, 1, -20)
		chart.AnchorPoint, chart.Position = Vector2.zero, UDim2.fromOffset(16, 20)
		-- a small tablet is hardly larger than a phone
		local small = Theme.view().Y < 700
		chartScale.Scale = if small then 0.7 else 1
		place.AnchorPoint, place.Position = Vector2.zero, UDim2.fromOffset(16, 26 + SIZE * chartScale.Scale)
		place.TextXAlignment = Enum.TextXAlignment.Left
	else
		local view = Theme.view()
		local at, floor = HudLayout.keys(view.X, view.Y), view.Y - HudLayout.BAR
		swordScale.Scale = at.swordScale
		sword.Size = UDim2.fromOffset(at.swordLong, HudLayout.SWORD_HIGH)
		sword.AnchorPoint, sword.Position = Vector2.new(0, 1), UDim2.new(0, at.sword.x, 1, -12)
		chart.AnchorPoint, chart.Position = Vector2.zero, UDim2.new(0, at.map.x, 1, at.map.y - floor)
		chartScale.Scale = at.scale
		place.AnchorPoint, place.Position = Vector2.zero, UDim2.new(0, at.place.x, 1, at.place.y - floor)
		place.Size = UDim2.fromOffset(at.place.w, at.place.h)
		place.TextXAlignment = Enum.TextXAlignment.Left
	end
end
Theme.onDevice(function()
	arrange()
	-- on a small chart the stone alone points north, the letter would be too small to read
	northLetter.Visible = chartScale.Scale >= 1
end)
player:GetAttributeChangedSignal("UIOpen"):Connect(function()
	local open = player:GetAttribute("UIOpen") == true
	-- on a phone a window needs the room, elsewhere the hud stays behind the shade
	ScreenClear.set(gui, not (open and Theme.compact()))
end)

-- the edges of the screen for low health and level ups. They end well before the middle, where enemies are
local fx = Theme.screen("ScreenEffects", 1, { ScreenInsets = Enum.ScreenInsets.None })
local edges: { Frame } = {}
for _, side in { { 0, 0, 1, 0.16, 90 }, { 0, 0.84, 1, 0.16, 270 }, { 0, 0, 0.11, 1, 0 }, { 0.89, 0, 0.11, 1, 180 } } do
	local e = make("Frame", {
		Position = UDim2.fromScale(side[1], side[2]),
		Size = UDim2.fromScale(side[3], side[4]),
		BorderSizePixel = 0,
		BackgroundColor3 = Theme.danger,
		BackgroundTransparency = 1,
	}, fx)
	make("UIGradient", {
		Rotation = side[5],
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }),
	}, e)
	table.insert(edges, e)
end
local tint, tintColour = 0, Theme.danger
local function flash(colour: Color3, strength: number)
	tint, tintColour = math.max(tint, strength), colour
end

local cursorGui = Theme.screen("Cursor", 20, { ScreenInsets = Enum.ScreenInsets.None })
local cursor = make("Frame", {
	AnchorPoint = CENTRE,
	Size = UDim2.fromOffset(7, 7),
	BackgroundColor3 = Theme.white,
	BorderSizePixel = 0,
}, cursorGui)
make("UICorner", { CornerRadius = UDim.new(1, 0) }, cursor)
make("UIStroke", { Color = Theme.deep, Thickness = 1.5, Transparency = 0.25 }, cursor)

-- guide: chevrons along the road and a marker over the destination
local trail = make("Folder", { Name = "GuideTrail" }, workspace)
local function chevron(): { BasePart }
	local arms = {}
	for _ = 1, 2 do
		table.insert(
			arms,
			make("Part", {
				Anchored = true,
				CanCollide = false,
				CanQuery = false,
				CanTouch = false,
				CastShadow = false,
				Material = Enum.Material.Neon,
				-- neon burns the theme's gold out to a hard yellow, a third less of it stays gold
				Color = Theme.gold:Lerp(Color3.new(), 0.35),
				Size = Vector3.new(0.35, 0.12, 2),
				Transparency = 1,
			}, trail)
		)
	end
	return arms
end
local chevrons = {}
for i = 1, 12 do
	chevrons[i] = chevron()
end
local beacon = make(
	"Part",
	{ Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one },
	trail
)
local board = make(
	"BillboardGui",
	{ Size = UDim2.fromOffset(180, 46), AlwaysOnTop = true, StudsOffsetWorldSpace = Vector3.new(0, 9, 0) },
	beacon
)
local boardText = Theme.text(board, {
	Size = UDim2.fromScale(1, 1),
	TextColor3 = Theme.white,
	TextSize = 16,
	TextXAlignment = Enum.TextXAlignment.Center,
})
Theme.outline(boardText)

local character: Progression.Profile? = nil
local goal: Guide.Target? = nil
local path: { { number } } = {}

local function floorAt(x: number, z: number): number
	return math.max(Map.height(x, z), Map.GROUND)
end

local function replan()
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (character and root) then
		return
	end
	-- the guide only leads through the quest chain
	goal = if Features.Quests then Guide.target(character, root.Position.X, root.Position.Z) else nil
	if player:GetAttribute("Training") then
		goal = nil
	end
	path = if goal then Route.find(root.Position.X, root.Position.Z, goal.x, goal.z) else {}
	-- the place markers leave the quest destination to the quest beacon
	local mark = if goal then Marks.signAt(goal.x, goal.z) else nil
	for _, giver in givers do
		if goal and giver.x == goal.x and giver.z == goal.z then
			mark = nil
		end
	end
	if mark ~= goalMark then
		if goalSign then
			goalSign:Destroy()
		end
		goalMark = mark
		goalSign = if mark
			then MapStamp.sign(marks, mark.kind, UDim2.fromOffset(mark.x * SCALE, mark.z * SCALE), 18, 3, true)
			else nil
	end
	player:SetAttribute("Goal", if goal then Vector3.new(goal.x, 0, goal.z) else nil)
end

local lastLevel: number? = nil
local lastRace: string? = nil
Net.event("ProfileChanged").OnClientEvent:Connect(function(snapshot)
	character = snapshot.character
	givers = if Features.Quests then Marks.givers(snapshot.character) else {}
	for _, stone in giverStones do
		stone:Destroy()
	end
	table.clear(giverStones)
	for _, giver in givers do
		local at = UDim2.fromOffset(giver.x * SCALE, giver.z * SCALE)
		table.insert(giverStones, MapStamp.giver(marks, at, 17, 4, giver.ready, giver.beside))
	end
	local p = snapshot.character :: Progression.Profile
	levelText.Text = tostring(p.level)
	local ratio = math.clamp(p.xp / Progression.xpToNext(p.level), 0, 1)
	xpFill.Size = UDim2.new(ratio, -ratio * (GRIP + 80), 0, 2)
	-- another race has a level of its own, that is no level up
	if lastLevel and p.level > lastLevel and p.race == lastRace then
		TopLine.moment({
			kind = "level",
			key = "level",
			text = `Level {p.level}`,
			colour = Theme.gold,
			seconds = 2.2,
			began = function()
				flash(Theme.gold, 0.9)
				Sfx.play("level_up")
			end,
		})
	end
	lastLevel, lastRace = p.level, p.race
	replan()
end)
task.spawn(function()
	local ready = Net.event("Ready")
	while not character do
		ready:FireServer()
		task.wait(2)
	end
end)

local lastHealth, lastMax = 100, 100
local lostSum, lostTil, struckAt = 0, 0, -1
local slow = 0
local function place3(name: string, list: { Vector3 }, from: Vector3)
	local pool = pools[name]
	local used = 0
	for _, position in list do
		local dx, dz = (position.X - from.X) * SCALE, (position.Z - from.Z) * SCALE
		if dx * dx + dz * dz < (SIZE / 2 - 5) ^ 2 then
			used += 1
			local d = pool[used]
			if not d then
				d = dot(STYLE[name][1], STYLE[name][2], 3, STYLE[name][3])
				pool[used] = d
			end
			d.Position = UDim2.fromOffset(SIZE / 2 + dx, SIZE / 2 + dz)
			d.Visible = true
		end
	end
	for i = used + 1, #pool do
		pool[i].Visible = false
	end
end

local placeUntil = 0
-- the arms all start hidden; the walk below is skipped while there is no goal and they are still hidden
local chevronsHidden = true

-- properties below are only written when the value differs, so an unchanged HUD costs no writes
RunService.PreRender:Connect(function(dt: number)
	local mouse = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	if cursor.Visible ~= mouse then
		cursor.Visible = mouse
	end
	if UserInputService.MouseIconEnabled ~= not mouse then
		UserInputService.MouseIconEnabled = not mouse
	end
	if mouse then
		local held = UserInputService.MouseBehavior == Enum.MouseBehavior.LockCenter
		local at = if held then workspace.CurrentCamera.ViewportSize / 2 else UserInputService:GetMouseLocation()
		cursor.Position = UDim2.fromOffset(at.X, at.Y)
	end

	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (root and hum) then
		return
	end
	local position, look = root.Position, root.CFrame.LookVector
	scroll(position.X, position.Z)
	marks.Position = UDim2.new(0.5, -position.X * SCALE, 0.5, -position.Z * SCALE)
	me.Rotation = math.deg(math.atan2(look.X, -look.Z))

	setHealth(hum.Health / math.max(hum.MaxHealth, 1), dt)
	local words = `{math.ceil(hum.Health)} / {math.floor(hum.MaxHealth)}`
	if healthText.Text ~= words then
		healthText.Text = words
	end
	if setMana then
		setMana(Theme.number(player, "Mana", 100) / math.max(Theme.number(player, "MaxMana", 100), 1), dt)
	end
	local breath = math.clamp(Theme.number(player, "Stamina", 100) / 100, 0, 1)
	setStamina(breath, dt)
	-- under a quarter there is no breath left for a roll
	local tired = if breath < 0.25 then Theme.danger else Theme.stamina
	if staminaFill.BackgroundColor3 ~= tired then
		staminaFill.BackgroundColor3 = tired
	end

	-- the wash over the edges of the screen for a blow is HurtView's, here the blade itself tells it
	local now = os.clock()
	local share = hum.Health / math.max(hum.MaxHealth, 1)
	if hum.Health < lastHealth - 0.5 and hum.MaxHealth == lastMax then
		lostSum = (if now < lostTil then lostSum else 0) + lastHealth - hum.Health
		lostTil = now + 0.9
		lost.Text = `-{math.max(1, math.round(lostSum))}`
		struckAt = now
	end
	lastHealth, lastMax = hum.Health, hum.MaxHealth
	if now < lostTil then
		lost.Visible = true
		lost.Position = UDim2.new(math.clamp(share, 0.08, 0.95), 0, 0, if Theme.phone() then 74 else -5)
	elseif lost.Visible then
		lost.Visible = false
	end
	local low = hum.Health > 0 and share < LOW
	local beat = if GuiService.ReducedMotionEnabled then 0 else math.sin(now * 5)
	local blow = math.clamp(1 - (now - struckAt) / 0.35, 0, 1)
	healthSteel.BackgroundColor3 = Theme.steel:Lerp(Theme.danger, math.max(blow, if low then 0.7 + beat * 0.3 else 0))
	healthFill.BackgroundColor3 = if low then Theme.danger:Lerp(Theme.white, 0.12 + beat * 0.12) else Theme.health
	if chips[1].Visible ~= low then
		for _, chip in chips do
			chip.Visible = low
		end
	end
	tint = math.max(0, tint - dt * 1.4)
	local strength = if low then math.max(tint, 0.35 + beat * 0.12) else tint
	local edgeColour = if low and tint < 0.05 then Theme.danger else tintColour
	local edgeClear = 1 - strength * 0.75
	for _, band in edges do
		if band.BackgroundColor3 ~= edgeColour then
			band.BackgroundColor3 = edgeColour
		end
		if band.BackgroundTransparency ~= edgeClear then
			band.BackgroundTransparency = edgeClear
		end
	end

	slow += dt
	if slow > 0.2 then
		slow = 0
		replan()
		local label = Place.label(position.X, position.Z)
		if place.Text ~= label then
			place.Text, placeUntil = label, os.clock() + 5
		end
		-- a phone has no room to say all the time where you are, only when it changes
		place.Visible = not Theme.phone() or os.clock() < placeUntil
		local mobs, npcs, others = {}, {}, {}
		local folder = workspace:FindFirstChild("Mobs")
		for _, model in if folder then folder:GetChildren() else {} do
			local body = model:FindFirstChild("HumanoidRootPart") :: BasePart?
			-- only what is close enough to matter
			if body and (body.Position - position).Magnitude < 90 then
				table.insert(mobs, body.Position)
			end
		end
		for id, spot in Map.npcs do
			local stone = Marks.signAt(spot[1], spot[2]) ~= nil
			for _, giver in givers do
				stone = stone or giver.npc == id
			end
			if not stone then
				table.insert(npcs, Vector3.new(spot[1], 0, spot[2]))
			end
		end
		for _, sign in signs do
			local near = math.abs(sign.mark.x - position.X) < sign.reach
				and math.abs(sign.mark.z - position.Z) < sign.reach
			if sign.frame.Visible ~= near then
				sign.frame.Visible = near
			end
		end
		for _, other in Players:GetPlayers() do
			local body = other ~= player
				and other.Character
				and other.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if body then
				table.insert(others, body.Position)
			end
		end
		place3("mob", mobs, position)
		place3("npc", npcs, position)
		place3("player", others, position)
	end

	if goal then
		local offset = Vector2.new(goal.x - position.X, goal.z - position.Z)
		local distance = offset.Magnitude
		local reach = SIZE / 2 - 6
		local shown = offset * SCALE
		if shown.Magnitude > reach then
			shown = shown.Unit * reach
		end
		goalDot.Position = UDim2.fromOffset(SIZE / 2 + shown.X, SIZE / 2 + shown.Y)
		-- the stone of the person you are sent to is the goal already
		local close = distance * SCALE < reach
		local met = goalMark ~= nil and close
		for _, giver in givers do
			met = met or (giver.x == goal.x and giver.z == goal.z and close)
		end
		goalDot.Visible = not met
		beacon.Position = Vector3.new(goal.x, floorAt(goal.x, goal.z), goal.z)
		boardText.Text = `{goal.label}\n{math.floor(distance * 0.28)} m`
		board.Enabled = distance > 14
	else
		goalDot.Visible, board.Enabled = false, false
	end

	-- walk the path, dropping a chevron every few studs ahead of the player
	local spacing, phase = 7, (os.clock() * 9) % 7
	local index, travelled, wanted = 1, 0, 6 + phase
	if path[1] then
		path[1] = { position.X, position.Z }
	end
	if not goal and chevronsHidden then
		return
	end
	chevronsHidden = not goal
	local eye = workspace.CurrentCamera.CFrame.Position
	for n, arms in chevrons do
		local shownAt: CFrame? = nil
		while goal and index < #path do
			local a, b = path[index], path[index + 1]
			local seg = Vector2.new(b[1] - a[1], b[2] - a[2])
			local length = seg.Magnitude
			if wanted <= travelled + length and length > 0 then
				local p = Vector2.new(a[1], a[2]) + seg.Unit * (wanted - travelled)
				local here = Vector3.new(p.X, floorAt(p.X, p.Y) + 0.45, p.Y)
				if (p - Vector2.new(goal.x, goal.z)).Magnitude > 7 then
					shownAt = CFrame.lookAt(here, here + Vector3.new(seg.X, 0, seg.Y))
				end
				break
			end
			travelled += length
			index += 1
		end
		for i, arm in arms do
			local side = if i == 1 then -1 else 1
			local clear = 1
			if shownAt then
				-- one right before the camera would lie across the screen, and the last ones run out softly
				local near = math.clamp(((shownAt.Position - eye).Magnitude - 9) / 7, 0, 1)
				local far = math.clamp((#chevrons + 1 - n - phase / spacing) / 4, 0, 1)
				clear = 1 - 0.75 * near * far
			end
			if arm.Transparency ~= clear then
				arm.Transparency = clear
			end
			if shownAt then
				arm.CFrame = shownAt * CFrame.new(side * 0.62, 0, 0) * CFrame.Angles(0, side * math.rad(42), 0)
			end
		end
		wanted += spacing
	end
end)
