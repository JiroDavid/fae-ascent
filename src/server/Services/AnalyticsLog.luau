--!strict
-- only published servers record these, so every call is allowed to fail quietly
local AnalyticsService = game:GetService("AnalyticsService")

local STEPS =
	{ "join", "accept first quest", "first hit", "first kill", "level 2", "first craft", "first gather", "reach gate" }

local AnalyticsLog = {}

function AnalyticsLog.step(player: Player, name: string)
	local index = table.find(STEPS, name)
	if index then
		pcall(function()
			AnalyticsService:LogOnboardingFunnelStepEvent(player, index, name)
		end)
	end
end

function AnalyticsLog.coins(player: Player, delta: number, balance: number, source: string)
	if delta == 0 then
		return
	end
	local flow = if delta > 0 then Enum.AnalyticsEconomyFlowType.Source else Enum.AnalyticsEconomyFlowType.Sink
	pcall(function()
		AnalyticsService:LogEconomyEvent(
			player,
			flow,
			"Coins",
			math.abs(delta),
			balance,
			Enum.AnalyticsEconomyTransactionType.Gameplay.Name,
			source
		)
	end)
end

return AnalyticsLog
