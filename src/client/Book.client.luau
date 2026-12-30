--!strict
-- the Tally on this screen: its window (6), the hunt at the right edge, and the moment a rare prize is found. The server
-- keeps the state (Services/BookService), the words and numbers come from Rules/Book
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Book then
	return
end
local Net = require(Shared.Net)
local Items = require(Shared.Data.Items)
local MobRigIndex = require(Shared.Data.MobRigIndex)
local Mobs = require(Shared.Data.Mobs)
local Races = require(Shared.Data.Races)
local Relics = require(Shared.Data.Relics)
local Book = require(Shared.Rules.Book)
local Progression = require(Shared.Rules.Progression)
local Relic = require(Shared.Rules.Relic)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local MenuBar = require(script.Parent:WaitForChild("MenuBar"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local Rows = require(script.Parent:WaitForChild("Rows"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Slips = require(script.Parent:WaitForChild("Slips"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local make = Theme.make
local player = game:GetService("Players").LocalPlayer
local character: Progression.Profile? = nil

local gui = Theme.screen("Tally", 6)
local sheet = Screens.sheet(gui, "Tally", Vector2.new(780, 520))
local list = Rows.list(sheet.body, UDim2.new(), UDim2.fromScale(1, 1), sheet.size.X - 20)
local tab = 1
local refresh: () -> ()
local mark = Screens.tabs(sheet, Book.TABS :: any, function(chosen: number)
	tab = chosen
	list.CanvasPosition = Vector2.zero
	refresh()
end)

---------------------------------------------------------------- pictures of enemies
local built: { [string]: Model | false } = {}

-- its own body standing still, nil while it has none or cannot be built
local function body(kind: string): Model?
	if built[kind] == nil then
		built[kind] = false
		if MobRigIndex[kind] then
			local holder = Instance.new("Model")
			local ok, why = pcall(function()
				local made = MobBody.new(kind, holder)
				local parts: { BasePart }, places: { CFrame } = {}, {}
				local rest = { turns = {}, root = CFrame.identity, squash = Vector3.one }
				MobBody.place(made, CFrame.identity, rest, Vector3.zero, parts, places)
				for i, part in parts do
					part.CFrame = places[i]
				end
				built[kind] = made.folder
				made.folder.Parent = nil
			end)
			if not ok then
				warn(`Tally: no picture of {kind}: {why}`)
			end
			holder:Destroy()
		end
	end
	local own = built[kind]
	return if own then own:Clone() else nil
end

local function creature(parent: Frame, kind: string, known: boolean)
	local view = make("ViewportFrame", {
		Ambient = Color3.fromRGB(170, 170, 185),
		BackgroundTransparency = 1,
		ImageColor3 = if known then Color3.new(1, 1, 1) else Color3.new(),
		ImageTransparency = if known then 0 else 0.2,
		LightColor = Color3.fromRGB(255, 246, 230),
		LightDirection = Vector3.new(0.5, -0.7, 1),
		Size = UDim2.fromScale(1, 1),
	}, parent)
	local model = body(kind)
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, part in if model then model:GetDescendants() else {} do
		if part:IsA("BasePart") and part.Transparency < 1 then
			low = low:Min(part.CFrame.Position - part.Size / 2)
			high = high:Max(part.CFrame.Position + part.Size / 2)
		end
	end
	if not model or low.X > high.X then
		Glyph.draw(view, "aim", 24, Theme.soft, Theme.well)
		return
	end
	model.Parent = view
	local middle = (low + high) / 2
	local camera = Instance.new("Camera")
	camera.FieldOfView = 30
	local far = (high - low).Magnitude / 2 / math.sin(math.rad(15)) * 0.9
	camera.CFrame = CFrame.lookAt(middle + Vector3.new(-0.7, 0.25, -1).Unit * far, middle)
	camera.Parent = view
	view.CurrentCamera = camera
end

---------------------------------------------------------------- the window
local function pin(id: string)
	Net.event("BookPin"):FireServer(id)
end

local function creatureRow(p: Progression.Profile, order: number, kind: string)
	local known = Book.known(p, kind)
	local lines = Book.carries(p, kind)
	local id = Book.relicPin(kind)
	local hunted = p.book.pin == id
	-- an enemy never met only gives away where it lives
	local huntable = known and Relics[kind] ~= nil and Relic.rank(p, kind) < Relic.RANKS
	local rest = table.move(lines, 2, #lines, 1, {})
	Rows.add(list, order, {
		title = if known then Mobs[kind].name else "Not found yet",
		about = lines[1],
		note = if #rest > 0 then table.concat(rest, ". ") else nil,
		whole = true,
		faded = not known,
		picture = function(at: Frame)
			creature(at, kind, known)
		end,
		button = if huntable then (if hunted then "Unpin" else "Hunt") else nil,
		quiet = not hunted,
		act = function()
			pin(if hunted then "" else id)
		end,
	})
end

-- the weapon a relic would take the form of
local function inHand(p: Progression.Profile): string
	local held = Items[p.weapon.id]
	local race = Races[p.race]
	return if held and held.weaponType then p.weapon.id elseif race then race.training else "starter_sword"
end

local function relicPicture(at: Frame, p: Progression.Profile, kind: string, rank: number)
	local view = ItemPicture(at, inHand(p), { Size = UDim2.new(1, 0, 1, -8) }, nil, kind)
	if rank == 0 then
		view.ImageColor3, view.ImageTransparency = Color3.new(), 0.2
	end
	-- the rank in five marks
	for i = 1, Relic.RANKS do
		local mark_ = make("Frame", {
			AnchorPoint = Vector2.new(0.5, 1),
			BackgroundColor3 = if i <= rank then Theme.gold else Theme.line,
			BorderSizePixel = 0,
			Position = UDim2.new(0.5, (i - (Relic.RANKS + 1) / 2) * 8, 1, -1),
			Size = UDim2.fromOffset(6, 6),
		}, at)
		Theme.round(mark_, 3)
	end
end

local function relicRow(p: Progression.Profile, order: number, kind: string)
	local own, rank = Relics[kind], Relic.rank(p, kind)
	local met = Book.known(p, kind)
	local id = Book.relicPin(kind)
	local hunted, worn = p.book.pin == id, Relic.worn(p) == kind
	local button: string?, act: (() -> ())? = nil, nil
	if rank > 0 then
		button = if worn then "Put away" else "Carry"
		act = function()
			Net.event("BookWear"):FireServer(if worn then "" else kind)
		end
	elseif met then
		button = if hunted then "Unpin" else "Hunt"
		act = function()
			pin(if hunted then "" else id)
		end
	end
	local from = if met then Mobs[kind].name else `Something in {Book.place(kind)}`
	Rows.add(list, order, {
		title = Book.relicName(p, kind),
		about = if rank > 0 then `{own.story} {Relic.words(kind, rank)}.` else `Falls from: {from}`,
		note = if rank >= Relic.RANKS
			then `Rank {rank} of {Relic.RANKS}{if worn then ", carried" else ""}`
			elseif rank > 0 then `Rank {rank}{if worn then ", carried" else ""}. {Book.odds(p, kind)}`
			elseif met then Book.odds(p, kind)
			else nil,
		whole = true,
		faded = rank == 0,
		picture = function(at: Frame)
			relicPicture(at, p, kind, rank)
		end,
		button = button,
		quiet = not (hunted and rank == 0),
		act = act,
	})
end

local function itemRow(p: Progression.Profile, order: number, id: string)
	local known, done = Book.known(p, id), Book.reached(p, id)
	local pinned = p.book.pin == id
	local sources = Book.sources(p, id)
	local box = Rows.add(list, order, {
		title = if known then Items[id].name else "Not found yet",
		about = if #sources > 0 then table.concat(sources, ". ") else "Nobody knows where it comes from",
		whole = true,
		item = id,
		faded = not known,
		note = if Book.have(p, id) > 0
			then (if Items[id].kind == "material" then `{Book.have(p, id)} in your bag` else "You have it")
			else nil,
		button = if done then nil elseif pinned then "Unpin" else "Pin",
		quiet = not pinned,
		act = function()
			pin(if pinned then "" else id)
		end,
	})
	local view = box:FindFirstChildWhichIsA("ViewportFrame", true)
	if view and not known then
		view.ImageColor3, view.ImageTransparency = Color3.new(), 0.2
	end
end

function refresh()
	local p = character
	if not p or not sheet.window.Visible then
		return
	end
	Rows.clear(list)
	mark(tab)
	local which = Book.TABS[tab]
	local pages = Book.pages(p, which)
	local found = 0
	for _, id in pages do
		local has = if which == "Relics" then Relic.rank(p, id) > 0 else Book.known(p, id)
		found += if has then 1 else 0
	end
	Rows.heading(list, 0, `Found {found} of {#pages}`)
	for i, id in pages do
		if which == "Creatures" then
			creatureRow(p, i, id)
		elseif which == "Relics" then
			relicRow(p, i, id)
		else
			itemRow(p, i, id)
		end
	end
end
sheet.window:GetPropertyChangedSignal("Visible"):Connect(refresh)

local context = make("InputContext", {}, script)
local action = make("InputAction", { Name = "Tally" }, context)
make("InputBinding", { KeyCode = Enum.KeyCode.Six }, action)
MenuBar.add("Tally", "scroll", action, "6")
action.Pressed:Connect(function()
	Screens.toggle(sheet.window)
end)
Screens.stop("Tally", sheet.window)

---------------------------------------------------------------- the hunt at the right edge
local hud = Theme.screen("Hunt", 2)
local chip = Theme.panelFrame(hud, { Name = "Hunt", Visible = false })
local scale = make("UIScale", {}, chip)
local function words(y: number, size: number, face: Font, colour: Color3): TextLabel
	return Theme.text(chip, {
		FontFace = face,
		Position = UDim2.fromOffset(10, y),
		Size = UDim2.new(1, -18, 0, size + 4),
		TextColor3 = colour,
		TextSize = size,
		TextTruncate = Enum.TextTruncate.AtEnd,
	})
end
local caps = words(6, 13, Theme.LABEL, Theme.wax)
caps.Text = "HUNTING"
local name = words(21, 17, Theme.DISPLAY, Theme.ink)
local first = words(43, 13, Theme.LABEL, Theme.soft)
local second = words(58, 13, Theme.LABEL, Theme.soft)
local rail = make("Frame", {
	BackgroundColor3 = Theme.well,
	BorderSizePixel = 0,
	Position = UDim2.new(0, 10, 1, -7),
	Size = UDim2.new(1, -20, 0, 3),
}, chip)
local fill = make("Frame", { BackgroundColor3 = Theme.gold, BorderSizePixel = 0 }, rail)

-- a phone has no room for it, the window and the slips still tell it all
local function track()
	local p = character
	local hunt = if p then Book.track(p) else nil
	chip.Visible = hunt ~= nil and not Theme.phone() and not Slips.showing() and player:GetAttribute("UIOpen") ~= true
	if not hunt then
		return
	end
	local at, size, wide = Slips.place()
	chip.Position, chip.Size = UDim2.fromOffset(at.X, at.Y), UDim2.fromOffset(wide, 84)
	scale.Scale = size
	name.Text, first.Text, second.Text = hunt.name, hunt.lines[1] or "", hunt.lines[2] or ""
	fill.Size = UDim2.fromScale(math.clamp(hunt.share, 0, 1), 1)
end
Slips.watch(track)
player:GetAttributeChangedSignal("UIOpen"):Connect(track)
Theme.onDevice(track)

---------------------------------------------------------------- finds and news
-- one quiet shaft of light over the body, no sparks
local function beam(at: Vector3): () -> ()
	local holder = make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Name = "Find",
		CFrame = CFrame.new(at),
		Size = Vector3.one * 0.2,
		Transparency = 1,
	}, workspace)
	local foot = make("Attachment", {}, holder)
	local head = make("Attachment", { Position = Vector3.new(0, 16, 0) }, holder)
	local light = make("Beam", {
		Attachment0 = foot,
		Attachment1 = head,
		Color = ColorSequence.new(Theme.white, Theme.gold),
		FaceCamera = true,
		LightEmission = 0.6,
		LightInfluence = 0,
		Transparency = NumberSequence.new(0.25, 1),
		Width0 = 0,
		Width1 = 0,
	}, holder)
	local grow = TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
	TweenService:Create(light, grow, { Width0 = 1.1, Width1 = 0.3 }):Play()
	local gone = false
	local function remove()
		if gone then
			return
		end
		gone = true
		TweenService:Create(light, grow, { Width0 = 0, Width1 = 0 }):Play()
		task.delay(0.6, holder.Destroy, holder)
	end
	-- a long fight holds the card back, the light does not wait for ever
	task.delay(20, remove)
	return remove
end

Net.event("BookFind").OnClientEvent
	:Connect(function(at: Vector3, kind: string, rank: number, chance: number, tries: number)
		local own, mob = Relics[kind], Mobs[kind]
		if not own or not mob or not character then
			return
		end
		local remove = beam(at)
		Sfx.play("reward")
		local form = inHand(character)
		-- felt first, read a moment later
		task.delay(
			0.8,
			Slips.post,
			{
				kind = "skill",
				caps = if rank == 1 then "RELIC FOUND" else `RELIC, RANK {rank}`,
				title = own.name,
				about = `{mob.name}, {math.max(1, math.floor(chance * 100 + 0.5))}%, on defeat {tries}`,
				item = form,
				relic = kind,
				seconds = 5,
				ended = remove,
			} :: Slips.Slip
		)
	end)

Net.event("BookNews").OnClientEvent:Connect(function(what: string, id: string)
	if what == "page" and Mobs[id] then
		Slips.post({
			kind = "skill",
			key = "page " .. id,
			caps = "NEW PAGE",
			title = Mobs[id].name,
			about = "Press 6 to read it",
			sign = "scroll",
		})
	elseif what == "reached" and (Items[id] or Relics[string.match(id, "^relic:(.+)$") or ""]) then
		local relic = Relics[string.match(id, "^relic:(.+)$") or ""]
		Slips.post({
			kind = "skill",
			key = "reached",
			caps = "HUNT COMPLETE",
			title = if relic then relic.name else Items[id].name,
			about = if relic then "It is at its highest rank" else "It is in your bag",
			sign = "check",
			began = function()
				Sfx.play("quest")
			end,
		})
	end
end)

Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: Progression.Profile })
	character = data.character
	track()
	refresh()
end)
Net.event("Ready"):FireServer()
