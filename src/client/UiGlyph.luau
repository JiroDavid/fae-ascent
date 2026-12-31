--!strict
-- every icon of the menus and the hud, drawn out of plain frames on a grid of 24. The skill icons come from SkillArt
local Art = require(script.Parent:WaitForChild("SkillArt"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)
local bar = Art.bar

local Glyph = {}

local function disc(parent: Instance, x: number, y: number, size: number, colour: Color3): Frame
	local f = bar(parent, x, y, size, size, 0, colour)
	make("UICorner", { CornerRadius = UDim.new(1, 0) }, f)
	return f
end
local function ring(parent: Instance, x: number, y: number, size: number, thick: number, colour: Color3)
	local f = disc(parent, x, y, size - thick * 2, colour)
	f.BackgroundTransparency = 1
	make("UIStroke", { Color = colour, Thickness = thick }, f)
end
-- weapons are drawn upright and then laid over at an angle
local function tilt(parent: Instance, turn: number): Frame
	return make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Rotation = turn,
		Size = UDim2.fromScale(1, 1),
	}, parent)
end
-- a blade with its point up and its guard at y = 5
local function blade(parent: Instance, x: number, wide: number, long: number, guard: number, colour: Color3)
	bar(parent, x, 5 - long / 2, wide, long, 0, colour)
	bar(parent, x, 5 - long, wide * 0.7071, wide * 0.7071, 45, colour)
	bar(parent, x, 5.6, guard, 2.4, 0, colour)
	bar(parent, x, 9, 2.4, 5, 0, colour)
end

local DRAW: { [string]: (Instance, Color3, Color3) -> () } = {
	greatsword = function(parent, colour, back)
		local t = tilt(parent, 45)
		blade(t, 0, 6.5, 14, 13, colour)
		bar(t, 0, -1, 1.4, 11, 0, back)
	end,
	blade = function(parent, colour)
		blade(tilt(parent, 45), 0, 3.6, 15, 9, colour)
	end,
	daggers = function(parent, colour)
		blade(tilt(parent, 42), 0, 3.4, 10, 7, colour)
		blade(tilt(parent, -42), 0, 3.4, 10, 7, colour)
	end,
	rapier = function(parent, colour)
		local t = tilt(parent, 45)
		blade(t, 0, 2, 17, 8, colour)
		ring(t, 0, 6.5, 8, 1.4, colour)
	end,
	claws = function(parent, colour)
		for i = -1, 1 do
			local t = tilt(parent, 24)
			bar(t, i * 6, math.abs(i) * 1.5, 3, 15, 0, colour)
			bar(t, i * 6, 7.5 + math.abs(i) * 1.5, 2.1, 2.1, 45, colour)
		end
	end,
	staff = function(parent, colour)
		local t = tilt(parent, 30)
		bar(t, 0, 4, 2.4, 15, 0, colour)
		ring(t, 0, -6.5, 9.5, 1.8, colour)
		disc(t, 0, -6.5, 3.6, colour)
	end,
	scythe = function(parent, colour)
		local t = tilt(parent, 18)
		bar(t, 3, 1, 2.4, 20, 0, colour)
		bar(t, -1.5, -8, 11, 3.8, -12, colour)
		bar(t, -7.4, -4.6, 6.5, 3, -52, colour)
	end,
	lute = function(parent, colour, back)
		local t = tilt(parent, 38)
		disc(t, 0, 5, 12, colour)
		disc(t, 0, 0.5, 8, colour)
		bar(t, 0, -5, 2.6, 11, 0, colour)
		bar(t, 0, -10, 6, 2.6, 0, colour)
		disc(t, 0, 4, 3.4, back)
	end,
	sword_shield = function(parent, colour, back)
		bar(parent, 0, -4, 16, 9, 0, colour)
		bar(parent, 0, 1, 11.3, 11.3, 45, colour)
		bar(parent, 0, -0.5, 1.8, 10, 0, back)
		bar(parent, 0, -4, 6.5, 1.8, 0, back)
	end,
	hammer = function(parent, colour, back)
		local t = tilt(parent, 40)
		bar(t, 0, 3.5, 2.8, 15, 0, colour)
		bar(t, 0, -5.5, 16, 8, 0, colour)
		bar(t, -5, -5.5, 1.3, 8, 0, back)
		bar(t, 5, -5.5, 1.3, 8, 0, back)
	end,
	katana = function(parent, colour)
		bar(parent, 2, -3, 3, 17, 35, colour)
		bar(parent, -3, 5, 8, 2.4, 35, colour)
		bar(parent, -5.5, 8, 3, 6, 35, colour)
	end,
	light_greatsword = function(parent, colour)
		bar(parent, 2.5, -2.5, 6, 17, 45, colour)
		bar(parent, -3.5, 3.5, 11, 2.6, 45, colour)
		bar(parent, -6, 6, 3, 6, 45, colour)
	end,
	dual_blades = function(parent, colour)
		for side = -1, 1, 2 do
			bar(parent, 0, -1, 2.8, 20, 40 * side, colour)
			bar(parent, -5 * side, 5, 8, 2.2, 40 * side, colour)
		end
	end,
	spear = function(parent, colour)
		bar(parent, -1, 1, 2.2, 21, 45, colour)
		bar(parent, 6, -6, 6, 6, 45, colour)
	end,
	umbrella = function(parent, colour, back)
		disc(parent, 0, -3, 17, colour)
		bar(parent, 0, 3, 19, 12, 0, back)
		bar(parent, 0, 3, 2, 14, 0, colour)
		bar(parent, -2, 10, 5, 2, 0, colour)
	end,
	fan = function(parent, colour)
		for _, turn in { -52, -26, 0, 26, 52 } do
			local a = math.rad(turn)
			bar(parent, math.sin(a) * 7, 6 - math.cos(a) * 7, 3.6, 14, turn, colour)
		end
		bar(parent, 0, 7, 4, 4, 45, colour)
	end,
	bag = function(parent, colour, back)
		ring(parent, 0, -6, 9, 1.8, colour)
		local body = bar(parent, 0, 2.5, 18, 14, 0, colour)
		make("UICorner", { CornerRadius = UDim.new(0, 3) }, body)
		bar(parent, 0, 0.5, 18, 1.4, 0, back)
		bar(parent, 0, 1.5, 3.6, 3.6, 45, back)
	end,
	chart = function(parent, colour)
		bar(parent, 0, 2, 1.8, 10, 0, colour)
		bar(parent, -3.5, -1.5, 1.8, 9.5, -45, colour)
		bar(parent, 3.5, -1.5, 1.8, 9.5, 45, colour)
		for _, at in { { 0, 8 }, { -7, -5 }, { 7, -5 } } do
			bar(parent, at[1], at[2], 5.4, 5.4, 45, colour)
		end
		bar(parent, 0, 1.5, 4.2, 4.2, 45, colour)
	end,
	scroll = function(parent, colour, back)
		bar(parent, 0, 0, 14, 17, 0, colour)
		bar(parent, 0, -8.5, 19, 3.4, 0, colour)
		bar(parent, 0, 8.5, 19, 3.4, 0, colour)
		for i, wide in { 9, 9, 5 } do
			bar(parent, (wide - 9) / 2, i * 3.6 - 7, wide, 1.4, 0, back)
		end
	end,
	map = function(parent, colour, back)
		for i, y in { 1.5, -1.5, 1.5 } do
			bar(parent, (i - 2) * 6.8, y, 6, 16, 0, colour)
		end
		bar(parent, 6.8, -1, 1.8, 6.5, 45, back)
		bar(parent, 6.8, -1, 1.8, 6.5, -45, back)
		bar(parent, -3, 2, 6, 1.4, -20, back)
	end,
	menu = function(parent, colour)
		for i, wide in { 19, 14, 9 } do
			local y = (i - 2) * 6.5
			bar(parent, (wide - 19) / 2, y, wide, 3, 0, colour)
			bar(parent, (wide - 19) / 2 + wide / 2, y, 2.1, 2.1, 45, colour)
		end
	end,
	coin = function(parent, colour, back)
		disc(parent, 0, 0, 18, colour)
		bar(parent, 0, 0, 7, 7, 45, back)
	end,
	coat = function(parent, colour, back)
		bar(parent, 0, 2, 12, 17, 0, colour)
		bar(parent, -8, -1, 4.5, 11, 18, colour)
		bar(parent, 8, -1, 4.5, 11, -18, colour)
		bar(parent, 0, 2, 1.3, 17, 0, back)
		bar(parent, 0, -6.5, 4.4, 4.4, 45, back)
	end,
	close = function(parent, colour)
		bar(parent, 0, 0, 2.6, 19, 45, colour)
		bar(parent, 0, 0, 2.6, 19, -45, colour)
	end,
	check = function(parent, colour)
		bar(parent, -4.5, 3, 2.8, 8, -45, colour)
		bar(parent, 3, 0, 2.8, 16, 42, colour)
	end,
	phoenix = function(parent, colour)
		for side = -1, 1, 2 do
			for i, long in { 13, 10, 7 } do
				bar(parent, side * (i * 2.6 + 2), 3 - i * 1.6, 2.8, long, side * (22 + i * 14), colour)
			end
		end
		bar(parent, 0, 3, 5, 12, 0, colour)
		bar(parent, 0, -5, 6, 6, 45, colour)
	end,
	aim = function(parent, colour, back)
		disc(parent, 0, 0, 17, colour)
		disc(parent, 0, 0, 12, back)
		for _, side in { { 0, -8 }, { 0, 8 }, { -8, 0 }, { 8, 0 } } do
			bar(parent, side[1], side[2], if side[1] == 0 then 2 else 7, if side[1] == 0 then 7 else 2, 0, colour)
		end
		disc(parent, 0, 0, 4, colour)
	end,
	hero = function(parent, colour, back)
		disc(parent, 0, -6, 9, colour)
		bar(parent, 0, 6, 17, 10, 0, colour)
		bar(parent, 0, 3, 5, 5, 45, back)
	end,
	boat = function(parent, colour)
		bar(parent, 0, 6, 15, 5, 0, colour)
		bar(parent, -7.5, 6, 3.6, 3.6, 45, colour)
		bar(parent, 7.5, 6, 3.6, 3.6, 45, colour)
		bar(parent, 0, -2, 2, 14, 0, colour)
		bar(parent, 4.5, -3, 6, 8, 0, colour)
		bar(parent, -4, -1, 4, 5, 0, colour)
	end,
	camp = function(parent, colour, back)
		bar(parent, -4.6, 1, 3, 18, 30, colour)
		bar(parent, 4.6, 1, 3, 18, -30, colour)
		bar(parent, 0, 8.4, 21, 2.6, 0, colour)
		bar(parent, 0, 2.5, 7, 7, 45, colour)
		bar(parent, 0, 5, 3.4, 6, 0, back)
	end,
	call = function(parent, colour)
		bar(parent, 0, -4, 5, 14, 0, colour)
		bar(parent, 0, 8, 5, 5, 0, colour)
	end,
	left = function(parent, colour)
		bar(parent, 0, -4, 3, 13, 45, colour)
		bar(parent, 0, 4, 3, 13, -45, colour)
	end,
	right = function(parent, colour)
		bar(parent, 0, -4, 3, 13, -45, colour)
		bar(parent, 0, 4, 3, 13, 45, colour)
	end,
	wall = function(parent, colour, back)
		bar(parent, 0, 3, 20, 12, 0, colour)
		for x = -1, 1 do
			bar(parent, x * 7.5, -5, 5, 7, 0, colour)
		end
		bar(parent, 0, 6, 5, 6, 0, back)
	end,
	-- a tankard with foam on it
	cup = function(parent, colour, back)
		ring(parent, 6, 2, 11, 2.6, colour)
		bar(parent, -2, 2.5, 13, 15, 0, colour)
		bar(parent, -4.5, 3.5, 2, 8, 0, back)
		bar(parent, 0.5, 3.5, 2, 8, 0, back)
		for x = -1, 1 do
			disc(parent, x * 5 - 2, -6, 7, colour)
		end
	end,
	-- low and wide with a saucer, and steam over it
	teacup = function(parent, colour, back)
		ring(parent, 8, 1, 8, 2.2, colour)
		local cup = bar(parent, -1, 2, 16, 10, 0, colour)
		make("UICorner", { CornerRadius = UDim.new(0.45, 0) }, cup)
		bar(parent, -1, -1.5, 16, 4, 0, colour)
		bar(parent, -1, 9, 20, 2.2, 0, colour)
		bar(parent, -4, -7.5, 1.8, 5, 14, colour)
		bar(parent, 2, -7.5, 1.8, 5, 14, colour)
		bar(parent, -1, -0.8, 11, 1.4, 0, back)
	end,
	goblet = function(parent, colour, back)
		local cup = bar(parent, 0, -4, 13, 13, 0, colour)
		make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, cup)
		bar(parent, 0, -8, 13, 5, 0, colour)
		bar(parent, 0, 5, 2.4, 8, 0, colour)
		bar(parent, 0, 9.5, 11, 2.2, 0, colour)
		bar(parent, 0, -6.5, 8.5, 1.4, 0, back)
	end,
	bowl = function(parent, colour, back)
		local bowl = bar(parent, 0, 3, 20, 12, 0, colour)
		make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, bowl)
		bar(parent, 0, -1, 20, 5, 0, colour)
		bar(parent, 0, 9, 9, 2.4, 0, colour)
		bar(parent, 0, 0.5, 15, 1.4, 0, back)
		for x = -1, 1 do
			bar(parent, x * 5, -7.5, 1.8, 5, 14, colour)
		end
	end,
	bread = function(parent, colour, back)
		local loaf = bar(parent, 0, 1, 22, 13, 0, colour)
		make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, loaf)
		bar(parent, 0, 5, 20, 5, 0, colour)
		for x = -1, 1 do
			bar(parent, x * 5.5, 0, 1.6, 6.5, 24, back)
		end
	end,
	eclipse = function(parent, colour, back)
		ring(parent, 0, 0, 20, 2, colour)
		disc(parent, 0, 0, 11, colour)
		disc(parent, 2.5, -2, 9, back)
	end,
	dash = function(parent, colour)
		for i = -1, 1 do
			bar(parent, i * 6 - 1, -3, 3, 9, -45, colour)
			bar(parent, i * 6 - 1, 3, 3, 9, 45, colour)
		end
	end,
	roll = function(parent, colour, back)
		ring(parent, 0, 0, 18, 2.8, colour)
		bar(parent, 8, -4, 7, 7, 0, back)
		bar(parent, 5.5, -8, 2.8, 8, 45, colour)
		bar(parent, 9, -3, 2.8, 7, 20, colour)
	end,
}

-- `back` is what lies behind the icon, for the holes in it. Drawing again replaces what was there
function Glyph.draw(parent: GuiObject, name: string, size: number, colour: Color3, back: Color3, layer: number?): Frame
	local old = parent:FindFirstChild("Glyph")
	if old then
		old:Destroy()
	end
	local holder = make("Frame", {
		Name = "Glyph",
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(24, 24),
		ZIndex = layer or 2,
	})
	make("UIScale", { Scale = size / 24 }, holder)
	local draw = DRAW[name]
	if draw then
		draw(holder, colour, back)
	else
		Art.icon(holder, name :: any, colour, back)
		-- Art.icon empties what it draws in
		if not holder:FindFirstChildOfClass("UIScale") then
			make("UIScale", { Scale = size / 24 }, holder)
		end
	end
	holder.Parent = parent
	return holder
end

return Glyph
