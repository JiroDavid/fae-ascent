local MoveSet = require("../src/shared/Data/MoveSet")
local WeaponTypes = require("../src/shared/Data/WeaponTypes")

local LISTED = {
	"jump_l",
	"jump_r",
	"rise",
	"fall",
	"land",
	"land_run",
	"land_heavy",
	"hang_in",
	"hang_idle",
	"mantle",
	"vault_l",
	"vault_r",
	"hop",
	"hop_l",
	"hop_far",
	"hop_land",
	"push_off",
	"roll_f",
	"roll_b",
	"roll_l",
	"roll_r",
	"double_jump",
	"crouch_up",
	"sprint_start",
	"sprint_stop",
	"turn_180",
	"dash",
	"glide",
	"wall_run_l",
	"wall_run_r",
	"wall_up",
}

return {
	["every movement clip on the list has a length and a stand-in"] = function()
		for _, name in LISTED do
			local spec = assert(MoveSet.moves[name], name)
			local keys = spec.stand.keys
			assert(math.abs(spec.stand.duration - spec.length) < 1e-6, name)
			assert(keys[1].t == 0 and math.abs(keys[#keys].t - spec.length) < 1e-6, name)
			for i, key in keys do
				assert(i == 1 or key.t > keys[i - 1].t, name)
				assert(#key.body == 6 and #key.chest == 3 and key.right[2] and key.left[2] and key.grip, name)
				assert(#key.rightFoot >= 3 and #key.leftFoot >= 3, name)
				assert(math.abs(key.body[1]) <= 2.5 and math.abs(key.body[3]) <= 2.5, name)
			end
		end
	end,
	["windows run forward and end inside the move"] = function()
		for name, spec in MoveSet.moves do
			local last = 0
			for _, w in spec.windows or {} do
				assert(w.from >= last and w.to > w.from and w.to <= spec.length + 1e-6, name)
				assert(not w.rise or (w.rise > w.from and w.rise <= w.to), name)
				assert(not w.cross or (w.cross >= w.from and w.cross < w.to), name)
				last = w.to
			end
		end
	end,
	["lip to standing takes 0.30 to 0.40 seconds, a vault 0.25"] = function()
		local mantle = MoveSet.moves.mantle
		assert(mantle.length >= 0.3 and mantle.length <= 0.4 and MoveSet.moves.vault_l.length == 0.25)
	end,
	["every weapon has a size"] = function()
		local sized = {}
		for _, types in MoveSet.SIZES do
			for _, id in types do
				assert(not sized[id], id)
				sized[id] = true
			end
		end
		for id in WeaponTypes do
			assert(sized[id], id)
		end
	end,
	["drawn movement clips have names the game asks for"] = function()
		local files = {
			require("../src/shared/Data/Clips/movement") :: any,
			require("../src/shared/Data/Clips/movement_more") :: any,
			require("../src/shared/Data/Clips/movement_wall") :: any,
		}
		for _, clips in files do
			for name in clips do
				assert(MoveSet.moves[name], name)
			end
		end
	end,
}
