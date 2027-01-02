--!strict
-- when the blows of the left click land and when the next click is taken: the numbers of the anim-kit
-- (src/client/AnimKit/M1.lua), in frames, sixty a second. One click is one step of it, played at the speed it was
-- drawn in, so the server has to know the same numbers (tests/kitswing.spec holds both together).
-- A combo is as strong a second as it was with its older timing
local KitIndex = require("./KitIndex")

export type Step = { id: string, hits: { number }, cancel: number, recover: number }

local KitTimings = {}

-- by weapon: the moves in the order they are clicked, the first is step 1 of the kit
KitTimings.combos = {
	claws = {
		{ id = "felyn_m1_1", hits = { 6 }, cancel = 14, recover = 16 },
		{ id = "felyn_m1_2", hits = { 6 }, cancel = 14, recover = 16 },
		{ id = "felyn_m1_3", hits = { 7 }, cancel = 18, recover = 16 },
		{ id = "felyn_m1_4", hits = { 7, 12 }, cancel = 20, recover = 16 },
		{ id = "felyn_m1_5", hits = { 13 }, cancel = 34, recover = 16 },
	},
	dual_blades = {
		{ id = "dual_blades_m1_1", hits = { 6 }, cancel = 15, recover = 16 },
		{ id = "dual_blades_m1_2", hits = { 7 }, cancel = 16, recover = 16 },
		{ id = "dual_blades_m1_3", hits = { 7, 9 }, cancel = 18, recover = 16 },
		{ id = "dual_blades_m1_4", hits = { 7, 12 }, cancel = 20, recover = 16 },
		{ id = "dual_blades_m1_5", hits = { 11 }, cancel = 32, recover = 18 },
	},
	fan = {
		{ id = "melodin_m1_1", hits = { 8 }, cancel = 18, recover = 16 },
		{ id = "melodin_m1_2", hits = { 8 }, cancel = 18, recover = 16 },
		{ id = "melodin_m1_3", hits = { 7 }, cancel = 18, recover = 16 },
		{ id = "melodin_m1_4", hits = { 9, 16 }, cancel = 24, recover = 16 },
		{ id = "melodin_m1_5", hits = { 15 }, cancel = 36, recover = 20 },
	},
	greatsword = {
		{ id = "cindren_m1_1", hits = { 20 }, cancel = 42, recover = 16 },
		{ id = "cindren_m1_2", hits = { 19 }, cancel = 42, recover = 16 },
		{ id = "cindren_m1_3", hits = { 22 }, cancel = 44, recover = 16 },
		{ id = "cindren_m1_5", hits = { 38 }, cancel = 74, recover = 34 },
	},
	hammer = {
		{ id = "forgekin_m1_1", hits = { 21 }, cancel = 44, recover = 16 },
		{ id = "forgekin_m1_2", hits = { 19 }, cancel = 42, recover = 16 },
		{ id = "forgekin_m1_4", hits = { 19 }, cancel = 42, recover = 16 },
		{ id = "forgekin_m1_5", hits = { 20 }, cancel = 62, recover = 32 },
	},
	katana = {
		{ id = "umbral_m1_1", hits = { 7 }, cancel = 19, recover = 16 },
		{ id = "umbral_m1_2", hits = { 7 }, cancel = 18, recover = 16 },
		{ id = "umbral_m1_3", hits = { 7 }, cancel = 18, recover = 16 },
		{ id = "umbral_m1_4", hits = { 8 }, cancel = 20, recover = 16 },
		{ id = "umbral_m1_5", hits = { 15, 18 }, cancel = 34, recover = 20 },
	},
	light_greatsword = {
		{ id = "light_greatsword_m1_1", hits = { 12 }, cancel = 26, recover = 16 },
		{ id = "light_greatsword_m1_2", hits = { 11 }, cancel = 25, recover = 16 },
		{ id = "light_greatsword_m1_4", hits = { 12, 19 }, cancel = 30, recover = 16 },
		{ id = "light_greatsword_m1_3", hits = { 12 }, cancel = 26, recover = 16 },
		{ id = "light_greatsword_m1_5", hits = { 18 }, cancel = 42, recover = 24 },
	},
	rapier = {
		{ id = "zephyrin_m1_1", hits = { 6 }, cancel = 17, recover = 16 },
		{ id = "zephyrin_m1_3", hits = { 6 }, cancel = 16, recover = 16 },
		{ id = "zephyrin_m1_2", hits = { 7 }, cancel = 18, recover = 16 },
		{ id = "zephyrin_m1_4", hits = { 5, 11, 17 }, cancel = 25, recover = 16 },
		{ id = "zephyrin_m1_5", hits = { 13 }, cancel = 36, recover = 20 },
	},
	scythe = {
		{ id = "noxling_m1_1", hits = { 11 }, cancel = 24, recover = 16 },
		{ id = "noxling_m1_2", hits = { 11 }, cancel = 24, recover = 16 },
		{ id = "noxling_m1_3", hits = { 11 }, cancel = 25, recover = 16 },
		{ id = "noxling_m1_4", hits = { 11, 20 }, cancel = 30, recover = 16 },
		{ id = "noxling_m1_5", hits = { 20 }, cancel = 48, recover = 26 },
	},
	sword_shield = {
		{ id = "terran_m1_1", hits = { 9 }, cancel = 22, recover = 16 },
		{ id = "terran_m1_2", hits = { 9 }, cancel = 21, recover = 16 },
		{ id = "terran_m1_3", hits = { 11 }, cancel = 26, recover = 16 },
		{ id = "terran_m1_5", hits = { 18 }, cancel = 42, recover = 22 },
	},
	umbrella = {
		{ id = "undra_m1_1", hits = { 9 }, cancel = 22, recover = 16 },
		{ id = "undra_m1_2", hits = { 9 }, cancel = 22, recover = 16 },
		{ id = "undra_m1_3", hits = { 11 }, cancel = 26, recover = 16 },
		{ id = "undra_m1_4", hits = { 11, 17 }, cancel = 28, recover = 16 },
		{ id = "undra_m1_5", hits = { 20 }, cancel = 40, recover = 22 },
	},
	blade = {
		{ id = "blade1", hits = { 8 }, cancel = 21, recover = 16 },
		{ id = "blade5", hits = { 8 }, cancel = 20, recover = 16 },
		{ id = "blade4", hits = { 9 }, cancel = 21, recover = 16 },
		{ id = "blade6", hits = { 16 }, cancel = 38, recover = 20 },
	},
} :: { [string]: { Step } }

-- the older timing swung a hammer at this pace
local SLOWER: { [string]: number } = { hammer = 0.88 }
-- a light weapon whistles higher
local PITCH: { [string]: number } =
	{ greatsword = 0.75, hammer = 0.7, scythe = 0.8, light_greatsword = 0.9, umbrella = 0.95, rapier = 1.25, katana = 1.1, claws = 1.2, dual_blades = 1.2 }
-- damage a second no left click goes beyond, the limit tests/weapon.spec holds every weapon to
local MOST = 3.35
-- seconds the picture may stand on a blow. Longer breaks the flow of the clicks
local STOP = 0.05

local function timeline(old: { any }?, count: number, pitch: number): { any }
	local out: { any } = {}
	for i = 1, count do
		table.insert(out, { at = `hit{i}`, offset = -0.1, sound = "whoosh", pitch = pitch })
		local blow: any = { at = `hit{i}`, sound = "impact", volume = 0.35, shake = 0.3 }
		for _, event in old or {} do
			if event.at == blow.at and not event.offset and event.sound == "impact" then
				for _, field in { "pitch", "punch", "shake", "volume", "fov" } do
					blow[field] = event[field]
				end
			end
		end
		blow.stop = if count > 1 and i < count then 0.02 else STOP
		table.insert(out, blow)
	end
	return out
end

local function rate(moves: { [string]: any }, combo: { string }): number
	local damage, time = 0, 0
	for _, id in combo do
		damage += moves[id].multiplier
		time += moves[id].open or moves[id].duration * 0.6
	end
	return damage / time
end

-- old: the combo of the plain blade before. The kits still name theirs themselves
function KitTimings.fill(moves: { [string]: any }, old: { string })
	for weapon, steps in KitTimings.combos do
		local kit: any = nil
		for _, list in { KitIndex.kits, KitIndex.extra } do
			for _, one in list do
				if one.weapon == weapon then
					kit = one
				end
			end
		end
		local before = math.min(MOST, rate(moves, if kit then kit.combo else old) * (SLOWER[weapon] or 1))
		local damage, frames, ids = 0, 0, {}
		for _, step in steps do
			damage += moves[step.id].multiplier
			frames += step.cancel
			table.insert(ids, step.id)
		end
		local scale = before * frames / 60 / damage
		for _, step in steps do
			local move = moves[step.id]
			move.drawn = true
			move.multiplier *= scale
			move.hit = step.hits[1] / 60
			move.again = nil
			if #step.hits > 1 then
				local again = {}
				for i = 2, #step.hits do
					table.insert(again, step.hits[i] / 60)
				end
				move.again = again
			end
			move.open = step.cancel / 60
			move.cancel = math.min(step.cancel, step.hits[#step.hits] + 8) / 60
			move.cooldown = move.open
			move.duration = (step.cancel + step.recover) / 60
			move.timeline = timeline(move.timeline, #step.hits, PITCH[weapon] or 1)
			move.dash = nil
		end
		if kit then
			-- a weapon has as many clicks as the kit has steps for it, what is left over goes
			for _, id in kit.combo do
				if not table.find(ids, id) then
					kit.moves[id], moves[id] = nil, nil
				end
			end
			kit.combo = ids
		end
	end
end

return KitTimings
