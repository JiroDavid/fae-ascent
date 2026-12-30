--!strict
-- draws the moonlight on fighters at night (Rules/NightSight): one faint Highlight for each body close by. It is a tint
-- and a line on the body itself and lights nothing round it. The colour is the moon of the homeland it stands in.
-- Whoever has another Highlight on the same body takes it over for that time: a blow, a stance that broke, a target.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Rules = require(ReplicatedStorage:WaitForChild("Shared").Rules.NightSight)
local LookBlend = require(script.Parent:WaitForChild("LookBlend"))

type Shine = { light: Highlight, fill: number, line: number, seen: number }

local NightSight = {}

-- bodies that somebody else outlines from the outside, as AimMode does with its targets
NightSight.taken = setmetatable({}, { __mode = "k" }) :: { [Instance]: boolean }

local FAR = 130
local shines: { [Instance]: Shine } = {}

-- 0 by day, 1 at night
function NightSight.night(): number
	local night = Lighting:GetAttribute("Night")
	return if type(night) == "number" then night else 0
end

local function own(): Vector3?
	local char = Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root.Position else nil
end

local function gloomy(at: Vector3): boolean
	for _, place in CollectionService:GetTagged("LookPlace") do
		if place:IsA("BasePart") and (Rules.GLOOM :: any)[place:GetAttribute("Look")] then
			local p, half = place.CFrame:PointToObjectSpace(at), place.Size / 2
			if math.abs(p.X) <= half.X and math.abs(p.Y) <= half.Y and math.abs(p.Z) <= half.Z then
				return true
			end
		end
	end
	return false
end

local fought = -math.huge
-- an enemy at this place is after somebody
function NightSight.engaged(at: Vector3)
	local me = own()
	if me and (at - me).Magnitude <= Rules.NEAR then
		fought = os.clock()
	end
end

-- 0 or 1: whether a body here gets the rim of a gloomy place, because there is a fight round you
function NightSight.gloom(at: Vector3): number
	local me = own()
	if os.clock() - fought > Rules.AFTER or not me or (at - me).Magnitude > Rules.NEAR then
		return 0
	end
	return if gloomy(at) then 1 else 0
end

local COOL = Color3.fromRGB(Rules.COOL[1], Rules.COOL[2], Rules.COOL[3])

local function other(body: Instance): boolean
	local owner = body.Parent
	return body:FindFirstChildOfClass("Highlight") ~= nil
		or NightSight.taken[body] == true
		or (
			owner ~= nil
			and owner ~= workspace
			and (NightSight.taken[owner] == true or owner:FindFirstChildOfClass("Highlight") ~= nil)
		)
end

-- once a frame for every body. at: where it stands, clear: 0 whole to 1 not to be seen, gloom: see NightSight.gloom
function NightSight.step(
	body: Instance,
	who: string,
	at: Vector3,
	night: number,
	clear: number,
	dt: number,
	gloom: number?
)
	local shine = shines[body]
	local eye = workspace.CurrentCamera.CFrame.Position
	local far = (at - eye).Magnitude
	local share = if far < FAR then (1 - clear) * math.min(1, (FAR - far) / 30) else 0
	local dim = (gloom or 0) * share
	local wanted = math.max(night * share, dim)
	if wanted < 0.02 and not shine then
		return
	end
	if not shine then
		local light = Instance.new("Highlight")
		light.FillTransparency, light.OutlineTransparency = 1, 1
		light.DepthMode = Enum.HighlightDepthMode.Occluded
		local color = LookBlend.moon(at)
		light.FillColor, light.OutlineColor = color, color
		light.Adornee = body
		light.Parent = script
		shine = { light = light, fill = 0, line = 0, seen = 0 }
		shines[body] = shine :: Shine
	end
	local s = shine :: Shine
	s.seen = os.clock()
	local fill, line = Rules.rim(who, night * share, dim)
	if dim > 0 and s.light.FillColor ~= COOL then
		s.light.FillColor, s.light.OutlineColor = COOL, COOL
	elseif wanted >= 0.02 and dim == 0 and s.light.FillColor == COOL then
		local moon = LookBlend.moon(at)
		s.light.FillColor, s.light.OutlineColor = moon, moon
	end
	local x = 1 - math.exp(-dt / Rules.EASE)
	s.fill += (fill - s.fill) * x
	s.line += (line - s.line) * x
	if wanted < 0.02 and s.fill < 0.004 and s.line < 0.01 then
		s.light:Destroy()
		shines[body] = nil
		return
	end
	s.light.FillTransparency, s.light.OutlineTransparency = 1 - s.fill, 1 - s.line
	s.light.Enabled = not other(body)
end

function NightSight.forget(body: Instance)
	local shine = shines[body]
	if shine then
		shine.light:Destroy()
		shines[body] = nil
	end
end

-- bodies nobody stepped for a while are gone
function NightSight.sweep()
	local now = os.clock()
	for body, shine in shines do
		if now - shine.seen > 0.5 then
			NightSight.forget(body)
		end
	end
end

return NightSight
