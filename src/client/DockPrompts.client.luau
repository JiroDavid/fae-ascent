--!strict
-- the ferry post and the ferryman stand so close that both ask for the same key. Only the nearer one asks
local Players = game:GetService("Players")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Ferry = require(Shared.Rules.Ferry)
local Map = require(Shared.Data.MapLayout)

local player = Players.LocalPlayer
local FLAT = Vector3.new(1, 0, 1)
-- how far from the post the choice is made: further than either prompt reaches
local NEAR = 26
local EVERY = 0.15

local keepers: { [string]: string } = {}
for _, dock in Map.docks do
	local x, z = Ferry.ferryman(dock)
	for id, spot in Map.npcs do
		if (spot[1] - x) ^ 2 + (spot[2] - z) ^ 2 < 1 then
			keepers[dock.id] = id
		end
	end
end

local function prompt(within: Instance?, name: string): ProximityPrompt?
	local found = within and within:FindFirstChild(name, true)
	return if found and found:IsA("ProximityPrompt") then found else nil
end

-- both are streamed in and out, so they are looked up when they are needed
local function ferryPrompt(id: string): ProximityPrompt?
	local folder = workspace:FindFirstChild("Ferry")
	return prompt(folder and folder:FindFirstChild(`Post_{id}`), "FerryPrompt")
end
local function talkPrompt(id: string): ProximityPrompt?
	local folder = workspace:FindFirstChild("Npcs")
	for _, model in if folder then folder:GetChildren() else {} do
		if model:GetAttribute("NpcId") == id then
			return prompt(model, "TalkPrompt")
		end
	end
	return nil
end

local choice: string? = nil
local shut: ProximityPrompt? = nil
local function open()
	if shut then
		shut.Enabled = true
		shut = nil
	end
	choice = nil
end

while true do
	task.wait(EVERY)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then
		open()
		continue
	end
	local at = root.Position
	local dock = Ferry.nearest(at.X, at.Z)
	local keeper = keepers[dock.id]
	if not keeper or (at.X - dock.post[1]) ^ 2 + (at.Z - dock.post[2]) ^ 2 > NEAR * NEAR then
		open()
		continue
	end
	local ferry, talk = ferryPrompt(dock.id), talkPrompt(keeper)
	if not (ferry and talk) then
		open()
		continue
	end
	local x, z = Ferry.ferryman(dock)
	local toPost = ((at - Vector3.new(dock.post[1], 0, dock.post[2])) * FLAT).Magnitude
	local toMan = ((at - Vector3.new(x, 0, z)) * FLAT).Magnitude
	choice = Ferry.asked(toPost, toMan, choice)
	local on, off = if choice == "post" then ferry else talk, if choice == "post" then talk else ferry
	on.Enabled, off.Enabled = true, false
	shut = off
end
