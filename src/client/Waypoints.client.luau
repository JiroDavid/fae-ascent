--!strict
-- quiet markers over places of interest: a small diamond, and the name only when you look its way
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Map = require(Shared.Data.MapLayout)
local Waypoints = require(Shared.Rules.Waypoints)
local Theme = require(script.Parent.Theme)
local make = Theme.make

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

local gui =
	make("ScreenGui", { Name = "Waypoints", ResetOnSpawn = false, DisplayOrder = 0 }, player:WaitForChild("PlayerGui"))

local COLOURS = {
	hall = Color3.fromRGB(255, 214, 130),
	area = Color3.fromRGB(150, 220, 255),
	tower = Color3.new(1, 1, 1),
}

type Marker = {
	poi: Waypoints.Poi,
	board: BillboardGui,
	diamond: Frame,
	name: TextLabel,
	far: TextLabel,
	alpha: number, -- how much of the marker shows
	focus: number, -- how much of the name shows
	wanted: boolean,
	distance: number,
}

local markers: { [string]: Marker } = {}
for _, poi in Waypoints.all() do
	local anchor = make("Attachment", {
		Name = "Waypoint",
		Position = Vector3.new(poi.x, Map.height(poi.x, poi.z) + poi.height, poi.z),
	}, workspace.Terrain)
	local board = make("BillboardGui", {
		Name = poi.id,
		Adornee = anchor,
		AlwaysOnTop = true,
		Size = UDim2.fromOffset(220, 46),
		LightInfluence = 0,
		Enabled = false,
	}, gui)
	local name = make("TextLabel", {
		BackgroundTransparency = 1,
		Size = UDim2.new(1, 0, 0, 18),
		Font = Enum.Font.Oswald,
		TextSize = 16,
		TextColor3 = Color3.new(1, 1, 1),
		Text = poi.name,
	}, board)
	local diamond = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, 0, 0, 25),
		Size = UDim2.fromOffset(8, 8),
		Rotation = 45,
		BackgroundColor3 = COLOURS[poi.kind],
		BorderSizePixel = 0,
	}, board)
	make("UIStroke", { Color = Color3.fromRGB(16, 18, 30), Transparency = 0.4, Thickness = 1 }, diamond)
	local far = make("TextLabel", {
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(0, 32),
		Size = UDim2.new(1, 0, 0, 14),
		Font = Enum.Font.Oswald,
		TextSize = 13,
		TextColor3 = COLOURS[poi.kind],
	}, board)
	markers[poi.id] = {
		poi = poi,
		board = board,
		diamond = diamond,
		name = name,
		far = far,
		alpha = 0,
		focus = 0,
		wanted = false,
		distance = 0,
	}
end

local since = 1
RunService.PreRender:Connect(function(dt: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	since += dt
	if since > 0.25 then
		since = 0
		for _, marker in markers do
			marker.wanted = false
		end
		local goal = player:GetAttribute("Goal") :: Vector3?
		local shown = Waypoints.pick(root.Position.X, root.Position.Z, if goal then { x = goal.X, z = goal.Z } else nil)
		for _, entry in shown do
			local marker = markers[entry.poi.id]
			marker.wanted, marker.distance = true, entry.distance
			marker.far.Text = `{math.floor(entry.distance / 5 + 0.5) * 5} m`
		end
	end
	local view = camera.ViewportSize
	local step = math.min(1, dt * 8)
	for _, marker in markers do
		marker.alpha += ((if marker.wanted then 1 else 0) - marker.alpha) * step
		marker.board.Enabled = marker.alpha > 0.03
		if not marker.board.Enabled then
			continue
		end
		local anchor = marker.board.Adornee :: Attachment
		local screen, inFront = camera:WorldToViewportPoint(anchor.WorldPosition)
		local looking = inFront and (Vector2.new(screen.X, screen.Y) - view / 2).Magnitude < view.Y * 0.24
		marker.focus += ((if looking then 1 else 0) - marker.focus) * step
		local a, f = marker.alpha, marker.alpha * marker.focus
		marker.diamond.BackgroundTransparency = 1 - a * (0.6 + 0.4 * marker.focus)
		marker.name.TextTransparency, marker.name.TextStrokeTransparency = 1 - f, 1 - f * 0.7
		marker.far.TextTransparency, marker.far.TextStrokeTransparency = 1 - f, 1 - f * 0.6
	end
end)
