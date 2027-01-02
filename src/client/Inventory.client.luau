--!strict
-- B: the bag, with weapons, items and story items (no weapons tab while combat is in the lab)
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Boons = require(Shared.Data.Boons)
local Items = require(Shared.Data.Items)
local Races = require(Shared.Data.Races)
local Recipes = require(Shared.Data.Recipes)
local WeaponTypes = require(Shared.Data.WeaponTypes)
local Net = require(Shared.Net)
local Features = require(Shared.Features)
local Boon = require(Shared.Rules.Boon)
local Look = require(Shared.Rules.Look)
local Progression = require(Shared.Rules.Progression)
local Stats = require(Shared.Rules.Stats)
local Weapon = require(Shared.Rules.Weapon)
local Acts = require(script.Parent:WaitForChild("Acts"))
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local MenuBar = require(script.Parent:WaitForChild("MenuBar"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)
-- the metal of a thing, as the stone in the corner of its plate
local RIM: { [string]: Color3 } = {
	wood = Color3.fromRGB(176, 180, 186),
	iron = Color3.fromRGB(128, 130, 138),
	fae = Color3.fromRGB(52, 151, 159),
}
type Tab = { name: string, kinds: { [string]: string }, empty: string }
local TABS: { Tab } = {
	{ name = "Weapons", kinds = { weapon = "Weapon" }, empty = "No weapons yet. Pick a race to get your first one." },
	{
		name = "Armour",
		kinds = { armour = "Armour" },
		empty = "No armour yet. Buy a coat from Mira the Cook, or have some made by Dunmar the Smith.",
	},
	{
		name = "Items",
		kinds = { material = "Crafting material", food = "Food" },
		empty = "Nothing here yet. Defeat enemies, or gather food and ore.",
	},
	{
		name = "Looks",
		kinds = { outfit = "Outfit", belt = "On the belt", temper = "Blade light" },
		empty = "Nothing here yet. Shops sell outfits, things for your belt and blade lights.",
	},
	{ name = "Story", kinds = { quest = "Story item" }, empty = "Items from story quests will be kept here." },
}
-- story items come from quests, which are off too; they stay in the save
if not Features.Quests then
	table.remove(TABS, 5)
end
-- weapons are built and tested in the lab until combat comes back, they stay in the save meanwhile
if not Features.Combat then
	table.remove(TABS, 2)
	table.remove(TABS, 1)
end

local equip = if Features.Combat then Net.event("EquipWeapon") else nil
local wear = if Features.Combat then Net.event("WearArmour") else nil
local eat = if Features.Combat then Net.event("UseItem") else nil
local keep = Net.event("WearKeepsake")
local profile: Progression.Profile? = nil
local tab = 1
local selected: string? = nil
local known: { [string]: boolean }? = nil

local gui = Theme.screen("Inventory", 6)
local layer = Theme.screen("Finds", 3)
local sheet = Screens.sheet(gui, "Bag", Vector2.new(880, 540))
local window, compact = sheet.window, sheet.compact
local coins = Theme.text(sheet.head, {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -60, 0, 0),
	Size = UDim2.new(0, 120, 1, -8),
	TextSize = if compact then 16 else 19,
	TextXAlignment = Enum.TextXAlignment.Right,
})
local purse = make("Frame", {
	AnchorPoint = Vector2.new(1, 0),
	BackgroundTransparency = 1,
	Position = UDim2.new(1, -34, 0, 0),
	Size = UDim2.new(0, 20, 1, -8),
}, sheet.head)
Glyph.draw(purse, "coin", 17, Theme.gold, Theme.panel)

local SIDE = if compact then 236 else 306
local CELL = if compact then Vector2.new(92, 106) else Vector2.new(119, 140)
local grid = make("ScrollingFrame", {
	Name = "Grid",
	Active = true,
	AutomaticCanvasSize = Enum.AutomaticSize.Y,
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	CanvasSize = UDim2.new(),
	ScrollBarImageColor3 = Theme.soft,
	ScrollBarThickness = 5,
	ScrollingDirection = Enum.ScrollingDirection.Y,
	Size = UDim2.new(1, -SIDE - 14, 1, 0),
}, sheet.body)
Theme.scroll(grid)
make("UIPadding", {
	PaddingLeft = UDim.new(0, 3),
	PaddingTop = UDim.new(0, 3),
	PaddingBottom = UDim.new(0, 4),
	PaddingRight = UDim.new(0, 10),
}, grid)
make("UIGridLayout", {
	CellSize = UDim2.fromOffset(CELL.X, CELL.Y),
	CellPadding = UDim2.fromOffset(7, 7),
	SortOrder = Enum.SortOrder.LayoutOrder,
}, grid)
local empty = Theme.text(sheet.body, {
	FontFace = Theme.QUOTE,
	-- an empty tab has no panel at the side either, so the middle is the middle of the window
	AnchorPoint = CENTRE,
	Position = UDim2.fromScale(0.5, 0.45),
	Size = UDim2.new(1, -60, 0, 66),
	TextColor3 = Theme.soft,
	TextSize = 16,
	TextWrapped = true,
	TextXAlignment = Enum.TextXAlignment.Center,
})

local side = make("Frame", {
	Name = "Side",
	AnchorPoint = Vector2.new(1, 0),
	BackgroundTransparency = 1,
	Position = UDim2.fromScale(1, 0),
	Size = UDim2.new(0, SIDE, 1, 0),
}, sheet.body)
local PICTURE = if compact then 0 else 148
local stage = make("Frame", {
	BackgroundColor3 = Theme.well,
	BorderSizePixel = 0,
	Size = UDim2.new(1, 0, 0, PICTURE),
	Visible = not compact,
}, side)
local y = if compact then 0 else PICTURE + 10
local function lineOf(high: number, props: { [string]: any }): TextLabel
	props.Position = UDim2.fromOffset(0, y)
	props.Size = UDim2.new(1, 0, 0, high)
	y += high
	return Theme.text(side, props)
end
local title = lineOf(26, { TextSize = if compact then 19 else 23, TextTruncate = Enum.TextTruncate.AtEnd })
local kind = lineOf(18, { FontFace = Theme.LABEL, TextColor3 = Theme.soft, TextTruncate = Enum.TextTruncate.AtEnd })
local about = lineOf(if compact then 36 else 60, {
	FontFace = Theme.BODY,
	TextSize = 14,
	TextTruncate = Enum.TextTruncate.AtEnd,
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
})
y += 4

type Bar = { row: Frame, fill: Frame, mark: Frame, value: TextLabel }
local bars: { [string]: Bar } = {}
local barsAt = y
for _, stat in { "Damage", "Speed", "Reach" } do
	local row = make("Frame", {
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(0, y),
		Size = UDim2.new(1, 0, 0, 20),
	}, side)
	y += if compact then 18 else 24
	Theme.text(row, { FontFace = Theme.LABEL, Text = stat, Size = UDim2.new(0, 60, 1, 0) })
	local track = Theme.strip(row, {
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = Theme.line,
		Position = UDim2.new(0, 64, 0.5, 0),
		Size = UDim2.new(1, -124, 0, 7),
	})
	local fill = Theme.strip(track, { BackgroundColor3 = Theme.ink, Size = UDim2.fromScale(0.5, 1), ZIndex = 2 })
	-- where the weapon in hand sits
	local mark = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundColor3 = Theme.accent,
		BorderSizePixel = 0,
		Size = UDim2.fromOffset(3, 17),
		ZIndex = 3,
	}, track)
	local value = Theme.text(row, {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.fromScale(1, 0),
		Size = UDim2.new(0, 48, 1, 0),
		TextXAlignment = Enum.TextXAlignment.Right,
	})
	bars[stat] = { row = row, fill = fill, mark = mark, value = value }
end
local note = lineOf(if compact then 20 else 40, {
	FontFace = Theme.LABEL,
	TextColor3 = Theme.soft,
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
})
local noteAt, aboutAt, aboutSize = note.Position, about.Position, about.Size
if compact then
	stage.Position, stage.Size = UDim2.fromOffset(0, 48), UDim2.new(0, 104, 1, -98)
end
local use = Theme.button(side, "go", {
	Name = "Equip",
	AnchorPoint = Vector2.new(0, 1),
	Position = UDim2.fromScale(0, 1),
	Size = UDim2.new(1, 0, 0, if compact then 44 else 48),
	TextSize = 18,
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
	local item = Items[id]
	-- worn where everybody sees it, so on a phone it gets the room of the three blades
	local keepsake = item.kind == "outfit" or item.kind == "belt" or item.kind == "temper" or item.kind == "armour"
	stage.Visible = not compact or keepsake
	if stage.Visible then
		ItemPicture(stage, id, { Size = UDim2.fromScale(1, 1) }, true)
		Theme.round(stage, Theme.CARD)
		Theme.border(stage, Theme.line, 1)
	end
	title.Text = if p.weapon.id == id then Look.weaponName(p) or item.name else item.name
	about.Text = item.description
	-- there the words go beside the picture
	local beside = compact and keepsake
	about.Position = if beside then UDim2.fromOffset(114, 46) else aboutAt
	about.Size = if beside then UDim2.new(1, -114, 1, -96) else aboutSize
	note.Visible = not beside
	local isWeapon = item.kind == "weapon"
	use.Visible = isWeapon
	for _, bar in bars do
		bar.row.Visible = isWeapon
	end
	-- without the three blades the note moves up to the words
	note.Position = if isWeapon then noteAt else UDim2.fromOffset(0, barsAt)
	if not isWeapon then
		kind.Text = `{TABS[tab].kinds[item.kind]}, you have {p.inventory[id] or 0}`
		note.Text = ""
		local ready = true
		if item.kind == "armour" then
			ready = p.level >= (item.level or 1)
			local numbers =
				`{math.round((item.health or 0) * 100)}% more health, {math.round((item.guard or 0) * 100)}% less damage`
			local cover = "A bought or found outfit covers its look, not its numbers"
			-- on a phone there is no room for the note
			kind.Text = if beside then numbers else "Armour"
			about.Text = if beside then `{item.description}\n{cover}` else item.description
			note.Text = `{numbers} taken. {cover}`
			use.Text = if p.armour == id then "Take off" elseif ready then "Wear" else `From level {item.level}`
			use.Visible = wear ~= nil
		elseif keepsake then
			kind.Text = TABS[tab].kinds[item.kind]
			note.Text = if item.kind == "temper"
				then "Colours the edge and the trail of every weapon you hold"
				else "Everybody can see it. Only for looks"
			use.Text = if Look.worn(p, id) then "Take off" else "Put on"
			use.Visible = true
		elseif item.boon then
			local boon = Boons[item.boon]
			local now, left = Boon.of(p)
			note.Text = if now == boon
				then `{boon.words}, for {left} more enemies`
				else `{boon.words} for {boon.kills} enemies or one boss`
			use.Text = "Drink"
			use.Visible = eat ~= nil
			ready = not (now == boon and left >= boon.kills)
		elseif item.kind == "food" and (item.heal or item.mana) then
			note.Text = if item.heal
				then `Gives back {math.round(item.heal * 100)}% of your health`
				else `Gives back {math.round((item.mana or 0) * 100)}% of your mana`
			use.Text = "Use"
			use.Visible = eat ~= nil
		end
		Theme.enable(use, ready)
		return
	end
	local weaponType = WeaponTypes[item.weaponType or ""]
	local upgrade = if p.weapon.id == id then p.weapon.upgrade else p.weapons[id] or 0
	kind.Text = `{if p.weapon.id == id and Look.hue(p) then item.name .. ", " else ""}{weaponType.name}, {string.lower(
		weaponType.weight
	)}{if upgrade > 0 then `, upgraded +{upgrade}` else ""}`
	local now = stats(p, id)
	local held = if Items[p.weapon.id] then stats(p, p.weapon.id) else now
	for stat, bar in bars do
		-- every bar is read against the strongest thing it could be at this level
		local full = if stat == "Damage" then 2.6 * (Stats.of(p).power + 42) elseif stat == "Speed" then 4.4 else 55
		bar.fill.Size = UDim2.fromScale(math.clamp(now[stat] / full, 0.03, 1), 1)
		bar.mark.Position = UDim2.fromScale(math.clamp(held[stat] / full, 0, 1), 0.5)
		bar.mark.Visible = p.weapon.id ~= id
		bar.value.Text = if stat == "Speed" then string.format("%.1f/s", now[stat]) else string.format("%d", now[stat])
		local change = now[stat] - held[stat]
		bar.value.TextColor3 = if change > 0.05 then Theme.good elseif change < -0.05 then Theme.danger else Theme.ink
	end
	local fits = Weapon.canUse(p.race, id)
	local usable = fits and p.level >= Weapon.levelOf(id)
	local using = p.weapon.id == id
	Theme.enable(
		use,
		usable and not using,
		if using
			then "In hand"
			elseif usable then "Equip"
			elseif fits then `From level {Weapon.levelOf(id)}`
			else "Your race cannot use this"
	)
	note.Text = if usable and Weapon.mastery(p.race, id) < 1
		then "Not your race's weapon: 25% less damage"
		elseif using then ""
		else "The red line is the weapon in your hand"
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

local refresh: () -> ()
local cards: { [string]: { button: TextButton, edge: UIStroke } } = {}
local function mark(id: string)
	local one = cards[id]
	if one then
		local chosen = id == selected
		one.button.BackgroundColor3 = if chosen then Theme.light else Theme.well
		one.edge.Color, one.edge.Thickness = if chosen then Theme.accent else Theme.line, if chosen then 2.5 else 1
	end
end

local function tag(parent: Instance, text: string, colour: Color3, ink: Color3)
	local label = Theme.text(parent, {
		AnchorPoint = Vector2.new(1, 0),
		BackgroundColor3 = colour,
		BackgroundTransparency = 0,
		Position = UDim2.new(1, -4, 0, 4),
		Size = UDim2.fromOffset(#text * 6.5 + 12, 18),
		Text = text,
		TextColor3 = ink,
		TextSize = 13,
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = 3,
	})
	Theme.round(label, Theme.TAG)
end

local function card(p: Progression.Profile, entry: { id: string, count: number }, order: number)
	local id = entry.id
	local item = Items[id]
	local isWeapon = item.kind == "weapon"
	local own, usable = isWeapon and isOwn(p, id), not isWeapon or Weapon.canUse(p.race, id)
	local b = make("TextButton", {
		Name = id,
		AutoButtonColor = false,
		BorderSizePixel = 0,
		LayoutOrder = order,
		Text = "",
	}, grid) :: TextButton
	Theme.round(b, Theme.CARD)
	cards[id] = { button = b, edge = Theme.border(b, Theme.line, 1) }
	mark(id)
	local names = if compact then 32 else 38
	-- the tag has the top line for itself, so it never lies on the picture
	local shown = ItemPicture(b, id, { Position = UDim2.fromOffset(6, 19), Size = UDim2.new(1, -12, 1, -names - 21) })
	shown.ImageTransparency = if usable then 0 else 0.6
	Theme.text(b, {
		Position = UDim2.new(0, 4, 1, -names),
		Size = UDim2.new(1, -8, 0, names - 2),
		Text = item.name,
		TextColor3 = if usable then Theme.ink else Theme.soft,
		TextSize = if compact then 13 else 15,
		TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Center,
	})
	if item.tier and RIM[item.tier] then
		Theme.border(Theme.diamond(b, UDim2.fromOffset(12, 12), 13, RIM[item.tier], 3), Theme.ink, 1)
	end
	local worn = (item.kind == "armour" and p.armour == id) or Look.worn(p, id)
	if worn or (isWeapon and p.weapon.id == id) then
		tag(b, if worn then "Worn" else "In hand", Theme.accent, Theme.white)
	elseif own then
		tag(b, "Your race", Theme.gold, Theme.ink)
	elseif entry.count > 1 then
		tag(b, tostring(entry.count), Theme.ink, Theme.light)
	end
	b.Activated:Connect(function()
		local mine, before = profile, selected
		if not mine then
			return
		end
		-- the list stays as it is: written anew it would lose the place of the finger and of the gamepad
		selected = id
		if before then
			mark(before)
		end
		mark(id)
		describe(mine)
		if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad and use.Visible and use.Active then
			GuiService.SelectedObject = use
		end
	end)
end

local showTab: (number) -> ()
local drawnTab = 0
function refresh()
	local p = profile
	if not p or not window.Visible then
		return
	end
	coins.Text = tostring(p.coins)
	showTab(tab)
	local focus = GuiService.SelectedObject
	local stood = if focus and focus.Parent == grid then focus.Name else nil
	local at = if drawnTab == tab then grid.CanvasPosition else Vector2.zero
	drawnTab = tab
	table.clear(cards)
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
	grid.CanvasPosition = at
	local again = stood and cards[stood]
	if again then
		GuiService.SelectedObject = again.button
	end
	empty.Text = if #list == 0 then TABS[tab].empty else ""
	describe(p)
end

local names = {}
for i, entry in TABS do
	names[i] = entry.name
end
showTab = Screens.tabs(sheet, names, function(i: number)
	tab, selected = i, nil
	refresh()
end)
use.Activated:Connect(function()
	local p = profile
	local item = if selected then Items[selected] else nil
	if not (p and selected and item) then
		return
	end
	if item.kind == "armour" and wear then
		wear:FireServer(if p.armour == selected then "" else selected)
	elseif item.kind == "outfit" or item.kind == "belt" or item.kind == "temper" then
		keep:FireServer(selected)
	elseif item.kind == "food" and eat then
		eat:FireServer(selected)
		Acts.ask("eat")
	elseif equip and p.weapon.id ~= selected and Weapon.canUse(p.race, selected :: string) then
		equip:FireServer(selected)
	end
end)
window:GetPropertyChangedSignal("Visible"):Connect(refresh)

-- a slip at the left edge for new weapons, armour and story items
local MAX_TOASTS = 3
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
	local high = if compact then 44 else 58
	-- on a phone the slips hang under the map, above the thumb
	local top = if compact then UDim.new(0, 110 + (slot - 1) * 50) else UDim.new(0.36, (slot - 1) * 66)
	local away, home = UDim2.new(UDim.new(0, -320), top), UDim2.new(UDim.new(0, 0), top)
	local slip = Theme.strip(layer, {
		BackgroundColor3 = Theme.night,
		Position = away,
		Size = UDim2.fromOffset(if compact then 200 else 244, high),
	})
	ItemPicture(
		slip,
		id,
		{ Position = UDim2.fromOffset(6, 3), Size = UDim2.fromOffset(high - 6, high - 6), ZIndex = 2 }
	)
	local what = Items[id].kind
	Theme.text(slip, {
		FontFace = Theme.LABEL,
		Position = UDim2.new(0, high + 8, 0.5, -20),
		Size = UDim2.new(1, -high - 10, 0, 18),
		Text = if what == "weapon" then "New weapon" elseif what == "armour" then "New armour" else "Story item",
		TextColor3 = Theme.gold,
		TextSize = 14,
		ZIndex = 2,
	})
	Theme.text(slip, {
		Position = UDim2.new(0, high + 8, 0.5, -2),
		Size = UDim2.new(1, -high - 10, 0, 20),
		Text = Items[id].name,
		TextColor3 = Theme.white,
		TextSize = 16,
		TextTruncate = Enum.TextTruncate.AtEnd,
		ZIndex = 2,
	})
	Theme.tween(slip, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = home })
	task.delay(4, function()
		Theme.tween(slip, TweenInfo.new(0.2), { Position = away })
		task.wait(0.25)
		slip:Destroy()
		toasts[slot] = nil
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

local context = make("InputContext", {}, script)
local action = make("InputAction", { Name = "Bag" }, context)
for _, key in { Enum.KeyCode.B, Enum.KeyCode.DPadLeft } do
	make("InputBinding", { KeyCode = key }, action)
end
MenuBar.add("Bag", "bag", action, "B")
action.Pressed:Connect(function()
	Screens.toggle(window)
end)
Screens.stop("Bag", window)
Net.event("Ready"):FireServer()
