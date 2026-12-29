--!strict
-- whose turn it is to attack a player, so a group does not strike all at once
local Turns = {}

-- how many may be busy attacking one player with each class of attack, and how far apart their blows land
-- (docs/combat/QUALITY_BAR.md, rule 13)
Turns.MOST = { light = 1, heavy = 1, ranged = 2 } :: { [string]: number }
Turns.GAP = 0.4

type Turn = { who: any, class: string, blow: number, til: number }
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

-- blow is when the first blow would land. A turn that nobody ends runs out a second later
function Turns.ask(book: Book, target: any, who: any, class: string, blow: number, now: number): boolean
	local turns = open(book, target, now)
	local same = 0
	for _, turn in turns do
		if turn.who == who or math.abs(turn.blow - blow) < Turns.GAP then
			return false
		end
		same += if turn.class == class then 1 else 0
	end
	if same >= Turns.MOST[class] then
		return false
	end
	table.insert(turns, { who = who, class = class, blow = blow, til = blow + 1 })
	book[target] = turns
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
