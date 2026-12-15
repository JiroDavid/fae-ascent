--!strict
-- paints a top-down picture of the floor from the same data that built it
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Map = require(ReplicatedStorage:WaitForChild("Shared").Data.MapLayout)

local SHARP = 768 -- pixels across when the picture can be a real image
local CELL = 16 -- studs per tile otherwise
local COLOURS: { [string]: { number } } = {
	Grass = { 112, 160, 76 },
	LeafyGrass = { 82, 128, 60 },
	Ground = { 174, 142, 100 },
	Cobblestone = { 184, 176, 158 },
	Pavement = { 168, 166, 152 },
	Rock = { 132, 126, 120 },
	Slate = { 126, 122, 124 },
	Basalt = { 82, 76, 92 },
	Mud = { 128, 94, 62 },
	Sand = { 214, 196, 146 },
	Snow = { 236, 240, 246 },
	Water = { 72, 148, 196 },
}

local image: EditableImage? = nil
local content: any = nil
local grid: buffer? = nil

local MapImage = {}

local function paint(PIXELS: number): buffer
	local pixels = buffer.create(PIXELS * PIXELS * 4)
	local step = Map.SIZE * 2 / PIXELS

	local function set(px: number, pz: number, r: number, g: number, b: number)
		if px >= 0 and px < PIXELS and pz >= 0 and pz < PIXELS then
			local at = (pz * PIXELS + px) * 4
			buffer.writeu8(pixels, at, math.clamp(r, 0, 255))
			buffer.writeu8(pixels, at + 1, math.clamp(g, 0, 255))
			buffer.writeu8(pixels, at + 2, math.clamp(b, 0, 255))
			buffer.writeu8(pixels, at + 3, 255)
		end
	end
	local function toPixel(world: number): number
		return math.floor((world + Map.SIZE) / step)
	end
	local function disc(x: number, z: number, radius: number, r: number, g: number, b: number)
		local cx, cz, reach = toPixel(x), toPixel(z), math.ceil(radius / step)
		for dx = -reach, reach do
			for dz = -reach, reach do
				if dx * dx + dz * dz <= (radius / step) ^ 2 then
					-- lit from the top left
					local shade = -(dx + dz) * 9
					set(cx + dx, cz + dz, r + shade, g + shade, b + shade)
				end
			end
		end
	end
	local function box(x: number, z: number, w: number, d: number, r: number, g: number, b: number)
		for px = toPixel(x - w / 2), toPixel(x + w / 2) do
			for pz = toPixel(z - d / 2), toPixel(z + d / 2) do
				local edge = px == toPixel(x - w / 2)
					or pz == toPixel(z - d / 2)
					or px == toPixel(x + w / 2)
					or pz == toPixel(z + d / 2)
				local k = if edge then 0.55 else 1
				set(px, pz, r * k, g * k, b * k)
			end
		end
	end

	local above = table.create(PIXELS, 0)
	for pz = 0, PIXELS - 1 do
		local z = -Map.SIZE + (pz + 0.5) * step
		local left = 0
		for px = 0, PIXELS - 1 do
			local x = -Map.SIZE + (px + 0.5) * step
			local height = Map.height(x, z)
			local material = Map.material(x, z)
			local colour = COLOURS[material] or COLOURS.Grass
			local slope = if px > 0
					and pz > 0
					and material ~= "Water"
				then (height - left) + (height - above[px + 1])
				else 0
			local grain = math.noise(x / 6, z / 6, 0.5) * 14
			local shade = math.clamp(slope * 14, -45, 45) + grain
			set(px, pz, colour[1] + shade, colour[2] + shade, colour[3] + shade)
			left, above[px + 1] = height, height
		end
		if pz % 8 == 0 then
			task.wait()
		end
	end

	for _, prop in Map.scatter() do
		if prop.kind == "tree" then
			disc(prop.x, prop.z, 6 * prop.scale, 66, 112, 50)
		elseif prop.kind == "pine" then
			disc(prop.x, prop.z, 5.5 * prop.scale, 42, 86, 56)
		elseif prop.kind == "blossom" then
			disc(prop.x, prop.z, 6 * prop.scale, 232, 158, 190)
		elseif prop.kind == "bush" then
			disc(prop.x, prop.z, 3, 74, 118, 54)
		elseif prop.kind == "rock" then
			disc(prop.x, prop.z, 3.5 * prop.scale, 150, 146, 140)
		else
			disc(prop.x, prop.z, 2.5, 240, 208, 110)
		end
	end
	local roofs = { { 158, 72, 66 }, { 72, 100, 148 }, { 86, 124, 98 }, { 172, 110, 62 }, { 100, 82, 118 } }
	for _, b in Map.buildings() do
		local roof = roofs[b.style % #roofs + 1]
		box(b.x, b.z, b.hx * 2, b.hz * 2, roof[1], roof[2], roof[3])
	end
	for i, h in Map.halls do
		local roof = roofs[i % #roofs + 1]
		box(h.x, h.z, h.hx * 2, h.hz * 2, roof[1] + 30, roof[2] + 30, roof[3] + 30)
	end
	for i, a in Map.town do
		local b = Map.town[i % #Map.town + 1]
		local steps = math.ceil(math.sqrt((b[1] - a[1]) ^ 2 + (b[2] - a[2]) ^ 2) / 10)
		for k = 0, steps do
			disc(a[1] + (b[1] - a[1]) * k / steps, a[2] + (b[2] - a[2]) * k / steps, 9, 196, 190, 178)
		end
	end
	for _, tree in Map.village().giants do
		disc(tree.x, tree.z, 62 * tree.scale, 44, 98, 52)
		disc(tree.x - 8, tree.z - 8, 36 * tree.scale, 66, 128, 62)
	end
	for _, mark in Map.landmarks do
		disc(mark.x, mark.z, mark.r * 0.6, 214, 208, 196)
	end
	disc(Map.PLAZA.x, Map.PLAZA.z, 20, 96, 180, 214)
	local church, k, gate = Map.areas.cathedral, Map.areas.cloister, Map.areas.arena
	for i = -3, 3 do
		box(church.x - 34, church.z + i * 22, 7, 14, 190, 186, 174)
		box(church.x + 34, church.z + i * 22, 7, 14, 190, 186, 174)
		for _, side in { -1, 1 } do
			disc(k.x + i * 20, k.z + side * 60, 4, 204, 200, 188)
		end
	end
	for i = 0, 15 do
		local a = i / 16 * math.pi * 2
		disc(gate.x + math.cos(a) * 80, gate.z + math.sin(a) * 80, 4, 204, 200, 188)
	end
	disc(Map.tower[1], Map.tower[2], 95, 208, 206, 214)
	box(-2170, 1330, 120, 10, 134, 96, 62) -- dock

	return pixels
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

local CELLS = Map.SIZE * 2 // CELL
local painting = false
local function tiles(): buffer
	if not grid and not painting then
		painting = true
		grid = paint(CELLS)
	end
	while not grid do
		task.wait(0.1)
	end
	return grid :: buffer
end

local function colourAt(cells: buffer, gx: number, gz: number): Color3
	local at = (math.clamp(gz, 0, CELLS - 1) * CELLS + math.clamp(gx, 0, CELLS - 1)) * 4
	return Color3.fromRGB(buffer.readu8(cells, at), buffer.readu8(cells, at + 1), buffer.readu8(cells, at + 2))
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
	local cells: buffer? = nil
	task.spawn(function()
		cells = tiles()
	end)
	local lastX, lastZ = math.huge, math.huge
	return function(x, z)
		local gx, gz = math.floor((x + Map.SIZE) / CELL), math.floor((z + Map.SIZE) / CELL)
		holder.Position = UDim2.new(0.5, (gx * CELL - Map.SIZE - x) * scale, 0.5, (gz * CELL - Map.SIZE - z) * scale)
		if cells and (gx ~= lastX or gz ~= lastZ) then
			lastX, lastZ = gx, gz
			local i = 0
			for dz = -half, half do
				for dx = -half, half do
					i += 1
					pool[i].BackgroundColor3 = colourAt(cells, gx + dx, gz + dz)
				end
			end
		end
	end
end

-- the whole floor out to `span` studs from the centre, filling `board`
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
		local cells = tiles()
		local across = 120
		local function sample(i: number, j: number): Color3
			local x, z = -span + (i + 0.5) * span * 2 / across, -span + (j + 0.5) * span * 2 / across
			return colourAt(cells, math.floor((x + Map.SIZE) / CELL), math.floor((z + Map.SIZE) / CELL))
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
