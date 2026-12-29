--!strict
-- what works on yourself for a while, for the small stones over the health bar: a drink that lasts for a hunt, what your
-- own skills and your friends' put on you, the guard and a shield
local Items = require("../Data/Items")
local Boon = require("./Boon")
local HudLayout = require("./HudLayout")
local Progression = require("./Progression")
local Status = require("./Status")

export type Entry = {
	id: string,
	name: string,
	-- an item to show, or else a drawing of UiGlyph
	item: string?,
	glyph: string,
	-- short, for the corner of the stone: a plain number counts enemies, "6s" seconds
	left: string,
	words: string,
}

local Lasting = {}

Lasting.MOST = HudLayout.LASTING_MOST
-- Rules/Combat pays the guard of a skill out as this share
local GUARD = 40

local items: { [string]: string } = {}
for id, item in Items do
	if item.boon then
		items[item.boon] = id
	end
end

local STATS = {
	{ stat = "damage", name = "Strength", glyph = "greatsword", words = "%d%% more damage" },
	{ stat = "haste", name = "Haste", glyph = "daggers", words = "Combos %d%% faster" },
	{ stat = "armor", name = "Armour", glyph = "coat", words = "%d%% less damage taken" },
	{ stat = "speed", name = "Swiftness", glyph = "dash", words = "%d%% faster on foot" },
}

local function seconds(ends: number, now: number): string
	return `{math.ceil(ends - now)}s`
end

-- `body` reads an attribute of the character, `player` one of the player
function Lasting.list(
	p: Progression.Profile?,
	body: (string) -> unknown,
	player: (string) -> unknown,
	now: number
): { Entry }
	local out: { Entry } = {}
	local boon, left = nil, 0
	if p then
		boon, left = Boon.of(p)
	end
	if p and p.boon and boon then
		local item = items[p.boon.id]
		table.insert(out, {
			id = p.boon.id,
			name = if item then Items[item].name else "A round for the house",
			item = item,
			glyph = "cup",
			left = tostring(left),
			words = `{boon.words}, for {left} more {if left == 1 then "enemy" else "enemies"} or one boss`,
		})
	end
	for _, row in STATS do
		local amountKey, endsKey = Status.key(row.stat)
		local ends = body(endsKey) :: number?
		local amount = Status.value(body(amountKey) :: number?, ends, now)
		if amount > 0 and ends then
			table.insert(out, {
				id = row.stat,
				name = row.name,
				glyph = row.glyph,
				left = seconds(ends, now),
				words = string.format(row.words, math.round(amount * 100)),
			})
		end
	end
	local guard = player("GuardUntil") :: number?
	if guard and guard > now then
		table.insert(out, {
			id = "guard",
			name = "Guard",
			glyph = "sword_shield",
			left = seconds(guard, now),
			words = `{GUARD}% less damage taken`,
		})
	end
	local shield, till = (body("Shield") or 0) :: number, body("ShieldUntil") :: number?
	if shield > 0 and till and till > now then
		table.insert(out, {
			id = "shield",
			name = "Shield",
			glyph = "wall",
			left = seconds(till, now),
			words = `Soaks up {math.ceil(shield)} more damage`,
		})
	end
	while #out > Lasting.MOST do
		table.remove(out)
	end
	return out
end

return Lasting
