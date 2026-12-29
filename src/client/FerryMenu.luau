--!strict
-- the boarding sheet of the ferry: one line for every dock, with the enemies that wait there. Ferry.client opens it:
--   FerryMenu.open(dock, level, function(id) remote:FireServer(id) end)
--   FerryMenu.say("Catch your breath first.", true)    the line under the title, true for a warning
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Map = require(Shared.Data.MapLayout)
local Ferry = require(Shared.Rules.Ferry)
local Rows = require(script.Parent:WaitForChild("Rows"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local FREE = "The crossing is free, and there is always a ferry back."
local FerryMenu = {}

local gui = Theme.screen("FerryMenu", 7)
local sheet = Screens.sheet(gui, "The ferry", Vector2.new(620, 472))
local note = Theme.text(sheet.body, {
	FontFace = Theme.QUOTE,
	Size = UDim2.new(1, 0, 0, 20),
	Text = FREE,
	TextColor3 = Theme.soft,
	TextSize = 15,
})
local list = Rows.list(sheet.body, UDim2.fromOffset(0, 28), UDim2.new(1, 8, 1, -28))

function FerryMenu.say(text: string?, warning: boolean?)
	note.Text = text or FREE
	note.TextColor3 = if warning then Theme.danger else Theme.soft
end

function FerryMenu.open(here: Map.Dock, level: number, board: (string) -> ())
	FerryMenu.say()
	Rows.clear(list)
	local order = 0
	for _, dock in Map.docks do
		if dock ~= here then
			order += 1
			local low, high = Ferry.levels(dock)
			local _, warning = Ferry.advice(dock, level)
			Rows.add(list, order, {
				title = dock.name,
				about = dock.about,
				note = if low and warning
					then `Enemies level {low} to {high}. You are level {level}: too hard for now`
					elseif low then `Enemies level {low} to {high}`
					else "Safe, no enemies",
				noteColour = if warning then Theme.danger elseif low then Theme.ink else Theme.good,
				glyph = if warning then "swords" elseif low then "cleave" else "boat",
				button = "Board",
				act = function()
					FerryMenu.say("Casting off...")
					board(dock.id)
				end,
			})
		end
	end
	Screens.show(sheet.window, false, Vector3.new(here.post[1], here.y, here.post[2]))
end

function FerryMenu.close()
	Screens.hide(sheet.window)
end

function FerryMenu.shown(): boolean
	return sheet.window.Visible
end

return FerryMenu
