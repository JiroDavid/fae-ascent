local Imbue = require("../src/shared/Rules/Imbue")
local Items = require("../src/shared/Data/Items")
local KitIndex = require("../src/shared/Data/KitIndex")
local Moves = require("../src/shared/Data/Moves")
local SoundLibrary = require("../src/shared/Data/SoundLibrary")

return {
	["every weapon shows the element of its race, whatever it is made of"] = function()
		for _, item in Items do
			if item.kind == "weapon" then
				assert(not Imbue.plain(Imbue.make(item.tier, false, item.weaponType), Moves.cindren_m1_1), item.name)
			end
		end
	end,
	["a plain weapon keeps its combo and jump attacks plain, every ability keeps its element"] = function()
		for race, kit in KitIndex.kits do
			for _, list in { kit.combo, kit.air } do
				for _, id in list do
					assert(Imbue.plain("wood", Moves[id]), `{race} {id}`)
					assert(not Imbue.plain("element", Moves[id]), `{race} {id}`)
				end
			end
			for _, id in kit.slots do
				assert(not Imbue.plain("wood", Moves[id]), `{race} {id}`)
			end
		end
	end,
	["a body without a mark keeps its effects"] = function()
		assert(not Imbue.plain(nil, nil))
	end,
	["every weapon has a voice for swings, blows and slams"] = function()
		for _, item in Items do
			if item.kind == "weapon" then
				local cues = SoundLibrary[Imbue.voice(Imbue.make(item.tier, false), item.weaponType)]
				for _, cue in
					{ "swing_light", "swing_medium", "swing_heavy", "hit_light", "hit_heavy", "hit_finisher", "slam" }
				do
					assert(cues[cue], item.name)
				end
			end
		end
	end,
}
