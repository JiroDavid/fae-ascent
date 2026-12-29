--!strict
-- asks whether nothing can touch a player right now. The dodge roll lives in its own service, which hands its answer in
-- here with provide; MobService asks at the moment of every blow
local PlayerGuard = {}

-- now is workspace:GetServerTimeNow()
type Ask = (player: Player, now: number) -> boolean
local asks: { Ask } = {}

function PlayerGuard.provide(ask: Ask)
	table.insert(asks, ask)
end

function PlayerGuard.protected(player: Player, now: number): boolean
	for _, ask in asks do
		if ask(player, now) then
			return true
		end
	end
	return false
end

return PlayerGuard
