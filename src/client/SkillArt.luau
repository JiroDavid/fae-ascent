--!strict
-- draws the runes, the glowing links and the skill icons out of plain frames, so no images are needed
local Theme = require(script.Parent:WaitForChild("Theme"))

export type Icon =
	"cleave"
	| "thrust"
	| "slam"
	| "swords"
	| "star"
	| "flame"
	| "health"
	| "shield"
	| "mana"
	| "clock"
	| "eye"
	| "wing"
	| "bolt"
	| "orb"
	| "cross"
	| "crown"
	| "lock"
	| "crescent"
	| "spikes"
	| "fan"
	| "swirl"
	| "rain"
	| "comet"

local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)
local ROUND = UDim.new(1, 0)
-- strokes of each made-up rune on a small grid: x, y, width, height, rotation
local RUNES = {
	{ { 0, 0, 2, 14, 0 }, { 3, -3, 2, 8, 45 }, { 3, 3, 2, 8, -45 } },
	{ { -3, 0, 2, 14, 0 }, { 3, 0, 2, 14, 0 }, { 0, 0, 2, 9, 45 } },
	{ { 0, 0, 2, 14, 0 }, { 0, -4, 9, 2, 0 }, { 0, 2, 6, 2, 0 } },
	{ { 0, -2, 2, 10, 35 }, { 0, -2, 2, 10, -35 }, { 0, 5, 8, 2, 0 } },
	{ { -2, 0, 2, 14, 15 }, { 3, -3, 5, 2, -30 }, { 2, 3, 5, 2, 30 } },
}

local Art = {}

Art.PANEL = Color3.fromRGB(20, 21, 30)
Art.EDGE = Color3.fromRGB(74, 78, 108)
Art.TEXT = Color3.fromRGB(236, 238, 246)
Art.DIM = Color3.fromRGB(146, 150, 170)
Art.MANA = Color3.fromRGB(122, 214, 255)

function Art.circle(parent: Instance, at: Vector2, size: number, props: { [string]: any }): Frame
	props.AnchorPoint = CENTRE
	props.BorderSizePixel = 0
	props.Position = UDim2.fromOffset(at.X, at.Y)
	props.Size = UDim2.fromOffset(size, size)
	local frame = make("Frame", props, parent)
	make("UICorner", { CornerRadius = ROUND }, frame)
	return frame
end

function Art.bar(
	parent: Instance,
	x: number,
	y: number,
	width: number,
	height: number,
	turn: number,
	colour: Color3
): Frame
	return make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundColor3 = colour,
		BorderSizePixel = 0,
		Position = UDim2.new(0.5, x, 0.5, y),
		Rotation = turn,
		Size = UDim2.fromOffset(width, height),
	}, parent)
end

-- a strip that fades out at its ends
function Art.banner(parent: Instance, props: { [string]: any }, from: Color3, to: Color3): Frame
	props.BackgroundColor3 = Color3.new(1, 1, 1)
	props.BorderSizePixel = 0
	local frame = make("Frame", props, parent)
	make("UIGradient", {
		Color = ColorSequence.new(from, to),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.12, 0.1),
			NumberSequenceKeypoint.new(0.8, 0.15),
			NumberSequenceKeypoint.new(1, 1),
		}),
	}, frame)
	return frame
end

-- a soft round light, the same picture the spark particles use
function Art.glow(
	parent: Instance,
	at: UDim2,
	size: number,
	colour: Color3,
	strength: number,
	layer: number
): ImageLabel
	return make("ImageLabel", {
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Image = "rbxasset://textures/particles/sparkles_main.dds",
		ImageColor3 = colour,
		ImageTransparency = 1 - strength,
		Position = at,
		Size = UDim2.fromOffset(size, size),
		ZIndex = layer,
	}, parent)
end

-- a square standing on its corner
function Art.diamond(parent: Instance, at: Vector2, size: number, round: number, props: { [string]: any }): Frame
	props.AnchorPoint = CENTRE
	props.BorderSizePixel = 0
	props.Position = UDim2.fromOffset(at.X, at.Y)
	props.Rotation = 45
	props.Size = UDim2.fromOffset(size, size)
	local frame = make("Frame", props, parent)
	make("UICorner", { CornerRadius = UDim.new(0, round) }, frame)
	return frame
end

-- a ring of made-up runes between two thin circles
function Art.seal(parent: Instance, radius: number, count: number, colour: Color3, faint: number): Frame
	local disc = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(radius * 2, radius * 2),
	}, parent)
	for _, r in { radius, radius - 30, radius * 0.62 } do
		local ring = Art.circle(disc, Vector2.new(radius, radius), r * 2, { BackgroundTransparency = 1 })
		make("UIStroke", { Color = colour, Thickness = 1.5, Transparency = faint }, ring)
	end
	for _, turn in { 0, 30, 60 } do
		local square = Art.bar(disc, 0, 0, radius * 1.14, radius * 1.14, turn, colour)
		square.BackgroundTransparency = 1
		make("UIStroke", { Color = colour, Thickness = 1, Transparency = faint + (1 - faint) * 0.35 }, square)
	end
	for i = 1, count do
		local angle = math.rad(i * 360 / count)
		local rune = make("Frame", {
			AnchorPoint = CENTRE,
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(
				radius + math.cos(angle) * (radius - 15),
				radius + math.sin(angle) * (radius - 15)
			),
			Rotation = math.deg(angle) + 90,
			Size = UDim2.fromOffset(16, 16),
		}, disc)
		for _, stroke in RUNES[i % #RUNES + 1] do
			Art.bar(rune, stroke[1], stroke[2], stroke[3], stroke[4], stroke[5], colour).BackgroundTransparency = faint
		end
	end
	return disc
end

-- a branch: leaves its start going up and arrives at its end from below
export type Branch = { glow: { Frame }, core: { Frame }, at: (number) -> Vector2 }
function Art.branch(parent: Instance, from: Vector2, to: Vector2, width: number, pieces: number): Branch
	local bend = Vector2.new(0, (from.Y - to.Y) * 0.5)
	local function at(t: number): Vector2
		local a, b, c, d = from, from - bend, to + bend, to
		local s = 1 - t
		return a * s ^ 3 + b * (3 * s * s * t) + c * (3 * s * t * t) + d * t ^ 3
	end
	local out: Branch = { glow = {}, core = {}, at = at }
	for i = 1, pieces do
		local a, b = at((i - 1) / pieces), at(i / pieces)
		local along, middle = b - a, (a + b) / 2
		for _, layer in { { out.glow, width * 3.5, 1 }, { out.core, width, 2 } } :: { any } do
			table.insert(
				layer[1],
				make("Frame", {
					AnchorPoint = CENTRE,
					BorderSizePixel = 0,
					Position = UDim2.fromOffset(middle.X, middle.Y),
					Rotation = math.deg(math.atan2(along.Y, along.X)),
					Size = UDim2.fromOffset(along.Magnitude + (if layer[3] == 1 then 0 else 1.5), layer[2]),
					ZIndex = layer[3],
				}, parent)
			)
		end
	end
	return out
end

local function sword(parent: Instance, turn: number, colour: Color3)
	local hilt = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Rotation = turn,
		Size = UDim2.fromScale(1, 1),
	}, parent)
	Art.bar(hilt, 0, -3, 4, 15, 0, colour)
	Art.bar(hilt, 0, -10.5, 2.8, 2.8, 45, colour)
	Art.bar(hilt, 0, 5, 11, 2.5, 0, colour)
	Art.bar(hilt, 0, 9, 2.5, 6, 0, colour)
end

local function drop(parent: Instance, y: number, size: number, colour: Color3)
	-- a square this big, this far up, meets the circle without a corner showing
	local low = y + size * 0.15
	local ball = Art.bar(parent, 0, low, size, size, 0, colour)
	make("UICorner", { CornerRadius = ROUND }, ball)
	Art.bar(parent, 0, low - size * 0.354, size / 2, size / 2, 45, colour)
end

local DRAW: { [Icon]: (Instance, Color3, Color3) -> () } = {
	cleave = function(parent, colour)
		sword(parent, 45, colour)
	end,
	thrust = function(parent, colour)
		sword(parent, 90, colour)
	end,
	slam = function(parent, colour)
		sword(parent, 180, colour)
	end,
	swords = function(parent, colour)
		sword(parent, 45, colour)
		sword(parent, -45, colour)
	end,
	star = function(parent, colour)
		Art.bar(parent, 0, 0, 13, 13, 0, colour)
		Art.bar(parent, 0, 0, 13, 13, 45, colour)
	end,
	flame = function(parent, colour, back)
		drop(parent, 1, 17, colour)
		drop(parent, 4, 8, back)
	end,
	health = function(parent, colour)
		Art.bar(parent, 0, 0, 18, 6, 0, colour)
		Art.bar(parent, 0, 0, 6, 18, 0, colour)
	end,
	shield = function(parent, colour)
		Art.bar(parent, 0, -4, 16, 9, 0, colour)
		Art.bar(parent, 0, 1, 11.3, 11.3, 45, colour)
	end,
	mana = function(parent, colour)
		drop(parent, 0, 15, colour)
	end,
	eye = function(parent, colour, back)
		Art.bar(parent, -3, 0, 10, 10, 45, colour)
		Art.bar(parent, 3, 0, 10, 10, 45, colour)
		local ball = Art.bar(parent, 0, 0, 8, 8, 0, back)
		make("UICorner", { CornerRadius = ROUND }, ball)
		local spark = Art.bar(parent, 0, 0, 3, 3, 0, colour)
		make("UICorner", { CornerRadius = ROUND }, spark)
	end,
	wing = function(parent, colour)
		for i = -1, 1 do
			Art.bar(parent, i * 6 - 1, -3, 3, 9, -45, colour)
			Art.bar(parent, i * 6 - 1, 3, 3, 9, 45, colour)
		end
	end,
	bolt = function(parent, colour)
		Art.bar(parent, 2, -5, 4, 12, 25, colour)
		Art.bar(parent, 0, 0, 12, 4, -15, colour)
		Art.bar(parent, -2, 5, 4, 12, 25, colour)
	end,
	orb = function(parent, colour, back)
		for _, at in { { -5, 4, 10 }, { 5, 4, 10 }, { 0, -5, 11 } } do
			local ball = Art.bar(parent, at[1], at[2], at[3], at[3], 0, colour)
			make("UICorner", { CornerRadius = ROUND }, ball)
			local shine = Art.bar(ball, -1, -1, 3, 3, 0, back)
			make("UICorner", { CornerRadius = ROUND }, shine)
		end
	end,
	cross = function(parent, colour)
		Art.bar(parent, 0, 0, 5, 21, 45, colour)
		Art.bar(parent, 0, 0, 5, 21, -45, colour)
	end,
	crown = function(parent, colour)
		Art.bar(parent, 0, 6, 20, 5, 0, colour)
		for x = -1, 1 do
			Art.bar(parent, x * 7, 0, 7, 7, 45, colour)
			Art.bar(parent, x * 7, if x == 0 then -8 else -5, 4, 4, 45, colour)
		end
		Art.bar(parent, 0, -2, 5, 9, 0, colour)
	end,
	crescent = function(parent, colour, back)
		for _, piece in { { 0, 0, 21, colour }, { 5, -3, 18, back } } :: { any } do
			local ball = Art.bar(parent, piece[1], piece[2], piece[3], piece[3], 0, piece[4])
			make("UICorner", { CornerRadius = ROUND }, ball)
		end
	end,
	spikes = function(parent, colour)
		for _, piece in { { -7, 9 }, { 0, 15 }, { 7, 9 } } do
			Art.bar(parent, piece[1], 9 - piece[2] / 2, 5, piece[2], 0, colour)
			Art.bar(parent, piece[1], 9 - piece[2], 3.6, 3.6, 45, colour)
		end
	end,
	fan = function(parent, colour)
		for _, turn in { -38, 0, 38 } do
			local a = math.rad(turn)
			Art.bar(parent, math.sin(a) * 10, 9 - math.cos(a) * 10, 3.5, 17, turn, colour)
		end
	end,
	swirl = function(parent, colour, back)
		local ring = Art.bar(parent, 0, 0, 20, 20, 0, colour)
		make("UICorner", { CornerRadius = ROUND }, ring)
		local hole = Art.bar(parent, 0, 0, 13, 13, 0, back)
		make("UICorner", { CornerRadius = ROUND }, hole)
		for _, side in { -1, 1 } do
			Art.bar(parent, side * 8, side * 2, 6, 6, 0, back)
			Art.bar(parent, side * 8, side * -2, 6, 6, 45, colour)
		end
		local heart = Art.bar(parent, 0, 0, 5, 5, 45, colour)
		heart.ZIndex = 2
	end,
	rain = function(parent, colour)
		drop(parent, -2, 9, colour)
		for _, side in { -1, 1 } do
			local low = make("Frame", {
				BackgroundTransparency = 1,
				Position = UDim2.fromOffset(side * 7.5, 5),
				Size = UDim2.fromScale(1, 1),
			}, parent)
			drop(low, 0, 7, colour)
		end
	end,
	comet = function(parent, colour)
		local ball = Art.bar(parent, -4, 4, 12, 12, 0, colour)
		make("UICorner", { CornerRadius = ROUND }, ball)
		Art.bar(parent, 4, -4, 3, 13, 45, colour)
		Art.bar(parent, 0, -6, 2.5, 9, 45, colour)
		Art.bar(parent, 7, 1, 2.5, 9, 45, colour)
	end,
	lock = function(parent, colour, back)
		local ring = Art.bar(parent, 0, -4, 12, 14, 0, colour)
		make("UICorner", { CornerRadius = ROUND }, ring)
		local hole = Art.bar(parent, 0, -4, 6, 8, 0, back)
		make("UICorner", { CornerRadius = ROUND }, hole)
		Art.bar(parent, 0, 4, 17, 11, 0, colour)
		Art.bar(parent, 0, 4, 3, 5, 0, back)
	end,
	clock = function(parent, colour, back)
		local face = Art.bar(parent, 0, 0, 18, 18, 0, colour)
		make("UICorner", { CornerRadius = ROUND }, face)
		Art.bar(parent, 0, -3, 2, 7, 0, back)
		Art.bar(parent, 2.5, 0, 6, 2, 0, back)
	end,
}

-- back is the colour behind the icon, for shapes with a hole in them
function Art.icon(parent: Instance, kind: Icon, colour: Color3, back: Color3)
	parent:ClearAllChildren()
	DRAW[kind](parent, colour, back)
end

return Art
