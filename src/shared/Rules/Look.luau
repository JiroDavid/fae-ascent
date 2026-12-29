--!strict
-- what a character looks like: outfit, hair, what hangs on the belt and the light in the blade. Outfit and hair are saved
-- by name, so the list can grow and change its order; belt and temper are the ids of their items
local Items = require("../Data/Items")
local Keepsakes = require("../Data/Keepsakes")
local Outfits = require("../Data/Outfits") :: any
local Progression = require("./Progression")

type Entry = { name: string, item: string? }
local LISTS: { [string]: { key: string, list: { Entry } } } = {
	Outfit = { key = "outfit", list = Outfits.outfits },
	Hair = { key = "hair", list = Outfits.hairs },
}

local Look = {}

-- some outfits have to be bought first
local function has(p: Progression.Profile, entry: Entry): boolean
	return entry.item == nil or (p.inventory[entry.item] or 0) > 0
end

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
	if not row or not entry or not has(p, entry) then
		return false
	end
	(p.look :: any)[row.key] = entry.name
	return true
end

-- the next one in the list that is his to wear, side is 1 or -1
function Look.step(p: Progression.Profile, kind: string, side: number): number
	local list, i = LISTS[kind].list, Look.index(p, kind)
	repeat
		i = (i - 1 + side) % #list + 1
	until has(p, list[i])
	return i
end

local function outfitOf(id: string): string?
	for _, entry in LISTS.Outfit.list do
		if entry.item == id then
			return entry.name
		end
	end
	return nil
end

function Look.worn(p: Progression.Profile, id: string): boolean
	local item = Items[id]
	if not item then
		return false
	elseif item.kind == "outfit" then
		return p.look.outfit == outfitOf(id)
	end
	return (item.kind == "belt" and p.look.belt == id) or (item.kind == "temper" and p.look.temper == id)
end

-- puts a keepsake on, or takes it off when it is on already. id comes from a remote. Answers with its kind
function Look.wear(p: Progression.Profile, id: unknown): string?
	local item = if type(id) == "string" then Items[id] else nil
	if not item or (p.inventory[id :: string] or 0) < 1 then
		return nil
	end
	local off, name = Look.worn(p, id :: string), id :: string
	if item.kind == "outfit" then
		p.look.outfit = if off then "" else outfitOf(name) or ""
	elseif item.kind == "belt" then
		p.look.belt = if off then "" else name
	elseif item.kind == "temper" then
		p.look.temper = if off then "" else name
	else
		return nil
	end
	return item.kind
end

-- the armour everybody sees on him. An outfit that was bought or found covers it, its numbers stay (Stats.of)
function Look.armour(p: Progression.Profile): string?
	local item = Items[p.armour]
	if not item or item.kind ~= "armour" or (p.inventory[p.armour] or 0) < 1 then
		return nil
	end
	local outfit = LISTS.Outfit.list[Look.index(p, "Outfit")]
	return if outfit.item and has(p, outfit) then nil else p.armour
end

-- the light in the blade, nil for the one of the race
function Look.hue(p: Progression.Profile): { number }?
	return if (p.inventory[p.look.temper] or 0) > 0 then Keepsakes.tempers[p.look.temper] else nil
end

-- the weapon in hand is called by the name it was given
function Look.weaponName(p: Progression.Profile): string?
	local temper, held = Items[p.look.temper], Items[p.weapon.id]
	return if held and temper and Look.hue(p) then temper.name elseif held then held.name else nil
end

return Look
