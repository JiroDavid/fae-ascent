--!strict
-- point lights are built with shadows off (thousands of them), so an unshadowed lamp lights the far side of any wall.
-- Shadows go on only for the nearest few outdoor lights. Room lamps (tagged Inside by LightPass) are worse: they would
-- light the street through closed walls, so a room lamp is only switched on when it is among the nearest few and then
-- always casts shadows; from further off the room reads through its glowing windows alone.
local RunService = game:GetService("RunService")

-- every shadowed light near a moving character redraws its shadow cube each frame, so walking through a dense street
-- cost about 5 fps with 12 + 8; 6 + 4 keeps the lamps right beside the player shadowed and the rest unshadowed.
-- Those counts (6 outdoor within 70 studs, 4 rooms) are the High preset in Rules.Graphics; Medium and Low lower them
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))
local RoomLamps = require(script.Parent:WaitForChild("RoomLamps"))
local ROOM_REACH = 60
-- a light already in the set keeps its place until it drops this many ranks, so the set does not churn while walking
local SLACK = 3
local CAP_BELOW = 30
local CAP_SCALE = 0.75

local lights: { [PointLight]: boolean } = {}
local rooms: { [PointLight]: boolean } = {}
local shadowed: { [PointLight]: boolean } = {}
local lit: { [PointLight]: boolean } = {}
-- dim chandelier and hearth fills (Inside + Fill): unshadowed, so they only burn while the camera is inside their own
-- building, which keeps them out of the street and off the room-lamp budget
local fills: { [PointLight]: boolean } = {}
-- each room lamp's building box, found on first use
local homes: { [PointLight]: { any } | false } = {}
-- room lamps in the homeland towns (Forge, Elderwood, Moonmere) burn only while the camera is inside their own room,
-- like the fills, so every homeland interior behaves the same; the street reads the room through its windows
local HOMELANDS = { ForgeVibe = true, ElderVibe = true, MoonVibe = true }
local inHomeland: { [PointLight]: boolean } = {}

local function where(light: PointLight): Vector3?
	local holder = light.Parent
	if holder and holder:IsA("BasePart") then
		return holder.Position
	elseif holder and holder:IsA("Attachment") then
		return holder.WorldPosition
	end
	return nil
end

local function sort(light: PointLight)
	if lights[light] or rooms[light] or fills[light] then
		return
	end
	if light:GetAttribute("Fill") then
		fills[light] = true
		light.Enabled = false
		light.Shadows = false
		return
	end
	if light:GetAttribute("Inside") then
		rooms[light] = true
		local node = light.Parent
		while node and node.Parent ~= workspace do
			node = node.Parent
		end
		inHomeland[light] = node ~= nil and HOMELANDS[node.Name] == true
		light.Enabled = false
		light.Shadows = false
		-- only the nearest few rooms are ever lit and they cast shadows, so they can be bright enough to fill the room
		if not light:GetAttribute("Boosted") then
			light:SetAttribute("Boosted", true)
			light.Brightness *= 1.7
			light.Range = math.max(light.Range, 17)
		end
		return
	end
	lights[light] = true
	if light.Range <= CAP_BELOW and not light:GetAttribute("Capped") then
		light:SetAttribute("Capped", true)
		light.Range *= CAP_SCALE
	end
end

-- lamps that RoomLamps hung up itself are its own business
local function track(light: PointLight)
	if light:GetAttribute("Plain") then
		return
	end
	if not light:GetAttribute("RoomLamp") then
		sort(light)
		RoomLamps.meet(light, where(light))
	end
end

RoomLamps.start()

workspace.DescendantAdded:Connect(function(d)
	if d:IsA("PointLight") then
		track(d)
	end
end)
workspace.DescendantRemoving:Connect(function(d)
	if d:IsA("PointLight") then
		lights[d] = nil
		rooms[d] = nil
		inHomeland[d] = nil
		fills[d] = nil
		homes[d] = nil
		shadowed[d] = nil
		lit[d] = nil
		RoomLamps.forget(d)
	end
end)

task.spawn(function()
	local seen = 0
	for _, d in workspace:GetDescendants() do
		if d:IsA("PointLight") then
			track(d)
		end
		seen += 1
		if seen % 4000 == 0 then
			task.wait()
		end
	end
end)

-- the room's own building: shadowed lamps in some kit houses are shut in by the merged wall meshes and leave the room
-- black, so while the camera stands inside that building its lamps drop shadows (the leak only shows from outside)
local function home(light: PointLight): { any } | false
	local known = homes[light]
	if known ~= nil then
		return known
	end
	local m = light:FindFirstAncestorWhichIsA("Model")
	while m and m:GetAttribute("Door") == nil do
		m = m:FindFirstAncestorWhichIsA("Model")
	end
	local box: { any } | false = false
	if m then
		-- a furnished room knows its own box (HomelandInteriors), so lights wait until the camera is past the door
		local interior = m:FindFirstChild("Interior")
		local rcf = interior and interior:GetAttribute("RoomCF")
		local rsize = interior and interior:GetAttribute("RoomSize")
		if typeof(rcf) == "CFrame" and typeof(rsize) == "Vector3" then
			box = { rcf * CFrame.new(0, rsize.Y / 2, 0), rsize + Vector3.new(1, 1, 1) }
		else
			local cf, size = m:GetBoundingBox()
			box = { cf, size }
		end
	end
	homes[light] = box
	return box
end

local function within(box: { any } | false, p: Vector3): boolean
	if not box then
		return false
	end
	local q = (box[1] :: CFrame):PointToObjectSpace(p)
	local half = (box[2] :: Vector3) / 2
	return math.abs(q.X) < half.X and math.abs(q.Y) < half.Y and math.abs(q.Z) < half.Z
end

-- scratch list for nearest(): its { distance, light } pairs are reused from call to call. Positions are still read
-- live, because a lamp can move (a light on a prop moved by script or on a character)
local close: { { any } } = {}
local pairPool: { { any } } = {}
local function byDistance(a: { any }, b: { any }): boolean
	return a[1] < b[1]
end

local function nearest(
	set: { [PointLight]: boolean },
	here: Vector3,
	reach: number,
	count: number,
	held: { [PointLight]: boolean }
): { [PointLight]: boolean }
	local found = 0
	for light in set do
		local p = where(light)
		if p then
			local d = (p - here).Magnitude
			if d < reach then
				found += 1
				local pair = pairPool[found]
				if not pair then
					pair = {}
					pairPool[found] = pair
				end
				pair[1], pair[2] = d, light
				close[found] = pair
			end
		end
	end
	for i = #close, found + 1, -1 do
		close[i] = nil
	end
	table.sort(close, byDistance)
	local keep: { [PointLight]: boolean } = {}
	local n = 0
	for i = 1, math.min(#close, count - SLACK) do
		keep[close[i][2]] = true
		n += 1
	end
	for i = 1, math.min(#close, count + SLACK) do
		local light = close[i][2]
		if held[light] and not keep[light] and n < count then
			keep[light] = true
			n += 1
		end
	end
	for i = 1, math.min(#close, count) do
		if n >= count then
			break
		end
		local light = close[i][2]
		if not keep[light] then
			keep[light] = true
			n += 1
		end
	end
	-- no lights held between calls
	for i = 1, found do
		close[i][2] = nil
	end
	return keep
end

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	clock += dt
	if clock < 0.4 then
		return
	end
	clock = 0
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local here = camera.CFrame.Position
	local preset = GraphicsMode.preset
	local keep = nearest(lights, here, preset.lampReach, preset.lampShadows, shadowed)
	for light in keep do
		if not light.Shadows then
			light.Shadows = true
		end
	end
	for light in shadowed do
		if not keep[light] then
			light.Shadows = false
		end
	end
	shadowed = keep
	local on = nearest(rooms, here, ROOM_REACH, preset.rooms, lit)
	for light in on do
		local inside = within(home(light), here)
		if (inHomeland[light] or not preset.roomsFromOutside) and not inside then
			on[light] = nil
			continue
		end
		light.Shadows = not inside
		light.Enabled = true
	end
	for light in lit do
		if not on[light] then
			light.Enabled = false
			light.Shadows = false
		end
	end
	lit = on
	for light in fills do
		local p = where(light)
		local want = p ~= nil and (p - here).Magnitude < ROOM_REACH and within(home(light), here)
		if light.Enabled ~= want then
			light.Enabled = want
		end
	end
end)
