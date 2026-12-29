--!strict
-- K: the skill tree. Your race grows in the middle, others stand grey beside it where the window has room for them.
-- A tree starts at the bottom and ends in a god, everything above your rank is still in the dark.
-- Rules/TreeView says where everything goes in a window of any shape; `arrange` puts it there
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
-- combat is built in the lab for now (lab/README.md)
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Net = require(Shared.Net)
local KitIndex = require(Shared.Data.KitIndex)
local Mobs = require(Shared.Data.Mobs)
local Moves = require(Shared.Data.Moves)
local Races = require(Shared.Data.Races)
local Ranks = require(Shared.Data.Ranks)
local Skills = require(Shared.Data.Skills)
local Trees = require(Shared.Data.Trees)
local Combat = require(Shared.Rules.Combat)
local HudLayout = require(Shared.Rules.HudLayout)
local Loadout = require(Shared.Rules.Loadout)
local Progression = require(Shared.Rules.Progression)
local SkillTree = require(Shared.Rules.SkillTree)
local TreeView = require(Shared.Rules.TreeView)
local Theme = require(script.Parent:WaitForChild("Theme"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Art = require(script.Parent:WaitForChild("SkillArt"))
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local MenuBar = require(script.Parent:WaitForChild("MenuBar"))
local PadSign = require(script.Parent:WaitForChild("PadSign"))

local player = Players.LocalPlayer
local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)
local SLOTS = { "Q", "E", "R", "C", "X" }
local SIDE, GAP, WIDE, TALL = TreeView.SIDE, TreeView.GAP, TreeView.WIDE, TreeView.TALL

local WHITE = Color3.new(1, 1, 1)
-- the night side of the survey sheet, gold only for what is learned
local CREAM = Theme.panel
local MUTED = Color3.fromRGB(158, 170, 184)
local GOLD = Theme.gold
local BRONZE = Theme.chart
local NIGHT = Theme.deep
local SLATE = Theme.night
local ASH = Theme.chart
local WARN = Color3.fromRGB(255, 142, 118)

local AMBER, FIRE, ROSE = Color3.fromRGB(206, 150, 40), Color3.fromRGB(226, 104, 36), Color3.fromRGB(198, 56, 110)
local RED, GREEN, BLUE = Color3.fromRGB(196, 62, 52), Color3.fromRGB(64, 156, 78), Color3.fromRGB(52, 118, 206)
local TEAL, VIOLET = Color3.fromRGB(40, 152, 146), Color3.fromRGB(136, 80, 192)
type Look = { icon: Art.Icon, colour: Color3 }
-- the first one a passive has gives it its icon, so the most telling ones come first
local STATS: { { any } } = {
	{ "skillDamage", "star", AMBER, "Skill damage" },
	{ "burnDamage", "flame", FIRE, "Burn, bleed and poison damage" },
	{ "burnDuration", "flame", FIRE, "Burn, bleed and poison time" },
	{ "effect", "star", AMBER, "Effect" },
	{ "execute", "cross", ROSE, "Damage to enemies low on health" },
	{ "lifesteal", "mana", ROSE, "Damage back as health" },
	{ "orbHeal", "orb", TEAL, "Healing from orbs" },
	{ "finisher", "slam", RED, "Last combo hit" },
	{ "comboDamage", "cleave", RED, "Combo damage" },
	{ "critChance", "eye", AMBER, "Critical chance" },
	{ "critDamage", "eye", AMBER, "Critical damage" },
	{ "healthRegen", "health", GREEN, "Health back each second" },
	{ "damageTaken", "shield", GREEN, "Damage taken" },
	{ "maxHealth", "health", GREEN, "Health" },
	{ "cooldown", "clock", VIOLET, "Skill cooldown" },
	{ "moveSpeed", "wing", TEAL, "Walking speed" },
	{ "stamina", "bolt", TEAL, "Stamina" },
	{ "reach", "thrust", VIOLET, "Reach" },
	{ "manaCost", "mana", BLUE, "Mana cost" },
	{ "manaRegen", "mana", BLUE, "Mana back each second" },
	{ "maxMana", "mana", BLUE, "Mana" },
	{ "damage", "swords", AMBER, "Damage" },
}
local FORM_ICONS: { [string]: Art.Icon } = {
	sweep = "cleave",
	rush = "wing",
	lance = "thrust",
	wave = "crescent",
	spikes = "spikes",
	fan = "fan",
	dash = "wing",
	slam = "slam",
	spin = "swirl",
	burst = "star",
	vortex = "swirl",
	rain = "rain",
	meteor = "comet",
}
local SHAPE_ICONS: { [string]: Art.Icon } = { arc = "cleave", line = "thrust", sphere = "slam" }
local ROMAN = { "I", "II", "III", "IV", "V", "VI" }
local EFFECT_WORDS: { [string]: string } = {
	damage = "Damage dealt +",
	haste = "Combo speed +",
	armor = "Damage taken -",
	speed = "Run speed +",
	weaken = "Damage dealt -",
	expose = "Damage taken +",
	slow = "Speed -",
}
local SUMMON_WORDS: { [string]: { string } } = {
	shadow = { "A shadow clone attacks", "shadow clones attack" },
	beast = { "A spirit beast attacks", "spirit beasts attack" },
	turret = { "A turret shoots", "turrets shoot" },
}
local FIELD_WORDS: { [string]: string } = {
	fire = "fire",
	smoke = "smoke",
	rain = "rain",
	spring = "spring",
	plague = "poison cloud",
	song = "song",
	quake = "quake",
	tornado = "tornado",
}
local LASTING: { [string]: string } =
	{ fire = "Burns", shadow = "Bleeds", wild = "Bleeds", dark = "Poisons", spark = "Burns" }

type Node = {
	hold: TextButton,
	scale: UIScale,
	fill: Frame,
	trims: { UIStroke },
	art: Frame?,
	numeral: TextLabel?,
	light: ImageLabel,
	halo: UIStroke,
	owned: boolean,
	badge: TextLabel?,
	label: TextLabel,
	look: Look,
	at: Vector2,
}
type Line = { parent: string, child: string, branch: Art.Branch, spark: Frame }

local character: Progression.Profile? = nil
local selected: string? = nil
local builtFor: string? = nil
local builtOthers = -1
local lastRank: number? = nil
local nodes: { [string]: Node } = {}
local lines: { Line } = {}
local marks: { [string]: { UIStroke } } = {}
local veil: Frame? = nil
local edge: Frame? = nil
local confirming = false

local order: { string } = {}
for id in Races do
	table.insert(order, id)
end
table.sort(order, function(a, b)
	return Races[a].order < Races[b].order
end)

-- dark race colours would not show on a dark screen
local function tintOf(race: string): Color3
	local row = Races[race]
	if not row then
		return MUTED
	end
	local rgb = row.glow or row.colour
	local h, s, v = Color3.fromRGB(rgb[1], rgb[2], rgb[3]):ToHSV()
	return Color3.fromHSV(h, math.min(s, 0.72), math.max(v, 0.9))
end

local function heading(parent: Instance, props: { [string]: any }): TextLabel
	props.TextColor3 = props.TextColor3 or CREAM
	return Theme.text(parent, props)
end

local gui = Theme.screen("SkillTree", 6)
local behind = Theme.screen("SkillSky", 5, { ScreenInsets = Enum.ScreenInsets.None })

---------------------------------------------------------------- the sky behind everything
local sky = make("Frame", {
	BackgroundColor3 = WHITE,
	BorderSizePixel = 0,
	ClipsDescendants = true,
	Size = UDim2.fromScale(1, 1),
	Visible = false,
}, behind)
local skyColour = make("UIGradient", { Rotation = 90 }, sky)
local clouds: { ImageLabel } = {}
for i, spot in { { 0.12, 0.2, 900 }, { 0.5, 0.05, 1100 }, { 0.9, 0.3, 950 }, { 0.3, 0.95, 1000 }, { 0.75, 0.9, 1100 } } do
	clouds[i] = make("ImageLabel", {
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Image = "rbxasset://textures/particles/smoke_main.dds",
		ImageTransparency = 0.86,
		Position = UDim2.fromScale(spot[1], spot[2]),
		Rotation = i * 70,
		Size = UDim2.fromOffset(spot[3], spot[3]),
	}, sky)
end
local random = Random.new(7)
for i = 1, 70 do
	local size = random:NextNumber(1, 3)
	local star = make("Frame", {
		BackgroundColor3 = CREAM,
		BackgroundTransparency = 0.3,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(random:NextNumber(), random:NextNumber()),
		Rotation = 45,
		Size = UDim2.fromOffset(size, size),
	}, sky)
	if i % 3 == 0 and not GuiService.ReducedMotionEnabled then
		local info = TweenInfo.new(
			random:NextNumber(1.2, 3),
			Enum.EasingStyle.Sine,
			Enum.EasingDirection.InOut,
			-1,
			true,
			random:NextNumber(0, 2)
		)
		TweenService:Create(star, info, { BackgroundTransparency = 1 }):Play()
	end
end

local window = make("Frame", {
	Name = "Tree",
	BackgroundTransparency = 1,
	Size = UDim2.fromScale(1, 1),
	Visible = false,
}, gui) :: Frame
Screens.still(window)
window:SetAttribute("Night", true)
-- the title and the buttons stand in Roblox's top bar, so the tree gets all of the height below it
local top = Theme.screen("SkillTop", 6, { ScreenInsets = Enum.ScreenInsets.TopbarSafeInsets })
local strip = make("Frame", {
	Name = "Strip",
	BackgroundTransparency = 1,
	Size = UDim2.fromScale(1, 1),
	Visible = false,
}, top)
local sealHold = make("Frame", {
	AnchorPoint = CENTRE,
	BackgroundTransparency = 1,
	Size = UDim2.fromOffset(1, 1),
}, window)
local sealScale = make("UIScale", {}, sealHold)

-- the picture of a pad button on a badge or a button, see PadSign
local signs: { [Instance]: ImageLabel } = {}
local function padSign(on: GuiObject, size: number)
	signs[on] = make("ImageLabel", {
		Name = "PadSign",
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(size, size),
		ZIndex = 7,
	}, on)
end

local function button(parent: Instance, props: { [string]: any }): TextButton
	local b = make("TextButton", {
		BackgroundColor3 = SLATE,
		BorderSizePixel = 0,
		FontFace = Theme.DISPLAY,
		AutoButtonColor = false,
		TextColor3 = CREAM,
		TextSize = 13,
	})
	for key, value in props do
		b[key] = value
	end
	b.Parent = parent
	Theme.press(b)
	return b
end
-- the gold line around everything you can press
local function trim(parent: Instance, colour: Color3, thick: number): UIStroke
	return make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Color = colour,
		Thickness = thick,
	}, parent)
end

-- a thin line that fades out at both ends, with a diamond in the middle
local function ornament(parent: Instance, y: number, width: number, colour: Color3, layer: number): Frame
	local line = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundColor3 = colour,
		BorderSizePixel = 0,
		Position = UDim2.new(0.5, 0, 0, y),
		Size = UDim2.fromOffset(width, 2),
		ZIndex = layer,
	}, parent)
	make("UIGradient", {
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.3, 0.2),
			NumberSequenceKeypoint.new(0.7, 0.2),
			NumberSequenceKeypoint.new(1, 1),
		}),
	}, line)
	local middle = Art.diamond(line, Vector2.new(width / 2, 1), 9, 1, { BackgroundColor3 = colour })
	middle.ZIndex = layer
	for _, side in { -1, 1 } do
		Art.diamond(line, Vector2.new(width / 2 + side * 14, 1), 5, 1, { BackgroundColor3 = colour })
	end
	return line
end

---------------------------------------------------------------- top: who you are and what is next
local title = heading(strip, {
	TextSize = 23,
	TextTruncate = Enum.TextTruncate.AtEnd,
	Position = UDim2.fromOffset(10, 4),
})
local points = heading(strip, {
	TextColor3 = GOLD,
	TextSize = 16,
	TextTruncate = Enum.TextTruncate.AtEnd,
	Position = UDim2.fromOffset(10, 31),
})

local journey = make("Frame", { BackgroundTransparency = 1, ZIndex = 3 }, strip)
local nextName = heading(journey, {
	TextSize = 18,
	TextXAlignment = Enum.TextXAlignment.Center,
	Size = UDim2.fromScale(1, 1),
})
type Meter = { frame: Frame, fill: Frame, text: TextLabel }
local meters: { Meter } = {}
for i = 1, 3 do
	local frame = make("Frame", {
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = NIGHT,
		BackgroundTransparency = 0.2,
		BorderSizePixel = 0,
		ClipsDescendants = true,
	}, journey)
	trim(frame, BRONZE, 1)
	local fill = make("Frame", { BorderSizePixel = 0, Size = UDim2.fromScale(0, 1) }, frame)
	local text = Theme.text(frame, {
		TextColor3 = CREAM,
		TextSize = 14,
		TextXAlignment = Enum.TextXAlignment.Center,
		Size = UDim2.fromScale(1, 1),
		ZIndex = 2,
	})
	meters[i] = { frame = frame, fill = fill, text = text }
end
local rise = button(strip, {
	Name = "Rise",
	AnchorPoint = CENTRE,
	BackgroundColor3 = GOLD,
	TextColor3 = NIGHT,
	TextSize = 18,
	TextTruncate = Enum.TextTruncate.AtEnd,
})
local riseEdge = trim(rise, WHITE, 2)
if not GuiService.ReducedMotionEnabled then
	TweenService:Create(
		riseEdge,
		TweenInfo.new(0.8, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
		{ Transparency = 0.8 }
	):Play()
end

-- two buttons for testing, never in the published game
local change = button(strip, {
	Name = "ChangeRace",
	Text = "Change race (test)",
	TextSize = 14,
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -184, 0, 4),
	Size = UDim2.fromOffset(140, 23),
})
trim(change, BRONZE, 1)
local maxed = button(strip, {
	Name = "MaxTree",
	Text = "Max everything (test)",
	TextSize = 14,
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -184, 0, 30),
	Size = UDim2.fromOffset(140, 23),
})
trim(maxed, GOLD, 1.5)
maxed.Activated:Connect(function()
	Net.event("DevMaxTree"):FireServer()
end)
local reset = button(strip, { Name = "Reset", AnchorPoint = Vector2.new(1, 0), TextSize = 15 })
trim(reset, BRONZE, 1)
local close = button(strip, {
	Name = "Close",
	AnchorPoint = Vector2.new(1, 0),
	Text = "",
	Position = UDim2.new(1, -8, 0, 7),
	Size = UDim2.fromOffset(44, 44),
})
trim(close, BRONZE, 1)
Glyph.draw(close, "close", 18, CREAM, SLATE)
Screens.closeSign(close, WHITE)

---------------------------------------------------------------- middle: the trees on one sheet that zooms and moves
local view = make("ScrollingFrame", {
	Name = "Lanes",
	Active = true,
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	CanvasSize = UDim2.new(),
	ScrollingDirection = Enum.ScrollingDirection.XY,
	ScrollBarThickness = 4,
	ScrollBarImageColor3 = GOLD,
	ScrollBarImageTransparency = 0.4,
	ElasticBehavior = Enum.ElasticBehavior.Never,
	ZIndex = 2,
	Selectable = false,
}, window) :: ScrollingFrame
local sheet = make("Frame", { Name = "Sheet", BackgroundTransparency = 1 }, view)
local sheetScale = make("UIScale", {}, sheet)
local grove = make("Frame", { Name = "Grove", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, sheet)

local plan = TreeView.plan(954, 706)
local zoom = plan.zoom
local function sheetWide(): number
	return WIDE + plan.others * 2 * (SIDE + GAP)
end
-- the canvas is measured in pixels of the screen, a place on the sheet in its own
local function lookAt(x: number, y: number)
	view.CanvasPosition = Vector2.new(
		TreeView.look(plan.tree.w, sheetWide() * zoom, x * zoom),
		TreeView.look(plan.tree.h, TALL * zoom, y * zoom)
	)
end
local function lookAtSkill(id: string)
	local node = nodes[id]
	if node then
		lookAt(node.at.X + plan.others * (SIDE + GAP), node.at.Y)
	end
end

local zoomButtons: { TextButton } = {}
local function setZoom(to: number)
	local box = plan.tree
	-- what is in the middle stays there
	local middle = (view.CanvasPosition + Vector2.new(box.w, box.h) / 2) / zoom
	zoom = math.clamp(to, plan.fit, math.max(TreeView.CLOSEST, plan.fit))
	local across, down = sheetWide() * zoom, TALL * zoom
	sheetScale.Scale = zoom
	sheet.Size = UDim2.fromOffset(sheetWide(), TALL)
	sheet.Position = UDim2.fromOffset(math.max(0, box.w - across) / 2, math.max(0, box.h - down) / 2)
	view.CanvasSize = UDim2.fromOffset(math.max(across, 0), math.max(down, 0))
	view.ScrollBarThickness = if zoom > plan.fit + 0.001 then 4 else 0
	lookAt(middle.X, middle.Y)
	-- from far away the names are only dust
	for _, node in nodes do
		node.label.Visible = zoom * TreeView.LETTERS >= 11
	end
	for i, b in zoomButtons do
		b.TextTransparency = if (i == 1 and zoom <= plan.fit) or (i == 2 and zoom >= TreeView.CLOSEST) then 0.6 else 0
	end
end
for i, sign in { "-", "+" } do
	local b = button(strip, {
		Name = if i == 1 then "Further" else "Closer",
		AnchorPoint = Vector2.new(1, 0),
		BackgroundTransparency = 0.15,
		Text = sign,
		TextSize = 26,
		Size = UDim2.fromOffset(44, 44),
		ZIndex = 4,
	})
	trim(b, BRONZE, 1)
	zoomButtons[i] = b
	b.Activated:Connect(function()
		local to = if i == 1 then zoom / 1.35 else zoom * 1.35
		-- the last step out shows all of it, the first one in can be read
		if i == 1 and to < math.max(plan.fit * 1.2, TreeView.readable() * 0.95) then
			to = plan.fit
		elseif i == 2 and zoom < TreeView.readable() then
			to = TreeView.readable()
		end
		setZoom(to)
	end)
end

---------------------------------------------------------------- beside or below: the skill you picked
local dock = make("Frame", {
	Name = "Dock",
	Active = true,
	BackgroundColor3 = WHITE,
	BackgroundTransparency = 0.05,
	BorderSizePixel = 0,
	ZIndex = 4,
}, window)
local dockScale = make("UIScale", {}, dock)
local dockColour = make("UIGradient", { Rotation = 0 }, dock)
trim(dock, BRONZE, 1.5)
for _, corner in { { 0, 0 }, { 1, 0 }, { 0, 1 }, { 1, 1 } } do
	local gem = Art.diamond(dock, Vector2.zero, 10, 1, { BackgroundColor3 = BRONZE, ZIndex = 3 })
	gem.Position = UDim2.fromScale(corner[1], corner[2])
end
local sampleLight = Art.glow(dock, UDim2.fromOffset(34, 34), 90, GOLD, 0.6, 1)
local sampleHold = make("Frame", {
	AnchorPoint = CENTRE,
	BackgroundTransparency = 1,
	Position = UDim2.fromOffset(34, 34),
	Size = UDim2.fromOffset(80, 80),
	ZIndex = 2,
}, dock)
make("UIScale", { Scale = 0.62 }, sampleHold)
local sample = make("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, sampleHold)
local name = heading(dock, {
	TextSize = 20,
	TextTruncate = Enum.TextTruncate.AtEnd,
	Position = UDim2.fromOffset(68, 8),
	Size = UDim2.new(1, -74, 0, 24),
})
local kind = Theme.text(dock, {
	TextSize = 14,
	TextTruncate = Enum.TextTruncate.AtEnd,
	Position = UDim2.fromOffset(68, 33),
	Size = UDim2.new(1, -74, 0, 17),
})
local about = Theme.text(dock, { TextColor3 = CREAM, FontFace = Theme.BODY })
local facts = Theme.text(dock, { TextColor3 = CREAM, RichText = true, LineHeight = 1.15 })
-- an attack can have eight lines to say, so they scroll, and the sentence with them
local reader = make("ScrollingFrame", {
	Active = true,
	AutomaticCanvasSize = Enum.AutomaticSize.Y,
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	CanvasSize = UDim2.new(),
	Position = UDim2.fromOffset(14, 66),
	ScrollBarImageColor3 = BRONZE,
	ScrollBarThickness = 4,
	ScrollingDirection = Enum.ScrollingDirection.Y,
}, dock) :: ScrollingFrame
Theme.scroll(reader)
make("UIListLayout", { Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, reader)
for i, text in { about, facts } do
	text.AutomaticSize = Enum.AutomaticSize.Y
	text.LayoutOrder = i
	text.TextWrapped = true
	text.TextYAlignment = Enum.TextYAlignment.Top
	text.Parent = reader
end
local hint = Theme.text(dock, {
	AnchorPoint = Vector2.new(0, 1),
	TextSize = 14,
	TextColor3 = MUTED,
	TextWrapped = true,
	TextXAlignment = Enum.TextXAlignment.Center,
	Position = UDim2.new(0, 8, 1, -56),
	Size = UDim2.new(1, -16, 0, 32),
})
local learn = button(dock, {
	Name = "Unlock",
	AnchorPoint = Vector2.new(0.5, 1),
	TextSize = 18,
	Position = UDim2.new(0.5, 0, 1, -8),
	Size = UDim2.fromOffset(220, 44),
})
local learnEdge = trim(learn, GOLD, 1.5)
local slotButtons: { [string]: TextButton } = {}
for i, slot in SLOTS do
	slotButtons[slot] = button(dock, {
		Name = "Slot" .. slot,
		AnchorPoint = Vector2.new(0.5, 1),
		Text = slot,
		TextSize = 17,
		Position = UDim2.new(0.5, (i - 3) * 47, 1, -8),
		Size = UDim2.fromOffset(44, 44),
	})
	trim(slotButtons[slot], BRONZE, 1)
	padSign(slotButtons[slot], 30)
end

-- a short message over the tree, for things that cannot be done yet
local notice = make("CanvasGroup", {
	AnchorPoint = Vector2.new(0.5, 1),
	BackgroundColor3 = NIGHT,
	BorderSizePixel = 0,
	GroupTransparency = 1,
	Visible = false,
	ZIndex = 6,
}, window)
trim(notice, WARN, 2)
local noticeLock = make("Frame", {
	AnchorPoint = CENTRE,
	BackgroundTransparency = 1,
	Position = UDim2.fromOffset(30, 27),
	Size = UDim2.fromOffset(24, 24),
}, notice)
Art.icon(noticeLock, "lock", WARN, NIGHT)
local noticeText = Theme.text(notice, {
	TextColor3 = CREAM,
	TextSize = 14,
	TextWrapped = true,
	Position = UDim2.fromOffset(58, 0),
	Size = UDim2.new(1, -70, 1, 0),
})
local noticeId = 0
local function tell(text: string)
	noticeId += 1
	local mine = noticeId
	noticeText.Text = text
	-- the outline does not fade with the rest, so the box is taken away afterwards
	notice.Visible = true
	TweenService:Create(notice, TweenInfo.new(0.12), { GroupTransparency = 0 }):Play()
	task.delay(3.5, function()
		if mine == noticeId then
			TweenService:Create(notice, TweenInfo.new(0.2), { GroupTransparency = 1 }):Play()
			task.wait(0.2)
			notice.Visible = mine ~= noticeId
		end
	end)
end

---------------------------------------------------------------- where everything grows
local function place(skill: Skills.Skill, width: number): Vector2
	return Vector2.new(TreeView.at(skill.path, skill.rank, skill.twig == true, width))
end

local function lookOf(skill: Skills.Skill): Look
	if skill.kind ~= "passive" then
		local move = Moves[(skill.moveId or (skill.improves :: { string })[1]) :: string]
		local icon = if move.heal or (move.linger and move.linger.heal)
			then "health"
			elseif move.guard or move.shield then "shield"
			elseif move.form then FORM_ICONS[move.form]
			else SHAPE_ICONS[move.shape.kind]
		return { icon = icon :: Art.Icon, colour = tintOf(skill.race):Lerp(NIGHT, 0.28) }
	elseif skill.rank == #Ranks then
		return { icon = "crown", colour = Color3.fromRGB(214, 154, 44) }
	end
	for _, stat in STATS do
		if skill.bonuses and (skill.bonuses :: any)[stat[1]] then
			return { icon = stat[2], colour = stat[3] }
		end
	end
	return { icon = "star", colour = ASH }
end

local function slotOf(state: SkillTree.State, id: string): string?
	for slot, equipped in state.equipped do
		if equipped == id then
			return slot
		end
	end
	return nil
end

-- icons are drawn on a fixed grid, so the holder is what gets scaled
local function iconHolder(parent: Instance, scale: number, layer: number): Frame
	local holder = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(24, 24),
		ZIndex = layer,
	}, parent)
	make("UIScale", { Scale = scale }, holder)
	return make("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, holder)
end

-- attacks are cut gems, upgrades and passives are round stones
local function gem(parent: Instance, skill: Skills.Skill, size: number): (Frame, { UIStroke })
	local middle = Vector2.new(parent:GetAttribute("Middle") :: number, parent:GetAttribute("Middle") :: number)
	local trims = {}
	local body
	if skill.kind == "attack" then
		local back = Art.diamond(parent, middle, size * 0.98, 6, { BackgroundColor3 = NIGHT, ZIndex = 2 })
		table.insert(trims, trim(back, GOLD, 2))
		body = Art.diamond(parent, middle, size * 0.8, 5, { BackgroundColor3 = SLATE, ZIndex = 3 })
		table.insert(trims, trim(body, BRONZE, 1))
		for i = 0, 3 do
			local a = math.rad(i * 90)
			local tip = Vector2.new(math.cos(a), math.sin(a)) * size * 0.72
			local stud = Art.diamond(parent, middle + tip, 7, 1, { BackgroundColor3 = NIGHT, ZIndex = 4 })
			table.insert(trims, trim(stud, GOLD, 1.5))
		end
	else
		local back = Art.circle(parent, middle, size * 1.18, { BackgroundColor3 = NIGHT, ZIndex = 2 })
		table.insert(trims, trim(back, BRONZE, 1.5))
		body = Art.circle(parent, middle, size * 0.94, { BackgroundColor3 = SLATE, ZIndex = 3 })
		table.insert(trims, trim(body, GOLD, 1.5))
	end
	-- light falls on it from above
	make("UIGradient", {
		Color = ColorSequence.new(WHITE, Color3.fromRGB(110, 116, 126)),
		Rotation = if skill.kind == "attack" then 45 else 90,
	}, body)
	return body, trims
end

local function sizeOf(skill: Skills.Skill): number
	return if skill.rank == #Ranks
		then 62
		elseif skill.kind == "attack" then 43
		elseif skill.cost == 0 then 44
		elseif skill.twig then 27
		else 34
end

local refresh: () -> ()
local shake: (string) -> ()

-- picking a skill says right away why it cannot be learned yet
local function pick(id: string)
	selected = id
	refresh()
	local p = character
	local skill = Skills[id]
	if not p or skill.race ~= p.race or p.skills.unlocked[id] then
		return
	end
	local ok, problem = SkillTree.canUnlock(p.skills, p.race, p.level, id)
	if ok then
		return
	end
	if problem == "rank too low" then
		shake(id)
		local need = SkillTree.title(p.race, skill.rank)
		if SkillTree.pointsLeft(p.skills, p.level) >= skill.cost then
			tell(`You have the points, but {skill.name} needs a higher rank: {need}.`)
		else
			tell(`{skill.name} needs a higher rank: {need}.`)
		end
	end
end

local function buildOwnNode(lane: Frame, id: string, skill: Skills.Skill, tint: Color3)
	local at = place(skill, WIDE)
	for _, parent in skill.requires do
		local branch = Art.branch(
			lane,
			place(Skills[parent], WIDE),
			at,
			if skill.twig then 1.5 else 2.5,
			if skill.twig then 6 else 10
		)
		local spark = Art.circle(lane, at, 5, { BackgroundColor3 = WHITE, ZIndex = 3 })
		table.insert(lines, { parent = parent, child = id, branch = branch, spark = spark })
	end
	local size = sizeOf(skill)
	-- a finger needs 44 px at the smallest size a tree can be read
	local room = math.max(size * 1.8, 45 / TreeView.readable())
	local light = Art.glow(lane, UDim2.fromOffset(at.X, at.Y), size * 3.6, tint, 0.6, 2)
	local hold = make("TextButton", {
		Name = id,
		Text = "",
		AnchorPoint = CENTRE,
		AutoButtonColor = false,
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(at.X, at.Y),
		Size = UDim2.fromOffset(room, room),
		ZIndex = 5,
	}, lane)
	hold:SetAttribute("Middle", room / 2)
	local scale = make("UIScale", {}, hold)
	if skill.rank == #Ranks then
		-- a slow sun behind the god
		local sun = make("Frame", {
			AnchorPoint = CENTRE,
			BackgroundTransparency = 1,
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromOffset(10, 10),
		}, hold)
		for i = 1, 8 do
			local ray = Art.bar(sun, 0, 0, 3, if i % 2 == 0 then 128 else 108, i * 22.5, GOLD)
			make("UIGradient", {
				Rotation = 90,
				Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 1),
					NumberSequenceKeypoint.new(0.3, 0.3),
					NumberSequenceKeypoint.new(0.7, 0.3),
					NumberSequenceKeypoint.new(1, 1),
				}),
			}, ray)
		end
		TweenService:Create(sun, TweenInfo.new(40, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, -1), {
			Rotation = 360,
		}):Play()
	end
	local fill, trims = gem(hold, skill, size)
	local middle = Vector2.new(room / 2, room / 2)
	local ring = if skill.kind == "attack"
		then Art.diamond(hold, middle, size * 1.2, 8, { BackgroundTransparency = 1 })
		else Art.circle(hold, middle, size * 1.42, { BackgroundTransparency = 1 })
	local halo = trim(ring, WHITE, 2)
	local art, numeral, badge
	if skill.kind == "upgrade" then
		numeral = heading(hold, {
			Text = ROMAN[skill.step] or "",
			TextSize = TreeView.LETTERS,
			TextXAlignment = Enum.TextXAlignment.Center,
			Size = UDim2.fromScale(1, 1),
			ZIndex = 5,
		})
	else
		art = iconHolder(hold, size / (if skill.kind == "attack" then 42 else 40), 5)
	end
	if skill.kind == "attack" then
		badge = Theme.text(hold, {
			AnchorPoint = CENTRE,
			BackgroundColor3 = GOLD,
			BackgroundTransparency = 0,
			TextColor3 = NIGHT,
			TextSize = TreeView.LETTERS,
			TextXAlignment = Enum.TextXAlignment.Center,
			Position = UDim2.fromOffset(middle.X + size * 0.62, middle.Y - size * 0.5),
			Size = UDim2.fromOffset(24, 24),
			ZIndex = 6,
		})
		make("UICorner", { CornerRadius = UDim.new(1, 0) }, badge)
		padSign(badge, 28)
	end
	local alone = skill.path == 0
	local label = heading(lane, {
		-- the root and the god have the sheet beside them for themselves
		AnchorPoint = if alone then Vector2.new(0, 0.5) else Vector2.new(0.5, 0),
		Text = if skill.kind == "upgrade" then "" else skill.name,
		TextSize = if alone then 21 else TreeView.LETTERS,
		TextStrokeColor3 = NIGHT,
		TextStrokeTransparency = 0.25,
		TextXAlignment = if alone then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center,
		Position = if alone
			then UDim2.fromOffset(at.X + size * 0.8, at.Y)
			else UDim2.fromOffset(at.X, at.Y + size * 0.76),
		Size = UDim2.fromOffset(if alone then 320 else 160, 22),
		ZIndex = 6,
	})
	nodes[id] = {
		hold = hold,
		scale = scale,
		fill = fill,
		trims = trims,
		art = art,
		numeral = numeral,
		light = light,
		halo = halo,
		owned = false,
		badge = badge,
		label = label,
		look = lookOf(skill),
		at = at,
	}
	local quick = TweenInfo.new(0.12)
	hold.MouseEnter:Connect(function()
		TweenService:Create(scale, quick, { Scale = 1.14 }):Play()
	end)
	hold.MouseLeave:Connect(function()
		TweenService:Create(scale, quick, { Scale = 1 }):Play()
	end)
	hold.SelectionGained:Connect(function()
		if selected ~= id then
			selected = id
			refresh()
		end
	end)
	hold.Activated:Connect(function()
		pick(id)
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
			local next = if learn.Visible then learn else nil
			for _, slot in SLOTS do
				next = next or if slotButtons[slot].Visible then slotButtons[slot] else nil
			end
			GuiService.SelectedObject = next or GuiService.SelectedObject
		end
	end)
end

function shake(id: string)
	local node = nodes[id]
	if not node then
		return
	end
	task.spawn(function()
		for i = 1, 8 do
			node.hold.Position = UDim2.fromOffset(node.at.X + (if i % 2 == 0 then 5 else -5) * (1 - i / 8), node.at.Y)
			task.wait(0.035)
		end
		node.hold.Position = UDim2.fromOffset(node.at.X, node.at.Y)
	end)
end

-- the other races are grey and small, only there to look at
local function buildSideNode(lane: Frame, id: string, skill: Skills.Skill)
	local at = place(skill, SIDE)
	local grey = Color3.fromRGB(58, 74, 94)
	for _, parent in skill.requires do
		local branch = Art.branch(lane, place(Skills[parent], SIDE), at, 1, if skill.path == 2 then 1 else 3)
		for i, piece in branch.core do
			piece.BackgroundColor3 = grey
			piece.BackgroundTransparency = 0.35
			branch.glow[i]:Destroy()
		end
	end
	local attack = skill.kind == "attack"
	local size = if skill.rank == #Ranks then 24 elseif attack then 15 elseif skill.twig then 8 else 11
	local hold = make("TextButton", {
		Name = id,
		Text = "",
		AnchorPoint = CENTRE,
		AutoButtonColor = false,
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(at.X, at.Y),
		Size = UDim2.fromOffset(math.max(size + 8, 20), math.max(size + 8, 20)),
		ZIndex = 4,
	}, lane)
	local middle = Vector2.one * math.max(size + 8, 20) / 2
	local fill = if attack
		then Art.diamond(hold, middle, size, 2, { BackgroundColor3 = Color3.fromRGB(78, 96, 118) })
		else Art.circle(hold, middle, size, { BackgroundColor3 = Color3.fromRGB(50, 64, 82) })
	marks[id] = { trim(fill, Color3.fromRGB(110, 130, 152), 1) }
	if skill.rank == #Ranks then
		Art.icon(iconHolder(hold, 0.62, 3), "crown", Color3.fromRGB(150, 164, 180), Color3.fromRGB(50, 64, 82))
	end
	hold.MouseEnter:Connect(function()
		fill.BackgroundColor3 = Color3.fromRGB(190, 202, 214)
	end)
	hold.MouseLeave:Connect(function()
		fill.BackgroundColor3 = if attack then Color3.fromRGB(78, 96, 118) else Color3.fromRGB(50, 64, 82)
	end)
	hold.Activated:Connect(function()
		pick(id)
	end)
end

-- the small trees of other races are too fine for a finger: a tap beside a mark takes the nearest one
local function nearest(lane: Frame)
	local catch = make("TextButton", {
		Name = "Nearest",
		Text = "",
		AutoButtonColor = false,
		BackgroundTransparency = 1,
		Selectable = false,
		Size = UDim2.fromScale(1, 1),
		ZIndex = 1,
	}, lane) :: TextButton
	catch.Activated:Connect(function(input: InputObject)
		local best: string?, rate = nil, math.huge
		for _, o in lane:GetChildren() do
			if o:IsA("TextButton") and Skills[o.Name] then
				local middle = o.AbsolutePosition + o.AbsoluteSize / 2
				local far = (Vector2.new(input.Position.X, input.Position.Y) - middle).Magnitude
				if far < rate then
					best, rate = o.Name, far
				end
			end
		end
		if best then
			pick(best)
		end
	end)
end

local function buildLane(race: string, x: number, own: boolean)
	local width = if own then WIDE else SIDE
	local tint = tintOf(race)
	local lane = make("Frame", {
		Name = race,
		BackgroundColor3 = WHITE,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(x, 0),
		Size = UDim2.fromOffset(width, TALL),
	}, grove)
	make("UIGradient", {
		Color = if own
			then ColorSequence.new({
				ColorSequenceKeypoint.new(0, SLATE:Lerp(tint, 0.22)),
				ColorSequenceKeypoint.new(0.35, SLATE:Lerp(tint, 0.08)),
				ColorSequenceKeypoint.new(1, NIGHT),
			})
			else ColorSequence.new(SLATE, NIGHT),
		Transparency = NumberSequence.new(if own then 0.25 else 0.5),
		Rotation = 90,
	}, lane)

	if own then
		for i, path in Trees[race].paths do
			heading(lane, {
				AnchorPoint = Vector2.new(0.5, 0),
				Text = path,
				TextColor3 = tint:Lerp(CREAM, 0.35),
				TextSize = 22,
				TextStrokeColor3 = NIGHT,
				TextStrokeTransparency = 0.25,
				TextXAlignment = Enum.TextXAlignment.Center,
				Position = UDim2.fromOffset(width * (0.5 + (i - 2) * 0.355), 98),
				Size = UDim2.fromOffset(160, 26),
				ZIndex = 9,
			})
		end
	else
		heading(lane, {
			Text = Races[race].name,
			TextColor3 = Color3.fromRGB(146, 160, 176),
			TextSize = TreeView.LETTERS,
			TextXAlignment = Enum.TextXAlignment.Center,
			Position = UDim2.fromOffset(0, 4),
			Size = UDim2.new(1, 0, 0, 22),
			ZIndex = 5,
		})
	end

	for id, skill in Skills do
		if skill.race ~= race then
			continue
		elseif own then
			buildOwnNode(lane, id, skill, tint)
		else
			buildSideNode(lane, id, skill)
		end
	end
	if not own then
		nearest(lane)
		return
	end
	for _, side in { 0, 1 } do
		local rail = make("Frame", {
			AnchorPoint = Vector2.new(side, 0),
			BackgroundColor3 = GOLD,
			BackgroundTransparency = 0.35,
			BorderSizePixel = 0,
			Position = UDim2.fromScale(side, 0),
			Size = UDim2.new(0, 2, 1, 0),
			ZIndex = 8,
		}, lane)
		for rank = 1, 8 do
			Art.diamond(rail, Vector2.new(1, TreeView.row(rank) - 34), 8, 1, { BackgroundColor3 = GOLD, ZIndex = 8 })
		end
	end
	-- the dark that lifts a little with every rank
	local dark = make("Frame", {
		BackgroundColor3 = NIGHT,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 0),
		ZIndex = 7,
	}, lane)
	make("UIGradient", {
		Rotation = 90,
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.4),
			NumberSequenceKeypoint.new(0.9, 0.5),
			NumberSequenceKeypoint.new(1, 0.6),
		}),
	}, dark)
	veil = dark
	edge = ornament(lane, 0, WIDE - 30, GOLD, 8)
end

local seal: Frame? = nil
local function build(race: string)
	grove:ClearAllChildren()
	for _, list in { nodes, lines, marks } :: { any } do
		table.clear(list)
	end
	if seal then
		seal:Destroy()
		seal = nil
	end
	builtFor, selected, veil, edge = race, nil, nil, nil
	local middle = table.find(order, race)
	local tint = if middle then tintOf(race) else MUTED
	skyColour.Color = ColorSequence.new(SLATE:Lerp(tint, 0.1), NIGHT)
	dockColour.Color = ColorSequence.new(SLATE:Lerp(tint, 0.1), SLATE)
	for _, cloud in clouds do
		cloud.ImageColor3 = tint
	end
	if not middle then
		return
	end
	local disc = Art.seal(sealHold, 300, 40, tint, 0.82)
	TweenService:Create(disc, TweenInfo.new(180, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, -1), {
		Rotation = 360,
	}):Play()
	seal = disc
	local x = 0
	local beside = plan.others
	for offset = -beside, beside do
		buildLane(order[(middle + offset - 1) % #order + 1], x, offset == 0)
		x += (if offset == 0 then WIDE else SIDE) + GAP
	end
end

-- light that spreads out when a skill wakes up
local function burst(id: string)
	local lane, node = grove:FindFirstChild(Skills[id].race), nodes[id]
	if not lane or not node then
		return
	end
	local tint = tintOf(Skills[id].race)
	local info = TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local shine = Art.glow(lane, UDim2.fromOffset(node.at.X, node.at.Y), 90, tint:Lerp(WHITE, 0.4), 1, 6)
	TweenService:Create(shine, info, { Size = UDim2.fromOffset(420, 420), ImageTransparency = 1 }):Play()
	local ring = Art.circle(lane, node.at, 44, { BackgroundTransparency = 1, ZIndex = 6 })
	TweenService:Create(trim(ring, GOLD, 4), info, { Transparency = 1, Thickness = 1 }):Play()
	TweenService:Create(ring, info, { Size = UDim2.fromOffset(170, 170) }):Play()
	for i = 1, 10 do
		local a = math.rad(i * 36)
		local piece =
			Art.diamond(lane, node.at, 8, 1, { BackgroundColor3 = if i % 2 == 0 then GOLD else tint, ZIndex = 6 })
		TweenService:Create(piece, info, {
			Position = UDim2.fromOffset(node.at.X + math.cos(a) * 95, node.at.Y + math.sin(a) * 95),
			BackgroundTransparency = 1,
		}):Play()
		task.delay(0.8, piece.Destroy, piece)
	end
	task.delay(0.8, function()
		shine:Destroy()
		ring:Destroy()
	end)
	node.scale.Scale = 1.5
	TweenService:Create(node.scale, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
		:Play()
end

-- the moment of rising: the new name across the whole screen
local function ceremony(over: string, big: string, under: string, colour: Color3)
	local layer = make("ScreenGui", {
		Name = "Risen",
		ResetOnSpawn = false,
		DisplayOrder = 20,
		ScreenInsets = Enum.ScreenInsets.None,
	}, player:WaitForChild("PlayerGui"))
	local banner = make("CanvasGroup", {
		AnchorPoint = CENTRE,
		BackgroundColor3 = WHITE,
		BorderSizePixel = 0,
		GroupTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.42),
		Size = UDim2.new(1, 0, 0, 210),
	}, layer)
	make("UIGradient", {
		Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, NIGHT),
			ColorSequenceKeypoint.new(0.5, colour:Lerp(NIGHT, 0.72)),
			ColorSequenceKeypoint.new(1, NIGHT),
		}),
	}, banner)
	Art.glow(banner, UDim2.fromScale(0.5, 0.5), 620, colour, 0.35, 1)
	for _, y in { 10, 198 } do
		ornament(banner, y, 1100, GOLD, 2)
	end
	local function row(text: string, shade: Color3, size: number, y: number): TextLabel
		return heading(banner, {
			Text = text,
			TextColor3 = shade,
			TextSize = size,
			TextXAlignment = Enum.TextXAlignment.Center,
			AnchorPoint = CENTRE,
			Position = UDim2.new(0.5, 0, 0, y),
			Size = UDim2.new(1, 0, 0, size + 10),
			ZIndex = 3,
		})
	end
	row(over, GOLD, 24, 44)
	local swell = make("UIScale", { Scale = 1.4 }, row(big, CREAM, 72, 100))
	row(under, CREAM, 24, 160)
	TweenService:Create(banner, TweenInfo.new(0.25), { GroupTransparency = 0 }):Play()
	TweenService:Create(swell, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
		:Play()
	task.delay(2.6, function()
		local out = TweenService:Create(banner, TweenInfo.new(0.5), { GroupTransparency = 1 })
		out.Completed:Once(function()
			layer:Destroy()
		end)
		out:Play()
	end)
end

---------------------------------------------------------------- what the skill you picked says
local function percent(value: number): string
	return `{if value > 0 then "+" else ""}{math.round(value * 1000) / 10}%`
end

local function seconds(value: number): string
	return `{math.round(value * 10) / 10}s`
end

-- with the weapon of the race in hand its own five skills are on the keys, and an attack of the tree makes those better.
-- Only with another weapon is the attack itself put on a key
type Use = { own: string?, helps: { { name: string, slot: string } } }
local function useOf(p: Progression.Profile, skill: Skills.Skill): Use?
	local kit = Loadout.kit(p.race, p.weapon.id)
	if not kit or skill.kind ~= "attack" or skill.race ~= p.race then
		return nil
	end
	local out: Use = { own = nil, helps = {} }
	for slot, id in kit.slots do
		if table.find(skill.kit or {}, id) then
			table.insert(out.helps, { name = kit.moves[id].name, slot = slot })
			if kit.moves[id].name == skill.name then
				out.own = slot
			end
		end
	end
	return out
end

-- no letters for a finger, it has the stones
local function onKey(slot: string): string
	return if Theme.touch() then "" else ` on {PadSign.word(slot)}`
end

local function factsOf(p: Progression.Profile, skill: Skills.Skill, missing: boolean, use: Use?): string
	local rows = {}
	local function row(label: string, value: string)
		table.insert(rows, `<font color="#9eaab8">{label}</font>  <b>{value}</b>`)
	end
	local moveId = skill.moveId
	if use then
		local kit = KitIndex.kits[p.race]
		moveId = if use.own then kit.slots[use.own] else nil
		for _, help in use.helps do
			row(`{help.name}{onKey(help.slot)}`, `{percent(skill.trains or 0)} damage`)
		end
	end
	if moveId then
		local move = Moves[moveId]
		local hits = Combat.directHits(moveId)
		row("Damage", `{math.round(move.multiplier * 100)}%{if hits > 1 then ` in {hits} hits` else ""}`)
		local extra = {}
		local who = if move.team then "you and allies near you" else "you"
		local function effectWords(list: { Moves.Effect }?, out: { string })
			for _, e in list or {} do
				table.insert(out, `{EFFECT_WORDS[e.stat] or e.stat}{math.round(e.amount * 100)}% for {seconds(e.time)}`)
			end
		end
		local linger = move.linger
		if linger then
			local words = SUMMON_WORDS[linger.kind] or { "A helper attacks", "helpers attack" }
			local what = if linger.summons == 1
				then words[1]
				elseif linger.summons then `{linger.summons} {words[2]}`
				else `The {FIELD_WORDS[linger.kind] or "field"} stays`
			table.insert(
				extra,
				`{what} for {seconds(linger.time)}, {math.round((linger.share or 0.5) * 100)}% of the damage`
			)
			if linger.heal then
				table.insert(extra, `Heals allies inside {math.round(linger.heal * 100)}% each {seconds(linger.every)}`)
			end
			local inside = {}
			effectWords(linger.buffs, inside)
			effectWords(linger.curses, inside)
			for _, line in inside do
				table.insert(extra, `Inside: {line}`)
			end
		end
		if move.shield then
			table.insert(extra, `Shield for {who}, {math.round(move.shield * 100)}% of your health`)
		end
		if move.buffs then
			local buffs = {}
			effectWords(move.buffs, buffs)
			table.insert(extra, `{if move.team then "You and allies: " else ""}{table.concat(buffs, ", ")}`)
		end
		if move.curses then
			local curses = {}
			effectWords(move.curses, curses)
			table.insert(extra, `Enemies hit: {table.concat(curses, ", ")}`)
		end
		if (move.stack or 1) > 1 then
			table.insert(extra, `Up to {move.stack} at once`)
		end
		if move.burn then
			table.insert(
				extra,
				`{LASTING[move.element or ""] or "Hurts"} for {math.round(move.burn.multiplier * 100)}% more`
			)
		end
		if move.heal then
			table.insert(extra, `Heals {who} {math.round(move.heal * 100)}%`)
		end
		if move.drain then
			table.insert(extra, `Gives back {math.round(move.drain * 100)}% as health`)
		end
		if move.guard then
			table.insert(extra, `Damage taken -40% for {seconds(move.guard)}`)
		end
		if move.stun then
			table.insert(extra, `Stuns for {seconds(move.stun)}`)
		end
		if move.pull then
			table.insert(extra, if move.pull > 0 then "Pulls enemies in" else "Pushes enemies away")
		end
		if #extra > 0 then
			row("Also", table.concat(extra, "\n            "))
		end
		row("Mana", `{move.mana or 0}`)
		if move.stamina then
			row("Stamina", `{move.stamina}`)
		end
		row("Cooldown", seconds(move.cooldown))
	end
	for _, stat in STATS do
		local value = skill.bonuses and (skill.bonuses :: any)[stat[1]]
		if value then
			row(stat[4], percent(value))
		end
	end
	if missing then
		for _, parent in skill.requires do
			if not p.skills.unlocked[parent] then
				row("Learn first", Skills[parent].name)
			end
		end
	end
	return table.concat(rows, "\n")
end

local function describe(p: Progression.Profile, id: string)
	local skill = Skills[id]
	local state = p.skills
	local mine = skill.race == p.race
	local owned = mine and state.unlocked[id] == true
	local look = lookOf(skill)
	local shade = if mine then look.colour else ASH
	sample:ClearAllChildren()
	sample:SetAttribute("Middle", 40)
	local fill = gem(sample, skill, if skill.kind == "attack" then 52 else 56)
	fill.BackgroundColor3 = shade
	if skill.kind == "upgrade" then
		heading(sample, {
			Text = ROMAN[skill.step] or "",
			TextSize = 26,
			TextXAlignment = Enum.TextXAlignment.Center,
			Size = UDim2.fromScale(1, 1),
			ZIndex = 5,
		})
	else
		Art.icon(iconHolder(sample, 1.35, 5), look.icon, WHITE, shade)
	end
	sampleLight.ImageColor3 = shade
	name.Text = skill.name
	local ultimate = SkillTree.isUltimate(id)
	local what = if ultimate
		then "ULTIMATE"
		elseif skill.kind == "attack" then "ATTACK"
		elseif skill.kind == "upgrade" then "MASTERY"
		else "PASSIVE, ALWAYS ON"
	kind.Text = `{string.upper(Races[skill.race].name)}   {what}`
	kind.TextColor3 = if mine then tintOf(skill.race) else MUTED
	local use = useOf(p, skill)
	if use and not use.own then
		kind.Text = `{string.upper(Races[skill.race].name)}   TRAINING`
		about.Text = "Makes skills you already use stronger."
	elseif use then
		about.Text = (string.gsub(skill.description, " Learning it makes .*$", ""))
	else
		about.Text = skill.description
	end
	facts.Text = factsOf(p, skill, mine and not owned, use)

	local slot = slotOf(state, id)
	local pickable = owned and skill.kind == "attack" and not use
	local focus = GuiService.SelectedObject
	for key, b in slotButtons do
		b.Visible = pickable and SkillTree.fits(key, id)
		signs[b].Image = PadSign.skill(key)
		signs[b].ImageColor3 = if slot == key then NIGHT else WHITE
		b.Text = if signs[b].Image == "" then key else ""
		b.BackgroundColor3 = if slot == key then GOLD else SLATE
		b.TextColor3 = if slot == key then NIGHT else CREAM
	end
	local ok, problem = SkillTree.canUnlock(state, p.race, p.level, id)
	learn.Visible = mine and not owned
	learn.Text = `Learn for {skill.cost} {if skill.cost == 1 then "point" else "points"}`
	learn.BackgroundColor3 = if ok then GOLD else SLATE
	learn.TextColor3 = if ok then NIGHT else MUTED
	learnEdge.Color = if ok then GOLD else BRONZE
	hint.TextColor3 = MUTED
	if not mine then
		hint.Text = `Only the {Races[skill.race].name} race can learn this`
	elseif owned then
		hint.Text = if skill.kind ~= "attack" or use
			then "Learned, always on"
			elseif ultimate then `Your ultimate{onKey("X")}`
			elseif slot then `Ready to use{onKey(slot)}. Press it here again to take it off`
			else "Pick a button for this attack:"
	elseif ok then
		hint.Text = "Ready to learn"
		hint.TextColor3 = GOLD
	elseif problem == "rank too low" then
		hint.Text = `You need a higher rank: {SkillTree.title(p.race, skill.rank)}.`
		hint.TextColor3 = WARN
	elseif problem == "locked" then
		hint.Text = "Learn the skill below it first"
	else
		hint.Text = "Not enough points"
	end
	-- the button a gamepad stood on is gone once the skill is learned: back to the skill, not into the tree next to it
	if focus and focus:IsDescendantOf(dock) and not (focus :: GuiObject).Visible and nodes[id] then
		GuiService.SelectedObject = nodes[id].hold
	end
end

---------------------------------------------------------------- keeping it all up to date
local function paintNodes(p: Progression.Profile, fresh: boolean)
	local tint = tintOf(p.race)
	for id, node in nodes do
		local skill = Skills[id]
		local owned = p.skills.unlocked[id] == true
		local ready = SkillTree.canUnlock(p.skills, p.race, p.level, id)
		local full = node.look.colour
		local shade = if owned then full elseif ready then full:Lerp(SLATE, 0.55) else SLATE
		if owned and not node.owned and not fresh then
			task.defer(burst, id)
		end
		node.owned = owned
		node.fill.BackgroundColor3 = shade
		for i, line in node.trims do
			line.Color = if owned
				then (if i == 1 then GOLD else GOLD:Lerp(BRONZE, 0.4))
				elseif ready then BRONZE:Lerp(GOLD, 0.35)
				else Color3.fromRGB(58, 74, 94)
		end
		local ink = if owned then WHITE elseif ready then CREAM else Color3.fromRGB(118, 134, 152)
		if node.art then
			Art.icon(node.art, node.look.icon, ink, shade)
		end
		if node.numeral then
			node.numeral.TextColor3 = ink
		end
		node.light.Visible = owned or ready
		node.light.ImageColor3 = if owned then tint else GOLD
		node.light.ImageTransparency = if owned then (if skill.kind == "attack" then 0.35 else 0.6) else 0.75
		node.halo.Enabled = id == selected
		node.label.TextColor3 = if owned then CREAM elseif ready then CREAM:Lerp(MUTED, 0.3) else MUTED:Lerp(SLATE, 0.2)
		if node.badge then
			local use = useOf(p, skill)
			local slot = if use then use.own elseif owned then slotOf(p.skills, id) else nil
			node.badge.Visible = slot ~= nil and not Theme.touch()
			local sign = signs[node.badge]
			sign.Image = if slot then PadSign.skill(slot) else ""
			node.badge.Text = if sign.Image == "" then slot or "" else ""
			-- the engine draws white lines, they need the dark behind them
			node.badge.BackgroundColor3 = if sign.Image == "" then GOLD else NIGHT
			node.badge.Size = if sign.Image == "" then UDim2.fromOffset(24, 24) else UDim2.fromOffset(32, 32)
		end
	end
	for id, strokes in marks do
		local picked = id == selected
		for _, line in strokes do
			line.Thickness = if picked then 2.5 else 1
			line.Color = if picked then WHITE else Color3.fromRGB(110, 130, 152)
		end
	end
	-- a branch fills with light once both of its ends are yours
	for _, line in lines do
		local from = p.skills.unlocked[line.parent] == true
		local both = from and p.skills.unlocked[line.child] == true
		for _, piece in line.branch.glow do
			piece.BackgroundColor3 = tint
			piece.BackgroundTransparency = if both then 0.65 elseif from then 0.9 else 1
		end
		for _, piece in line.branch.core do
			piece.BackgroundColor3 = if both
				then tint:Lerp(WHITE, 0.45)
				elseif from then BRONZE
				else Color3.fromRGB(54, 70, 90)
		end
		line.spark.Visible = both
	end
end

local function paintJourney(p: Progression.Profile)
	local goal = Ranks[p.skills.rank + 1]
	local chosen = Races[p.race] ~= nil
	local can = SkillTree.canRankUp(p.skills, p.race)
	rise.Visible = can
	nextName.Text = if not chosen
		then "Choose a race first"
		elseif goal or plan.journey then ""
		else "You have the highest rank"
	if can and goal then
		rise.Text = if rise.Size.X.Offset < 210
			then "Rank up"
			else `Become {SkillTree.title(p.race, p.skills.rank + 1)}`
	end
	local rows: { { any } } = {}
	if chosen and goal and not can then
		rows = {
			{ "Rank XP", p.skills.rankXp, goal.xp },
		}
		if goal.skills then
			table.insert(rows, { "Skills", SkillTree.learned(p.skills), goal.skills })
		end
		if goal.trial then
			local mob = Mobs[goal.trial.mob]
			table.insert(rows, { `{mob.name}s`, p.skills.felled[goal.trial.mob] or 0, goal.trial.count })
		end
	end
	local tint = tintOf(p.race)
	for i, meter in meters do
		local row = rows[i]
		meter.frame.Visible = row ~= nil
		if row then
			local room = journey.Size.X.Offset
			local wide = math.min(300, (room + 8) / #rows - 8)
			meter.frame.Size = UDim2.fromOffset(wide, 22)
			meter.frame.Position = UDim2.new(0.5, (i - 1) * (wide + 8) - (#rows * (wide + 8) - 8) / 2, 0.5, 0)
			local done = row[2] >= row[3]
			meter.fill.Size = UDim2.fromScale(math.clamp(row[2] / row[3], 0, 1), 1)
			meter.fill.BackgroundColor3 = if done then Color3.fromRGB(150, 112, 44) else tint:Lerp(NIGHT, 0.5)
			meter.text.Text = `{row[1]} {row[2]} / {row[3]}`
		end
	end
	if veil and edge then
		-- everything above the last open rank lies in the dark
		local y = if not goal then 0 elseif p.skills.rank == #Ranks - 1 then 94 else TreeView.row(p.skills.rank) - 34
		veil.Size = UDim2.new(1, 0, 0, y)
		edge.Position = UDim2.new(0.5, 0, 0, y)
		veil.Visible, edge.Visible = goal ~= nil, goal ~= nil
	end
end

-- is there anything to learn or rise to right now
local function waiting(p: Progression.Profile): boolean
	if SkillTree.canRankUp(p.skills, p.race) then
		return true
	end
	for id in Skills do
		if SkillTree.canUnlock(p.skills, p.race, p.level, id) then
			return true
		end
	end
	return false
end

function refresh()
	local p = character
	if not p then
		return
	end
	local left = SkillTree.pointsLeft(p.skills, p.level)
	MenuBar.badge("Skills", if not waiting(p) then nil elseif left > 0 then tostring(left) else "!")
	-- nine trees are a lot to draw, so only when somebody looks
	if not window.Visible then
		return
	end
	local fresh = builtFor ~= p.race or builtOthers ~= plan.others
	if fresh then
		local kept = if builtFor == p.race then selected else nil
		build(p.race)
		builtOthers = plan.others
		if kept then
			selected = kept
		else
			selected = TreeView.opens(p.skills, p.race, p.level)
		end
		setZoom(zoom)
	end
	local chosen = Races[p.race] ~= nil
	title.Text = if chosen then SkillTree.title(p.race, p.skills.rank) else "No race yet"
	points.Text = if chosen then `{math.max(0, left)} skill {if left == 1 then "point" else "points"}` else ""
	reset.Visible, dock.Visible = chosen, chosen
	reset.Text = if confirming then "Sure? Press again" else "Reset (free)"
	reset.BackgroundColor3 = if confirming then Theme.danger else SLATE
	paintNodes(p, fresh)
	paintJourney(p)
	if selected then
		describe(p, selected)
	end
end

-- the first skill that can be learned, in the middle of the box
local function open()
	local p = character
	if not p or not Races[p.race] then
		return
	end
	selected = TreeView.opens(p.skills, p.race, p.level) or selected
	refresh()
	setZoom(plan.zoom)
	local id: string? = selected
	if id then
		lookAtSkill(id)
	end
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		-- after Screens has picked something of its own
		task.defer(function()
			local node = selected and nodes[selected]
			if window.Visible and node then
				GuiService.SelectedObject = node.hold
			end
		end)
	end
end

local function arrange()
	local size = Theme.view()
	plan = TreeView.plan(size.X, size.Y - Theme.TOP_BAR)
	local box, panel, scale = plan.tree, plan.panel, plan.scale
	view.Position, view.Size = UDim2.fromOffset(box.x, box.y), UDim2.fromOffset(box.w, box.h)
	sealHold.Position = UDim2.fromOffset(box.x + box.w / 2, box.y + box.h / 2)
	sealScale.Scale = math.min(box.w, box.h) / 640
	dock.Position = UDim2.fromOffset(panel.x, panel.y)
	dock.Size = UDim2.fromOffset(panel.w / scale, panel.h / scale)
	dockScale.Scale = scale
	local across, down = panel.w / scale - 28, panel.h / scale - 154
	reader.Size = UDim2.fromOffset(across, math.max(down, 18))
	for _, text in { about, facts } do
		text.Size = UDim2.fromOffset(across - 10, 0)
		text.TextSize = if across > 260 then 15 else 14
	end
	notice.Position = UDim2.fromOffset(box.x + box.w / 2, box.y + box.h - 10)
	notice.Size = UDim2.fromOffset(math.min(box.w - 16, 520), 54)
	for i, b in zoomButtons do
		b.Position = UDim2.new(1, -174 - (2 - i) * 48, 0, 7)
	end

	-- the top bar right of Roblox's buttons. A phone held upright has no room there for more than a name
	local room = size.X - HudLayout.ROBLOX
	local low = plan.journey
	local slim = room < 340
	local ends = if slim then 60 else 176
	-- they stand in the title line, over the tree they would cover a skill
	local zooms = plan.fit < TreeView.readable() and not slim
	for _, b in zoomButtons do
		b.Visible = zooms
	end
	ends += if zooms then 96 else 0
	local words = if low then room - ends - 10 else 220
	title.Size, points.Size = UDim2.fromOffset(words, 26), UDim2.fromOffset(words, 20)
	reset.Parent = if slim then window else strip
	reset.Position = if slim then UDim2.new(1, -8, 0, 2) else UDim2.new(1, -60, 0, 7)
	reset.Size = UDim2.fromOffset(if slim then 90 else 108, if slim then 24 else 44)
	local tests = RunService:IsStudio() and room > 1150
	change.Visible, maxed.Visible = tests, tests
	if tests then
		ends += 156
	end
	if low then
		journey.Parent = window
		journey.Position = UDim2.fromOffset(low.x, low.y)
		journey.Size = UDim2.fromOffset(low.w - (if slim then 98 else 0), low.h)
		-- a rank is waiting, so nobody misses the bars it stands on
		rise.Parent = window
		rise.Position = UDim2.fromOffset(low.x + journey.Size.X.Offset / 2, low.y + 12)
		rise.Size = UDim2.fromOffset(math.min(300, journey.Size.X.Offset), 26)
	else
		journey.Parent = strip
		journey.Position = UDim2.fromOffset(words + 20, 0)
		journey.Size = UDim2.fromOffset(room - words - 30 - ends, 58)
		rise.Parent = strip
		rise.Position = UDim2.fromOffset(words + 20 + journey.Size.X.Offset / 2, 29)
		rise.Size = UDim2.fromOffset(math.min(300, journey.Size.X.Offset), 44)
	end
	refresh()
	setZoom(plan.zoom)
	if selected then
		lookAtSkill(selected)
	end
end
Theme.onDevice(arrange)

-- the empty part of the sheet can be dragged with the mouse, a finger does it without help
local grip: Vector2? = nil
view.InputBegan:Connect(function(input: InputObject)
	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		grip = Vector2.new(input.Position.X, input.Position.Y)
	end
end)
UserInputService.InputChanged:Connect(function(input: InputObject)
	if grip and input.UserInputType == Enum.UserInputType.MouseMovement then
		local now = Vector2.new(input.Position.X, input.Position.Y)
		view.CanvasPosition += grip - now
		grip = now
	end
end)
UserInputService.InputEnded:Connect(function(input: InputObject)
	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		grip = nil
	end
end)
local pinched = 1
UserInputService.TouchPinch:Connect(function(_, spread: number, _, state: Enum.UserInputState)
	if not window.Visible then
		return
	elseif state == Enum.UserInputState.Begin then
		pinched = zoom
	end
	setZoom(pinched * spread)
end)
-- nobody walks behind this window (Screens.still), so the walking keys move the tree
local steering = make("InputContext", { Name = "TreeSteering", Enabled = false, Priority = 5000, Sink = true }, script)
local steer = make("InputAction", { Name = "TreePan", Type = Enum.InputActionType.Direction2D }, steering)
make("InputBinding", {
	Up = Enum.KeyCode.W,
	Down = Enum.KeyCode.S,
	Left = Enum.KeyCode.A,
	Right = Enum.KeyCode.D,
}, steer)
make("InputBinding", { KeyCode = Enum.KeyCode.Thumbstick2 }, steer)
local PACE = 900

-- small lights run up every branch you own
RunService.PreRender:Connect(function(dt: number)
	if not window.Visible then
		return
	end
	local push = steer:GetState()
	if typeof(push) == "Vector2" and push.Magnitude > 0.15 then
		view.CanvasPosition += Vector2.new(push.X, -push.Y) * PACE * dt
	end
	local now = os.clock()
	for i, line in lines do
		if line.spark.Visible then
			local at = line.branch.at((now * 0.45 + i * 0.37) % 1)
			line.spark.Position = UDim2.fromOffset(at.X, at.Y)
		end
	end
end)

rise.Activated:Connect(function()
	Net.event("RankUp"):FireServer()
end)
learn.Activated:Connect(function()
	local p, id = character, selected
	if not p or not id then
		return
	end
	if SkillTree.canUnlock(p.skills, p.race, p.level, id) then
		Net.event("UnlockSkill"):FireServer(id)
	else
		pick(id)
	end
end)
for slot, b in slotButtons do
	b.Activated:Connect(function()
		local p, id = character, selected
		if p and id then
			Net.event("EquipSkill"):FireServer(slot, if p.skills.equipped[slot] == id then "" else id)
		end
	end)
end
reset.Activated:Connect(function()
	if confirming then
		confirming = false
		Net.event("RespecSkills"):FireServer()
	else
		confirming = true
		task.delay(3, function()
			confirming = false
			refresh()
		end)
	end
	refresh()
end)
change.Activated:Connect(function()
	local chooser = player:FindFirstChild("OpenRaceSelect") :: BindableEvent?
	if chooser then
		chooser:Fire()
	end
end)
close.Activated:Connect(function()
	Screens.hide(window)
end)

window:GetPropertyChangedSignal("Visible"):Connect(function()
	sky.Visible, strip.Visible, steering.Enabled = window.Visible, window.Visible, window.Visible
	grip = nil
	if window.Visible then
		open()
	end
end)

local context = make("InputContext", {}, script)
local action = make("InputAction", { Name = "Skills" }, context)
make("InputBinding", { KeyCode = Enum.KeyCode.K }, action)
MenuBar.add("Skills", "chart", action, "K")
action.Pressed:Connect(function()
	Screens.toggle(window)
end)
Screens.stop("Skills", window)

Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: Progression.Profile })
	local before = character
	character = data.character
	local rank = data.character.skills.rank
	local rose = before ~= nil and before.race == data.character.race and lastRank ~= nil and rank > lastRank
	lastRank = rank
	refresh()
	if rose then
		-- everybody on the server hears about a new god, see NewGod
		if rank < #Ranks then
			local race = data.character.race
			ceremony("New rank", SkillTree.title(race, rank), Ranks[rank].line, tintOf(race))
		end
		open()
	end
end)
Net.event("NewGod").OnClientEvent:Connect(function(who: string, race: string)
	ceremony("A new god walks the world", SkillTree.title(race, #Ranks), who, tintOf(race))
end)
Net.event("Ready"):FireServer()
