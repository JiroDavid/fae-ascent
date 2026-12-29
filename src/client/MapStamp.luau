--!strict
-- the signs that stand on the minimap and on the map: the same place has the same sign on both
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Marks = require(ReplicatedStorage:WaitForChild("Shared").Rules.Marks)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)

local MapStamp = {}

local GLYPHS: { [string]: string } = { dock = "boat", camp = "camp" }

function MapStamp.colour(kind: Marks.Kind): Color3
	return if kind == "hunt" or kind == "boss" then Theme.danger elseif kind == "gather" then Theme.good else Theme.ink
end

-- the border of a field, `across` pixels wide. An arena has a second line inside
function MapStamp.field(parent: Instance, kind: Marks.Kind, at: UDim2, across: number, layer: number): Frame
	local colour = MapStamp.colour(kind)
	local ring = make("Frame", {
		Name = "Field",
		AnchorPoint = CENTRE,
		BackgroundColor3 = colour,
		BackgroundTransparency = 0.84,
		BorderSizePixel = 0,
		Position = at,
		Size = UDim2.fromOffset(across, across),
		ZIndex = layer,
	}, parent)
	make("UICorner", { CornerRadius = UDim.new(1, 0) }, ring)
	Theme.border(ring, colour, 2)
	if kind == "boss" then
		local inner = make("Frame", {
			AnchorPoint = CENTRE,
			BackgroundTransparency = 1,
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.new(1, -9, 1, -9),
		}, ring)
		make("UICorner", { CornerRadius = UDim.new(1, 0) }, inner)
		Theme.border(inner, colour, 1)
	end
	return ring
end

-- a ferry or a camp: a dark stone with its picture, a gold one when you are sent there. nil for places that have none
function MapStamp.sign(
	parent: Instance,
	kind: Marks.Kind,
	at: UDim2,
	across: number,
	layer: number,
	goal: boolean?
): Frame?
	local glyph = GLYPHS[kind]
	if not glyph then
		return nil
	end
	local holder = make("Frame", {
		Name = "Sign",
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = at,
		Size = UDim2.fromOffset(across, across),
		ZIndex = layer,
	}, parent)
	local stone, line = if goal then Theme.gold else Theme.night, if goal then Theme.night else Theme.light
	Theme.border(Theme.diamond(holder, UDim2.fromScale(0.5, 0.5), across, stone, 1), line, 1)
	Glyph.draw(holder, glyph, across * 0.56, line, stone, 2)
	return holder
end

-- somebody with a job for you: a gold stone. The tick means that the pay is waiting
function MapStamp.giver(
	parent: Instance,
	at: UDim2,
	across: number,
	layer: number,
	ready: boolean,
	beside: boolean?
): Frame
	local holder = make("Frame", {
		Name = "Giver",
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = if beside then at - UDim2.fromOffset(0, across * 0.9) else at,
		Size = UDim2.fromOffset(across, across),
		ZIndex = layer,
	}, parent)
	Theme.border(Theme.diamond(holder, UDim2.fromScale(0.5, 0.5), across, Theme.gold, 1), Theme.night, 1.5)
	Glyph.draw(holder, if ready then "check" else "call", across * 0.6, Theme.night, Theme.gold, 2)
	return holder
end

return MapStamp
