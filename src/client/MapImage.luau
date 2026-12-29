--!strict
-- the ground around the player on the minimap: soft rows of colour for the land, and on them the roads, the crowns and
-- the roofs of the built place at their true size. All of it is plain frames, so it needs no uploaded picture and no
-- permission for editable images. The data is Rules/Chart, and IslandMap paints the big map with the same colours
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Map = require(Shared.Data.MapLayout)
local MapSheets = require(Shared.Data.MapSheets)
local Chart = require(Shared.Rules.Chart)

local MapImage = {}

type Tone = MapSheets.Tone
type Tones = MapSheets.Tones
local SEA = MapSheets.SEA
local ISLANDS = MapSheets.ground
local CROWNS: Tones = {
	conifer = { 40, 86, 62 },
	blossom = { 222, 152, 184 },
	ember = { 186, 96, 46 },
	dead = { 96, 84, 76 },
}
local WALL = Color3.fromRGB(224, 204, 160)
local WALL_EDGE = Color3.fromRGB(116, 92, 66)
local ROOF_EDGE = Color3.fromRGB(44, 32, 34)

local function rgb(tone: Tone): Color3
	return Color3.fromRGB(tone[1], tone[2], tone[3])
end

-- lit from the top left, so a slope shows without a line
local function groundAt(x: number, z: number): Color3
	local kind, island = Chart.ground(x, z), Chart.island(x, z)
	local tones = island and ISLANDS[island]
	if kind == "sea" or not tones then
		return rgb(SEA)
	end
	local tone = tones[kind]
	if kind == "water" or kind == "lava" then
		return rgb(tone)
	end
	local slope = Map.height(x, z) * 2 - Map.height(x - 16, z) - Map.height(x, z - 16)
	local shade = math.clamp(slope * 1.6, -26, 20)
	return Color3.fromRGB(
		math.clamp(tone[1] + shade, 0, 255),
		math.clamp(tone[2] + shade, 0, 255),
		math.clamp(tone[3] + shade, 0, 255)
	)
end

-- how long an uploaded picture may take before the land is drawn without it
local PATIENCE = 8

-- fills `parent` with an uploaded picture. `instead` runs when there is none, or when it does not come
function MapImage.picture(parent: Instance, id: number, instead: () -> ()): ImageLabel?
	if id == 0 then
		instead()
		return nil
	end
	local label = Instance.new("ImageLabel")
	label.Name = "Picture"
	label.BackgroundTransparency = 1
	label.Image = `rbxassetid://{id}`
	label.Size = UDim2.fromScale(1, 1)
	label.Parent = parent
	task.delay(PATIENCE, function()
		if label.Parent and not label.IsLoaded then
			instead()
		end
	end)
	return label
end

-- a gradient holds 20 colours at most
MapImage.STOPS = 19
local STOPS = MapImage.STOPS

-- colours a frame from the left to the right with STOPS + 1 colours, `from` is the first one in the list
function MapImage.wash(gradient: UIGradient, colours: { Color3 }, from: number)
	local keys = table.create(STOPS + 1) :: { ColorSequenceKeypoint }
	for i = 0, STOPS do
		keys[i + 1] = ColorSequenceKeypoint.new(i / STOPS, colours[from + i])
	end
	gradient.Color = ColorSequence.new(keys)
end

local STEP = Chart.CELL
-- the picture stays where it is until the player has crossed this much of it
local HOP = 16
local ACROSS = 2 -- gradients side by side

export type Line = { ax: number, az: number, bx: number, bz: number, wall: boolean }
-- the streets of the towns are on the ground already, the trails between the fields are not
local lines: { Line } = {}
for _, road in Map.roads do
	for i = 2, #road do
		local a, b = road[i - 1], road[i]
		if not (Map.inCity(a[1], a[2]) and Map.inCity(b[1], b[2])) then
			table.insert(lines, { ax = a[1], az = a[2], bx = b[1], bz = b[2], wall = false })
		end
	end
end
for i, a in Map.wall do
	local b = Map.wall[i % #Map.wall + 1]
	table.insert(lines, { ax = a[1], az = a[2], bx = b[1], bz = b[2], wall = true })
end
MapImage.lines = lines

local function frame(parent: Instance, layer: number): Frame
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.BorderSizePixel = 0
	f.ZIndex = layer
	f.Parent = parent
	return f
end

-- frames that are handed out again on every hop
local function pool(make: () -> Frame): (() -> Frame, () -> ())
	local all: { Frame } = {}
	local used, shown = 0, 0
	local function take(): Frame
		used += 1
		local f = all[used]
		if not f then
			f = make()
			all[used] = f
		end
		if used > shown then
			f.Visible = true
		end
		return f
	end
	local function done()
		for i = used + 1, shown do
			all[i].Visible = false
		end
		used, shown = 0, used
	end
	return take, done
end

-- fills `clip` with the ground around the player; call the result every frame
function MapImage.minimap(clip: GuiObject, scale: number, span: number): (x: number, z: number) -> ()
	local holder = Instance.new("Frame")
	holder.BackgroundTransparency = 1
	holder.Size = UDim2.fromOffset(0, 0)
	holder.Parent = clip

	local wide = STOPS * STEP -- studs under one gradient
	local half = wide * ACROSS / 2
	local count = wide * ACROSS / STEP
	local washes: { UIGradient } = {}
	local function buildWashes()
		for j = 0, count - 1 do
			for i = 0, ACROSS - 1 do
				local f = frame(holder, 1)
				f.AnchorPoint = Vector2.zero
				f.Position = UDim2.fromOffset((i * wide - half) * scale, (j * STEP - half) * scale)
				-- a little over the next one, or the seams shine through
				f.Size = UDim2.fromOffset(wide * scale + 0.5, STEP * scale + 1)
				f.BackgroundColor3 = Color3.new(1, 1, 1)
				local gradient = Instance.new("UIGradient")
				gradient.Parent = f
				table.insert(washes, gradient)
			end
		end
	end
	-- the ground of every island whose picture is uploaded lies there at its full size and only moves
	local pictures: { [string]: Frame } = {}
	local missing: { [string]: boolean } = {}
	local lastX, lastZ = math.huge, math.huge
	clip.BackgroundColor3 = rgb(SEA)
	for _, view in MapSheets.views do
		local box = Chart.box(view.name)
		local id = MapSheets.pictures[view.id].ground
		missing[view.name] = id == 0
		if box and id ~= 0 then
			local under = frame(holder, 1)
			under.AnchorPoint = Vector2.zero
			under.BackgroundTransparency = 1
			under.Size = UDim2.fromOffset(box.w * scale, box.d * scale)
			under.Visible = false
			pictures[view.name] = under
		end
	end
	local asked: { [string]: boolean } = {}
	local function ask(name: string, under: Frame)
		asked[name] = true
		for _, view in MapSheets.views do
			if view.name == name then
				MapImage.picture(under, MapSheets.pictures[view.id].ground, function()
					missing[name] = true
					lastX = math.huge
				end)
			end
		end
	end
	-- what was worked out once is kept while the player walks about
	local known: { [number]: Color3 } = {}
	local held = 0
	local function groundOf(x: number, z: number): Color3
		local key = math.floor(x / STEP) * 10000 + math.floor(z / STEP)
		local colour = known[key]
		if not colour then
			if held > 12000 then
				table.clear(known)
				held = 0
			end
			colour = groundAt(x, z)
			known[key] = colour
			held += 1
		end
		return colour
	end

	local function corner(f: Frame)
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(1, 0)
		round.Parent = f
	end
	local function edge(f: Frame, colour: Color3, thickness: number)
		local stroke = Instance.new("UIStroke")
		stroke.Color, stroke.Thickness = colour, thickness
		stroke.Parent = f
	end
	local takeRoad, roadsDone = pool(function()
		return frame(holder, 2)
	end)
	local takeCrown, crownsDone = pool(function()
		local f = frame(holder, 3)
		corner(f)
		return f
	end)
	local takeWall, wallsDone = pool(function()
		local f = frame(holder, 4)
		f.BackgroundColor3 = WALL
		edge(f, WALL_EDGE, 1)
		return f
	end)
	local takeRoof, roofsDone = pool(function()
		local f = frame(holder, 5)
		edge(f, ROOF_EDGE, 1)
		return f
	end)

	local reach = span / scale / 2 + HOP
	local function wash(cx: number, cz: number)
		if #washes == 0 then
			buildWashes()
		end
		local colours: { Color3 } = table.create(count + 1) :: any
		for j = 0, count - 1 do
			local z = cz - half + (j + 0.5) * STEP
			for i = 0, count do
				colours[i + 1] = groundOf(cx - half + i * STEP, z)
			end
			for i = 0, ACROSS - 1 do
				MapImage.wash(washes[j * ACROSS + i + 1], colours, i * STOPS + 1)
			end
		end
	end

	local function lay(cx: number, cz: number)
		local island = Chart.island(cx, cz)
		for name, under in pictures do
			local box = Chart.box(name) :: any
			local near = math.abs(cx - box.x - box.w / 2) < box.w / 2 + reach
				and math.abs(cz - box.z - box.d / 2) < box.d / 2 + reach
			under.Visible = near
			if near then
				if not asked[name] then
					ask(name, under)
				end
				under.Position = UDim2.fromOffset((box.x - cx) * scale, (box.z - cz) * scale)
			end
		end
		if island and missing[island] then
			wash(cx, cz)
		end
		for _, gradient in washes do
			(gradient.Parent :: Frame).Visible = island ~= nil and missing[island] == true
		end

		local tones = ISLANDS[island or "City of Aster"]
		for _, line in lines do
			local x, z = (line.ax + line.bx) / 2 - cx, (line.az + line.bz) / 2 - cz
			local dx, dz = line.bx - line.ax, line.bz - line.az
			if math.abs(x) < reach + math.abs(dx) / 2 and math.abs(z) < reach + math.abs(dz) / 2 then
				local f = if line.wall then takeWall() else takeRoad()
				local thick = if line.wall then 8 else 7
				if not line.wall then
					f.BackgroundColor3 = rgb(tones.path)
				end
				f.Position = UDim2.fromOffset(x * scale, z * scale)
				f.Rotation = math.deg(math.atan2(dz, dx))
				-- longer by its own width, so a bend has no gap
				f.Size = UDim2.fromOffset((math.sqrt(dx * dx + dz * dz) + thick * 0.8) * scale, thick * scale)
			end
		end
		roadsDone()
		wallsDone()

		local trees, houses = Chart.near(cx, cz, reach)
		for _, tree in trees do
			local f = takeCrown()
			local giant = tree.crown == "giant"
			f.BackgroundColor3 = rgb(CROWNS[tree.crown] or tones.leaf)
			-- people live and fight under the giants
			f.BackgroundTransparency = if giant then 0.68 else 0.12
			f.Position = UDim2.fromOffset((tree.x - cx) * scale, (tree.z - cz) * scale)
			f.Size = UDim2.fromOffset(tree.r * 2 * scale, tree.r * 2 * scale)
		end
		crownsDone()
		for _, house in houses do
			local f = takeRoof()
			f.BackgroundColor3 = rgb(if house.great then tones.great else tones.roof)
			f.Position = UDim2.fromOffset((house.x - cx) * scale, (house.z - cz) * scale)
			f.Rotation = house.turn
			f.Size = UDim2.fromOffset(house.w * scale, house.d * scale)
		end
		roofsDone()
	end

	return function(x, z)
		local cx, cz = math.round(x / HOP) * HOP, math.round(z / HOP) * HOP
		if cx ~= lastX or cz ~= lastZ then
			lastX, lastZ = cx, cz
			lay(cx, cz)
		end
		holder.Position = UDim2.new(0.5, (cx - x) * scale, 0.5, (cz - z) * scale)
	end
end

return MapImage
