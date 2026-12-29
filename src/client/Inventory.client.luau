--!strict
-- B: the bag, with weapons, items and story items (no weapons tab while combat is in the lab)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Items = require(Shared.Data.Items)
local Races = require(Shared.Data.Races)
local Recipes = require(Shared.Data.Recipes)
local WeaponTypes = require(Shared.Data.WeaponTypes)
local ItemModel = require(Shared.ItemModel)
local Net = require(Shared.Net)
local Features = require(Shared.Features)
local Progression = require(Shared.Rules.Progression)
local Stats = require(Shared.Rules.Stats)
local Weapon = require(Shared.Rules.Weapon)
local Art = require(script.Parent:WaitForChild("SkillArt"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local WHITE = Color3.new(1, 1, 1)
local CARD = Color3.fromRGB(34, 36, 50)
local GREY = Color3.fromRGB(58, 61, 76)
local GOOD = Color3.fromRGB(116, 214, 120)
local GOLD = Color3.fromRGB(255, 200, 84)
local BAD = Color3.fromRGB(240, 120, 104)
local RIM: { [string]: Color3 } = {
	wood = Color3.fromRGB(150, 116, 78),
	iron = Color3.fromRGB(128, 130, 138),
	fae = Color3.fromRGB(52, 151, 159),
	armour = Color3.fromRGB(150, 128, 92),
	material = Color3.fromRGB(96, 150, 110),
	food = Color3.fromRGB(206, 150, 64),
	quest = Color3.fromRGB(178, 112, 236),
}
type Tab = { name: string, kinds: { [string]: string }, empty: string }
local TABS: { Tab } = {
	{ name = "Weapons", kinds = { weapon = "Weapon" }, empty = "No weapons yet. Pick a race to get your first one." },
	{
		name = "Armour",
		kinds = { armour = "Armour" },
		empty = "No armour yet. Mira sells a Street Wanderer coat, Nimwe and Dunmar make the rest.",
	},
	{
		name = "Items",
		kinds = { material = "Crafting material", food = "Food" },
		empty = "Nothing here yet. Defeat monsters and gather around the city.",
	},
	{ name = "Story", kinds = { quest = "Story item" }, empty = "Items from story quests will be kept here." },
}
-- story items come from quests, which are off too; they stay in the save
if not Features.Quests then
	table.remove(TABS, 4)
end
-- weapons are built and tested in the lab until combat comes back, they stay in the save meanwhile
if not Features.Combat then
	table.remove(TABS, 2)
	table.remove(TABS, 1)
end

local player = Players.LocalPlayer
local equip = if Features.Combat then Net.event("EquipWeapon") else nil
local wear = if Features.Combat then Net.event("WearArmour") else nil
local eat = if Features.Combat then Net.event("UseItem") else nil
local profile: Progression.Profile? = nil
local tab = 1
local selected: string? = nil
local known: { [string]: boolean }? = nil

local gui = Theme.make("ScreenGui", {
	Name = "Inventory",
	ResetOnSpawn = false,
	DisplayOrder = 6,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
}, player:WaitForChild("PlayerGui"))
-- the button and notices sit on their own lower layer so they never cover a window
local layer = Theme.make("ScreenGui", {
	Name = "BagButton",
	ResetOnSpawn = false,
	DisplayOrder = 3,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
}, player:WaitForChild("PlayerGui"))
local window = Screens.window(gui, Vector2.new(780, 460))
window.BackgroundColor3 = Art.PANEL
local rim = window:FindFirstChildOfClass("UIStroke")
if rim then
	rim.Color, rim.Transparency = Art.EDGE, 0
end

local function button(parent: Instance, props: { [string]: any }): TextButton
	local defaults = {
		Font = Enum.Font.GothamBold,
		TextSize = 15,
		TextColor3 = WHITE,
		BackgroundColor3 = GREY,
		BorderSizePixel = 0,
	}
	for key, value in props do
		(defaults :: any)[key] = value
	end
	local b = Theme.make("TextButton", defaults, parent)
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 8) }, b)
	return b
end

-- a small picture of the real model, seen from the side with the tip up
local function picture(parent: Instance, id: string, props: { [string]: any }): ViewportFrame
	props.BackgroundTransparency = 1
	props.Ambient = Color3.fromRGB(170, 170, 185)
	props.LightColor = Color3.fromRGB(255, 246, 230)
	props.LightDirection = Vector3.new(-1, -0.6, 0.4)
	local view = Theme.make("ViewportFrame", props, parent)
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, piece in ItemModel.build(id) do
		local item = Items[id]
		-- the off hand sits beside the main one so both can be seen
		local shift = if not piece.left
			then CFrame.identity
			-- turned half round: in the hand the shield's face looks away from the arm, so the camera saw its back
			elseif item.weaponType == "sword_shield" then CFrame.new(0, -1.6, -1) * CFrame.Angles(0, math.pi, 0)
			else CFrame.new(0, -1.5, 0.3)
		piece.part.CFrame = shift * piece.offset
		piece.part.Anchored = true
		piece.part.Parent = view
		local reach = piece.part.Size.Magnitude / 2 * 0.8
		low = low:Min(piece.part.Position - Vector3.one * reach)
		high = high:Max(piece.part.Position + Vector3.one * reach)
	end
	if low.X == math.huge then
		return view
	end
	local middle, size = (low + high) / 2, high - low
	local camera = Instance.new("Camera")
	camera.FieldOfView = 20
	local across = math.max(size.Y, size.Z) * 0.5
	local distance = across / math.tan(math.rad(10))
	camera.CFrame = CFrame.lookAt(middle + Vector3.new(distance, distance * 0.12, 0), middle, Vector3.new(0, 1, -1))
	camera.Parent = view
	view.CurrentCamera = camera
	return view
end

Theme.text(window, {
	Text = "Bag",
	TextColor3 = Art.TEXT,
	TextSize = 24,
	Position = UDim2.fromOffset(20, 12),
	Size = UDim2.fromOffset(120, 34),
})
local coins = Theme.text(window, {
	TextColor3 = Color3.fromRGB(255, 206, 96),
	TextXAlignment = Enum.TextXAlignment.Right,
	Position = UDim2.fromOffset(500, 12),
	Size = UDim2.fromOffset(210, 34),
})
local close = button(window, {
	Name = "Close",
	Text = "X",
	BackgroundColor3 = Theme.accent,
	Position = UDim2.fromOffset(730, 12),
	Size = UDim2.fromOffset(36, 34),
})
close.Activated:Connect(function()
	Screens.hide(window)
end)

local grid = Theme.make("ScrollingFrame", {
	Name = "Grid",
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	Position = UDim2.fromOffset(16, 104),
	Size = UDim2.fromOffset(452, 342),
	CanvasSize = UDim2.new(),
	AutomaticCanvasSize = Enum.AutomaticSize.Y,
	ScrollBarThickness = 5,
	ScrollBarImageColor3 = Art.EDGE,
}, window)
Theme.make("UIPadding", {
	PaddingLeft = UDim.new(0, 4),
	PaddingTop = UDim.new(0, 4),
	PaddingBottom = UDim.new(0, 4),
}, grid)
Theme.make("UIGridLayout", {
	CellSize = UDim2.fromOffset(102, 118),
	CellPadding = UDim2.fromOffset(8, 8),
	SortOrder = Enum.SortOrder.LayoutOrder,
}, grid)
local empty = Theme.text(window, {
	TextColor3 = Art.DIM,
	TextWrapped = true,
	TextXAlignment = Enum.TextXAlignment.Center,
	Position = UDim2.fromOffset(70, 220),
	Size = UDim2.fromOffset(340, 60),
})

local side = Theme.make("Frame", {
	Name = "Side",
	BackgroundColor3 = Color3.fromRGB(27, 29, 41),
	BorderSizePixel = 0,
	Position = UDim2.fromOffset(484, 60),
	Size = UDim2.fromOffset(282, 386),
}, window)
Theme.make("UICorner", { CornerRadius = UDim.new(0, 8) }, side)
Theme.make("UIStroke", { Color = Art.EDGE, Thickness = 1 }, side)
local stage = Theme.make("Frame", {
	BackgroundColor3 = CARD,
	BorderSizePixel = 0,
	Position = UDim2.fromOffset(12, 12),
	Size = UDim2.new(1, -24, 0, 120),
}, side)
Theme.make("UICorner", { CornerRadius = UDim.new(0, 8) }, stage)
Theme.make("UIGradient", {
	Color = ColorSequence.new(WHITE, Color3.fromRGB(150, 150, 170)),
	Rotation = 90,
}, stage)
local title = Theme.text(side, {
	TextColor3 = Art.TEXT,
	TextSize = 18,
	TextTruncate = Enum.TextTruncate.AtEnd,
	Position = UDim2.fromOffset(14, 138),
	Size = UDim2.new(1, -28, 0, 24),
})
local kind = Theme.text(side, {
	TextColor3 = Art.DIM,
	TextSize = 12,
	Position = UDim2.fromOffset(14, 161),
	Size = UDim2.new(1, -28, 0, 16),
})
local about = Theme.text(side, {
	TextColor3 = Art.TEXT,
	Font = Enum.Font.GothamMedium,
	TextSize = 13,
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
	Position = UDim2.fromOffset(14, 182),
	Size = UDim2.new(1, -28, 0, 50),
})

type Bar = { row: Frame, fill: Frame, mark: Frame, value: TextLabel }
local bars: { [string]: Bar } = {}
for i, stat in { "Damage", "Speed", "Reach" } do
	local row = Theme.make("Frame", {
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(14, 236 + (i - 1) * 22),
		Size = UDim2.new(1, -28, 0, 18),
	}, side)
	Theme.text(row, { Text = stat, TextColor3 = Art.DIM, TextSize = 12, Size = UDim2.fromOffset(60, 18) })
	local track = Theme.make("Frame", {
		BackgroundColor3 = CARD,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(62, 5),
		Size = UDim2.fromOffset(132, 8),
	}, row)
	Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, track)
	local fill = Theme.make("Frame", { BorderSizePixel = 0, BackgroundColor3 = Theme.accent }, track)
	Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, fill)
	-- where the weapon in hand sits
	local mark = Theme.make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = WHITE,
		BorderSizePixel = 0,
		Size = UDim2.fromOffset(2, 14),
		ZIndex = 2,
	}, track)
	local value = Theme.text(row, {
		TextSize = 12,
		TextXAlignment = Enum.TextXAlignment.Right,
		Position = UDim2.new(1, -56, 0, 0),
		Size = UDim2.fromOffset(56, 18),
	})
	bars[stat] = { row = row, fill = fill, mark = mark, value = value }
end
local note = Theme.text(side, {
	TextSize = 12,
	TextColor3 = Art.DIM,
	TextWrapped = true,
	Position = UDim2.fromOffset(14, 302),
	Size = UDim2.new(1, -28, 0, 30),
})
local use = button(side, {
	Name = "Equip",
	TextSize = 16,
	Position = UDim2.new(0, 14, 1, -50),
	Size = UDim2.new(1, -28, 0, 38),
})

local function stats(p: Progression.Profile, id: string): { [string]: number }
	local feel = Weapon.feel(id)
	local upgrade = if p.weapon.id == id then p.weapon.upgrade else p.weapons[id] or 0
	local attack = (Items[id].attack or 0) + upgrade * Recipes.sword_upgrade_1.attackPerUpgrade
	local power = Stats.of(p).power
	return {
		Damage = math.floor(feel.hit * (power + attack) * Weapon.mastery(p.race, id)),
		Speed = feel.pace,
		Reach = feel.range,
	}
end

local function describe(p: Progression.Profile)
	local id = selected
	side.Visible = id ~= nil
	stage:ClearAllChildren()
	if not id then
		return
	end
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 8) }, stage)
	picture(stage, id, { Size = UDim2.fromScale(1, 1) })
	local item = Items[id]
	title.Text = item.name
	about.Text = item.description
	local isWeapon = item.kind == "weapon"
	use.Visible = isWeapon
	for _, bar in bars do
		bar.row.Visible = isWeapon
	end
	if not isWeapon then
		kind.Text = `{TABS[tab].kinds[item.kind]}, you have {p.inventory[id] or 0}`
		note.Text = ""
		local ready = true
		if item.kind == "armour" then
			ready = p.level >= (item.level or 1)
			kind.Text = "Armour"
			note.Text =
				`{math.round((item.health or 0) * 100)}% more health, {math.round((item.guard or 0) * 100)}% less damage taken`
			use.Text = if p.armour == id then "Take off" elseif ready then "Wear" else `From level {item.level}`
			use.Visible = wear ~= nil
		elseif item.kind == "food" and (item.heal or item.mana) then
			note.Text = if item.heal
				then `Gives back {math.round(item.heal * 100)}% of your health`
				else `Gives back {math.round((item.mana or 0) * 100)}% of your mana`
			use.Text = "Use"
			use.Visible = eat ~= nil
		end
		use.BackgroundColor3 = if ready then Theme.accent else GREY
		use.TextColor3 = if ready then WHITE else Art.DIM
		return
	end
	local weaponType = WeaponTypes[item.weaponType or ""]
	local upgrade = if p.weapon.id == id then p.weapon.upgrade else p.weapons[id] or 0
	kind.Text =
		`{weaponType.name}, {string.lower(weaponType.weight)}{if upgrade > 0 then `, upgraded +{upgrade}` else ""}`
	local now = stats(p, id)
	local held = if Items[p.weapon.id] then stats(p, p.weapon.id) else now
	for stat, bar in bars do
		-- every bar is read against the strongest thing it could be at this level
		local full = if stat == "Damage"
			then 2.6 * (Stats.of(p).power + 42)
			elseif stat == "Speed" then 4.4
			else 55
		bar.fill.Size = UDim2.fromScale(math.clamp(now[stat] / full, 0.03, 1), 1)
		bar.mark.Position = UDim2.fromScale(math.clamp(held[stat] / full, 0, 1), 0.5)
		bar.value.Text = if stat == "Speed" then string.format("%.1f/s", now[stat]) else string.format("%d", now[stat])
		local change = now[stat] - held[stat]
		bar.value.TextColor3 = if change > 0.05 then GOOD elseif change < -0.05 then BAD else Art.TEXT
	end
	local fits = Weapon.canUse(p.race, id)
	local usable = fits and p.level >= Weapon.levelOf(id)
	local using = p.weapon.id == id
	use.Text = if using
		then "In hand"
		elseif usable then "Equip"
		elseif fits then `From level {Weapon.levelOf(id)}`
		else "Your race cannot use this"
	use.BackgroundColor3 = if usable and not using then Theme.accent else GREY
	use.TextColor3 = if usable and not using then WHITE else Art.DIM
	note.Text = if usable and Weapon.mastery(p.race, id) < 1
		then "Not your race's weapon: 25% less damage."
		elseif using then ""
		else "The white line marks the weapon in your hand."
end

-- the weapon a race is made for comes first, then what it can use at all
local function isOwn(p: Progression.Profile, id: string): boolean
	local race = Races[p.race]
	return race ~= nil and Items[id].weaponType == Items[race.training].weaponType
end
local function place(p: Progression.Profile, id: string): number
	return if isOwn(p, id) then 1 elseif not Weapon.canUse(p.race, id) then 4 elseif p.weapon.id == id then 2 else 3
end

local function owned(p: Progression.Profile): { { id: string, count: number } }
	local out = {}
	if TABS[tab].kinds.weapon then
		local spare = if Items[p.weapon.id] then { p.weapon.id } else {}
		for id in p.weapons do
			if Items[id] then
				table.insert(spare, id)
			end
		end
		table.sort(spare, function(a, b)
			local first, second = place(p, a), place(p, b)
			return if first == second then Items[a].name < Items[b].name else first < second
		end)
		for _, id in spare do
			table.insert(out, { id = id, count = 1 })
		end
		return out
	end
	for id, count in p.inventory do
		if Items[id] and TABS[tab].kinds[Items[id].kind] then
			table.insert(out, { id = id, count = count })
		end
	end
	table.sort(out, function(a, b)
		return Items[a.id].name < Items[b.id].name
	end)
	return out
end

local tabButtons: { TextButton } = {}
local refresh: () -> ()

local function card(p: Progression.Profile, entry: { id: string, count: number }, order: number)
	local id = entry.id
	local item = Items[id]
	local isWeapon = item.kind == "weapon"
	local own, usable = isWeapon and isOwn(p, id), not isWeapon or Weapon.canUse(p.race, id)
	local b = button(grid, { Name = id, Text = "", LayoutOrder = order, BackgroundColor3 = CARD })
	Theme.make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Color = if id == selected then WHITE elseif own then GOLD else RIM[item.tier or item.kind],
		Thickness = if id == selected or own then 3 else 1.5,
	}, b)
	local shown = picture(b, id, { Position = UDim2.fromOffset(6, 4), Size = UDim2.new(1, -12, 0, 80) })
	if own then
		local tag = Theme.text(b, {
			Text = "YOUR RACE",
			TextColor3 = Color3.fromRGB(52, 34, 6),
			TextSize = 10,
			TextXAlignment = Enum.TextXAlignment.Center,
			BackgroundTransparency = 0,
			BackgroundColor3 = GOLD,
			AnchorPoint = Vector2.new(0.5, 0),
			Position = UDim2.new(0.5, 0, 0, 68),
			Size = UDim2.fromOffset(70, 16),
			ZIndex = 3,
		})
		Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, tag)
	end
	shown.ImageTransparency = if usable then 0 else 0.6
	Theme.text(b, {
		Text = item.name,
		TextColor3 = if usable then Art.TEXT else Art.DIM,
		TextSize = 11,
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Center,
		Position = UDim2.new(0, 4, 1, -32),
		Size = UDim2.new(1, -8, 0, 28),
	})
	local worn = item.kind == "armour" and p.armour == id
	local inHand = worn or (item.kind == "weapon" and p.weapon.id == id)
	if entry.count > 1 or inHand then
		local tag = Theme.text(b, {
			Text = if worn then "WORN" elseif inHand then "IN HAND" else `x{entry.count}`,
			TextColor3 = WHITE,
			TextSize = if inHand then 10 else 13,
			TextXAlignment = Enum.TextXAlignment.Center,
			BackgroundTransparency = 0,
			BackgroundColor3 = if inHand then Theme.accent else GREY,
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.new(1, -5, 0, 5),
			Size = UDim2.fromOffset(if inHand then 54 else 34, 18),
			ZIndex = 3,
		})
		Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, tag)
	end
	b.Activated:Connect(function()
		selected = id
		refresh()
	end)
end

function refresh()
	local p = profile
	if not p or not window.Visible then
		return
	end
	coins.Text = `{p.coins} coins`
	for i, b in tabButtons do
		b.BackgroundColor3 = if i == tab then Theme.accent else GREY
	end
	for _, child in grid:GetChildren() do
		if child:IsA("TextButton") then
			child:Destroy()
		end
	end
	local list = owned(p)
	local still = false
	for _, entry in list do
		still = still or entry.id == selected
	end
	if not still then
		selected = if list[1] then list[1].id else nil
	end
	for i, entry in list do
		card(p, entry, i)
	end
	empty.Text = if #list == 0 then TABS[tab].empty else ""
	describe(p)
end

for i, entry in TABS do
	tabButtons[i] = button(window, {
		Name = entry.name,
		Text = entry.name,
		Position = UDim2.fromOffset(20 + (i - 1) * 118, 58),
		Size = UDim2.fromOffset(110, 34),
	})
	tabButtons[i].Activated:Connect(function()
		tab, selected = i, nil
		refresh()
	end)
end
use.Activated:Connect(function()
	local p = profile
	local item = if selected then Items[selected] else nil
	if not (p and selected and item) then
		return
	end
	if item.kind == "armour" and wear then
		wear:FireServer(if p.armour == selected then "" else selected)
	elseif item.kind == "food" and eat then
		eat:FireServer(selected)
	elseif equip and p.weapon.id ~= selected and Weapon.canUse(p.race, selected :: string) then
		equip:FireServer(selected)
	end
end)
window:GetPropertyChangedSignal("Visible"):Connect(refresh)

-- a slip at the side of the screen for new weapons and story items
local MAX_TOASTS = 4
local toasts: { [number]: boolean } = {}
local function toast(id: string)
	local slot = 1
	while toasts[slot] do
		slot += 1
	end
	if slot > MAX_TOASTS then
		return
	end
	toasts[slot] = true
	local slip = Theme.make("Frame", {
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = Art.PANEL,
		BorderSizePixel = 0,
		Position = UDim2.new(0, -300, 0.42, (slot - 1) * 72),
		Size = UDim2.fromOffset(270, 62),
	}, layer)
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 8) }, slip)
	Theme.make("UIStroke", { Color = RIM[Items[id].tier or Items[id].kind], Thickness = 2 }, slip)
	picture(slip, id, { Position = UDim2.fromOffset(6, 4), Size = UDim2.fromOffset(54, 54) })
	Theme.text(slip, {
		Text = if Items[id].kind == "weapon"
			then "New weapon"
			elseif Items[id].kind == "armour" then "New armour"
			else "Story item",
		TextColor3 = Art.DIM,
		TextSize = 12,
		Position = UDim2.fromOffset(70, 10),
		Size = UDim2.fromOffset(190, 16),
	})
	Theme.text(slip, {
		Text = Items[id].name,
		TextColor3 = Art.TEXT,
		TextSize = 16,
		TextTruncate = Enum.TextTruncate.AtEnd,
		Position = UDim2.fromOffset(70, 28),
		Size = UDim2.fromOffset(192, 22),
	})
	local ease = TweenInfo.new(0.35, Enum.EasingStyle.Back)
	TweenService:Create(slip, ease, { Position = UDim2.new(0, 14, 0.42, (slot - 1) * 72) }):Play()
	task.delay(4, function()
		local away = UDim2.new(0, -300, 0.42, (slot - 1) * 72)
		local leave = TweenService:Create(slip, TweenInfo.new(0.3), { Position = away })
		leave.Completed:Once(function()
			slip:Destroy()
			toasts[slot] = nil
		end)
		leave:Play()
	end)
end

Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: Progression.Profile })
	local p = data.character
	profile = p
	local now: { [string]: boolean } = {}
	if Features.Combat then
		for id in p.weapons do
			now[id] = true
		end
		now[p.weapon.id] = true
	end
	for id in p.inventory do
		local sort = Items[id] and Items[id].kind
		if (Features.Quests and sort == "quest") or (Features.Combat and sort == "armour") then
			now[id] = true
		end
	end
	-- race weapons have their own screen, so only later finds are announced
	if known then
		for id in now do
			if not known[id] and Items[id] and not Items[id].training then
				toast(id)
			end
		end
	end
	known = now
	refresh()
end)

local context = Theme.make("InputContext", {}, script)
local action = Theme.make("InputAction", { Name = "Bag" }, context)
for _, key in { Enum.KeyCode.B, Enum.KeyCode.DPadLeft } do
	Theme.make("InputBinding", { KeyCode = key }, action)
end
local open = button(layer, {
	Name = "Open",
	Text = "Bag",
	TextSize = 16,
	BackgroundColor3 = Theme.accent,
	Position = UDim2.new(1, -312, 0, 8),
	Size = UDim2.fromOffset(70, 32),
})
Theme.make("InputBinding", { UIButton = open }, action)
action.Pressed:Connect(function()
	Screens.toggle(window)
end)
Net.event("Ready"):FireServer()
