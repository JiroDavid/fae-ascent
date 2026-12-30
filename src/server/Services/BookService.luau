--!strict
-- the server's side of the Tally (Rules/Book): counts defeats, rolls the relic, takes the pin and what he wears. Only with
-- Features.Book
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Features = require(ReplicatedStorage.Shared.Features)
local Net = require(ReplicatedStorage.Shared.Net)
local Book = require(ReplicatedStorage.Shared.Rules.Book)
local Progression = require(ReplicatedStorage.Shared.Rules.Progression)
local RateLimit = require(ReplicatedStorage.Shared.Rules.RateLimit)
local Relic = require(ReplicatedStorage.Shared.Rules.Relic)
local CharacterService = require(script.Parent.CharacterService)
local PlayerData = require(script.Parent.PlayerDataService)
local RelicService = require(script.Parent.RelicService)

local BookService = {}

local function dice(): number
	return math.random()
end

-- called for everybody who is paid for a defeat, right after the reward. at: the ground under the body
function BookService.kill(
	player: Player,
	character: Progression.Profile,
	kind: string,
	fallen: { [string]: number },
	at: Vector3
)
	if not Features.Book then
		return
	end
	-- lab only, for filming: workspace:SetAttribute("LabPrize", true) makes the next prize certain
	local force = Features.Lab and workspace:GetAttribute("LabPrize") == true
	RelicService.killed(player)
	local find, new = Book.kill(character, kind, fallen, dice, force)
	if find then
		if force then
			workspace:SetAttribute("LabPrize", nil)
		end
		Net.event("BookFind"):FireClient(player, at, find.relic, find.rank, find.chance, find.tries)
		CharacterService.refresh(player, true)
	end
	if new then
		Net.event("BookNews"):FireClient(player, "page", kind)
	end
end

function BookService.start()
	Net.event("BookFind")
	Net.event("BookNews")
	local requests: { [Player]: { number } } = {}
	Players.PlayerRemoving:Connect(function(player)
		requests[player] = nil
	end)
	Net.event("BookPin").OnServerEvent:Connect(function(player: Player, id: unknown)
		local times = requests[player] or {}
		requests[player] = times
		local character = PlayerData.get(player)
		if character and RateLimit.allow(times, os.clock(), 5, 1) and Book.pin(character, id) then
			PlayerData.changed(player)
		end
	end)
	Net.event("BookWear").OnServerEvent:Connect(function(player: Player, kind: unknown)
		local times = requests[player] or {}
		requests[player] = times
		local character = PlayerData.get(player)
		if character and RateLimit.allow(times, os.clock(), 5, 1) and Relic.wear(character, kind) then
			PlayerData.changed(player)
			CharacterService.refresh(player, true)
		end
	end)
end

return BookService
