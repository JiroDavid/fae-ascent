--!strict
-- Turns anchored props tagged "Spin" (waterwheels) on the client: each part turns about SpinAxis through SpinCentre at
-- SpinRate radians a second. Only parts within RANGE of the camera are updated.
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local RANGE = 300

type Spinner = { part: BasePart, base: CFrame, centre: Vector3, axis: Vector3, rate: number }
local spinners: { [BasePart]: Spinner } = {}

local function add(inst: Instance)
	if not inst:IsA("BasePart") then
		return
	end
	local centre = inst:GetAttribute("SpinCentre")
	local axis = inst:GetAttribute("SpinAxis")
	local rate = inst:GetAttribute("SpinRate")
	if typeof(centre) ~= "Vector3" or typeof(axis) ~= "Vector3" or type(rate) ~= "number" then
		return
	end
	spinners[inst] = { part = inst, base = inst.CFrame, centre = centre, axis = axis.Unit, rate = rate }
end

for _, inst in CollectionService:GetTagged("Spin") do
	add(inst)
end
CollectionService:GetInstanceAddedSignal("Spin"):Connect(add)
CollectionService:GetInstanceRemovedSignal("Spin"):Connect(function(inst)
	spinners[inst :: BasePart] = nil
end)

RunService.RenderStepped:Connect(function()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	local t = os.clock()
	for _, s in spinners do
		if (s.centre - eye).Magnitude < RANGE then
			local turn = CFrame.new(s.centre) * CFrame.fromAxisAngle(s.axis, t * s.rate) * CFrame.new(-s.centre)
			s.part.CFrame = turn * s.base
		end
	end
end)
