-- hands the sound map to listen.py: lune run art/sfx/map.luau
local serde = require("@lune/serde")
local stdio = require("@lune/stdio")
local Races = require("../../src/shared/Data/Races")
local SoundMap = require("../../src/shared/Data/SoundMap")
local SoundRules = require("../../src/shared/Rules/SoundRules")

local out = { lead = SoundMap.LEAD, bus = SoundMap.BUSES.World, races = {} }
for race in Races do
	local cues = {}
	for id, cue in SoundMap.CUES do
		cues[id] = SoundRules.layers(cue, { race = race, kind = "oni" })
	end
	out.races[race] = cues
end
stdio.write(serde.encode("json", out))
