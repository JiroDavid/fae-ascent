--!strict
-- what people do and where they stop, for the Creator Dashboard. What is sent and why: docs/ANALYTICS.md
-- Nothing leaves Studio or the lab, and nothing says who somebody is. A step counts once in a lifetime (kept in the
-- account). Coins are added up and sent once a minute, because Roblox takes 120 + 20 for every player a minute and
-- drops the rest without a word
local AnalyticsService = game:GetService("AnalyticsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Features = require(ReplicatedStorage.Shared.Features)
local FloorFunnel = require(ReplicatedStorage.Shared.Data.FloorFunnel)
local Funnel = require(ReplicatedStorage.Shared.Data.Funnel)
local Items = require(ReplicatedStorage.Shared.Data.Items)
local Mobs = require(ReplicatedStorage.Shared.Data.Mobs)
local NewMobs = require(ReplicatedStorage.Shared.Data.NewMobs)
local Quests = require(ReplicatedStorage.Shared.Data.Quests)
local Recipes = require(ReplicatedStorage.Shared.Data.Recipes)
local Shops = require(ReplicatedStorage.Shared.Data.Shops)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local Tally = require(ReplicatedStorage.Shared.Rules.Tally)
local PlayerData = require(script.Parent.PlayerDataService)

local ON = not RunService:IsStudio() and not Features.Lab
local FLUSH = 60
-- how long a step waits for the save of somebody who has just joined
local PATIENCE = 60
-- requests a minute, a little under what Roblox takes, so that the steps always get through
local ROOM, ROOM_EACH = 90, 16
-- events that found no room wait for the next minute, at most so many
local MOST_LATE = 200

local FIELDS = {
	Enum.AnalyticsCustomFieldKeys.CustomField01.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField02.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField03.Name,
}

type Coins = { source: string, kind: string, balance: number }
local sums: { [Player]: Tally.Sums } = {}
local rows: { [Player]: { [string]: Coins } } = {}
-- the race of everybody who has coins under way: the save may be closed before the last sums are sent
local known: { [Player]: string } = {}
local joined: { [Player]: number } = {}
local sent: { number } = {}
local late: { () -> () } = {}

local AnalyticsLog = {}

local function room(): boolean
	return RateLimit.allow(sent, os.clock(), ROOM + ROOM_EACH * #Players:GetPlayers(), 60)
end

local function race(player: Player): string
	local character = PlayerData.get(player)
	if not character then
		return known[player] or "none"
	end
	return if character.race ~= "" then character.race else "none"
end

local MARKET: { [string]: boolean } = {}
for _, shop in Shops do
	for _, ware in if shop.daily then shop.wares else {} do
		MARKET[ware.item] = Items[ware.item].value == nil
	end
end

-- levels in bands, so that all fields together stay far below the 8,000 values Roblox tells apart
local BANDS = { 1, 2, 4, 6, 8, 10, 15, 25, 50, 100 }
function AnalyticsLog.band(level: number): string
	for i = #BANDS, 1, -1 do
		if level >= BANDS[i] then
			local top = if BANDS[i + 1] then BANDS[i + 1] - 1 else nil
			return if top == nil
				then `Level - {BANDS[i]} and up`
				elseif top == BANDS[i] then `Level - {top}`
				else `Level - {BANDS[i]} to {top}`
		end
	end
	return "Level - 1"
end

-- something that happened; the race is always added, more holds up to two further fields
function AnalyticsLog.event(player: Player, name: string, value: number?, more: { string }?)
	if not ON then
		return
	end
	local fields: { [string]: string } = { [FIELDS[1]] = "Race - " .. race(player) }
	for i, text in more or {} do
		if FIELDS[i + 1] then
			fields[FIELDS[i + 1]] = text
		end
	end
	local function send()
		pcall(function()
			AnalyticsService:LogCustomEvent(player, name, value or 1, fields)
		end)
	end
	if room() then
		send()
	elseif #late < MOST_LATE then
		table.insert(late, send)
	end
end

-- send runs once in a lifetime for this key, as soon as the save is there. While nothing is sent nothing is written
-- down either, or a step taken in Studio would be missing later
local function once(player: Player, key: string, send: () -> ())
	if not ON then
		return
	end
	local function log(account: any)
		if Tally.first(account.seen, key) then
			table.insert(sent, os.clock())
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
			local ready = PlayerData.account(player)
			if ready then
				log(ready)
				return
			end
			task.wait(1)
		end
	end)
end

-- the funnel says how many get as far. The event says how long it took them, and counts a step on its own even when
-- the ones before it were left out
function AnalyticsLog.step(player: Player, name: string)
	local index = table.find(Funnel, name)
	if index then
		once(player, "step " .. name, function()
			AnalyticsService:LogOnboardingFunnelStepEvent(player, index, name)
			local since = joined[player]
			if index > 1 and since then
				AnalyticsLog.event(player, "First time", math.floor(os.clock() - since), { "Step - " .. name })
			end
		end)
	end
end

-- the way through Floor 1, quest by quest: where people stop. It happens once, so every player has the same session id
function AnalyticsLog.floor(player: Player, name: string)
	local index = table.find(FloorFunnel, name)
	if index then
		once(player, "floor " .. name, function()
			-- the dashboard splits a funnel by the fields of its first step only
			local fields = { [FIELDS[1]] = "Race - " .. race(player) }
			AnalyticsService:LogFunnelStepEvent(player, "Floor 1", "once", index, name, fields)
		end)
	end
end

-- kind is the name of an AnalyticsEconomyTransactionType. Left out it is Gameplay for income and Shop for spending
function AnalyticsLog.coins(player: Player, delta: number, balance: number, source: string, kind: string?)
	if not ON or delta == 0 then
		return
	end
	local types = Enum.AnalyticsEconomyTransactionType
	-- a body built again is the same source as the old one
	source = NewMobs.replaces[source] or source
	local mob = Mobs[source]
	local boss = delta > 0 and mob and mob.boss
	-- the dashboard names a hundred sources, so the bosses that are rows share one
	if mob and (mob :: any).fight then
		source = "boss"
	end
	-- and the jobs beside the story, which the event "Quest finished" still tells apart
	local job = Quests[source]
	if job and job.line then
		source = `{job.line}_quest`
	end
	-- what only the counter without a sign sells
	if MARKET[source] then
		source = "market"
	end
	-- so do the recipes of the boss weapons, one for every set and weapon type
	local made = Recipes[source] and Recipes[source].makes
	if made and Items[made].set then
		source = "boss_gear"
	elseif made and Items[made].kind == "weapon" then
		-- one row a tier: a row for every weapon type would not fit
		source = `make_{Items[made].tier}_weapon`
	end
	local what = kind or (if delta > 0 then types.Gameplay.Name else types.Shop.Name)
	local key = `{if delta > 0 then "+" else "-"}{what} {source}`
	local mine, list = sums[player] or {}, rows[player] or {}
	sums[player], rows[player], known[player] = mine, list, race(player)
	Tally.add(mine, key, math.abs(delta))
	list[key] = { source = source, kind = what, balance = balance }
	if boss then
		AnalyticsLog.step(player, "first boss")
	end
end

-- last: he is leaving, there is no next minute for him
local function flush(player: Player, last: boolean)
	local mine, list = sums[player], rows[player]
	if not mine then
		return
	end
	local fields = {
		[FIELDS[1]] = "Race - " .. race(player),
		[FIELDS[2]] = AnalyticsLog.band((player:GetAttribute("Level") or 1) :: number),
	}
	for key, sum in table.clone(mine) do
		if not last and not room() then
			return
		end
		mine[key] = nil
		local row = list[key]
		local flow = if string.sub(key, 1, 1) == "+"
			then Enum.AnalyticsEconomyFlowType.Source
			else Enum.AnalyticsEconomyFlowType.Sink
		pcall(function()
			AnalyticsService:LogEconomyEvent(
				player,
				flow,
				"Coins",
				sum.amount,
				row.balance,
				row.kind,
				row.source,
				fields
			)
		end)
		if Mobs[row.source] then
			AnalyticsLog.event(player, "Enemies defeated", sum.times, { "Enemy - " .. row.source })
		end
	end
end

function AnalyticsLog.start()
	if not ON then
		return
	end
	local function watch(player: Player)
		joined[player] = os.clock()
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
	PlayerData.onLesson(function(player)
		AnalyticsLog.step(player, "first lesson")
	end)
	Players.PlayerRemoving:Connect(function(player)
		flush(player, true)
		sums[player], rows[player], known[player], joined[player] = nil, nil, nil, nil
	end)
	task.spawn(function()
		while true do
			task.wait(FLUSH)
			while late[1] and room() do
				(table.remove(late, 1) :: () -> ())()
			end
			for player in table.clone(sums) do
				flush(player, false)
			end
		end
	end)
end

return AnalyticsLog
