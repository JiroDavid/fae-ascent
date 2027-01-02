--!strict
-- the objective line, the quest log (Y) and the sheet of whoever is spoken to: talk, buy, sell, make. Off while the main game is about map design
-- (Features.Quests); the quest NPCs then talk through NpcTalk.client like everyone else.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Quests then
	return
end
local Net = require(Shared.Net)
local Features = require(Shared.Features)
local Fames = require(Shared.Data.Fames)
local Bounties = require(Shared.Data.Bounties)
local Items = require(Shared.Data.Items)
local Npcs = require(Shared.Data.Npcs)
local Quests = require(Shared.Data.Quests)
local Races = require(Shared.Data.Races)
local Recipes = require(Shared.Data.Recipes)
local Shops = require(Shared.Data.Shops)
local Boons = require(Shared.Data.Boons)
local NpcLines = require(Shared.Data.NpcLines)
local Counters = require(Shared.Rules.Counter)
local Crafting = require(Shared.Rules.Crafting)
local Fame = require(Shared.Rules.Fame)
local Gear = require(Shared.Rules.Gear)
local Look = require(Shared.Rules.Look)
local Progression = require(Shared.Rules.Progression)
local Objective = require(Shared.Rules.Objective)
local Quest = require(Shared.Rules.Quest)
local Shop = require(Shared.Rules.Shop)
local Tips = require(Shared.Rules.Tips)
local Acts = require(script.Parent:WaitForChild("Acts"))
local Callers = require(script.Parent:WaitForChild("Callers"))
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local MenuBar = require(script.Parent:WaitForChild("MenuBar"))
local Purse = require(script.Parent:WaitForChild("Purse"))
local Rows = require(script.Parent:WaitForChild("Rows"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))
local TowerGate = require(script.Parent:WaitForChild("TowerGate"))

local player = Players.LocalPlayer
local make = Theme.make
local character: Progression.Profile? = nil
local gui = Theme.screen("Quests", 6)

---------------------------------------------------------------- one sheet for everybody with something to say
type Page = "Talk" | "Buy" | "Sell" | "Make"
type Counter = {
	npc: string,
	-- what was said this time when there is no work to talk about
	greeting: string,
	shop: string?,
	sheet: Screens.Sheet,
	words: TextLabel,
	purse: (coins: number) -> (),
	list: ScrollingFrame,
	pages: { Page },
	page: Page,
	mark: (number) -> (),
	-- the row that is open and how high it is, and where every row began when the list was last written
	open: string?,
	-- the first row opens by itself, so it shows that rows can be opened. A phone has no room for that
	fresh: boolean,
	tops: { [string]: number },
	high: number,
}
local counters: { [string]: Counter } = {}
local talking: Counter? = nil

-- what was asked for at the counter, and the answer the button gives once it has come. `have` grows by it
type Asked = {
	key: string,
	id: string,
	word: string,
	have: (Progression.Profile) -> number,
	before: number,
	till: number,
}
local wish: Asked? = nil
local said: { key: string, id: string, word: string, till: number, fresh: boolean }? = nil

local function ask(p: Progression.Profile, key: string, id: string, word: string, have: (Progression.Profile) -> number)
	wish = { key = key, id = id, word = word, have = have, before = have(p), till = os.clock() + 3 }
end

local function answerFor(key: string): any
	local now = said
	if not now or now.key ~= key or now.till <= os.clock() then
		return nil
	end
	return { word = now.word, left = now.till - os.clock(), fresh = now.fresh }
end

-- the weapons of other races would only make the list long
local function offered(p: Progression.Profile, id: string): boolean
	local recipe = Recipes[id]
	local made = recipe.makes and Items[recipe.makes]
	if not made then
		return Features.Combat and p.weapon.id ~= "" and p.weapon.upgrade == recipe.upgradeFrom
	elseif Gear.hidden(recipe.makes :: string) or Crafting.owned(p, recipe.makes :: string) then
		return false
	end
	local race = Races[p.race]
	return made.kind ~= "weapon"
		or (Features.Combat and race ~= nil and made.weaponType == Items[race.training].weaponType)
end

local function recipeRow(p: Progression.Profile, id: string): Rows.Row
	local recipe = Recipes[id]
	local makes = recipe.makes
	local made = makes and Items[makes]
	local key = makes or "upgrade"
	local done = makes ~= nil and Crafting.owned(p, makes)
	local held = Items[p.weapon.id]
	local ready = Crafting.refuse(p, id) == nil
	return {
		title = if made then made.name else `{if held then held.name else "Weapon"} +{p.weapon.upgrade + 1}`,
		about = if made and (made.level or 1) > p.level
			then `You need level {made.level} to use it`
			elseif made then made.description
			else "Your weapon gets stronger",
		costs = if done then nil else Counters.costs(p, id),
		note = if done then "You own this" else nil,
		noteColour = Theme.good,
		own = if makes and not Crafting.single(makes) then Counters.owned(p, makes) else nil,
		answer = answerFor(key),
		item = makes or p.weapon.id,
		button = "Make",
		act = if ready
			then function()
				ask(p, key, id, "Made", function(now)
					return if makes then Counters.owned(now, makes) else now.weapon.upgrade
				end)
				Net.event("Craft"):FireServer(id)
				Acts.ask("forge")
			end
			else nil,
	}
end

local pages: { [Page]: (Counter, Progression.Profile, (Rows.Row) -> ()) -> string } = {} :: any

function pages.Talk(c, p, add)
	local npc = c.npc
	local words: string? = nil
	-- what is finished is spoken of first, then the story before everything beside it
	local thanked = false
	local function speak(text: string, finished: boolean)
		if not words or (finished and not thanked) then
			words, thanked = text, finished
		end
	end
	for _, id in Quest.ORDER do
		local quest, progress = Quests[id], p.quests.active[id]
		if quest.npc == npc and Quest.available(p, id) then
			speak(quest.offer, false)
			add({
				title = quest.title,
				about = quest.task,
				note = "Reward: " .. Quest.words(quest),
				glyph = "scroll",
				button = "Accept",
				act = function()
					Net.event("AcceptQuest"):FireServer(id)
				end,
			})
		elseif Quest.receiver(quest) == npc and progress and progress >= quest.count then
			speak(quest.complete, true)
			add({
				title = quest.title,
				about = quest.task,
				note = "Done. Reward: " .. Quest.words(quest),
				noteColour = Theme.good,
				glyph = "check",
				button = "Finish",
				act = function()
					Net.event("TurnInQuest"):FireServer(id)
				end,
			})
		elseif quest.npc == npc and progress then
			speak(quest.offer, false)
			add({
				title = quest.title,
				about = quest.task,
				note = if progress >= quest.count
					then `Done, go to {Npcs[Quest.receiver(quest)].name}`
					else `{progress} of {quest.count}`,
				glyph = "scroll",
				progress = progress / quest.count,
			})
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
		local when = if bounty.weekly then "This week" else "Today"
		local finished = progress >= bounty.count
		if finished then
			speak(bounty.complete, true)
		end
		add({
			title = bounty.title,
			about = bounty.task,
			note = `{when}, {if finished then "done" else `{progress} of {bounty.count}`}. Reward: {Quest.words(bounty)}`,
			noteColour = if finished then Theme.good else nil,
			glyph = if finished then "check" else "swords",
			progress = progress / bounty.count,
			button = if finished then "Finish" else "Ask",
			act = function()
				if finished then
					Net.event("TurnInQuest"):FireServer(id)
				else
					c.words.Text = bounty.offer
				end
			end,
		})
	end
	return words or c.greeting
end

function pages.Buy(c, p, add)
	local shopId = c.shop :: string
	if Shop.closed(p, shopId) then
		return Shop.MESSAGES.stranger
	end
	local off = Fames.tiers[Fame.tier(Fame.of(p))].off
	for _, ware in Shops[shopId].wares do
		if not Shop.out(shopId, ware.item, math.floor(workspace:GetServerTimeNow())) then
			continue
		end
		local item = Items[ware.item]
		local price = Shop.cost(p, shopId, ware.item) :: number
		local owned = Crafting.owned(p, ware.item)
		-- a keepsake can go straight on
		local keepsake = owned and item.kind ~= "armour"
		local worn = keepsake and Look.worn(p, ware.item)
		local boon = Boons[item.boon or ""]
		local sealed = not owned and Shop.sealed(p, ware.item)
		local pays = not sealed and p.coins >= price
		add({
			title = item.name,
			about = Counters.about(ware.item),
			note = if owned
				then "You own this"
				elseif sealed then Shop.SEALED
				elseif pays and boon then `{price} coins. {boon.words} for {boon.kills} enemies or one boss`
				elseif pays and price < ware.price then `{price} coins, {off}% off for your name`
				elseif pays then `{price} coins`
				else `{price} coins, {price - p.coins} short`,
			noteColour = if owned then Theme.good elseif pays then Theme.ink else Theme.danger,
			own = if Crafting.single(ware.item) then nil else Counters.owned(p, ware.item),
			answer = answerFor(ware.item),
			item = ware.item,
			button = if worn then "Take off" elseif keepsake then "Put on" elseif owned then "Owned" else "Buy",
			act = if keepsake
				then function()
					Net.event("WearKeepsake"):FireServer(ware.item)
				end
				elseif pays and not owned then function()
					ask(p, ware.item, ware.item, "Bought", function(now)
						return Counters.owned(now, ware.item)
					end)
					Net.event("ShopBuy"):FireServer(shopId, ware.item, 1)
				end
				else nil,
		})
	end
	return Shops[shopId].line
end

function pages.Sell(c, p, add)
	local shopId = c.shop :: string
	local ids: { string } = {}
	for id in p.inventory do
		if Items[id] and Items[id].value then
			table.insert(ids, id)
		end
	end
	table.sort(ids)
	for _, id in ids do
		local held = math.min(p.inventory[id], Shop.MOST)
		local value = Items[id].value :: number
		add({
			title = `{held} {Items[id].name}`,
			about = `{value} {if value == 1 then "coin" else "coins"} each`,
			note = `{held * value} coins for all`,
			item = id,
			button = "Sell",
			act = function()
				Net.event("ShopSell"):FireServer(shopId, id, held)
			end,
		})
	end
	return if #ids == 0 then "You have nothing to sell yet." else Shops[shopId].line
end

function pages.Make(c, p, add)
	local recipes = {}
	for id, recipe in Recipes do
		-- what was made a moment ago stays until its button has said so
		local now = said
		local fresh = now ~= nil and now.id == id and recipe.makes ~= nil and answerFor(now.key) ~= nil
		if recipe.npc == c.npc and (fresh or offered(p, id)) then
			table.insert(recipes, id)
		end
	end
	table.sort(recipes, function(one, other)
		local first, second = Recipes[one].order, Recipes[other].order
		return if first == second then one < other else first < second
	end)
	for _, id in recipes do
		add(recipeRow(p, id))
	end
	if #recipes == 0 then
		return "I have nothing more to make for you."
	end
	return c.shop and Shops[c.shop].making or Npcs[c.npc].greeting
end

-- the lowest a sheet of a talk gets
local SHORTEST = 140

-- another page begins at its top, with nothing chosen
local function leaf(c: Counter, page: Page)
	c.page, c.open, c.fresh = page, nil, not c.sheet.compact
	c.list.CanvasPosition = Vector2.zero
end

local function show()
	local p, c = character, talking
	if not (p and c) then
		return
	end
	c.purse(p.coins)
	local at = c.list.CanvasPosition
	Rows.clear(c.list)
	local order = 0
	local top, tops = 0, {}
	local focus = GuiService.SelectedObject
	local owner = focus and focus:IsDescendantOf(c.list) and focus.Parent
	local wasRow, wasButton = owner and owner.Name, focus and focus.Name
	c.words.Text = pages[c.page](c, p, function(row)
		order += 1
		local name = row.title
		if row.item and c.page ~= "Sell" then
			if c.fresh then
				c.open, c.fresh = name, false
			end
			row.open = c.open == name
			row.pick = function()
				local before, y = c.tops[name] or 0, c.list.CanvasPosition.Y
				c.open = if c.open == name then nil else name
				show()
				-- a row above may have closed: the pressed one stays under the finger, and all of it is on the page
				local size = c.words.AbsoluteSize.Y / c.words.Size.Y.Offset
				local now = c.tops[name] or 0
				y += (now - before) * size
				if c.open then
					y = math.min(math.max(y, (now + c.high + 6) * size - c.list.AbsoluteSize.Y), now * size)
				end
				local to = Vector2.new(0, math.max(0, y))
				c.list.CanvasPosition = to
				-- the page may still have its old length here and refuse to go that far
				task.defer(function()
					c.list.CanvasPosition = to
				end)
			end
		end
		local box = Rows.add(c.list, order, row)
		tops[name] = top
		top += box.Size.Y.Offset + 6
		if row.open then
			c.high = box.Size.Y.Offset
		end
	end)
	c.tops = tops
	if said then
		said.fresh = false
	end
	-- the list begins under what is said, and the sheet ends under the list
	local size = c.words.TextSize
	local lines = math.max(1, math.ceil(#c.words.Text * size * 0.42 / (c.sheet.size.X - 4)))
	local high = math.ceil(lines * size * 1.35) + 8
	c.words.Size = UDim2.new(1, -4, 0, high)
	c.list.Position, c.list.Size = UDim2.fromOffset(0, high + 4), UDim2.new(1, 8, 1, -high - 4)
	c.sheet.resize(math.max(SHORTEST, high + 4 + top + 6))
	if order == 0 then
		Rows.heading(c.list, 1, "Nothing here today")
	end
	c.list.CanvasPosition = at
	-- the list is new, somebody with a gamepad is still where he was
	local again = wasRow and c.list:FindFirstChild(wasRow)
	local button = again
		and wasButton
		and (again:FindFirstChild(wasButton) or again:FindFirstChildWhichIsA("GuiButton"))
	if button and button:IsA("GuiObject") then
		GuiService.SelectedObject = button
	end
	c.mark(table.find(c.pages, c.page) or 1)
end

local function counterOf(npc: string): Counter
	local ready = counters[npc]
	if ready then
		return ready
	end
	local shopId = Shop.of(npc)
	local list: { Page } = { "Talk" }
	if shopId then
		table.insert(list, "Buy" :: Page)
		table.insert(list, "Sell" :: Page)
	end
	for _, recipe in Recipes do
		if recipe.npc == npc then
			table.insert(list, "Make" :: Page)
			break
		end
	end
	local sheet = Screens.sheet(gui, Npcs[npc].name, Vector2.new(700, 480))
	local high = if sheet.compact then 40 else 66
	local c: Counter = {
		npc = npc,
		greeting = Npcs[npc].greeting,
		shop = shopId,
		sheet = sheet,
		words = Theme.text(sheet.body, {
			FontFace = Theme.QUOTE,
			Position = UDim2.fromOffset(2, 0),
			Size = UDim2.new(1, -4, 0, high),
			TextSize = if sheet.compact then 14 else 16,
			TextWrapped = true,
			TextYAlignment = Enum.TextYAlignment.Top,
		}),
		purse = Purse.new(sheet),
		list = Rows.list(sheet.body, UDim2.fromOffset(0, high + 4), UDim2.new(1, 8, 1, -high - 4), sheet.size.X - 6),
		pages = list,
		page = "Talk",
		mark = function() end,
		fresh = false,
		tops = {},
		high = 0,
	}
	if #list > 1 then
		c.mark = Screens.tabs(sheet, list :: any, function(i: number)
			leaf(c, c.pages[i])
			show()
		end)
	end
	sheet.window:GetPropertyChangedSignal("Visible"):Connect(function()
		if not sheet.window.Visible and talking == c then
			talking = nil
		end
	end)
	counters[npc] = c
	return c
end

---------------------------------------------------------------- the log
local log = Screens.sheet(gui, "Quests", Vector2.new(700, 480))
local logList = Rows.list(log.body, UDim2.new(), UDim2.new(1, 8, 1, 0), log.size.X - 6)
local logPage = 1
local markLog: (number) -> ()
local function writeLog()
	local p = character
	if not p or not log.window.Visible then
		return
	end
	markLog(logPage)
	Rows.clear(logList)
	local order = 0
	local function add(row: Rows.Row)
		order += 1
		Rows.add(logList, order, row)
	end
	if logPage == 3 then
		local ids = {}
		for id in p.bounties.active do
			if Bounties[id] then
				table.insert(ids, id)
			end
		end
		table.sort(ids)
		for _, id in ids do
			local bounty, progress = Bounties[id], p.bounties.active[id]
			local finished = progress >= bounty.count
			add({
				title = bounty.title,
				about = bounty.task,
				note = if finished
					then `Done, go to {Npcs[bounty.npc].name}`
					else `{if bounty.weekly then "This week" else "Today"}, {progress} of {bounty.count}. Reward: {Quest.words(
						bounty
					)}`,
				noteColour = if finished then Theme.good else nil,
				glyph = if finished then "check" else "swords",
				progress = progress / bounty.count,
			})
		end
		if #ids == 0 then
			Rows.heading(logList, 1, "No bounties today")
		end
		return
	end
	local story = logPage == 1
	if story then
		local fame = Fame.of(p)
		local at = Fame.tier(fame)
		local after = Fames.tiers[at + 1]
		order += 1
		Rows.heading(
			logList,
			order,
			if after
				then `Fame {fame}: {Fames.tiers[at].name}. Next at {after.fame}: {after.name}`
				else `Fame {fame}: {Fames.tiers[at].name}`
		)
	end
	for _, id in Quest.ORDER do
		local quest, progress = Quests[id], p.quests.active[id]
		if (quest.line == nil) ~= story then
			continue
		elseif progress then
			local finished = progress >= quest.count
			add({
				title = quest.title,
				about = quest.task,
				note = if finished
					then `Done, go to {Npcs[Quest.receiver(quest)].name}`
					else `{progress} of {quest.count}. Reward: {Quest.words(quest)}`,
				noteColour = if finished then Theme.good else nil,
				glyph = "scroll",
				progress = progress / quest.count,
				button = if p.quests.follow == id then "Following" else "Follow",
				act = function()
					Net.event("FollowQuest"):FireServer(if p.quests.follow == id then "" else id)
				end,
			})
		elseif Quest.available(p, id) then
			add({ title = quest.title, about = `{Npcs[quest.npc].name} wants to talk to you`, glyph = "scroll" })
		end
	end
	for i = #Quest.ORDER, 1, -1 do
		local id = Quest.ORDER[i]
		if p.quests.done[id] and (Quests[id].line == nil) == story then
			add({ title = Quests[id].title, note = "Finished", glyph = "check", faded = true })
		end
	end
end
markLog = Screens.tabs(log, { "Story", "Islands and race", "Bounties" }, function(i: number)
	logPage = i
	writeLog()
end)
log.window:GetPropertyChangedSignal("Visible"):Connect(writeLog)
local context = make("InputContext", {}, script)
local action = make("InputAction", { Name = "Quests" }, context)
make("InputBinding", { KeyCode = Enum.KeyCode.Y }, action)
MenuBar.add("Quests", "scroll", action, "Y")
action.Pressed:Connect(function()
	Screens.toggle(log.window)
end)
Screens.stop("Quests", log.window)

---------------------------------------------------------------- over the head of whoever is next
local marker = make("BillboardGui", {
	AlwaysOnTop = true,
	MaxDistance = 300,
	ResetOnSpawn = false,
	Size = UDim2.fromOffset(44, 44),
	StudsOffsetWorldSpace = Vector3.new(0, 5, 0),
}, player:WaitForChild("PlayerGui"))
Theme.border(Theme.diamond(marker, UDim2.fromScale(0.5, 0.5), 40, Theme.gold), Theme.deep, 2)
Glyph.draw(marker, "scroll", 18, Theme.ink, Theme.gold, 2)

Callers.rumour = function(): string?
	return if character then Fame.talk(character, math.random()) else nil
end

local lastTip: string? = nil
-- how well known he was when last looked at, nil before the first look
local known: number? = nil
local function refresh()
	local p = character
	if not p then
		return
	end
	local now = Objective.of(p)
	-- in the training of his homeland the first job waits (client/Training.client)
	local taught = player:GetAttribute("Training") ~= nil
	TopLine.objective(if taught then nil else now.text, now.finished)
	MenuBar.badge("Quests", if now.ready > 0 then tostring(now.ready) else nil)
	local tier = Fame.tier(Fame.of(p))
	if known and tier > known then
		TopLine.say(`People talk about you: {Fames.tiers[tier].name}`, Theme.gold, 6)
		if known < Fame.MARKET and tier >= Fame.MARKET then
			TopLine.say("Somebody in an alley at the harbour of Aster has asked for you", Theme.white, 8)
		end
	end
	known = tier
	local input = UserInputService.PreferredInput
	local tip = Tips.current(
		p,
		if input == Enum.PreferredInput.Touch
			then "touch"
			elseif input == Enum.PreferredInput.Gamepad then "pad"
			else "keys"
	)
	if tip and tip ~= lastTip and not taught then
		TopLine.say(tip, Theme.white, 9)
	end
	lastTip = if taught then lastTip else tip
	local npcs = workspace:FindFirstChild("Npcs")
	local model = npcs and now.npc and npcs:FindFirstChild(now.npc)
	marker.Adornee = model and model:FindFirstChild("HumanoidRootPart") :: BasePart?
	marker.Enabled = marker.Adornee ~= nil and not taught
	TowerGate.tell(p.quests)
	for npc in Npcs do
		Callers.quiet[npc] = not Quest.business(p, npc)
	end
	show()
	writeLog()
end

player:GetAttributeChangedSignal("Training"):Connect(refresh)
Net.event("ProfileChanged").OnClientEvent:Connect(function(snapshot)
	local now: Progression.Profile = snapshot.character
	character = now
	local open = wish
	if open and open.till < os.clock() then
		wish = nil
	elseif open and open.have(now) > open.before then
		-- it stays open: whoever pressed twice gets two answers
		open.before = open.have(now)
		said = { key = open.key, id = open.id, word = open.word, till = os.clock() + Purse.TIME, fresh = true }
		if Recipes[open.id] and open.key ~= "upgrade" then
			-- the row of a thing one can only have once goes when it has been read
			task.delay(Purse.TIME + 0.02, show)
		end
	end
	refresh()
end)
-- why the counter said no
Net.event("ShopResult").OnClientEvent:Connect(function(ok: boolean, text: string?)
	if not ok then
		wish = nil
	end
	if not ok and text and talking then
		talking.words.Text = text
	end
end)
local function whereIs(npc: string): BasePart?
	local folder = workspace:FindFirstChild("Npcs")
	local model = folder and folder:FindFirstChild(npc)
	local root = model and model:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end
Net.event("Dialogue").OnClientEvent:Connect(function(npc: string)
	if player:GetAttribute("UIOpen") or Callers.quiet[npc] then
		return
	end
	local c = counterOf(npc)
	talking = c
	leaf(c, "Talk")
	local lines = NpcLines.named[npc]
	if lines and #lines > 0 then
		c.greeting = lines[math.random(#lines)]
	end
	-- with no job to talk about, the counter or the workbench comes first
	local jobs = 0
	if character then
		pages.Talk(c, character, function()
			jobs += 1
		end)
	end
	if jobs == 0 and #c.pages > 1 then
		local bench = c.shop ~= nil and Shops[c.shop].bench == true
		leaf(c, if bench then "Make" else c.pages[2])
	end
	show()
	Screens.show(c.sheet.window, false, whereIs(npc))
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
