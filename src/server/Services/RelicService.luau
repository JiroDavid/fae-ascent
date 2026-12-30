--!strict
-- the server's side of a relic's trait (Rules/Relic): after a blow, a perfect block or a defeat. Only with
-- Features.Book
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Features = require(ReplicatedStorage.Shared.Features)
local Net = require(ReplicatedStorage.Shared.Net)
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local Relic = require(ReplicatedStorage.Shared.Rules.Relic)
local Gear = require(ReplicatedStorage.Shared.Rules.Gear)
local MobService = require(script.Parent.MobService)
local PlayerData = require(script.Parent.PlayerDataService)
local StatusService = require(script.Parent.StatusService)

type Foe = { chain: Relic.Chain, rooted: number }

local RelicService = {}

local foes: { [Player]: { [Model]: Foe } } = setmetatable({}, { __mode = "k" }) :: any

local function carried(character: Progression.Profile?): (string, number)
	local kind = if Features.Book and character then Relic.worn(character) else ""
	return kind, if kind ~= "" then Relic.rank(character :: Progression.Profile, kind) else 0
end

local function against(player: Player, model: Model): Foe
	local mine = foes[player]
	if not mine then
		mine = setmetatable({}, { __mode = "k" }) :: any
		foes[player] = mine
	end
	local foe = mine[model]
	if not foe then
		foe = { chain = { count = 0, last = -math.huge }, rooted = -math.huge }
		mine[model] = foe
	end
	return foe
end

local function bleed(player: Player, model: Model, total: number)
	local tick = math.max(1, math.floor(total / Relic.BLEED_TICKS))
	for i = 1, Relic.BLEED_TICKS do
		task.delay(i, function()
			local hum = model:FindFirstChildOfClass("Humanoid")
			if not player.Parent or not model.Parent or not hum or hum.Health <= 0 then
				return
			end
			if MobService.deflects(model, player) then
				return
			end
			local at = MobService.position(model) or model:GetPivot().Position
			-- no element of this name, so only a quiet number shows
			Net.event("HitFx"):FireClient(player, at, tick, player.UserId, "tick_bleed", model)
			MobService.hit(model, player, tick)
		end)
	end
end

-- after a plain or charged blow reached an enemy. left: the share of its health before it
function RelicService.blow(
	player: Player,
	character: Progression.Profile,
	model: Model,
	damage: number,
	left: number,
	ender: boolean,
	charged: boolean,
	from: Vector3
)
	local kind, rank = carried(character)
	local set = Gear.of(character.weapon.id)
	if kind == "" and not (set and Gear.live(set.id)) then
		return
	end
	local foe = against(player, model)
	local count = Relic.chain(foe.chain, os.clock())
	local blow = { count = count, ender = ender, heavy = ender or charged, unhurt = left >= 1 }
	local does: Relic.Effects = if kind == "" then {} else Relic.blow(kind, rank, blow)
	-- the set of a boss weapon works beside the relic it may carry, the stronger of the two where both do one thing
	for trait, value in Gear.blow(character.weapon.id, blow) :: { [string]: number } do
		(does :: any)[trait] = math.max((does :: any)[trait] or 0, value)
	end
	if does.root and os.clock() - foe.rooted >= Relic.ROOT_EVERY then
		foe.rooted = os.clock()
		MobService.shove(model, from, 0, does.root)
	end
	if does.bleed then
		bleed(player, model, damage * does.bleed)
	end
	if does.push then
		MobService.shove(model, from, -does.push, 0)
	end
	for _, stat in { "slow", "weaken", "expose" } do
		local amount = (does :: any)[stat]
		if amount then
			StatusService.apply(model, stat, amount, (Relic.TIMES :: any)[stat])
		end
	end
end

function RelicService.parried(player: Player, model: Model, from: Vector3)
	local kind, rank = carried(PlayerData.get(player))
	if kind == "" then
		return
	end
	local does = Relic.parried(kind, rank)
	if does.root then
		local foe = against(player, model)
		if os.clock() - foe.rooted >= Relic.ROOT_EVERY then
			foe.rooted = os.clock()
			MobService.shove(model, from, 0, does.root)
		end
	end
	if does.armor and player.Character then
		StatusService.apply(player.Character, "armor", does.armor, Relic.TIMES.armor)
	end
end

function RelicService.killed(player: Player)
	local kind, rank = carried(PlayerData.get(player))
	local body = player.Character
	local hum = body and body:FindFirstChildOfClass("Humanoid")
	if kind == "" or not body or not hum or hum.Health <= 0 then
		return
	end
	local does = Relic.killed(kind, rank)
	if does.heal then
		hum.Health = math.min(hum.MaxHealth, hum.Health + hum.MaxHealth * does.heal)
	end
	if does.speed then
		StatusService.apply(body, "speed", does.speed, Relic.TIMES.speed)
	end
end

Players.PlayerRemoving:Connect(function(player)
	foes[player] = nil
end)

return RelicService
