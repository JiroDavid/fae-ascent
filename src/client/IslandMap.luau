--!strict
-- one island of the world drawn like a survey sheet: paper sea, inked shore, light from the top left
-- every island gets its own sheet, so none is cut off and none is a speck in the corner of a big square
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Map = require(Shared.Data.MapLayout)
local Chart = require(Shared.Rules.Chart)
local MapImage = require(script.Parent:WaitForChild("MapImage"))
local Theme = require(script.Parent:WaitForChild("Theme"))

export type View = { id: string, tab: string, name: string, x: number, z: number, span: number }

local IslandMap = {}

-- middle and half the width of each sheet, in studs. The names are the ones WorldMap and the areas use
IslandMap.VIEWS = {
	{ id = "aster", tab = "Aster", name = "City of Aster", x = -200, z = 0, span = 1610 },
	{ id = "elderwood", tab = "Elderwood", name = "Elderwood", x = -5580, z = 0, span = 1500 },
	{ id = "forge", tab = "Forge", name = "The Forge", x = 2300, z = -4540, span = 1840 },
	{ id = "moonmere", tab = "Moonmere", name = "Moonmere", x = 2300, z = 4350, span = 1800 },
} :: { View }

-- where a point of the world lies on the sheet, and whether it does
function IslandMap.at(view: View, x: number, z: number): (UDim2, boolean)
	local u, v = ((x - view.x) / view.span + 1) / 2, ((z - view.z) / view.span + 1) / 2
	return UDim2.fromScale(u, v), u > 0 and u < 1 and v > 0 and v < 1
end

local ACROSS = 300
local TRAIL, WALL = Color3.fromRGB(150, 98, 58), Color3.fromRGB(104, 82, 62)
local SEA, WAVE, INK = { 205, 211, 202 }, { 186, 197, 192 }, { 74, 58, 46 }
local LAVA = { 214, 124, 74 }
type Tones = { [string]: { number } }
-- quiet versions of the colours each island has in the world, on the same paper
local TONES: { [string]: Tones } = {
	aster = {
		grass = { 190, 188, 142 },
		moss = { 180, 184, 134 },
		sand = { 226, 212, 178 },
		rock = { 184, 172, 150 },
		path = { 240, 233, 214 },
		roof = { 166, 92, 66 },
		tree = { 126, 142, 96 },
	},
	elderwood = {
		grass = { 172, 172, 124 },
		moss = { 158, 172, 118 },
		sand = { 224, 212, 178 },
		rock = { 170, 160, 140 },
		path = { 226, 212, 180 },
		roof = { 118, 88, 98 },
		tree = { 88, 120, 80 },
	},
	forge = {
		grass = { 172, 152, 134 },
		moss = { 166, 160, 126 },
		sand = { 206, 188, 162 },
		rock = { 136, 124, 120 },
		path = { 222, 206, 186 },
		roof = { 184, 92, 52 },
		tree = { 134, 132, 92 },
	},
	moonmere = {
		grass = { 172, 186, 162 },
		moss = { 160, 180, 154 },
		sand = { 222, 214, 194 },
		rock = { 170, 168, 174 },
		path = { 234, 230, 224 },
		roof = { 92, 106, 146 },
		tree = { 118, 154, 128 },
		blossom = { 206, 158, 178 },
	},
}

local function wet(kind: string): boolean
	return kind == "sea" or kind == "water"
end

local function toneAt(view: View, x: number, z: number, step: number): (number, number, number)
	local kind = Chart.ground(x, z)
	if wet(kind) then
		-- a pen line where the land begins, and the sea in strokes beside it
		if not wet(Chart.ground(x + step, z)) or not wet(Chart.ground(x, z + step)) then
			return INK[1], INK[2], INK[3]
		end
		local near = not wet(Chart.ground(x + 64, z)) or not wet(Chart.ground(x - 64, z))
		local stroke = near and math.floor(z / step) % 5 == 0
		local tone = if stroke then WAVE else SEA
		return tone[1], tone[2], tone[3]
	end
	if wet(Chart.ground(x - step, z)) or wet(Chart.ground(x, z - step)) then
		return INK[1], INK[2], INK[3]
	end
	local tones, seen = TONES[view.id], Chart.kind(x, z)
	local tone = tones[seen] or if seen == "blossom" then tones.tree else LAVA
	local height = Map.height(x, z)
	local slope = height * 2 - Map.height(x - 16, z) - Map.height(x, z - 16)
	local shade = math.clamp(slope * 2.4, -34, 22)
	return math.clamp(tone[1] + shade, 0, 255), math.clamp(tone[2] + shade, 0, 255), math.clamp(tone[3] + shade, 0, 255)
end

local usable: boolean? = nil
-- needs "Allow Mesh & Image APIs" in the experience. Without it the calls only warn, so a pixel is written and read
local function canDraw(): boolean
	if usable == nil then
		local ok, value = pcall(function()
			local probe = AssetService:CreateEditableImage({ Size = Vector2.new(1, 1) })
			local pixel = buffer.create(4)
			buffer.fill(pixel, 0, 255)
			probe:WritePixelsBuffer(Vector2.zero, Vector2.one, pixel)
			local back = buffer.readu8(probe:ReadPixelsBuffer(Vector2.zero, Vector2.one), 0)
			probe:Destroy()
			return back
		end)
		usable = ok and value == 255
	end
	return usable == true
end

local function picture(board: GuiObject, view: View)
	local image = AssetService:CreateEditableImage({ Size = Vector2.new(ACROSS, ACROSS) }) :: any
	local label = Theme.make("ImageLabel", {
		Name = "Ground",
		BackgroundTransparency = 1,
		ImageContent = Content.fromObject(image),
		Size = UDim2.fromScale(1, 1),
	}, board)
	local step = view.span * 2 / ACROSS
	-- in bands, so the sheet fills from the top and no frame is held up
	local BAND = 4
	for from = 0, ACROSS - 1, BAND do
		local band = buffer.create(ACROSS * BAND * 4)
		local at = 0
		for row = from, from + BAND - 1 do
			local z = view.z - view.span + (row + 0.5) * step
			for column = 0, ACROSS - 1 do
				local r, g, b = toneAt(view, view.x - view.span + (column + 0.5) * step, z, step)
				buffer.writeu8(band, at, r)
				buffer.writeu8(band, at + 1, g)
				buffer.writeu8(band, at + 2, b)
				buffer.writeu8(band, at + 3, 255)
				at += 4
			end
		end
		if not label.Parent then
			image:Destroy()
			return
		end
		image:WritePixelsBuffer(Vector2.new(0, from), Vector2.new(ACROSS, BAND), band)
		task.wait()
	end
end

-- the same sheet out of plain frames, every row a few gradients long
local function rows(board: GuiObject, view: View)
	local STRIPS, DOWN = 9, 170
	local across = STRIPS * MapImage.STOPS
	local step = view.span * 2 / across
	local down = view.span * 2 / DOWN
	for j = 0, DOWN - 1 do
		local z = view.z - view.span + (j + 0.5) * down
		local colours: { Color3 } = {}
		for i = 0, across do
			table.insert(colours, Color3.fromRGB(toneAt(view, view.x - view.span + i * step, z, step)))
		end
		for i = 0, STRIPS - 1 do
			local strip = Theme.make("Frame", {
				BackgroundColor3 = Color3.new(1, 1, 1),
				BorderSizePixel = 0,
				Position = UDim2.fromScale(i / STRIPS, j / DOWN),
				Size = UDim2.new(1 / STRIPS, 1, 1 / DOWN, 1),
			}, board)
			MapImage.wash(Theme.make("UIGradient", {}, strip), colours, i * MapImage.STOPS + 1)
		end
		if j % 2 == 0 then
			task.wait()
		end
		if not board.Parent then
			return
		end
	end
end

-- the trails between the fields and the wall of Aster, on top of the ground. `pixels` is the width of the board
local function trails(board: GuiObject, view: View, pixels: number)
	local scale = pixels / (view.span * 2)
	for _, line in MapImage.lines do
		local at, inside = IslandMap.at(view, (line.ax + line.bx) / 2, (line.az + line.bz) / 2)
		if inside then
			local dx, dz = line.bx - line.ax, line.bz - line.az
			local thick = if line.wall then 2.5 else 2
			Theme.make("Frame", {
				Name = "Trail",
				AnchorPoint = Vector2.new(0.5, 0.5),
				BackgroundColor3 = if line.wall then WALL else TRAIL,
				BorderSizePixel = 0,
				Position = at,
				Rotation = math.deg(math.atan2(dz, dx)),
				Size = UDim2.fromOffset(math.sqrt(dx * dx + dz * dz) * scale + thick * 0.8, thick),
				ZIndex = 2,
			}, board)
		end
	end
end

function IslandMap.draw(board: GuiObject, view: View, pixels: number)
	trails(board, view, pixels)
	task.spawn(if canDraw() then picture else rows, board, view)
end

function IslandMap.viewAt(x: number, z: number): number
	local best, closest = 1, math.huge
	for i, view in IslandMap.VIEWS do
		local d = (view.x - x) ^ 2 + (view.z - z) ^ 2
		if d < closest then
			best, closest = i, d
		end
	end
	return best
end

return IslandMap
