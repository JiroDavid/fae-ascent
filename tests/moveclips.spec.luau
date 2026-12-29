-- the generated movement clips keep the promises the game code leans on. How they are made and what is measured before
-- they are written: docs/combat/AUTHORING.md, art/combat/moves.py
local Clip = require("../src/shared/Rules/Clip")
local MoveSet = require("../src/shared/Data/MoveSet")

local FILES: { [string]: any } = {
	base = require("../src/shared/Data/Clips/movement"),
	more = require("../src/shared/Data/Clips/movement_more"),
	wall = require("../src/shared/Data/Clips/movement_wall"),
}
for size, clips in require("../src/shared/Data/Clips/movement_weapons") :: any do
	FILES[size] = clips
end

local function each(check: (string, any) -> ())
	for file, clips in FILES do
		for name, raw in clips do
			check(`{file}/{name}`, raw)
		end
	end
end

return {
	["every clip decodes, and its marks, windows and contacts lie inside it"] = function()
		each(function(name, raw)
			local clip = Clip.decode(raw)
			assert(clip.length > 0.1 and clip.joints.Root and clip.root, name)
			for mark, t in raw.marks do
				assert(t >= 0 and t <= raw.length + 1e-3, `{name} {mark}`)
			end
			for _, list in { raw.windows or {}, raw.contacts or {} } do
				for _, w in list do
					assert(w.from >= 0 and w.to >= w.from and w.to <= raw.length + 1e-3, name)
				end
			end
		end)
	end,
	["a window says where the contact is, and the way starts at nothing"] = function()
		each(function(name, raw)
			for _, w in raw.windows or {} do
				assert((w.target == "hand" or w.target == "foot") and #w.at == 3, name)
			end
			local first = raw.travel and raw.travel[1]
			assert(not first or (first[1] == 0 and first[2] == 0 and first[3] == 0 and first[4] == 0), name)
		end)
	end,
	["everything the game asks for that is on the list is drawn"] = function()
		for name in MoveSet.moves do
			-- these two borrow hop, see MoveSampler
			assert(
				FILES.base[name] or FILES.more[name] or FILES.wall[name] or name == "hop_l" or name == "hop_far",
				name
			)
		end
	end,
	["the sizes of weapon have their own land, mantle and rolls"] = function()
		for _, size in { "light", "long", "heavy" } do
			for _, name in { "land", "mantle", "roll_f", "roll_b", "roll_l", "roll_r" } do
				assert(FILES[size][name], `{size} {name}`)
			end
			assert(FILES[size].mantle.length >= 0.3 and FILES[size].mantle.length <= 0.4, size)
		end
		assert(math.abs(FILES.base.vault_l.length - 0.25) < 1e-3 and math.abs(FILES.base.vault_r.length - 0.25) < 1e-3)
	end,
}
