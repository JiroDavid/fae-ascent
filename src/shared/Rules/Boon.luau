--!strict
-- a drink that lasts for one hunt. It counts enemies, not minutes, so walking and leaving the game cost nothing
local Boons = require("../Data/Boons")
local Mobs = require("../Data/Mobs")
local Progression = require("./Progression")

local Boon = {}

-- one at a time, the newer one takes over. False when it would change nothing
function Boon.take(p: Progression.Profile, id: string): boolean
	local boon, now = Boons[id], p.boon
	if not boon or (now and now.id == id and now.left >= boon.kills) then
		return false
	end
	p.boon = { id = id, left = boon.kills }
	return true
end

function Boon.of(p: Progression.Profile): (Boons.Boon?, number)
	local now = p.boon
	local boon = now and Boons[now.id]
	return if now and now.left > 0 then boon else nil, if now then now.left else 0
end

function Boon.kill(p: Progression.Profile, mobId: string)
	local now = p.boon
	if not now then
		return
	end
	now.left -= 1
	if now.left <= 0 or (Mobs[mobId] and Mobs[mobId].boss) then
		p.boon = nil
	end
end

return Boon
