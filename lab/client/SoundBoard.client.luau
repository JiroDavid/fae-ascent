--!strict
-- lab only: library sounds next to the ones the game plays today, to listen and choose. Nothing here changes the game.
-- Now is the current sound through Sfx, 1 to 3 are single files, Mix is a suggested combination. What is on the board is
-- in SoundBoardData, the same list for reading is docs/combat/SOUND_CANDIDATES.md
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Races = require(Shared.Data.Races)
local SoundMap = require(Shared.Data.SoundMap)
local Data = require(script.Parent:WaitForChild("SoundBoardData"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local make = Theme.make
local WIDTH, HEIGHT = 1070, 620
local LEFT, LABEL, CARD, GAP, HIGH = 150, 90, 118, 6, 72
-- a cut in the middle of a sound clicks without this
local FADE = 0.12
local PATIENCE = 8

---------------------------------------------------------------- playing

local holder = make("Folder", { Name = "SoundBoard" }, SoundService)
local function wire(from: Instance, to: Instance)
	make("Wire", { SourceInstance = from, TargetInstance = to }, from)
end
local output = make("AudioDeviceOutput", {}, holder)
local limiter = make("AudioLimiter", { MaxLevel = -1 }, holder)
wire(limiter, output)

type Voice = { source: AudioPlayer, fader: AudioFader, fade: Tween? }
local voices: { [number]: Voice } = {}
local function voice(id: number): Voice
	local known = voices[id]
	if known then
		return known
	end
	local fader = make("AudioFader", { Name = `Fader{id}` }, holder) :: AudioFader
	local source = make("AudioPlayer", { Name = tostring(id), Asset = `rbxassetid://{id}` }, holder) :: AudioPlayer
	wire(source, fader)
	wire(fader, limiter)
	local new: Voice = { source = source, fader = fader, fade = nil }
	voices[id] = new
	return new
end

-- every click ends what the last one started
local turn = 0
local function quiet()
	turn += 1
	for _, one in voices do
		one.source:Stop()
		if one.fade then
			one.fade:Cancel()
			one.fade = nil
		end
	end
end

local function start(piece: Data.Piece, mine: number)
	local sound = Data.SOUNDS[piece.id]
	local one = voice(piece.id)
	local source, fader = one.source, one.fader
	source.Volume = sound.gain * piece.volume
	source.PlaybackRegion = NumberRange.new(sound.from, sound.to)
	source.TimePosition = sound.from
	fader.Volume = 1
	source:Play()
	task.delay(math.max(0, sound.to - sound.from - FADE), function()
		if turn == mine then
			local fade = TweenService:Create(fader, TweenInfo.new(FADE), { Volume = 0 })
			one.fade = fade
			fade:Play()
		end
	end)
end

-- waits until all of it is loaded, or a layer would come late
local function play(pieces: { Data.Piece }, tell: (string) -> ())
	quiet()
	local mine = turn
	local since = os.clock()
	local function ready(): boolean
		for _, piece in pieces do
			if not voice(piece.id).source.IsReady then
				return false
			end
		end
		return true
	end
	while not ready() do
		if os.clock() - since > PATIENCE then
			tell("Did not load")
			return
		end
		tell("Loading")
		task.wait(0.1)
		if turn ~= mine then
			return
		end
	end
	tell("")
	for _, piece in pieces do
		task.delay(piece.wait, function()
			if turn == mine then
				start(piece, mine)
			end
		end)
	end
end

---------------------------------------------------------------- the window

local gui = Theme.screen("SoundBoard", 8)
local window = make("Frame", {
	Name = "SoundBoard",
	Active = true,
	AnchorPoint = Vector2.new(0.5, 0.5),
	BackgroundColor3 = Theme.night,
	BorderSizePixel = 0,
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(WIDTH, HEIGHT),
	Visible = false,
}, gui) :: Frame
window:SetAttribute("Night", true)
local function round(o: Instance, radius: number)
	make("UICorner", { CornerRadius = UDim.new(0, radius) }, o)
end
round(window, 18)
Theme.border(window, Theme.chart, 1)
local scale = make("UIScale", {}, window)
local function fit()
	local view = Theme.view()
	scale.Scale = math.clamp(math.min(view.X / (WIDTH + 24), (view.Y - Theme.TOP_BAR) / (HEIGHT + 12)), 0.4, 1.25)
end
workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
fit()

Theme.text(window, {
	Text = "Sound board",
	TextColor3 = Theme.white,
	TextSize = 26,
	Position = UDim2.fromOffset(24, 16),
	Size = UDim2.fromOffset(300, 32),
})
local words = Theme.text(window, {
	FontFace = Theme.BODY,
	TextColor3 = Theme.steel,
	TextSize = 14,
	TextWrapped = true,
	Position = UDim2.new(0, 24, 1, -58),
	Size = UDim2.new(1, -48, 0, 44),
})
local theme = Theme.text(window, {
	FontFace = Theme.BODY,
	TextColor3 = Theme.steel,
	TextSize = 14,
	Position = UDim2.fromOffset(LEFT + 40, 22),
	Size = UDim2.new(1, -LEFT - 110, 0, 24),
})
local close = make("TextButton", {
	Name = "Close",
	AnchorPoint = Vector2.new(1, 0),
	BackgroundColor3 = Theme.deep,
	BorderSizePixel = 0,
	FontFace = Theme.DISPLAY,
	Position = UDim2.new(1, -16, 0, 12),
	Size = UDim2.fromOffset(40, 40),
	Text = "X",
	TextColor3 = Theme.white,
	TextSize = 18,
}, window) :: TextButton
round(close, 20)

local side = make("Frame", {
	BackgroundTransparency = 1,
	Position = UDim2.fromOffset(20, 64),
	Size = UDim2.new(0, LEFT, 1, -130),
}, window)
make("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, side)
local list = make("ScrollingFrame", {
	AutomaticCanvasSize = Enum.AutomaticSize.Y,
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	CanvasSize = UDim2.new(),
	Position = UDim2.fromOffset(LEFT + 40, 64),
	ScrollBarImageColor3 = Theme.chart,
	ScrollBarThickness = 5,
	Size = UDim2.new(1, -LEFT - 60, 1, -130),
}, window) :: ScrollingFrame
make("UIListLayout", { Padding = UDim.new(0, GAP), SortOrder = Enum.SortOrder.LayoutOrder }, list)

local lit: TextButton? = nil
local litColour = Theme.deep
local function light(card: TextButton)
	if lit then
		lit.BackgroundColor3 = litColour
	end
	lit, litColour = card, card.BackgroundColor3
	card.BackgroundColor3 = card.BackgroundColor3:Lerp(Theme.gold, 0.45)
end

local function card(row: Frame, at: number, colour: Color3, title: string, under: string): TextButton
	local b = make("TextButton", {
		Name = title,
		AutoButtonColor = true,
		BackgroundColor3 = colour,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(LABEL + at * (CARD + GAP), 0),
		Size = UDim2.fromOffset(CARD, HIGH),
		Text = "",
	}, row) :: TextButton
	round(b, 12)
	Theme.text(b, {
		Text = title,
		TextColor3 = Theme.white,
		TextSize = 17,
		Position = UDim2.fromOffset(12, 6),
		Size = UDim2.new(1, -24, 0, 22),
	})
	Theme.text(b, {
		FontFace = Theme.BODY,
		Text = under,
		TextColor3 = Theme.steel,
		TextSize = 11,
		TextTruncate = Enum.TextTruncate.AtEnd,
		TextWrapped = true,
		TextYAlignment = Enum.TextYAlignment.Top,
		Position = UDim2.fromOffset(12, 29),
		Size = UDim2.new(1, -20, 1, -34),
	})
	return b
end

local function fill(group: string)
	for _, old in list:GetChildren() do
		if old:IsA("Frame") then
			old:Destroy()
		end
	end
	lit = nil
	list.CanvasPosition = Vector2.zero
	local race = Races[group]
	local name = if race then race.name else "Common"
	theme.Text = if race then `{name}: {SoundMap.RACES[group]}` else "Common: the same for every race"
	words.Text = "Now is what the game plays today. 1 to 3 are library sounds, Mix puts some of them together."
	for i, entry in Data.GROUPS[group] do
		local row = make("Frame", {
			BackgroundTransparency = 1,
			LayoutOrder = i,
			Size = UDim2.new(1, -8, 0, HIGH),
		}, list) :: Frame
		Theme.text(row, {
			Text = entry.label,
			TextColor3 = Theme.white,
			TextSize = 16,
			TextWrapped = true,
			Size = UDim2.fromOffset(LABEL - 8, HIGH),
		})
		local now = card(row, 0, Theme.soft, "Now", if entry.cue then entry.cue else "no sound yet")
		now.Activated:Connect(function()
			quiet()
			light(now)
			local played = entry.cue ~= nil
				and Sfx.play(entry.cue, {
					race = if race then group else nil,
					ground = entry.ground,
					kind = entry.kind,
				})
			words.Text = if played
				then `{name}, {entry.label}, now: {entry.cue}`
				else `{name}, {entry.label}, now: silent, its file is not uploaded or not loaded`
		end)
		local function offer(at: number, colour: Color3, title: string, under: string, text: string, p: { Data.Piece })
			local b = card(row, at, colour, title, under)
			b.Activated:Connect(function()
				light(b)
				local full = `{name}, {entry.label}, {title}: {text}`
				words.Text = full
				play(p, function(state)
					words.Text = if state == "" then full else `{full} ({state})`
				end)
			end)
			for _, piece in p do
				voice(piece.id)
			end
		end
		for n, id in entry.singles do
			local sound = Data.SOUNDS[id]
			local long = string.format("%.1f s", sound.to - sound.from)
			local text = `{sound.name}, {sound.why} ({id})`
			offer(n, Theme.deep, tostring(n), `{long}  {sound.name}`, text, { { id = id, volume = 1, wait = 0 } })
		end
		local mix, about = entry.mix, entry.mixWords
		if mix and about then
			local ids = {}
			for _, piece in mix do
				table.insert(ids, tostring(piece.id))
			end
			offer(#entry.singles + 1, Theme.accent, "Mix", about, `{about} ({table.concat(ids, " + ")})`, mix)
		end
	end
end

local groups = {}
for id in Races do
	table.insert(groups, id)
end
table.sort(groups, function(a, b)
	return Races[a].order < Races[b].order
end)
table.insert(groups, "common")

local chips: { [string]: TextButton } = {}
local chosen: string? = nil
local function choose(group: string)
	quiet()
	chosen = group
	for id, chip in chips do
		chip.BackgroundColor3 = if id == group then Theme.accent else Theme.deep
	end
	fill(group)
end
for i, id in groups do
	local chip = make("TextButton", {
		Name = id,
		BackgroundColor3 = Theme.deep,
		BorderSizePixel = 0,
		FontFace = Theme.DISPLAY,
		LayoutOrder = i,
		Size = UDim2.new(1, 0, 0, 40),
		Text = if Races[id] then Races[id].name else "Common",
		TextColor3 = Theme.white,
		TextSize = 16,
	}, side) :: TextButton
	round(chip, 12)
	chip.Activated:Connect(function()
		choose(id)
	end)
	chips[id] = chip
end

---------------------------------------------------------------- opening

close.Activated:Connect(function()
	Screens.hide(window)
end)
window:GetPropertyChangedSignal("Visible"):Connect(function()
	if not window.Visible then
		quiet()
	elseif not chosen then
		-- nothing is loaded before somebody wants to listen
		choose(groups[1])
	end
end)

local opener = Theme.screen("SoundBoardButton", 3)
local open = make("TextButton", {
	Name = "Open",
	BackgroundColor3 = Theme.accent,
	BorderSizePixel = 0,
	FontFace = Theme.DISPLAY,
	Position = UDim2.new(1, -732, 0, 8),
	Size = UDim2.fromOffset(106, 32),
	Text = "Sounds ( ; )",
	TextColor3 = Theme.white,
	TextSize = 15,
}, opener) :: TextButton
round(open, 12)
local context = make("InputContext", {}, script)
local action = make("InputAction", { Name = "SoundBoard" }, context)
make("InputBinding", { KeyCode = Enum.KeyCode.Semicolon }, action)
make("InputBinding", { UIButton = open }, action)
action.Pressed:Connect(function()
	Screens.toggle(window)
end)
