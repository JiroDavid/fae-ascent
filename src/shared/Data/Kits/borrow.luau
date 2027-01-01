--!strict
-- a kit for a weapon that has no moves of its own yet: the moves of a race's kit under new ids, with that race's clips,
-- numbers and timeline, without its effects and without what only that race may do (heals, shields, curses, shadows).
-- A move is made its own by naming fields in `moves`; a drawn clip is taken as soon as it is there, see
-- docs/combat/WEAPON_TYPES.md
local Borrow = {}

-- what belongs to the race the moves come from and not to the weapon
local THEIRS = {
	"element",
	"burn",
	"heal",
	"drain",
	"team",
	"shield",
	"guard",
	"buffs",
	"curses",
	"linger",
	"stack",
	"grantsOn",
}

export type Spec = {
	-- the kit borrowed from, its name and itself
	from: string,
	kit: any,
	weapon: string,
	-- only this race fights with it as a kit, left out for a shared weapon
	race: string?,
	-- fields the weapon does not take over, besides those of the race
	drop: { string }?,
	moves: { [string]: any },
}

function Borrow.kit(spec: Spec): any
	local source = spec.kit
	-- <weapon>_air1 is already the plain jump attack of the weapon, so the kit's two are <weapon>_jump1 and _jump2
	local function renamed(id: string): string
		return spec.weapon .. (string.gsub(string.sub(id, #spec.from + 1), "^_air", "_jump"))
	end
	local moves = {}
	for id, move in source.moves do
		local own = table.clone(move)
		for _, field in THEIRS do
			own[field] = nil
		end
		for _, field in spec.drop or {} do
			own[field] = nil
		end
		local timeline = {}
		for i, event in move.timeline do
			local one = table.clone(event)
			one.fx = nil
			timeline[i] = one
		end
		own.timeline = timeline
		local name = renamed(id)
		for field, value in spec.moves[string.sub(name, #spec.weapon + 2)] or {} do
			own[field] = value
		end
		moves[name] = own
	end
	local function all(list: { string }): { string }
		local out = {}
		for i, id in list do
			out[i] = renamed(id)
		end
		return out
	end
	local slots = {}
	for key, id in source.slots do
		slots[key] = renamed(id)
	end
	return {
		weapon = spec.weapon,
		race = spec.race,
		stand = spec.from,
		combo = all(source.combo),
		air = all(source.air),
		slots = slots,
		moves = moves,
	}
end

return Borrow
