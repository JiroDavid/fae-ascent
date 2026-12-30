--!strict
-- what Features.NewMobs puts into the main map: the new boar in the old one's place and the road band in its camps.
-- The infected forest has modules of its own behind the same switch
local NewMobs = {}

-- the new kind lives where the old one did
NewMobs.replaces = {
	bristle_boar = "boar",
	ridge_wolf = "wolf",
	briar_lurker = "spitter",
	thorn_golem_new = "thorn_golem",
	mire_slime = "slime",
	cloister_oni = "oni",
	wendigo_new = "wendigo",
	bramble_witch_new = "bramble_witch",
} :: { [string]: string }

-- and every so many of those points go to a bigger one of the same kind
NewMobs.larger = { mire_slime_big = { of = "mire_slime", every = 3 } } :: { [string]: { of: string, every: number } }

-- a defeat of the first also counts as one of the second: quests, bounties, the Tally, its relic and skill trials
NewMobs.counts = {
	bristle_boar = "boar",
	ridge_wolf = "wolf",
	briar_lurker = "spitter",
	thorn_golem_new = "thorn_golem",
	mire_slime = "slime",
	mire_slime_big = "slime",
	cloister_oni = "oni",
	wendigo_new = "wendigo",
	bramble_witch_new = "bramble_witch",
	road_cutter = "bandit",
	road_bowman = "bandit",
	band_captain = "bandit",
} :: { [string]: string }

NewMobs.area = { name = "Toll Road", x = -4925, z = -320, r = 180, levels = "6-8" }

-- off the road from Elderwood Dock to Wolf Ridge
export type Camp = { id: string, x: number, z: number, men: { [string]: number } }
NewMobs.camps = {
	{ id = "toll_gate", x = -4841, z = -272, men = { road_cutter = 1, road_bowman = 1 } },
	{ id = "toll_crossing", x = -4876, z = -364, men = { road_cutter = 2 } },
	{ id = "toll_house", x = -4932, z = -444, men = { road_cutter = 2, road_bowman = 1, band_captain = 1 } },
} :: { Camp }

-- a camp wants flat ground this far round its middle, and no further up or down than this
NewMobs.ROOM, NewMobs.RISE = 20, 4

-- where the cover from arrows stands in every camp: an angle round the fire and how far out. What stands there is the
-- camp's own (Data/TollKit). The gaps are the ways in
NewMobs.cover = {
	{ angle = 0.4, out = 16 },
	{ angle = 1.9, out = 17 },
	{ angle = 3.5, out = 16 },
	{ angle = 5.0, out = 17 },
}

-- a hunt leads to where a kind lives. The old names stay, so that whoever wants a boar or a bandit is led there too
function NewMobs.apply(areas: { [string]: any }, hunts: { [string]: string })
	areas.toll = table.clone(NewMobs.area)
	for new, old in NewMobs.replaces do
		hunts[new] = hunts[old]
	end
	for big, row in NewMobs.larger do
		hunts[big] = hunts[row.of]
	end
	for _, camp in NewMobs.camps do
		for kind in camp.men do
			hunts[kind], hunts[NewMobs.counts[kind]] = "toll", "toll"
		end
	end
end

-- Data/Spawns with the new kinds on the old points
function NewMobs.spawns(spawns: { [string]: { { number } } }): { [string]: { { number } } }
	local out = table.clone(spawns)
	for new, old in NewMobs.replaces do
		out[new], out[old] = out[old], nil
	end
	for big, row in NewMobs.larger do
		local small, large = {}, {}
		for i, point in out[row.of] do
			table.insert(if i % row.every == 0 then large else small, point)
		end
		out[row.of], out[big] = small, large
	end
	return out
end

return NewMobs
