--!strict
-- whose turn it is to attack a player, so a group does not strike all at once
local Turns = {}

-- how many may be busy attacking one player with each class of attack, and how far apart their blows land
-- (docs/combat/QUALITY_BAR.md, rule 13)
Turns.MOST = { light = 1, heavy = 1, ranged = 2 } :: { [string]: number }
Turns.GAP = 0.4

type Turn = { who: any, class: string, blow: number, last: number, til: number }
export type Book = { [any]: { Turn } }

local function open(book: Book, target: any, now: number): { Turn }
	local turns = book[target] or {}
	for i = #turns, 1, -1 do
		if turns[i].til <= now then
			table.remove(turns, i)
		end
	end
	book[target] = if #turns > 0 then turns else nil
	return turns
end

-- may this one attack now, its blows landing from blow to last?
function Turns.free(book: Book, target: any, who: any, class: string, blow: number, now: number, last: number?): boolean
	local turns = open(book, target, now)
	local same, over = 0, last or blow
	for _, turn in turns do
		if turn.who == who or (blow < turn.last + Turns.GAP and over > turn.blow - Turns.GAP) then
			return false
		end
		same += if turn.class == class then 1 else 0
	end
	return same < Turns.MOST[class]
end

function Turns.take(book: Book, target: any, who: any, class: string, blow: number, now: number, last: number?)
	local turns = open(book, target, now)
	-- a turn that nobody ends runs out a second later
	table.insert(turns, { who = who, class = class, blow = blow, last = last or blow, til = (last or blow) + 1 })
	book[target] = turns
end

function Turns.ask(book: Book, target: any, who: any, class: string, blow: number, now: number, last: number?): boolean
	if not Turns.free(book, target, who, class, blow, now, last) then
		return false
	end
	Turns.take(book, target, who, class, blow, now, last)
	return true
end

-- which of the three an attack counts as
function Turns.class(attack: { style: string, blow: string }): string
	return if attack.style == "ranged" then "ranged" else attack.blow
end

-- its attack is over or was broken off
function Turns.done(book: Book, who: any)
	for target, turns in book do
		for i = #turns, 1, -1 do
			if turns[i].who == who then
				table.remove(turns, i)
			end
		end
		if #turns == 0 then
			book[target] = nil
		end
	end
end

return Turns
