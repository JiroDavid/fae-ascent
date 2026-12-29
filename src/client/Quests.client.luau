--!strict
-- level, coins, quest tracker, NPC dialogue and crafting. Off while the main game is about map design
-- (Features.Quests); the quest NPCs then talk through NpcTalk.client like everyone else.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Quests then
	return
end
local Net = require(Shared.Net)
local Features = require(Shared.Features)
local Bounties = require(Shared.Data.Bounties)
local Items = require(Shared.Data.Items)
local Npcs = require(Shared.Data.Npcs)
local Quests = require(Shared.Data.Quests)
local Races = require(Shared.Data.Races)
local Recipes = require(Shared.Data.Recipes)
local Shops = require(Shared.Data.Shops)
local Crafting = require(Shared.Rules.Crafting)
local Progression = require(Shared.Rules.Progression)
local Quest = require(Shared.Rules.Quest)
local Shop = require(Shared.Rules.Shop)
local Tips = require(Shared.Rules.Tips)
local Theme = require(script.Parent:WaitForChild("Theme"))

local player = Players.LocalPlayer
local INK = Theme.panel
local ACCENT = Theme.accent

local character: Progression.Profile? = nil
local talking: string? = nil

local gui = Instance.new("ScreenGui")
gui.Name = "Quests"
gui.ResetOnSpawn = false
gui.DisplayOrder = 4
gui.Parent = player:WaitForChild("PlayerGui")

local function make(class: string, props: { [string]: any }, parent: Instance): any
	local o = Instance.new(class :: any) :: any
	for key, value in props do
		o[key] = value
	end
	o.Parent = parent
	return o
end

local function label(parent: Instance, props: { [string]: any }): TextLabel
	local l = make("TextLabel", {
		BackgroundTransparency = 1,
		Font = Enum.Font.GothamBold,
		TextSize = 14,
		TextWrapped = true,
		TextColor3 = Color3.new(1, 1, 1),
		TextStrokeTransparency = 0.4,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Top,
	}, parent)
	for key, value in props do
		(l :: any)[key] = value
	end
	return l
end

-- quest panel on the right, under the menu buttons
local panel = Theme.panelFrame(gui, {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -12, 0, 52),
	Size = UDim2.fromOffset(250, 0),
	AutomaticSize = Enum.AutomaticSize.Y,
})
make("Frame", { Size = UDim2.new(0, 4, 1, 0), BackgroundColor3 = ACCENT, BorderSizePixel = 0 }, panel)
local tracker = label(panel, {
	Position = UDim2.fromOffset(14, 0),
	Size = UDim2.new(1, -20, 0, 0),
	AutomaticSize = Enum.AutomaticSize.Y,
	TextColor3 = Theme.ink,
	TextStrokeTransparency = 1,
	Text = "Loading your save...",
})
make("UIPadding", { PaddingTop = UDim.new(0, 8), PaddingBottom = UDim.new(0, 8) }, tracker)

local tip = label(gui, {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 44),
	Size = UDim2.new(0.6, 0, 0, 40),
	TextSize = 16,
	TextColor3 = Color3.fromRGB(255, 235, 150),
	TextXAlignment = Enum.TextXAlignment.Center,
})

local window = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -200),
	Size = UDim2.fromOffset(440, 330),
	BackgroundColor3 = INK,
	BackgroundTransparency = 0.08,
	Visible = false,
}, gui)
make("UICorner", {}, window)
make("UIStroke", { Color = ACCENT, Thickness = 2 }, window)
local scale = make("UIScale", {}, window)
local camera = workspace.CurrentCamera
local function fit()
	scale.Scale = math.min(1, camera.ViewportSize.X / 480, camera.ViewportSize.Y / 520)
end
camera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
fit()
local title = label(window, {
	Position = UDim2.fromOffset(16, 10),
	Size = UDim2.new(1, -70, 0, 24),
	TextSize = 19,
	TextColor3 = Color3.fromRGB(196, 116, 8),
	TextStrokeTransparency = 1,
})
local body = label(window, {
	Position = UDim2.fromOffset(16, 42),
	Size = UDim2.new(1, -32, 0, 88),
	TextSize = 16,
	TextColor3 = Theme.ink,
	TextStrokeTransparency = 1,
})
local list = make("ScrollingFrame", {
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	Position = UDim2.fromOffset(16, 134),
	Size = UDim2.new(1, -24, 1, -144),
	CanvasSize = UDim2.new(),
	AutomaticCanvasSize = Enum.AutomaticSize.Y,
	ScrollBarThickness = 5,
	ScrollBarImageColor3 = Theme.soft,
}, window)
make("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, list)

-- what the counter is showing: nothing, its wares, or what it takes off you
local counter: ("buy" | "sell")? = nil

local function close()
	talking, counter = nil, nil
	window.Visible = false
	player:SetAttribute("UIOpen", false)
end
local x = make("TextButton", {
	Text = "X",
	Size = UDim2.fromOffset(32, 32),
	Position = UDim2.new(1, -40, 0, 8),
	BackgroundColor3 = ACCENT,
	TextColor3 = Color3.new(1, 1, 1),
	Font = Enum.Font.GothamBold,
	TextSize = 16,
}, window)
make("UICorner", {}, x)
x.Activated:Connect(close)

local function button(text: string, click: (() -> ())?)
	local b = make("TextButton", {
		Text = text,
		Size = UDim2.new(1, -8, 0, 40),
		Font = Enum.Font.GothamBold,
		TextSize = 14,
		TextWrapped = true,
		TextColor3 = Color3.new(1, 1, 1),
		BackgroundColor3 = if click then ACCENT else Color3.fromRGB(150, 150, 154),
	}, list)
	make("UICorner", {}, b)
	if click then
		b.Activated:Connect(click)
	end
end

-- the weapons of other races would only make the list long
local function offered(p: Progression.Profile, id: string): boolean
	local recipe = Recipes[id]
	local made = recipe.makes and Items[recipe.makes]
	if not made then
		return Features.Combat and p.weapon.id ~= "" and p.weapon.upgrade == recipe.upgradeFrom
	elseif Crafting.owned(p, recipe.makes :: string) then
		return false
	end
	local race = Races[p.race]
	return made.kind ~= "weapon"
		or (Features.Combat and race ~= nil and made.weaponType == Items[race.training].weaponType)
end

local function recipeButton(p: Progression.Profile, id: string)
	local recipe = Recipes[id]
	local cost = {}
	for item, n in recipe.cost do
		table.insert(cost, `{Items[item].name} {math.min(p.inventory[item] or 0, n)}/{n}`)
	end
	table.sort(cost)
	table.insert(cost, `{recipe.coins} coins`)
	local made = recipe.makes and Items[recipe.makes]
	local held = Items[p.weapon.id]
	local name = if made then made.name else `{if held then held.name else "Weapon"} +{p.weapon.upgrade + 1}`
	local level = if made and (made.level or 1) > p.level then ` (from level {made.level})` else ""
	local click = nil
	if not Crafting.refuse(p, id) then
		click = function()
			Net.event("Craft"):FireServer(id)
		end
	end
	button(`{name}{level}: {table.concat(cost, ", ")}`, click)
end

local show: () -> ()

local function showCounter(p: Progression.Profile, shopId: string)
	local shop = Shops[shopId]
	title.Text = shop.name
	button("Back", function()
		counter = nil
		show()
	end)
	if counter == "buy" then
		for _, ware in shop.wares do
			local item = Items[ware.item]
			local owned = item.kind == "armour" and Crafting.owned(p, ware.item)
			local click = nil
			if not owned and p.coins >= ware.price then
				click = function()
					Net.event("ShopBuy"):FireServer(shopId, ware.item, 1)
				end
			end
			local price = if owned then "yours already" else `{ware.price} coins`
			button(`{item.name}: {price}`, click)
		end
		return
	end
	local ids = {}
	for id in p.inventory do
		if Items[id] and Items[id].value then
			table.insert(ids, id)
		end
	end
	table.sort(ids)
	for _, id in ids do
		local held = math.min(p.inventory[id], Shop.MOST)
		button(`Sell {held} {Items[id].name}: {held * (Items[id].value :: number)} coins`, function()
			Net.event("ShopSell"):FireServer(shopId, id, held)
		end)
	end
	if #ids == 0 then
		body.Text = "Nothing in your bag that anybody on the four isles buys."
	end
end

function show()
	local p, npc = character, talking
	if not (p and npc) then
		return
	end
	for _, child in list:GetChildren() do
		if child:IsA("TextButton") then
			child:Destroy()
		end
	end
	title.Text = Npcs[npc].name
	body.Text = Npcs[npc].greeting
	local shopId = Shop.of(npc)
	if shopId and counter then
		body.Text = Shops[shopId].line
		showCounter(p, shopId)
		return
	end
	for _, id in Quest.ORDER do
		local quest, progress = Quests[id], p.quests.active[id]
		if quest.npc == npc and Quest.available(p, id) then
			body.Text = quest.offer
			button(`Accept: {quest.title} ({Quest.words(quest)})`, function()
				Net.event("AcceptQuest"):FireServer(id)
			end)
		elseif Quest.receiver(quest) == npc and progress and progress >= quest.count then
			body.Text = quest.complete
			button("Complete: " .. quest.title, function()
				Net.event("TurnInQuest"):FireServer(id)
			end)
		elseif quest.npc == npc and progress then
			body.Text = quest.offer
			button(`{quest.title} ({progress}/{quest.count})`, nil)
		end
	end
	local jobs = {}
	for id in p.bounties.active do
		if Bounties[id] and Bounties[id].npc == npc then
			table.insert(jobs, id)
		end
	end
	table.sort(jobs)
	for _, id in jobs do
		local bounty, progress = Bounties[id], p.bounties.active[id]
		if progress >= bounty.count then
			body.Text = bounty.complete
			button(`Complete: {bounty.title} ({Quest.words(bounty)})`, function()
				Net.event("TurnInQuest"):FireServer(id)
			end)
		else
			local when = if bounty.weekly then "This week" else "Today"
			-- a tap reads out what the job is
			button(`{when}: {bounty.title} ({progress}/{bounty.count})`, function()
				body.Text = bounty.offer
			end)
		end
	end
	if shopId then
		button(`Buy at {Shops[shopId].name}`, function()
			counter = "buy"
			show()
		end)
		button("Sell from your bag", function()
			counter = "sell"
			show()
		end)
	end
	local recipes = {}
	for id, recipe in Recipes do
		if recipe.npc == npc and offered(p, id) then
			table.insert(recipes, id)
		end
	end
	table.sort(recipes, function(one, other)
		local first, second = Recipes[one].order, Recipes[other].order
		return if first == second then one < other else first < second
	end)
	for _, id in recipes do
		recipeButton(p, id)
	end
end

local marker = make("BillboardGui", {
	Size = UDim2.fromOffset(40, 50),
	StudsOffsetWorldSpace = Vector3.new(0, 5.5, 0),
	AlwaysOnTop = true,
	ResetOnSpawn = false,
}, player.PlayerGui)
label(marker, {
	Size = UDim2.fromScale(1, 1),
	Text = "!",
	TextSize = 40,
	TextColor3 = Color3.fromRGB(255, 220, 80),
	TextXAlignment = Enum.TextXAlignment.Center,
})

local shadow: Model? = nil
local function golemShadow(visible: boolean)
	if visible and not shadow then
		local model = Instance.new("Model")
		-- width, height, x, centre height: a hulking shape with lit eyes
		for _, shape in
			{
				{ 8, 9, 0, 6 },
				{ 4, 3.5, 0, 12 },
				{ 3, 9, -5.5, 6 },
				{ 3, 9, 5.5, 6 },
				{ 0.7, 0.4, -0.9, 12.4 },
				{ 0.7, 0.4, 0.9, 12.4 },
			}
		do
			local part = Instance.new("Part")
			part.Anchored, part.CanCollide, part.CanQuery = true, false, false
			local eye = shape[1] < 1
			part.Color = if eye then Color3.fromRGB(255, 80, 50) else Color3.fromRGB(20, 8, 32)
			part.Material = Enum.Material.Neon
			part.Transparency = if eye then 0 else 0.55
			part.Size = Vector3.new(shape[1], shape[2], 1)
			part.CFrame = CFrame.new(shape[3], shape[4] + 2, if eye then -51.4 else -52)
			part.Parent = model
		end
		model.Parent = workspace
		shadow = model
	elseif not visible and shadow then
		shadow:Destroy()
		shadow = nil
	end
end

local function refresh()
	local p = character
	if not p then
		return
	end
	local lines = { `QUESTS          {p.coins} coins` }
	local nextNpc: string? = nil
	for _, id in Quest.ORDER do
		local quest, progress = Quests[id], p.quests.active[id]
		if progress then
			local complete = progress >= quest.count
			table.insert(lines, "")
			table.insert(lines, quest.title)
			table.insert(
				lines,
				if complete then "Return to " .. Npcs[Quest.receiver(quest)].name else `{progress}/{quest.count}`
			)
			if complete or quest.kind == "craft" or quest.kind == "talk" then
				nextNpc = nextNpc or Quest.receiver(quest)
			end
		elseif Quest.available(p, id) then
			table.insert(lines, "")
			table.insert(lines, "Talk to " .. Npcs[quest.npc].name)
			nextNpc = nextNpc or quest.npc
		end
	end
	local jobs = {}
	for id, progress in p.bounties.active do
		local bounty = Bounties[id]
		if bounty then
			local how = if progress >= bounty.count
				then "return to " .. Npcs[bounty.npc].name
				else `{progress}/{bounty.count}`
			table.insert(jobs, `{bounty.title}: {how}`)
		end
	end
	if #jobs > 0 then
		table.sort(jobs)
		table.insert(lines, "")
		table.insert(lines, "BOUNTIES")
		table.move(jobs, 1, #jobs, #lines + 1, lines)
	end
	tracker.Text = table.concat(lines, "\n")
	tip.Text = Tips.current(p) or ""
	local npcs = workspace:FindFirstChild("Npcs")
	local model = npcs and nextNpc and npcs:FindFirstChild(nextNpc)
	marker.Adornee = model and model:FindFirstChild("HumanoidRootPart") :: BasePart?
	marker.Enabled = marker.Adornee ~= nil
	golemShadow(p.quests.active.shadow_at_gate ~= nil or p.quests.done.shadow_at_gate == true)
	show()
end

Net.event("ProfileChanged").OnClientEvent:Connect(function(snapshot)
	character = snapshot.character
	refresh()
end)
-- why the counter said no
Net.event("ShopResult").OnClientEvent:Connect(function(ok: boolean, text: string?)
	if not ok and text and talking then
		body.Text = text
	end
end)
Net.event("Dialogue").OnClientEvent:Connect(function(npc: string)
	if player:GetAttribute("UIOpen") then
		return
	end
	talking, counter = npc, nil
	window.Visible = true
	player:SetAttribute("UIOpen", true)
	show()
end)

task.spawn(function()
	local ready = Net.event("Ready")
	while not character do
		ready:FireServer()
		task.wait(2)
	end
	-- NPC models may arrive after the first snapshot
	task.wait(3)
	refresh()
end)
