-- where the finisher camera stands: lune run art/combat/shot.luau undra small wolf [left]
-- six numbers, the lens and the point it looks at, in the space of the pair. Reads the exported clips
local process = require("@lune/process")

local Clip = require("../../src/shared/Rules/Clip")
local FinisherMoves = require("../../src/shared/Data/FinisherMoves")
local FinisherShot = require("../../src/shared/Rules/FinisherShot")
local MobClip = require("../../src/shared/Rules/MobClip")
local MobRigIndex = require("../../src/shared/Data/MobRigIndex")
local Mobs = require("../../src/shared/Data/Mobs")

local race, class, kind, way = table.unpack(process.args)
local entry = FinisherMoves.races[race][class]
local set = (require :: any)(`../../src/shared/Data/FinisherClips/{race}`)[class]
kind = if kind and kind ~= "" then kind else entry.made
local data, raw = Mobs[kind], set.victims[kind]
local scene = FinisherShot.scene(
	entry.beats,
	Clip.decode(set.attackers and set.attackers[kind] or set.attacker),
	function(t)
		local p = FinisherShot.mark(entry, data, Mobs[entry.made], t)
		return { p[1], p[2] + 3, p[3] }
	end,
	{
		stand = data.stand,
		radius = data.radius,
		height = data.height,
		throw = 12,
		rig = MobRigIndex[kind],
		clip = raw and MobClip.decode(raw),
		keys = entry.victim,
	}
)
local shots = FinisherShot.list(scene, 16 / 9, if way == "left" then -1 else 1, false)
local shot = assert(shots[1], "no shot")
local r = FinisherShot.report(scene, shot, 16 / 9)
print(table.concat(shot.from, " "), table.concat(shot.look, " "))
print(`clear {r.clear} inside {r.inside} hidden {r.hidden}, {#shots} places`)
