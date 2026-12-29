--!strict
-- how often a player may ask for something in a fight. Far above what hands can do, far below what a script can send
local RateLimit = require("./RateLimit")

local Limits = {}

-- requests, and the seconds they are counted over
Limits.RULES = {
	UseMove = { 20, 1 },
	Charge = { 12, 1 },
	Block = { 12, 1 },
	-- a whole pack that falls at once leaves dozens of orbs
	CollectOrb = { 80, 1 },
} :: { [string]: { number } }

export type Book = { [string]: { number } }

function Limits.allow(book: Book, name: string, now: number): boolean
	local rule = Limits.RULES[name]
	local times = book[name] or {}
	book[name] = times
	return RateLimit.allow(times, now, rule[1], rule[2])
end

return Limits
