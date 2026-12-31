--!strict
-- U: strength, vitality and spirit. Also the lines at the top when a key of the kit opens or somebody wakes up at a camp
-- the rune in the top bar carries the number of points that wait
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local KitIndex = require(Shared.Data.KitIndex)
local Features = require(Shared.Features)
local Net = require(Shared.Net)
local Loadout = require(Shared.Rules.Loadout)
local Progression = require(Shared.Rules.Progression)
local Stats = require(Shared.Rules.Stats)
local MenuBar = require(script.Parent:WaitForChild("MenuBar"))
local PadSign = require(script.Parent:WaitForChild("PadSign"))
local Rows = require(script.Parent:WaitForChild("Rows"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

if not Features.Lab then
	Net.event("WokeAtCamp").OnClientEvent:Connect(function(text: string)
		TopLine.say(text)
	end)
end
if not Features.Combat then
	return
end

---------------------------------------------------------------- the sheet

local GLYPHS: { [string]: string } = { strength = "greatsword", vitality = "health", spirit = "mana" }
local WHAT: { [string]: string } = { strength = "attack power", vitality = "health", spirit = "mana" }

local gui = Theme.screen("Hero", 6)
local sheet = Screens.sheet(gui, "Attributes", Vector2.new(600, 326))
local left = Theme.text(sheet.head, {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -44, 0, 0),
	Size = UDim2.new(0, 240, 1, -8),
	TextColor3 = Theme.soft,
	TextSize = 17,
	TextXAlignment = Enum.TextXAlignment.Right,
})
-- a phone needs the height for the three lines, there the way back stands in the title line
local compact = sheet.compact
local list = Rows.list(sheet.body, UDim2.new(), UDim2.new(1, 8, 1, if compact then 0 else -52))
local back = Theme.button(if compact then sheet.head else sheet.body, "plain", {
	Name = "Reset",
	AnchorPoint = if compact then Vector2.zero else Vector2.new(0, 1),
	Position = if compact then UDim2.fromOffset(sheet.titleWidth, -9) else UDim2.fromScale(0, 1),
	Size = if compact then UDim2.fromOffset(190, 44) else UDim2.fromOffset(250, 44),
	Text = "Reset points (free)",
	TextSize = if compact then 14 else 16,
})

back.Activated:Connect(function()
	Net.event("ResetPoints"):FireServer()
end)

local character: Progression.Profile? = nil
local function refresh()
	local p = character
	if not p then
		return
	end
	local spare = Stats.pointsLeft(p)
	MenuBar.badge("Attributes", if spare >= 1 then tostring(math.floor(spare)) else nil)
	if not sheet.window.Visible then
		return
	end
	left.Text = if spare > 0 then `{spare} to spend` else "You get one point every level"
	Rows.clear(list)
	for i, name in Stats.ATTRIBUTES do
		local points = p.attributes[name] or 0
		Rows.add(list, i, {
			title = `{Stats.NAMES[name]} {points}`,
			about = `+{points * Stats.PER_POINT[name]} {WHAT[name]}`,
			glyph = GLYPHS[name],
			button = `+{Stats.PER_POINT[name]}`,
			act = if spare > 0
				then function()
					Net.event("SpendPoint"):FireServer(name, 1)
				end
				else nil,
		})
	end
end
sheet.window:GetPropertyChangedSignal("Visible"):Connect(refresh)

Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: Progression.Profile })
	local before, now = character, data.character
	character = now
	local kit = KitIndex.kits[now.race]
	if before and kit and before.race == now.race then
		for _, slot in Loadout.opened(before.level, now.level) do
			local new = kit.moves[kit.slots[slot]].name
			local input = UserInputService.PreferredInput
			TopLine.moment({
				kind = "skill",
				text = if input == Enum.PreferredInput.Touch
					then `New skill: {new}`
					else `New skill on {PadSign.word(slot)}: {new}`,
			})
		end
	end
	refresh()
end)

local context = Theme.make("InputContext", {}, script)
local action = Theme.make("InputAction", { Name = "Hero" }, context)
Theme.make("InputBinding", { KeyCode = Enum.KeyCode.U }, action)
MenuBar.add("Attributes", "hero", action, "U")
action.Pressed:Connect(function()
	Screens.toggle(sheet.window)
end)
Screens.stop("Attributes", sheet.window)
Net.event("Ready"):FireServer()
