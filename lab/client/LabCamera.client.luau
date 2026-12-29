--!strict
-- lab only: looking at moves from outside while you play them, for recordings. Set attributes on Workspace:
--   LabView   "side", "front" or "wide" films the spot where the view was switched on, "" gives the camera back
--             "film" goes along with you: LabFilm is where it stands from you (Vector3), LabFov its angle
--   LabClean  true hides everything on the screen
-- LabFrameWorst and LabFrameMean say how long frames took, in milliseconds; setting LabFrameReset starts over
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
-- where the camera stands and where it looks, from the spot, with the enemy ahead at -Z
local VIEWS: { [string]: { Vector3 } } = {
	side = { Vector3.new(12, 2, -3), Vector3.new(0, 0.2, -3) },
	front = { Vector3.new(7, 3, -9), Vector3.new(0, 0, -1) },
	wide = { Vector3.new(24, 9, -9), Vector3.new(0, 1, -9) },
}

local at: CFrame? = nil
workspace:GetAttributeChangedSignal("LabView"):Connect(function()
	local char = player.Character
	at = if char then CFrame.new(char:GetPivot().Position) else nil
end)

local hidden: { ScreenGui } = {}
workspace:GetAttributeChangedSignal("LabClean"):Connect(function()
	for _, gui in hidden do
		gui.Enabled = true
	end
	table.clear(hidden)
	if workspace:GetAttribute("LabClean") then
		for _, gui in player:WaitForChild("PlayerGui"):GetChildren() do
			if gui:IsA("ScreenGui") and gui.Enabled then
				gui.Enabled = false
				table.insert(hidden, gui)
			end
		end
	end
end)

-- the engine turns its camera on from the last picture, and the keys go by it, so its own is put back before both
local own: CFrame? = nil
RunService:BindToRenderStep("LabCameraBack", Enum.RenderPriority.First.Value, function()
	if own then
		camera.CFrame, own = own, nil
	end
end)
RunService:BindToRenderStep("LabCamera", Enum.RenderPriority.Last.Value, function()
	local view = VIEWS[(workspace:GetAttribute("LabView") :: string?) or ""]
	if view and at then
		own = camera.CFrame
		camera.CFrame = at * CFrame.lookAt(view[1], view[2])
	elseif workspace:GetAttribute("LabView") == "film" and player.Character then
		own = camera.CFrame
		local p = player.Character:GetPivot().Position
		local spot = Vector3.new(p.X, 3, p.Z)
		local from = (workspace:GetAttribute("LabFilm") :: Vector3?) or Vector3.new(7, 1.6, -6)
		camera.CFrame = CFrame.lookAt(spot + from, spot + Vector3.new(0, 0.3, 0))
		camera.FieldOfView = (workspace:GetAttribute("LabFov") :: number?) or 50
	end
end)

local worst, sum, count = 0, 0, 0
RunService.RenderStepped:Connect(function(dt: number)
	if workspace:GetAttribute("LabFrameReset") then
		workspace:SetAttribute("LabFrameReset", nil)
		worst, sum, count = 0, 0, 0
	end
	worst, sum, count = math.max(worst, dt), sum + dt, count + 1
	if count % 15 == 0 then
		workspace:SetAttribute("LabFrameWorst", math.round(worst * 1e4) / 10)
		workspace:SetAttribute("LabFrameMean", math.round(sum / count * 1e4) / 10)
	end
end)
