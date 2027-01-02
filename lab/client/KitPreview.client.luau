--!nonstrict
-- lab only: ' opens a list of every left click step and showpiece of the anim-kit (src/client/AnimKit). A click puts the
-- weapon in the hand and plays it at the speed chosen on the strip; \ plays the last one again. Looks only, no damage.
-- From code: player:SetAttribute("KitPlay", "blade 1"), "blade all" or "flashy katanaIaido"
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Races = require(Shared.Data.Races)
local WeaponTypes = require(Shared.Data.WeaponTypes)
local Net = require(Shared.Net)
local BodyPose = require(script.Parent:WaitForChild("BodyPose"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local Kit = script.Parent:WaitForChild("AnimKit")
local PoseKit = require(Kit:WaitForChild("PoseKit"))
local KitRig = require(Kit:WaitForChild("KitRig"))
local M1 = require(Kit:WaitForChild("M1"))(PoseKit)
local Flashy = require(Kit:WaitForChild("Flashy"))(PoseKit)
local Flash = require(Kit:WaitForChild("Flash"))
local SlashBurst = require(Kit:WaitForChild("SlashBurst"))
local Impact = require(Kit:WaitForChild("Impact"))

local player = Players.LocalPlayer
local weaponEvent = Net.event("LabWeapon")
local raceEvent = Net.event("LabRace")

local ORDER = { "blade", "greatsword", "light_greatsword", "katana", "rapier", "claws", "umbrella", "scythe", "fan",
	"sword_shield", "hammer", "dual_blades" }
local MOVES = { "daggerDance", "daggerPhantom", "scytheStorm", "rapierWaltz", "umbrellaTempest", "katanaIaido" }
-- where the enemy is taken to stand, studs ahead: the showpieces are drawn for 6
local AHEAD = { m1 = 4.5, flashy = 6 }

local function speed(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

local function hue(): Color3
	local race = Races[player:GetAttribute("Race") or ""]
	local glow = race and race.glow
	return if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else Color3.fromRGB(190, 220, 255)
end

local function hold(weaponType: string)
	if player:GetAttribute("WeaponType") == weaponType then
		return
	end
	-- a fan and a shield are only given to their own race
	local kind = WeaponTypes[weaponType]
	if kind.only and player:GetAttribute("Race") ~= kind.race then
		raceEvent:FireServer(kind.race)
		task.wait(1)
	end
	weaponEvent:FireServer("iron_" .. weaponType, "iron")
	local give = os.clock() + 3
	while player:GetAttribute("WeaponType") ~= weaponType and os.clock() < give do
		task.wait()
	end
	-- the models arrive a moment after the name
	task.wait(0.3)
end

local playing
local function start(weaponType: string, attack: any, kind: string, stop: number?, onEnd: (() -> ())?)
	local char = player.Character
	local body = BodyPose.rig()
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not (char and body and root) then
		return
	end
	if playing then
		playing.stop()
	end
	local colour, state, done = hue(), {}, {}
	local spot = root.CFrame * CFrame.new(0, 0.2, -AHEAD[kind])
	local step = attack.step or attack
	local function marks(frame: number)
		for i, m in step.marks or {} do
			if frame >= m[1] and not done[i] then
				done[i] = true
				local at = if kind == "flashy" then SlashBurst.facing(spot.Position) else spot
				SlashBurst.play(m[2], at, { color = colour, scale = m[3], mirror = m[4], turn = m[5] })
			end
		end
		-- the impact of a showpiece is a flash and belongs to Flash.run
		for i, m in if kind == "m1" then step.impact or {} else {} do
			if frame >= m[1] and not done["i" .. i] then
				done["i" .. i] = true
				local at = if m[2] == "swing" then spot else spot * CFrame.new(0, -3.15, 0)
				Impact.play(m[2], at, { color = colour, scale = m[3] })
			end
		end
	end
	playing = KitRig.play(char, body, KitRig.new(weaponType), attack, {
		speed = speed,
		stop = stop,
		onFrame = function(frame)
			marks(frame)
			if kind == "flashy" then
				Flash.run(char, attack, frame, colour, state)
			end
		end,
		onEnd = onEnd,
	})
end

local function chain(weaponType: string, i: number)
	local name = KitRig.weapons[weaponType].kit
	local attack = M1.attack(name, i)
	local more = i < #M1[name].steps
	start(weaponType, attack, "m1", if more then attack.cancel else nil, if more then function()
		chain(weaponType, i + 1)
	end else nil)
end

local TYPES = { dagger = "dual_blades" }
local lastOne = "blade all"
local busy = false
local function play(what: string)
	if busy then
		return
	end
	busy, lastOne = true, what
	local first, second = string.match(what, "^(%S+) (%S+)$")
	if first == "flashy" and Flashy[second] then
		local move = Flashy[second]
		local weaponType = TYPES[move.weapon] or move.weapon
		hold(weaponType)
		start(weaponType, move, "flashy")
	elseif KitRig.weapons[first] then
		hold(first)
		local i = tonumber(second)
		if i then
			start(first, M1.attack(KitRig.weapons[first].kit, i), "m1")
		else
			chain(first, 1)
		end
	end
	busy = false
end
player:GetAttributeChangedSignal("KitPlay"):Connect(function()
	local what = player:GetAttribute("KitPlay")
	if type(what) == "string" and what ~= "" then
		player:SetAttribute("KitPlay", nil)
		play(what)
	end
end)

local gui = Theme.make(
	"ScreenGui",
	{ Name = "KitPreview", ResetOnSpawn = false, DisplayOrder = 8 },
	player:WaitForChild("PlayerGui")
)
local window = Screens.window(gui, Vector2.new(640, 560))
Theme.text(window, {
	Text = "ANIM KIT    Comma plays the last one again",
	TextSize = 18,
	Position = UDim2.fromOffset(18, 10),
	Size = UDim2.new(1, -36, 0, 26),
})
local function button(text: string, x: number, y: number, width: number, what: string)
	local b = Theme.make("TextButton", {
		Text = text,
		Font = Enum.Font.GothamBold,
		TextSize = 13,
		TextColor3 = Color3.new(1, 1, 1),
		BackgroundColor3 = Color3.fromRGB(58, 64, 78),
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(width, 28),
	}, window)
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 6) }, b)
	b.Activated:Connect(function()
		Screens.hide(window)
		play(what)
	end)
end
for row, weaponType in ORDER do
	local y = 12 + row * 34
	Theme.text(window, {
		Text = WeaponTypes[weaponType].name,
		TextSize = 14,
		Position = UDim2.fromOffset(18, y),
		Size = UDim2.fromOffset(150, 28),
	})
	button("Combo", 180, y, 90, weaponType .. " all")
	for i in M1[KitRig.weapons[weaponType].kit].steps do
		button(tostring(i), 224 + i * 54, y, 48, `{weaponType} {i}`)
	end
end
for i, name in MOVES do
	button(name, 18 + ((i - 1) % 3) * 202, 468 + ((i - 1) // 3) * 34, 196, "flashy " .. name)
end

local context = Theme.make("InputContext", {}, script)
local open = Theme.make("InputAction", { Name = "KitPreview" }, context)
Theme.make("InputBinding", { KeyCode = Enum.KeyCode.Quote }, open)
open.Pressed:Connect(function()
	Screens.toggle(window)
end)
local again = Theme.make("InputAction", { Name = "KitAgain" }, context)
Theme.make("InputBinding", { KeyCode = Enum.KeyCode.Comma }, again)
again.Pressed:Connect(function()
	play(lastOne)
end)
