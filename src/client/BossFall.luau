--!strict
-- whether a boss is dying close by. Hints, news and the card of the victory ask here and wait, so that nothing lies over
-- its end. BossScene begins it, MobEnd says when it is gone
local BossFall = {}
local till = 0

function BossFall.begin(seconds: number)
	till = math.max(till, os.clock() + seconds)
end

function BossFall.over()
	till = 0
end

function BossFall.busy(): boolean
	return os.clock() < till
end

return BossFall
