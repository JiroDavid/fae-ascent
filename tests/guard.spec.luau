-- every weapon's guard and its perfect block, on the server's clock
local Guard = require("../src/shared/Rules/Guard")
local Items = require("../src/shared/Data/Items")
local Races = require("../src/shared/Data/Races")

local shield = Guard.SPECS.sword_shield

local function raised(at: number): Guard.State
	local state: Guard.State = {}
	Guard.raise(state, at)
	return state
end

return {
	["every weapon of every race and tier can guard"] = function()
		for id, item in Items do
			assert(item.kind ~= "weapon" or Guard.of(item.weaponType), `{id} has no guard`)
		end
		for name, race in Races do
			assert(Guard.of(Items[race.training].weaponType), name)
		end
		assert(Guard.of(nil) == nil and Guard.of("") == nil)
	end,
	["a shield covers longest and best, the others have a tighter window"] = function()
		for weapon, spec in Guard.SPECS do
			assert(spec.through > 0 and spec.through < 1, weapon)
			assert(spec.perfect > Guard.CLAMP and spec.perfect <= shield.perfect and spec.hold > spec.perfect, weapon)
			if weapon ~= "sword_shield" then
				assert(spec.through > shield.through and spec.hold <= 1, weapon)
				assert(spec.perfect < shield.perfect and spec.front >= shield.front, weapon)
			end
		end
	end,
	["a fresh press is perfect, then only blocks, then a short guard is gone"] = function()
		local spec = Guard.SPECS.blade
		local state = raised(10)
		assert(Guard.judge(spec, state, 10) == "perfect")
		assert(Guard.judge(spec, state, 10 + spec.perfect - 0.01) == "perfect")
		assert(Guard.judge(spec, state, 10 + spec.perfect + 0.01) == "blocked")
		assert(Guard.judge(spec, state, 10 + spec.hold + 0.01) == nil)
		assert(Guard.judge(shield, state, 60) == "blocked", "a shield can be held for ever")
	end,
	["a press after the blow does not count, one before it does even when let go since"] = function()
		local state = raised(10)
		assert(Guard.judge(shield, state, 9.99) == nil)
		Guard.lower(state, 10.05)
		assert(Guard.judge(shield, state, 10.04) == "perfect" and Guard.judge(shield, state, 10.06) == nil)
	end,
	["tapping is never perfect and does not renew a short guard"] = function()
		local spec = Guard.SPECS.dual_blades
		local state = raised(10)
		for i = 1, 6 do
			Guard.lower(state, 10 + i * 0.2 - 0.05)
			Guard.raise(state, 10 + i * 0.2)
			assert(Guard.judge(spec, state, 10 + i * 0.2 + 0.01) ~= "perfect", `tap {i}`)
		end
		assert(Guard.judge(spec, state, 11.21) == nil, "tapping kept a short guard up")
		Guard.lower(state, 11.3)
		Guard.raise(state, 12.5)
		assert(Guard.judge(spec, state, 12.51) == "perfect", "rested, it is fresh again")
	end,
	["a second press while it is up changes nothing"] = function()
		local state = raised(10)
		Guard.raise(state, 11)
		assert(state.from == 10 and Guard.judge(shield, state, 11.01) == "blocked")
	end,
	["a client can claim a press only a moment before it arrived, and never later"] = function()
		assert(Guard.stamp(99.95, 100) == 99.95)
		assert(Guard.stamp(50, 100) == 100 - Guard.CLAMP)
		assert(Guard.stamp(200, 100) == 100)
		assert(Guard.stamp(math.huge, 100) == 100 and Guard.stamp(-math.huge, 100) == 100 - Guard.CLAMP)
		assert(Guard.stamp(0 / 0, 100) == 100 and Guard.stamp("99", 100) == 100 and Guard.stamp(nil, 100) == 100)
		assert(Guard.CLAMP <= 0.15)
		assert(Guard.grace(0) <= 0.02 and Guard.grace(5) == Guard.CLAMP)
		assert(Guard.grace(0.1) > 0.05, "a press from a 100 ms line arrives inside the wait")
		-- the earliest claim does not make the window longer: it is counted from the claim
		local state = raised(Guard.stamp(0, 100))
		assert(Guard.judge(shield, state, 100 - Guard.CLAMP + shield.perfect + 0.01) == "blocked")
	end,
}
