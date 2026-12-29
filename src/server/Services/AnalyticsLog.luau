--!strict
-- only published servers record these, so every call is allowed to fail quietly
-- a first step counts once in a lifetime (kept in the account), coins from enemies are added up and sent once a minute
local AnalyticsService = game:GetService("AnalyticsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FloorFunnel = require(ReplicatedStorage.Shared.Data.FloorFunnel)
local Funnel = require(ReplicatedStorage.Shared.Data.Funnel)
local Mobs = require(ReplicatedStorage.Shared.Data.Mobs)
local Tally = require(ReplicatedStorage.Shared.Rules.Tally)
local PlayerData = require(script.Parent.PlayerDataService)

local FLUSH = 60
-- how long a step waits for the save of somebody who has just joined
local PATIENCE = 60

local FIELDS = {
	Enum.AnalyticsCustomFieldKeys.CustomField01.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField02.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField03.Name,
}

local sums: { [Player]: Tally.Sums } = {}
-- what somebody had and was at the last coins from an enemy: the save may be closed before the last sums are sent
local known: { [Player]: { balance: number, race: string } } = {}

local AnalyticsLog = {}

local function race(player: Player): string
	local character = PlayerData.get(player)
	if not character then
		return if known[player] then known[player].race else "none"
	end
	return if character.race ~= "" then character.race else "none"
end

-- something that happened; the race is always added, more holds up to two further fields
function AnalyticsLog.event(player: Player, name: string, value: number?, more: { string }?)
	local fields: { [string]: string } = { [FIELDS[1]] = "Race - " .. race(player) }
	for i, text in more or {} do
		if FIELDS[i + 1] then
			fields[FIELDS[i + 1]] = text
		end
	end
	pcall(function()
		AnalyticsService:LogCustomEvent(player, name, value or 1, fields)
	end)
end

-- send runs once in a lifetime for this key, as soon as the save is there
local function once(player: Player, key: string, send: () -> ())
	local function log(account: any)
		if Tally.first(account.seen, key) then
			pcall(send)
		end
	end
	local account = PlayerData.account(player)
	if account then
		log(account)
		return
	end
	task.spawn(function()
		local til = os.clock() + PATIENCE
		while player.Parent == Players and os.clock() < til do
			local late = PlayerData.account(player)
			if late then
				log(late)
				return
			end
			task.wait(1)
		end
	end)
end

function AnalyticsLog.step(player: Player, name: string)
	local index = table.find(Funnel, name)
	if index then
		once(player, "step " .. name, function()
			AnalyticsService:LogOnboardingFunnelStepEvent(player, index, name)
		end)
	end
end

-- the way through Floor 1, quest by quest: where people stop. It happens once, so every player has the same session id
function AnalyticsLog.floor(player: Player, name: string)
	local index = table.find(FloorFunnel, name)
	if index then
		once(player, "floor " .. name, function()
			AnalyticsService:LogFunnelStepEvent(player, "Floor 1", "once", index, name)
		end)
	end
end

local function economy(player: Player, delta: number, balance: number, source: string, kind: string)
	local flow = if delta > 0 then Enum.AnalyticsEconomyFlowType.Source else Enum.AnalyticsEconomyFlowType.Sink
	pcall(function()
		AnalyticsService:LogEconomyEvent(player, flow, "Coins", math.abs(delta), balance, kind, source)
	end)
end

-- kind is the name of an AnalyticsEconomyTransactionType. Left out it is Gameplay for income and Shop for spending
function AnalyticsLog.coins(player: Player, delta: number, balance: number, source: string, kind: string?)
	if delta == 0 then
		return
	end
	if delta > 0 and Mobs[source] then
		local mine = sums[player] or {}
		sums[player] = mine
		Tally.add(mine, source, delta)
		known[player] = { balance = balance, race = race(player) }
		return
	end
	local types = Enum.AnalyticsEconomyTransactionType
	economy(player, delta, balance, source, kind or (if delta > 0 then types.Gameplay.Name else types.Shop.Name))
end

local function flush(player: Player)
	local mine = sums[player]
	if not mine then
		return
	end
	local character = PlayerData.get(player)
	for source, sum in Tally.drain(mine) do
		economy(
			player,
			sum.amount,
			if character then character.coins elseif known[player] then known[player].balance else sum.amount,
			source,
			Enum.AnalyticsEconomyTransactionType.Gameplay.Name
		)
		AnalyticsLog.event(player, "Enemies defeated", sum.times, { "Enemy - " .. source })
	end
end

function AnalyticsLog.start()
	local function watch(player: Player)
		AnalyticsLog.step(player, "join")
		-- PlayerDataService sets it; the first time is only the save arriving
		local last: number? = player:GetAttribute("Level") :: number?
		player:GetAttributeChangedSignal("Level"):Connect(function()
			local level = player:GetAttribute("Level") :: number
			if last and level > last then
				AnalyticsLog.event(player, "Level reached", level)
				if level >= 2 then
					AnalyticsLog.step(player, "level 2")
				end
			end
			last = level
		end)
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		task.spawn(watch, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		flush(player)
		sums[player], known[player] = nil, nil
	end)
	task.spawn(function()
		while true do
			task.wait(FLUSH)
			for player in table.clone(sums) do
				flush(player)
			end
		end
	end)
end

return AnalyticsLog
