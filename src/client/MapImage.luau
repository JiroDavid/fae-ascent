--!strict
-- the ground around the player on the minimap: soft rows of colour for the land, and on them the roads, the crowns and
-- the roofs of the built place at their true size. All of it is plain frames, so it needs no uploaded picture and no
-- permission for editable images. The data is Rules/Chart, and IslandMap paints the big map with the same colours
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Map = require(Shared.Data.MapLayout)
local Chart = require(Shared.Rules.Chart)

local MapImage = {}

type Tone = { number }
type Tones = { [string]: Tone }
local SEA: Tone = { 72, 148, 196 }
local ISLANDS: { [string]: Tones } = {
	["City of Aster"] = {
		grass = { 112, 160, 76 },
		moss = { 96, 148, 72 },
		sand = { 206, 188, 146 },
		rock = { 150, 142, 126 },
		path = { 204, 192, 164 },
		water = { 84, 160, 204 },
		lava = { 232, 112, 44 },
		roof = { 172, 72, 60 },
		great = { 172, 72, 60 },
		leaf = { 58, 104, 48 },
	},
	Elderwood = {
		-- the bare earth between the mosses
		grass = { 142, 134, 82 },
		moss = { 110, 144, 78 },
		sand = { 208, 192, 150 },
		rock = { 128, 126, 110 },
		path = { 214, 194, 152 },
		water = { 84, 160, 204 },
		lava = { 232, 112, 44 },
		roof = { 124, 80, 128 },
		great = { 92, 58, 112 },
		leaf = { 48, 98, 50 },
	},
	["The Forge"] = {
		grass = { 122, 106, 98 },
		moss = { 116, 122, 84 },
		sand = { 178, 156, 130 },
		rock = { 92, 82, 88 },
		path = { 190, 170, 148 },
		water = { 84, 160, 204 },
		lava = { 240, 124, 44 },
		roof = { 196, 92, 48 },
		great = { 146, 56, 40 },
		leaf = { 74, 96, 56 },
	},
	Moonmere = {
		grass = { 118, 158, 114 },
		moss = { 100, 146, 110 },
		sand = { 212, 202, 176 },
		rock = { 134, 132, 144 },
		path = { 208, 202, 192 },
		water = { 84, 160, 204 },
		lava = { 232, 112, 44 },
		roof = { 76, 88, 142 },
		great = { 54, 60, 112 },
		leaf = { 60, 112, 72 },
	},
}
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
	local function lay(cx: number, cz: number)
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

		local island = Chart.island(cx, cz)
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

	local lastX, lastZ = math.huge, math.huge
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
