--!strict
-- one island of the world drawn like a survey sheet: paper sea, inked shore, light from the top left
-- every island gets its own sheet, so none is cut off and none is a speck in the corner of a big square
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Map = require(Shared.Data.MapLayout)
local MapSheets = require(Shared.Data.MapSheets)
local Chart = require(Shared.Rules.Chart)
local MapImage = require(script.Parent:WaitForChild("MapImage"))
local Theme = require(script.Parent:WaitForChild("Theme"))

export type View = MapSheets.View

local IslandMap = {}
IslandMap.VIEWS = MapSheets.views

-- where a point of the world lies on the sheet, and whether it does
function IslandMap.at(view: View, x: number, z: number): (UDim2, boolean)
	local u, v = ((x - view.x) / view.span + 1) / 2, ((z - view.z) / view.span + 1) / 2
	return UDim2.fromScale(u, v), u > 0 and u < 1 and v > 0 and v < 1
end

local TRAIL, WALL = Color3.fromRGB(150, 98, 58), Color3.fromRGB(104, 82, 62)
local SEA, WAVE, INK = MapSheets.PAPER, MapSheets.WAVE, MapSheets.INK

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
	local tones = MapSheets.paper[view.id]
	local tone = tones[Chart.kind(x, z)] or tones.tree
	local height = Map.height(x, z)
	local slope = height * 2 - Map.height(x - 16, z) - Map.height(x, z - 16)
	local shade = math.clamp(slope * 2.4, -34, 22)
	return math.clamp(tone[1] + shade, 0, 255), math.clamp(tone[2] + shade, 0, 255), math.clamp(tone[3] + shade, 0, 255)
end

-- the sheet out of plain frames, every row a few gradients long. Only while its picture is not uploaded or does not come:
-- the engine shows about a thousand different gradients and leaves the rest white, so this one stays under 700
local function rows(board: GuiObject, view: View)
	local STRIPS, DOWN = 6, 110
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
	MapImage.picture(board, MapSheets.pictures[view.id].sheet, function()
		task.spawn(rows, board, view)
	end)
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
