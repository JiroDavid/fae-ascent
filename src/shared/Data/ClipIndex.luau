--!strict
-- every race's animations in one place, decoded the first time they are asked for
-- the files in Data/Clips are written by art/combat/author.py and never by hand
local Clip = require("../Rules/Clip")
local KitIndex = require("./KitIndex")

local raw: { [string]: { [string]: Clip.Raw } } = {
	cindren = require("./Clips/cindren") :: any,
	felyn = require("./Clips/felyn") :: any,
	forgekin = require("./Clips/forgekin") :: any,
	melodin = require("./Clips/melodin") :: any,
	noxling = require("./Clips/noxling") :: any,
	terran = require("./Clips/terran") :: any,
	umbral = require("./Clips/umbral") :: any,
	undra = require("./Clips/undra") :: any,
	zephyrin = require("./Clips/zephyrin") :: any,
}
local decoded: { [Clip.Raw]: Clip.Clip } = {}

local ClipIndex = { raw = raw }

-- nothing until the clip has been drawn and exported
function ClipIndex.get(race: string?, name: string?): Clip.Clip?
	-- a borrowed kit has the clips of the one it borrows from
	local kit = KitIndex.extra[race or ""]
	local own = raw[race or ""] or raw[kit and kit.stand or ""]
	local found = own and own[name or ""]
	if not found then
		return nil
	end
	local clip = decoded[found]
	if not clip then
		clip = Clip.decode(found)
		decoded[found] = clip
	end
	return clip
end

return ClipIndex
