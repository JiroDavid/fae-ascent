--!strict
-- local ground mist as soft particle cards. There is no local volumetric fog in the engine, so this is the substitute;
-- every card is overdraw, so the number alive at once is capped per Graphics level
local Mist = {}

export type Kind = { size: number, cards: number, life: number, clear: number, height: number }

Mist.KINDS = {
	water = { size = 24, cards = 3, life = 14, clear = 0.9, height = 2 },
	forest = { size = 20, cards = 3, life = 16, clear = 0.92, height = 3 },
	infected = { size = 16, cards = 4, life = 12, clear = 0.86, height = 2 },
} :: { [string]: Kind }

-- particles alive at once
Mist.CAP = { High = 48, Medium = 24, Low = 0 } :: { [string]: number }
Mist.CELL = 40
Mist.REACH = 130
-- closer than this a card would fill the screen
Mist.NEAR = 26

export type Cell = { key: string, kind: string, distance: number }

-- the nearest cells that fit under the level's cap, nearest first
function Mist.plan(cells: { Cell }, level: string): { Cell }
	local sorted = table.clone(cells)
	table.sort(sorted, function(a: Cell, b: Cell): boolean
		return if a.distance ~= b.distance then a.distance < b.distance else a.key < b.key
	end)
	local cap = Mist.CAP[level] or Mist.CAP.High
	local used = 0
	local out: { Cell } = {}
	for _, cell in sorted do
		local kind = Mist.KINDS[cell.kind]
		if kind and cell.distance >= Mist.NEAR and cell.distance <= Mist.REACH and used + kind.cards <= cap then
			used += kind.cards
			table.insert(out, cell)
		end
	end
	return out
end

-- 0..1: thickest at dawn and in the rain, thin at noon
function Mist.amount(clock: number, rain: number): number
	local function bump(at: number, wide: number): number
		local d = math.abs((clock - at + 12) % 24 - 12)
		return math.clamp(1 - d / wide, 0, 1)
	end
	local night = if clock >= 19 or clock < 5 then 0.6 else 0
	local hour = math.max(0.25, night, bump(6, 3), bump(18.5, 2.5) * 0.8)
	return math.clamp(math.max(hour, rain * 0.8), 0, 1)
end

return Mist
