--!strict
-- fetches what the fight draws before the first blow: pictures and meshes in the background, then the effects and the
-- clips of your own race, one a frame. Without it the first sparks of a session are missing while they download.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local BossFxData = require(Shared.Data.BossFx)
local ClipIndex = require(Shared.Data.ClipIndex)
local KitIndex = require(Shared.Data.KitIndex)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local KitFx = script.Parent:WaitForChild("KitFx")

local FxWarm = {}

local player = Players.LocalPlayer
local warmed: { [string]: boolean } = {}

local function pictures()
	local list: { Instance } = {}
	for _, id in Fx.TEX :: { [string]: string } do
		local image = Instance.new("ImageLabel")
		image.Image = id
		table.insert(list, image)
	end
	-- the cracks, grains and cloth of the players' and the bosses' effects: a Decal or an emitter shows nothing the
	-- first time its picture is asked for
	for _, id in BossFxData.TEXTURES do
		local decal = Instance.new("Decal")
		decal.Texture = `rbxassetid://{id}`
		table.insert(list, decal)
	end
	-- the server builds the meshes in the lab, so they may still be on their way
	local meshes = ReplicatedStorage:WaitForChild("Meshes", 30)
	local folder = meshes and meshes:WaitForChild("SkillFx", 30)
	if folder then
		table.insert(list, folder)
	end
	ContentProvider:PreloadAsync(list)
	for _, item in list do
		if item ~= folder then
			item:Destroy()
		end
	end
end

local function race()
	local name = (player:GetAttribute("Race") or "") :: string
	local kit = KitIndex.kits[name]
	if not kit or warmed[name] then
		return
	end
	warmed[name] = true
	local module = KitFx:FindFirstChild(name)
	if module then
		-- one that does not load is reported by Casts when it is used
		pcall(require, module)
	end
	for _, move in kit.moves do
		RunService.Heartbeat:Wait()
		ClipIndex.get(name, move.clip)
	end
end

function FxWarm.start()
	task.spawn(pictures)
	task.spawn(race)
	player:GetAttributeChangedSignal("Race"):Connect(race)
end

return FxWarm
