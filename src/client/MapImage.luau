--!strict
-- paints a top-down picture of the world from the heights sampled out of the built place
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Map = require(ReplicatedStorage:WaitForChild("Shared").Data.MapLayout)
local WorldMap = require(ReplicatedStorage.Shared.Data.WorldMap)

local SHARP = 1024 -- pixels across when the picture can be a real image
local CELL = 16 -- studs per tile otherwise
type Palette = { [WorldMap.Kind]: { number } }
local SEA = { 72, 148, 196 }
local PALETTES: { [string]: Palette } = {
	["City of Aster"] = {
		grass = { 112, 160, 76 },
		rock = { 150, 142, 126 },
		path = { 196, 186, 162 },
		roof = { 158, 72, 66 },
		tree = { 66, 112, 50 },
	},
	Elderwood = {
		grass = { 134, 104, 72 },
		rock = { 120, 112, 100 },
		path = { 178, 150, 108 },
		roof = { 112, 82, 118 },
		tree = { 50, 104, 52 },
	},
	["The Forge"] = {
		grass = { 104, 90, 82 },
		rock = { 76, 68, 74 },
		path = { 148, 128, 112 },
		roof = { 190, 92, 50 },
		tree = { 84, 104, 58 },
	},
	Moonmere = {
		grass = { 104, 146, 112 },
		rock = { 128, 126, 136 },
		path = { 190, 184, 176 },
		roof = { 78, 88, 136 },
		tree = { 206, 142, 172 },
	},
}

local image: EditableImage? = nil
local content: any = nil

local MapImage = {}

-- the colour of the ground at a point, lit from the top left
local function shadeAt(x: number, z: number): (number, number, number)
	local kind, island = Map.kind(x, z), WorldMap.island(x, z)
	local palette = island and PALETTES[island]
	if kind == "sea" or kind == "water" or not palette then
		return SEA[1], SEA[2], SEA[3]
	end
	local colour = palette[kind]
	local height = Map.height(x, z)
	local slope = height * 2 - Map.height(x - CELL, z) - Map.height(x, z - CELL)
	local shade = math.clamp(slope * 3, -36, 36) + math.noise(x / 40, z / 40, 0.5) * 12
	return math.clamp(colour[1] + shade, 0, 255),
		math.clamp(colour[2] + shade, 0, 255),
		math.clamp(colour[3] + shade, 0, 255)
end

local function paint(pixels: number): buffer
	local out = buffer.create(pixels * pixels * 4)
	local step = Map.SIZE * 2 / pixels
	local at = 0
	for pz = 0, pixels - 1 do
		local z = -Map.SIZE + (pz + 0.5) * step
		for px = 0, pixels - 1 do
			local r, g, b = shadeAt(-Map.SIZE + (px + 0.5) * step, z)
			buffer.writeu8(out, at, r)
			buffer.writeu8(out, at + 1, g)
			buffer.writeu8(out, at + 2, b)
			buffer.writeu8(out, at + 3, 255)
			at += 4
		end
		if pz % 8 == 0 then
			task.wait()
		end
	end
	return out
end

-- needs "Allow Mesh & Image APIs" in the experience's security settings. Without it the calls
-- only warn, so write a pixel and read it back to find out
local usable: boolean? = nil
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

local function sharp(): any
	if not image and canDraw() then
		local result = AssetService:CreateEditableImage({ Size = Vector2.new(SHARP, SHARP) })
		image = result
		content = Content.fromObject(result)
		task.spawn(function()
			result:WritePixelsBuffer(Vector2.zero, Vector2.new(SHARP, SHARP), paint(SHARP))
		end)
	end
	return content
end

local function colourAt(gx: number, gz: number): Color3
	return Color3.fromRGB(shadeAt((gx + 0.5) * CELL - Map.SIZE, (gz + 0.5) * CELL - Map.SIZE))
end

local function tile(parent: Instance): Frame
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.Parent = parent
	return f
end

-- fills `clip` with the ground around the player; call the result every frame
function MapImage.minimap(clip: GuiObject, scale: number, span: number): (x: number, z: number) -> ()
	local whole = sharp()
	if whole then
		local label = Instance.new("ImageLabel")
		label.BackgroundTransparency = 1
		label.Size = UDim2.fromOffset(Map.SIZE * 2 * scale, Map.SIZE * 2 * scale)
		label.ImageContent = whole
		label.Parent = clip
		return function(x, z)
			label.Position = UDim2.new(0.5, -(x + Map.SIZE) * scale, 0.5, -(z + Map.SIZE) * scale)
		end
	end
	-- a window of tiles that is recoloured as the player crosses into a new cell
	local holder = Instance.new("Frame")
	holder.BackgroundTransparency = 1
	holder.Parent = clip
	local half = math.ceil(span / (CELL * scale) / 2) + 1
	local pool: { Frame } = {}
	local size = CELL * scale
	for dz = -half, half do
		for dx = -half, half do
			local f = tile(holder)
			f.Position, f.Size =
				UDim2.fromOffset(dx * size, dz * size), UDim2.fromOffset(math.ceil(size) + 1, math.ceil(size) + 1)
			table.insert(pool, f)
		end
	end
	local lastX, lastZ = math.huge, math.huge
	return function(x, z)
		local gx, gz = math.floor((x + Map.SIZE) / CELL), math.floor((z + Map.SIZE) / CELL)
		holder.Position = UDim2.new(0.5, (gx * CELL - Map.SIZE - x) * scale, 0.5, (gz * CELL - Map.SIZE - z) * scale)
		if gx ~= lastX or gz ~= lastZ then
			lastX, lastZ = gx, gz
			local i = 0
			for dz = -half, half do
				for dx = -half, half do
					i += 1
					pool[i].BackgroundColor3 = colourAt(gx + dx, gz + dz)
				end
			end
		end
	end
end

-- the whole world out to `span` studs from the centre, filling `board`
function MapImage.full(board: GuiObject, span: number)
	local whole = sharp()
	if whole then
		local label = Instance.new("ImageLabel")
		label.BackgroundTransparency = 1
		label.AnchorPoint, label.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
		label.Size = UDim2.fromScale(Map.SIZE / span, Map.SIZE / span)
		label.ImageContent = whole
		label.Parent = board
		return
	end
	task.spawn(function()
		local across = 120
		local function sample(i: number, j: number): Color3
			local x, z = -span + (i + 0.5) * span * 2 / across, -span + (j + 0.5) * span * 2 / across
			return colourAt(math.floor((x + Map.SIZE) / CELL), math.floor((z + Map.SIZE) / CELL))
		end
		-- neighbouring cells of nearly the same colour share one frame
		for j = 0, across - 1 do
			local i = 0
			while i < across do
				local colour, run = sample(i, j), 1
				while i + run < across do
					local other = sample(i + run, j)
					if
						math.abs(other.R - colour.R) + math.abs(other.G - colour.G) + math.abs(other.B - colour.B)
						> 0.09
					then
						break
					end
					run += 1
				end
				local f = tile(board)
				f.BackgroundColor3 = colour
				f.Position, f.Size = UDim2.fromScale(i / across, j / across), UDim2.new(run / across, 1, 1 / across, 1)
				i += run
			end
			if j % 6 == 0 then
				task.wait()
			end
		end
	end)
end

return MapImage
