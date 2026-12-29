-- a blunt weapon lies on a body, not in it: both bodies are played from their clips and the head of the hammer is held
-- against the skin of the enemy (art/combat/pairs.py --press measures the same on the whole meshes)
local Clip = require("../src/shared/Rules/Clip")
local Finisher = require("../src/shared/Rules/Finisher")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local FinisherShot = require("../src/shared/Rules/FinisherShot")
local MobClip = require("../src/shared/Rules/MobClip")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs")
local Points = require("./finisherpress_points")
local forgekin = require("../src/shared/Data/FinisherClips/forgekin")

local LEAD, DEEP = 1.6, 0.15
-- the head of the hammer from the grip: the block and the thorn under it { from, to }, x y z
local HEAD = {
	{ { -0.6, -0.65, -4.55 }, { 0.6, 1.25, -3.25 } },
	{ { -0.15, -1.55, -4.1 }, { 0.15, -0.65, -3.8 } },
}
local GRIP = -0.05
local CHEST = { "UpperTorso", "Top", "Chest", "Spine", "Stem2", "Body" }

type Frame = { number }
local mul, back = FinisherShot.mul, FinisherShot.back

local function point(cf: Frame, x: number, y: number, z: number): { number }
	local p = mul(cf, { x, y, z, 0, 0, 0, 1 })
	return { p[1], p[2], p[3] }
end

-- the deepest point of the skin in the head of the hammer between contact and hold
local function depth(entry, set, kind): (number, string)
	local data, raw = Mobs[kind], set.victims[kind]
	local rest = raw.marks.rest
	local clip = Clip.decode(set.attackers and set.attackers[kind] or set.attacker)
	local victim, rig = MobClip.decode(raw), MobRigIndex[kind]
	local enemy: any = { stand = data.stand, throw = 12, rig = rig, clip = victim }
	local worst, where = 0, ""
	for t = entry.beats.contact, entry.beats.hold, 1 / 30 do
		local p = FinisherShot.mark(entry, data, Mobs[entry.made], t)
		local root = { p[1], p[2] + 3, p[3], 0, 1, 0, 0 }
		local hand = FinisherShot.player(Points.joints, clip, t, root).RightHand
		local parts, squash = FinisherShot.enemy(enemy, t)
		local function middle(name)
			local cf = parts[name]
			return { cf[1] * squash[1], cf[2] * squash[2], cf[3] * squash[3] }
		end
		local chest
		for _, name in CHEST do
			if parts[name] then
				chest = middle(name)
				break
			end
		end
		local function way(x, y, z)
			local q = point(hand, x, y, z)
			return { q[1] - hand[1], q[2] - hand[2], q[3] - hand[3] }
		end
		local to = { chest[1] - hand[1], chest[2] - hand[2], chest[3] - hand[3] }
		local by = Finisher.lead(to, way(0, 0, -1), way(0, 1, 0), rest, LEAD)
		local grip = mul(
			{ hand[1] + by[1], hand[2] + by[2], hand[3] + by[3], hand[4], hand[5], hand[6], hand[7] },
			{ 0, GRIP, 0, 0, 0, 0, 1 }
		)
		local home = back(grip)
		for name, skin in Points.skin[kind] do
			local cf, at = parts[name], middle(name)
			local turn = { 0, 0, 0, cf[4], cf[5], cf[6], cf[7] }
			for i = 1, #skin, 3 do
				local q = point(turn, skin[i] * squash[1], skin[i + 1] * squash[2], skin[i + 2] * squash[3])
				q = point(home, q[1] + at[1], q[2] + at[2], q[3] + at[3])
				for _, box in HEAD do
					local d = math.huge
					for axis = 1, 3 do
						d = math.min(d, q[axis] - box[1][axis], box[2][axis] - q[axis])
					end
					if d > worst then
						worst, where = d, `{name} at {t}`
					end
				end
			end
		end
	end
	return worst, where
end

return {
	["the head of the hammer lies on every body, at most 0.15 studs in it"] = function()
		local count = 0
		for class, set in forgekin :: any do
			for kind, victim in set.victims do
				-- the witch is rammed, not struck: there the length of the haft holds it off
				if victim.marks.rest or kind == "bramble_witch" then
					local deep, where = depth(FinisherMoves.races.forgekin[class], set, kind)
					assert(deep <= DEEP, `{class} {kind}: {deep} in {where}`)
					count += 1
				end
			end
		end
		assert(count == 7, count)
	end,
	["without a mark the blade is led through the middle of the chest, as before"] = function()
		local look, up = { 0, 0, -1 }, { 0, 1, 0 }
		local off = Finisher.lead({ 0.3, -0.4, -4 }, look, up, nil, LEAD)
		assert(math.abs(off[1] - 0.3) < 1e-9 and math.abs(off[2] + 0.4) < 1e-9 and math.abs(off[3]) < 1e-9)
		off = Finisher.lead({ 3, -4, -4 }, look, up, nil, LEAD)
		assert(math.abs(off[1] - 0.96) < 1e-9 and math.abs(off[2] + 1.28) < 1e-9)
	end,
	["with a mark the hand stays that far over the chest"] = function()
		local off = Finisher.lead({ 0, -2, -4 }, { 0, 0, -1 }, { 0, 1, 0 }, 2.5, LEAD)
		assert(math.abs(off[2] - 0.5) < 1e-9 and math.abs(off[3]) < 1e-9)
	end,
}
