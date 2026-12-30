--!strict
-- what Features.NewMobs puts into the main map: the new boar in the old one's place and the road band in its camps.
-- The infected forest has modules of its own behind the same switch
local NewMobs = {}

-- the new kind lives where the old one did
NewMobs.replaces = { bristle_boar = "boar" } :: { [string]: string }

-- a defeat of the first also counts as one of the second: quests, bounties, the Tally, its relic and skill trials
NewMobs.counts = {
	bristle_boar = "boar",
	road_cutter = "bandit",
	road_bowman = "bandit",
	band_captain = "bandit",
} :: { [string]: string }

NewMobs.area = { name = "Toll Road", x = -4925, z = -320, r = 180, levels = "6-8" }

-- off the road from Elderwood Dock to Wolf Ridge
export type Camp = { id: string, x: number, z: number, men: { [string]: number } }
NewMobs.camps = {
	{ id = "toll_gate", x = -4964, z = -180, men = { road_cutter = 1, road_bowman = 1 } },
	{ id = "toll_ford", x = -4876, z = -364, men = { road_cutter = 2 } },
	{ id = "toll_house", x = -4932, z = -444, men = { road_cutter = 2, road_bowman = 1, band_captain = 1 } },
} :: { Camp }

-- a camp wants flat ground this far round its middle, and no further up or down than this
NewMobs.ROOM, NewMobs.RISE = 20, 4

-- what gives cover from arrows: an angle round the fire, how far out, and what stands there. The gaps are the ways in
NewMobs.cover = {
	{ angle = 0.4, out = 16, what = "crates" },
	{ angle = 1.9, out = 17, what = "logs" },
	{ angle = 3.5, out = 16, what = "rock" },
	{ angle = 5.0, out = 17, what = "cart" },
}

-- a hunt leads to where a kind lives. The old names stay, so that whoever wants a boar or a bandit is led there too
function NewMobs.apply(areas: { [string]: any }, hunts: { [string]: string })
	areas.toll = table.clone(NewMobs.area)
	for new, old in NewMobs.replaces do
		hunts[new] = hunts[old]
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
	return out
end

return NewMobs
