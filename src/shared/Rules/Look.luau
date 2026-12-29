--!strict
-- the outfit and hair of a character. They are saved by name, so the list can grow and change its order
local Outfits = require("../Data/Outfits") :: any
local Progression = require("./Progression")

local LISTS: { [string]: { key: string, list: { { name: string } } } } = {
	Outfit = { key = "outfit", list = Outfits.outfits },
	Hair = { key = "hair", list = Outfits.hairs },
}

local Look = {}

-- the place in the list, the first one for a name that is not in it any more
function Look.index(p: Progression.Profile, kind: string): number
	local row = LISTS[kind]
	local saved = (p.look :: any)[row.key]
	for i, entry in row.list do
		if entry.name == saved then
			return i
		end
	end
	return 1
end

-- kind and index come from a remote
function Look.choose(p: Progression.Profile, kind: unknown, index: unknown): boolean
	local row = if type(kind) == "string" then LISTS[kind] else nil
	local entry = if row and type(index) == "number" then row.list[index] else nil
	if not row or not entry then
		return false
	end
	(p.look :: any)[row.key] = entry.name
	return true
end

return Look
