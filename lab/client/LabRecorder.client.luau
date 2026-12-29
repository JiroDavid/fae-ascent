--!strict
-- lab only: writes down where the body really was on every drawn frame, because recordings are too slow to judge
-- timing. Workspace attribute LabRec: true starts, false stops. The result is comma separated text in the StringValues
-- of ReplicatedStorage.LabRecording (one per 160000 letters), first line the column names, times in seconds.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end

local PARTS = { "HumanoidRootPart", "LowerTorso", "Head", "RightHand", "LeftHand", "RightFoot", "LeftFoot" }
local LIMIT = 60 * 60 * 3
local CHUNK = 160000

local player = Players.LocalPlayer
local lines: { string } = {}
local start = 0
local on = false

local function point(v: Vector3): string
	return string.format("%.3f,%.3f,%.3f", v.X, v.Y, v.Z)
end

local header = { "t", "dt" }
for _, name in PARTS do
	for _, axis in { "x", "y", "z" } do
		table.insert(header, name .. "_" .. axis)
	end
end
for _, name in { "yaw", "vel_x", "vel_y", "vel_z", "cam_x", "cam_y", "cam_z", "fov", "state" } do
	table.insert(header, name)
end

local function flush()
	local old = ReplicatedStorage:FindFirstChild("LabRecording")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "LabRecording"
	local text = table.concat(header, ",") .. "\n" .. table.concat(lines, "\n")
	for i = 1, #text, CHUNK do
		local value = Instance.new("StringValue")
		value.Name = string.format("%03d", i // CHUNK + 1)
		value.Value = string.sub(text, i, i + CHUNK - 1)
		value.Parent = folder
	end
	folder:SetAttribute("Frames", #lines)
	folder.Parent = ReplicatedStorage
end

workspace:GetAttributeChangedSignal("LabRec"):Connect(function()
	local want = workspace:GetAttribute("LabRec") == true
	if want == on then
		return
	end
	on = want
	if on then
		table.clear(lines)
		start = os.clock()
	else
		flush()
	end
end)

-- after the last camera and joint write of the frame
RunService:BindToRenderStep("LabRecorder", Enum.RenderPriority.Last.Value + 10, function(dt: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not on or not char or not root or #lines >= LIMIT then
		return
	end
	local out = { string.format("%.4f,%.4f", os.clock() - start, dt) }
	for _, name in PARTS do
		local part = char:FindFirstChild(name) :: BasePart?
		table.insert(out, if part then point(part.Position) else "0,0,0")
	end
	local look = root.CFrame.LookVector
	local camera = workspace.CurrentCamera
	table.insert(out, string.format("%.1f", math.deg(math.atan2(-look.X, -look.Z))))
	table.insert(out, point(root.AssemblyLinearVelocity))
	table.insert(out, point(camera.CFrame.Position))
	table.insert(out, string.format("%.1f", camera.FieldOfView))
	local state = char:GetAttribute("BodyOwner") or char:GetAttribute("Attacking") or ""
	table.insert(out, tostring(state))
	table.insert(lines, table.concat(out, ","))
end)
