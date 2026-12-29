--!strict
-- hangs up the lamps of Data/RoomLamps while the camera or the player is in their room and takes them down after, so no
-- street ever gets their light. Two rooms at most burn at once. The first lamp of a room in Aster casts shadows, unless
-- the Graphics setting has none; the merged walls of the homeland houses can shut a shadowed lamp in (LightShadows).
-- LightShadows tells this script about every lamp of the place and leaves these alone
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Data = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Data"):WaitForChild("RoomLamps"))
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local RoomLamps = {}

local EVERY, ROOMS = 0.25, 2
-- share of the way to full light a second
local FADE = 3

type Burning = { light: PointLight, at: Attachment, bright: number }
type State = { room: Data.Room, share: number, lamps: { Burning } }

local lit: { [Data.Room]: State } = {}
local hung: { [Data.Room]: Folder } = {}
-- lamps of the place that a room widens, by where they are
local wanted: { [string]: Data.Room } = {}
local met: { [Data.Room]: { [PointLight]: boolean } } = {}
local plain: { [PointLight]: { number } } = {}

local function key(x: number, y: number, z: number): string
	return `{math.round(x)},{math.round(y)},{math.round(z)}`
end

local function widen(light: PointLight)
	if not plain[light] then
		plain[light] = { light.Range, light.Brightness }
		light.Range = math.min(light.Range * Data.WIDER, Data.FAR)
		light.Brightness = math.max(light.Brightness, Data.LEAST)
	end
end

local function narrow(light: PointLight)
	local was = plain[light]
	if was then
		light.Range, light.Brightness = was[1], was[2]
		plain[light] = nil
	end
end

function RoomLamps.meet(light: PointLight, at: Vector3?)
	local room = at and wanted[key(at.X, at.Y, at.Z)]
	if room then
		met[room] = met[room] or {}
		met[room][light] = true
		if lit[room] then
			widen(light)
		end
	end
end

function RoomLamps.forget(light: PointLight)
	narrow(light)
	for _, lights in met do
		lights[light] = nil
	end
end

local function rgb(c: { number }): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end

local function start(room: Data.Room)
	local state: State = { room = room, share = 0, lamps = {} }
	for i, lamp in room.lamps do
		local at = Instance.new("Attachment")
		at.Name = "RoomLamp"
		at.Position = Vector3.new(lamp.x, lamp.y, lamp.z)
		local light = Instance.new("PointLight")
		light:SetAttribute("RoomLamp", true)
		light.Color, light.Range, light.Brightness = rgb(Data.look[room.island].light), lamp.range, 0
		light.Shadows = i == 1 and room.island == "Aster" and GraphicsMode.preset.lampShadows > 0
		light.Parent = at
		at.Parent = workspace.Terrain
		table.insert(state.lamps, { light = light, at = at, bright = lamp.bright })
	end
	for light in met[room] or {} do
		widen(light)
	end
	lit[room] = state
end

local function stop(state: State)
	for _, lamp in state.lamps do
		lamp.at:Destroy()
	end
	for light in met[state.room] or {} do
		narrow(light)
	end
	lit[state.room] = nil
end

local function piece(parent: Instance, size: Vector3, at: Vector3, colour: Color3, material: Enum.Material)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Size, p.Position, p.Color, p.Material = size, at, colour, material
	p.Parent = parent
end

-- the lantern of the Forge houses in small: a pane between two plates, on a rod
local function hang(room: Data.Room): Folder?
	local folder: Folder? = nil
	local look = Data.look[room.island]
	local metal, glow = rgb(look.metal), rgb(look.light):Lerp(Color3.new(), 0.3)
	for _, lamp in room.lamps do
		if lamp.rod > 0 then
			local into = folder or Instance.new("Folder")
			into.Name, folder = "RoomLantern", into
			local at = Vector3.new(lamp.x, lamp.y + 1.4, lamp.z)
			piece(into, Vector3.new(0.8, 1.1, 0.8), at, glow, Enum.Material.Neon)
			piece(into, Vector3.new(1.2, 0.3, 1.2), at + Vector3.new(0, 0.7, 0), metal, Enum.Material.Metal)
			piece(into, Vector3.new(1, 0.2, 1), at - Vector3.new(0, 0.65, 0), metal, Enum.Material.Metal)
			local rod = math.max(lamp.rod - 0.85, 0.1)
			piece(
				into,
				Vector3.new(0.16, rod, 0.16),
				at + Vector3.new(0, 0.85 + rod / 2, 0),
				metal,
				Enum.Material.Metal
			)
		end
	end
	if folder then
		folder.Parent = workspace
	end
	return folder
end

local lanterns: { Data.Room } = {}

local function look()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	local character = Players.LocalPlayer.Character
	local body = if character then character:GetPivot().Position else eye
	local found: { { any } } = {}
	for _, room in Data.rooms do
		if math.abs(room.x - body.X) < 80 and math.abs(room.z - body.Z) < 80 then
			local here = Data.inside(room, body.X, body.Y, body.Z)
			if here or Data.inside(room, eye.X, eye.Y, eye.Z) then
				-- the room one stands in comes before the one the camera looks through
				table.insert(
					found,
					{ if here then 0 else 1, (Vector3.new(room.x, room.y, room.z) - body).Magnitude, room }
				)
			end
		end
	end
	table.sort(found, function(a: { any }, b: { any })
		return if a[1] ~= b[1] then a[1] < b[1] else a[2] < b[2]
	end)
	local keep: { [Data.Room]: boolean } = {}
	for i = 1, math.min(#found, ROOMS) do
		local room = found[i][3]
		keep[room] = true
		if not lit[room] then
			start(room)
		end
	end
	for room, state in lit do
		if not keep[room] then
			stop(state)
		end
	end
	for _, room in lanterns do
		local far = (Vector3.new(room.x, room.y, room.z) - body).Magnitude
		local there = hung[room]
		if there and far > Data.DROP then
			there:Destroy()
			hung[room] = nil
		elseif not there and far < Data.HANG then
			hung[room] = hang(room)
		end
	end
end

function RoomLamps.start()
	if not Data.on then
		return
	end
	for _, room in Data.rooms do
		for _, l in room.wide do
			-- what the scan rounded can fall on either side of a whole stud
			for _, x in { l[1] - 0.05, l[1] + 0.05 } do
				for _, y in { l[2] - 0.05, l[2] + 0.05 } do
					for _, z in { l[3] - 0.05, l[3] + 0.05 } do
						wanted[key(x, y, z)] = room
					end
				end
			end
		end
		for _, lamp in room.lamps do
			if lamp.rod > 0 then
				table.insert(lanterns, room)
				break
			end
		end
	end
	local clock = 0
	RunService.Heartbeat:Connect(function(dt)
		clock += dt
		if clock >= EVERY then
			clock = 0
			look()
		end
		for _, state in lit do
			if state.share < 1 then
				state.share = math.min(state.share + dt * FADE, 1)
				for _, lamp in state.lamps do
					lamp.light.Brightness = lamp.bright * state.share
				end
			end
		end
	end)
end

return RoomLamps
