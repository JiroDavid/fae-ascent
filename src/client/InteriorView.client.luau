--!strict
-- from inside a furnished homeland room, its own window panes read as glass instead of a flat orange or cream plate:
-- while the camera is in the room (HomelandInteriors stores RoomCF and RoomSize on the Interior folder), the panes in
-- that room's walls get a local transparency, so daylight and the street show through. Only this client sees it, and
-- NightGlow keeps switching the panes' colour and glow by the hour as before.
local RunService = game:GetService("RunService")

local ROOTS = { "ForgeVibe", "ElderVibe", "MoonVibe" }
-- the lit window parts of each shell: Elderwood Sylvan panes, Moonmere machiya paper, Forge dwarf windows
local PANES = { Paper = true, PaneInner = true, Glow = true, Window = true }
local SEE = 0.72
local NEAR = 70

type Room = { model: Model, cf: CFrame, half: Vector3, panes: { BasePart }? }

local rooms: { [Instance]: Room } = {}
local current: Room? = nil

local function add(interior: Instance)
	local model = interior.Parent
	if not model or not model:IsA("Model") then
		return
	end
	local cf, size = interior:GetAttribute("RoomCF"), interior:GetAttribute("RoomSize")
	if typeof(cf) ~= "CFrame" or typeof(size) ~= "Vector3" then
		return
	end
	rooms[interior] = { model = model, cf = cf * CFrame.new(0, size.Y / 2, 0), half = size / 2 }
end

-- panes in the room's own walls: outside the room box by at most a wall's depth, never the room's own lanterns
local function panesOf(room: Room): { BasePart }
	local out = {}
	local interior = room.model:FindFirstChild("Interior")
	for _, d in room.model:GetDescendants() do
		if d:IsA("BasePart") and PANES[d.Name] and not (interior and d:IsDescendantOf(interior)) then
			local q = room.cf:PointToObjectSpace(d.Position)
			local ax, ay, az = math.abs(q.X) - room.half.X, math.abs(q.Y) - room.half.Y, math.abs(q.Z) - room.half.Z
			if ax < 2.5 and ay < 0.5 and az < 2.5 and (ax > -1.5 or az > -1.5) then
				table.insert(out, d)
			end
		end
	end
	return out
end

local function show(room: Room?, value: number)
	if not room then
		return
	end
	if not room.panes then
		room.panes = panesOf(room)
	end
	for _, p in room.panes :: { BasePart } do
		if p.Parent then
			p.LocalTransparencyModifier = value
		end
	end
end

local function watch(root: Instance)
	root.DescendantAdded:Connect(function(d)
		if d.Name == "Interior" and d:IsA("Folder") then
			task.defer(add, d)
		end
	end)
	root.DescendantRemoving:Connect(function(d)
		if rooms[d] then
			if current == rooms[d] then
				show(current, 0)
				current = nil
			end
			rooms[d] = nil
		end
	end)
	local seen = 0
	for _, d in root:GetDescendants() do
		if d.Name == "Interior" and d:IsA("Folder") then
			add(d)
		end
		seen += 1
		if seen % 5000 == 0 then
			task.wait()
		end
	end
end

task.spawn(function()
	for _, name in ROOTS do
		local root = workspace:WaitForChild(name, 60)
		if root then
			task.spawn(watch, root)
		end
	end
end)

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	clock += dt
	if clock < 0.3 then
		return
	end
	clock = 0
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local here = camera.CFrame.Position
	local found: Room? = nil
	for _, room in rooms do
		if (room.cf.Position - here).Magnitude < NEAR then
			local q = room.cf:PointToObjectSpace(here)
			if math.abs(q.X) < room.half.X and math.abs(q.Y) < room.half.Y + 0.5 and math.abs(q.Z) < room.half.Z then
				found = room
				break
			end
		end
	end
	if found ~= current then
		show(current, 0)
		current = found
		show(current, SEE)
	end
end)
