--!strict
local Items = require("../Data/Items")
local Progression = require("./Progression")

local Inventory = {}

local function valid(id: string, n: number): boolean
	return Items[id] ~= nil and n >= 1 and n % 1 == 0 and n < math.huge
end

function Inventory.count(p: Progression.Profile, id: string): number
	return p.inventory[id] or 0
end

function Inventory.add(p: Progression.Profile, id: string, n: number): boolean
	if not valid(id, n) then
		return false
	end
	p.inventory[id] = Inventory.count(p, id) + n
	return true
end

function Inventory.remove(p: Progression.Profile, id: string, n: number): boolean
	local held = Inventory.count(p, id)
	if not valid(id, n) or held < n then
		return false
	end
	p.inventory[id] = if held > n then held - n else nil
	return true
end

return Inventory
