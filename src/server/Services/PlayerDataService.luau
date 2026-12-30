--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")

local ProfileStore = require(ServerScriptService.Vendor.ProfileStore)
local Features = require(ReplicatedStorage.Shared.Features)
local Net = require(ReplicatedStorage.Shared.Net)
local Items = require(ReplicatedStorage.Shared.Data.Items)
local Book = require(ReplicatedStorage.Shared.Rules.Book)
local Bounty = require(ReplicatedStorage.Shared.Rules.Bounty)
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local Graphics = require(ReplicatedStorage.Shared.Rules.Graphics)
local Lessons = require(ReplicatedStorage.Shared.Rules.Lessons)
local Precious = require(ReplicatedStorage.Shared.Rules.Precious)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)

local LOAD_FAILED = "Your save could not load. Please rejoin."
-- by the reason ProfileStore gives for the last save. Without one another server took the save over
local ENDED = {
	External = "You joined Fae Ascent again on another server or device, so this one let you go. Your progress is there.",
	Shutdown = "This server is closing. You can join another one right away.",
}

-- ProfileStore writes every 5 minutes. What hurts to lose is written after SOON seconds, and nobody more often than
-- every GAP seconds: 3 calls a minute, where Roblox allows a server 60 and 40 more for every player (2026-12)
local SOON, GAP = 2, 20

local store = ProfileStore.New("PlayerData_v1", Progression.newAccount())
local sessions: { [Player]: any } = {}
local graphicsTimes: { [Player]: { number } } = {}
local lessonTimes: { [Player]: { number } } = {}
local readyTimes: { [Player]: { number } } = {}
local readyOwed: { [Player]: boolean } = {}
-- owed: since when something is not written yet. began: when the last write started
type Saving = { mark: string, owed: number?, began: number, busy: boolean }
local saving: { [Player]: Saving } = {}

local PlayerData = {}

function PlayerData.account(player: Player): Progression.Account?
	local session = sessions[player]
	return session and session.Data
end

function PlayerData.get(player: Player): Progression.Profile?
	local account = PlayerData.account(player)
	return account and account.slots[account.active]
end

-- writes until the store has answered, so a call that failed is made again
local function write(player: Player, state: Saving)
	if state.busy then
		return
	end
	state.busy = true
	while state.owed do
		task.wait(math.max(SOON, state.began + GAP - os.clock()))
		local session = sessions[player]
		if saving[player] ~= state or not (session and session:IsActive()) then
			break
		end
		if state.owed then
			if ProfileStore.IsCriticalState then
				-- the stores are in trouble, more calls would not help them
				state.began = os.clock()
			else
				session:Save()
			end
		end
	end
	state.busy = false
end

local changed: RemoteEvent

function PlayerData.changed(player: Player)
	local account = PlayerData.account(player)
	if not account then
		return
	end
	local character = account.slots[account.active]
	-- a new day brings new bounties
	if Features.Quests then
		Bounty.refresh(character, os.time())
	end
	if Features.Book then
		local reached = Book.sync(character)
		if reached then
			Net.event("BookNews"):FireClient(player, "reached", reached)
		end
	end
	-- nothing is held while combat is out of the main game, the weapon stays in the save
	local state, mark = saving[player], Precious.mark(account)
	if state and state.mark ~= mark then
		state.mark, state.owed = mark, os.clock()
		task.spawn(write, player, state)
	end
	local armed = Features.Combat and character.weapon.id ~= ""
	player:SetAttribute("Armed", armed)
	player:SetAttribute("Level", character.level)
	-- everybody else needs these to draw how this player moves
	player:SetAttribute("Race", character.race)
	local item = if armed then Items[character.weapon.id] else nil
	player:SetAttribute("WeaponType", item and item.weaponType)
	changed:FireClient(player, {
		character = character,
		gems = account.gems,
		spins = account.spins,
	})
end

-- the client's FirstSteps reads these two, like the graphics level
local function showLessons(player: Player, settings: Lessons.Settings)
	player:SetAttribute(Lessons.LEARNED, Lessons.pack(settings.learned))
	player:SetAttribute(Lessons.SWITCH, settings.lessons)
end

local function load(player: Player)
	local ok, session = pcall(function()
		return store:StartSessionAsync(tostring(player.UserId), {
			Cancel = function()
				return player.Parent ~= Players
			end,
		})
	end)
	if not ok or not session then
		if not ok then
			warn("save load failed:", session)
		end
		player:Kick(LOAD_FAILED)
		return
	end
	session:AddUserId(player.UserId)
	local opened, problem = Progression.prepare(session.Data, function()
		session:Reconcile()
	end)
	if not opened then
		-- the save is untouched, and ending the session lets another server try
		warn(`save of {player.UserId} could not be opened: {problem}`)
		session:EndSession()
		player:Kick(LOAD_FAILED)
		return
	end
	local reason = "External"
	session.OnLastSave:Connect(function(why: string)
		reason = why
	end)
	session.OnSessionEnd:Connect(function()
		sessions[player], saving[player] = nil, nil
		local text = ENDED[reason]
		if text then
			player:Kick(text)
		end
	end)
	if player.Parent ~= Players then
		session:EndSession()
		return
	end
	sessions[player] = session
	local state: Saving = { mark = Precious.mark(session.Data), began = os.clock(), busy = false }
	saving[player] = state
	session.OnSave:Connect(function()
		state.began = os.clock()
	end)
	session.OnAfterSave:Connect(function()
		if state.owed and state.owed <= state.began then
			state.owed = nil
		end
	end)
	-- the client's GraphicsMode reads this attribute, so the saved level is back before the menu opens
	player:SetAttribute(Graphics.ATTRIBUTE, session.Data.settings.graphics)
	showLessons(player, session.Data.settings)
	PlayerData.changed(player)
end

local function setGraphics(player: Player, value: unknown)
	local account = PlayerData.account(player)
	if not account then
		return
	end
	local times = graphicsTimes[player]
	if not times then
		times = {}
		graphicsTimes[player] = times
	end
	local saved = Graphics.request(account.settings, times, os.clock(), value)
	if saved then
		player:SetAttribute(Graphics.ATTRIBUTE, saved)
	end
end

local learned: ((Player) -> ())? = nil

-- fn hears of everybody who has just learned one of the first steps
function PlayerData.onLesson(fn: (Player) -> ())
	learned = fn
end

local function setLesson(player: Player, value: unknown)
	local account = PlayerData.account(player)
	if not account then
		return
	end
	local times = lessonTimes[player]
	if not times then
		times = {}
		lessonTimes[player] = times
	end
	if Lessons.request(account.settings, times, os.clock(), value) then
		showLessons(player, account.settings)
		if learned and type(value) == "string" then
			learned(player)
		end
	end
end

-- every client script asks with Ready when it starts, so a join sends a short burst. Asks before the save loads cost
-- nothing (no answer yet, load() sends it). Past 4 answers in 10 s the asks fold into one answer sent when the window
-- frees, so every ask is still answered with a fresh profile and a flood cannot multiply outbound traffic
local READY_LIMIT, READY_WINDOW = 4, 10
local function ready(player: Player)
	if not PlayerData.account(player) then
		return
	end
	local times = readyTimes[player]
	if not times then
		times = {}
		readyTimes[player] = times
	end
	if RateLimit.allow(times, os.clock(), READY_LIMIT, READY_WINDOW) then
		PlayerData.changed(player)
		return
	end
	if readyOwed[player] then
		return
	end
	readyOwed[player] = true
	task.delay(READY_WINDOW - (os.clock() - times[1]) + 0.05, function()
		readyOwed[player] = nil
		if player.Parent == Players then
			ready(player)
		end
	end)
end

function PlayerData.start()
	changed = Net.event("ProfileChanged")
	Net.event("Ready").OnServerEvent:Connect(ready)
	Net.event(Graphics.REMOTE).OnServerEvent:Connect(setGraphics)
	Net.event(Lessons.REMOTE).OnServerEvent:Connect(setLesson)

	Players.PlayerAdded:Connect(load)
	for _, player in Players:GetPlayers() do
		task.spawn(load, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		graphicsTimes[player] = nil
		lessonTimes[player] = nil
		readyTimes[player] = nil
		local session = sessions[player]
		if session then
			session:EndSession()
		end
	end)

	if RunService:IsStudio() then
		local reset = Instance.new("BindableEvent")
		reset.Name = "DevResetCharacter"
		reset.Parent = ServerStorage
		reset.Event:Connect(function(player: Player)
			local account = PlayerData.account(player)
			if account then
				account.slots[account.active] = Progression.newProfile()
				PlayerData.changed(player)
			end
		end)

		local grant = Instance.new("BindableEvent")
		grant.Name = "DevGrantCoins"
		grant.Parent = ServerStorage
		grant.Event:Connect(function(player: Player, amount: number)
			local character = PlayerData.get(player)
			if character then
				character.coins += amount
				PlayerData.changed(player)
			end
		end)
	end
end

return PlayerData
