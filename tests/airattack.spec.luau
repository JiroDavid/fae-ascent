-- the jump attack: it has clips of its own, never a swing of the ground combo, and the spins of Rules/AirAttack
local fs = require("@lune/fs")
local AirAttack = require("../src/shared/Rules/AirAttack")
local KitIndex = require("../src/shared/Data/KitIndex")
local Items = require("../src/shared/Data/Items")
local Races = require("../src/shared/Data/Races")
local Loadout = require("../src/shared/Rules/Loadout")

local Clips6 = {}
for _, file in fs.readDir("src/shared/Data") do
	local part = string.match(file, "^(Clips6%a*)%.luau$")
	for name, clip in if part then (require :: any)(`../src/shared/Data/{part}`) else {} do
		Clips6[name] = clip
	end
end

local function every(run: (string, any) -> ())
	for _, list in { KitIndex.kits, KitIndex.extra } do
		for name, kit in list :: { [string]: any } do
			run(name, kit)
		end
	end
end

local function same(a: any, b: any): boolean
	if a.length ~= b.length then
		return false
	end
	for track, flat in a.tracks do
		local other = b.tracks[track]
		if not other or #other ~= #flat then
			return false
		end
		for i, v in flat do
			if other[i] ~= v then
				return false
			end
		end
	end
	return true
end

return {
	["no race with any weapon gets a swing of the ground combo in the air"] = function()
		for race in Races do
			for id in Items do
				local combo = Loadout.combo(race, id)
				for _, air in Loadout.air(race, id) do
					assert(not table.find(combo, air), `{race} {id}: {air}`)
				end
			end
		end
	end,
	["every kit's jump attack is drawn with clips of its own"] = function()
		every(function(name, kit)
			for i, id in kit.air do
				local move = kit.moves[id]
				assert(move.clip == `air{i}`, `{id} asks for {move.clip}`)
				for _, part in move.parts or {} do
					assert(string.find(part.swing, "_air"), `{id} swings {part.swing}`)
				end
				local clip = AirAttack.clip(Clips6, name, move.clip)
				assert(clip and string.match(clip, `air{i}$`), `{id} has no clip in the air`)
				for _, one in kit.combo do
					local ground = AirAttack.clip(Clips6, name, kit.moves[one].clip)
					assert(not ground or not same(Clips6[clip], Clips6[ground]), `{id} is a copy of {one}`)
				end
			end
		end)
	end,
	["a spin of the first blow is one whole turn, done before the next blow may start"] = function()
		for name in AirAttack.spins do
			local kit = KitIndex.get(name) :: any
			assert(kit, name)
			local move = kit.moves[kit.air[1]]
			local hit = Clips6[AirAttack.clip(Clips6, name, "air1") :: string].marks.hit1
			local pitch, yaw = AirAttack.spin(name, "air1", 0, hit)
			assert(pitch == 0 and yaw == 0, name)
			local furthest = 0
			for f = 0, 120 do
				local a, b = AirAttack.spin(name, "air1", f / 60, hit)
				assert(a + b <= 0 and a + b <= furthest + 1e-9, `{name} turns back`)
				furthest = a + b
			end
			assert(math.abs(furthest + 2 * math.pi) < 1e-6, name)
			local a, b = AirAttack.spin(name, "air1", move.open, hit)
			assert(math.abs(a + b + 2 * math.pi) < 1e-6, `{name} still turns when air2 opens`)
		end
	end,
	["the greatsword goes head over heels, and nothing else of the clip does"] = function()
		local pitch, yaw = AirAttack.spin("cindren", "air1", 0.35, 0.5)
		assert(pitch < -math.pi / 2 and yaw == 0)
		for _, name in { "air2", "m1_1" } do
			local a, b = AirAttack.spin("cindren", name, 0.35, 0.5)
			assert(a == 0 and b == 0, name)
		end
	end,
}
