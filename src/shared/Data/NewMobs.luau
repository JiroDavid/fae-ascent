--!strict
-- what Features.NewMobs puts into the main map: the new boar in the old one's place and the road band in its camps.
-- The infected forest has modules of its own behind the same switch. Besides it holds the fields of Forge and Moonmere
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

-- kinds of their own in the body of another: its rig, clips, sounds, effects and eyes. They count as nothing but
-- themselves, so they have no row in counts
NewMobs.like = {
	slag_oni = "cloister_oni",
	ore_thief = "road_cutter",
	moon_wolf = "ridge_wolf",
	pale_wendigo = "wendigo_new",
} :: { [string]: string }

-- gives a table that is kept by kind the same row for the copies
function NewMobs.dress<T>(rows: { [string]: T }): { [string]: T }
	for new, old in NewMobs.like do
		if rows[new] == nil then
			rows[new] = rows[old]
		end
	end
	return rows
end

-- the fields outside of Elderwood, points as in Data/Spawns. Chosen by casts and walked to from the middle of the
-- field in the built place on 2027-01-02
export type Field = {
	area: { name: string, x: number, z: number, r: number, levels: string },
	points: { [string]: { { number } } },
}
NewMobs.fields = {
	slag = {
		area = { name = "Slag Flats", x = 2760, z = -3420, r = 90, levels = "10-12" },
		points = {
			slag_oni = {
				{ 2802, 66.2, -3480.5 },
				{ 2817, 68.9, -3379 },
				{ 2750, 68, -3424.5 },
				{ 2827, 59.3, -3433 },
				{ 2691.5, 69.9, -3410 },
				{ 2729, 68, -3467 },
				{ 2749.5, 69.3, -3386.5 },
				{ 2712.5, 69.3, -3437.5 },
			},
			ore_thief = {
				{ 2705.5, 71.8, -3364.5 },
				{ 2691.5, 68.8, -3456.5 },
				{ 2748, 66.6, -3498.5 },
				{ 2764.5, 71.8, -3352.5 },
				{ 2782.5, 68.2, -3398 },
				{ 2764.5, 67.7, -3456.5 },
				{ 2730.5, 72.6, -3340.5 },
				{ 2792.5, 67.5, -3438 },
			},
		},
	},
	shore = {
		area = { name = "Moonlit Shore", x = 2660, z = 3580, r = 85, levels = "12-14" },
		points = {
			-- three packs of three
			moon_wolf = {
				{ 2659.7, 10.4, 3639.3 },
				{ 2650.2, 10.5, 3639.2 },
				{ 2655.1, 10.4, 3631 },
				{ 2621.2, 10.4, 3545.8 },
				{ 2629.5, 10.4, 3550.5 },
				{ 2621.3, 10.4, 3555.3 },
				{ 2709, 10.4, 3551.3 },
				{ 2701, 10.4, 3556.4 },
				{ 2700.5, 10.4, 3546.9 },
			},
			pale_wendigo = {
				{ 2593, 10.4, 3620.5 },
				{ 2721.5, 10.4, 3626.5 },
				{ 2665, 11.5, 3506.5 },
				{ 2672, 10.4, 3589.5 },
				{ 2583, 10.8, 3564.5 },
				{ 2638, 10.5, 3600 },
				{ 2736.5, 10.4, 3585 },
			},
		},
	},
} :: { [string]: Field }

-- the infected forest and the court at its end, which Map/InfectedForest builds and fills itself (Data/InfectedSite)
NewMobs.red = {
	redroot = {
		area = { name = "Red Forest", x = -5610, z = 716, r = 100, levels = "9-12" },
		kinds = { "silk_grub", "needle_drone", "redroot_boar", "swallowed_bandit" },
	},
	warden_court = {
		area = { name = "Court of Vaelith", x = -5876, z = 788, r = 48, levels = "15", boss = true },
		kinds = { "vaelith" },
	},
} :: { [string]: { area: any, kinds: { string } } }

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
	for id, field in NewMobs.red do
		areas[id] = table.clone(field.area)
		for _, kind in field.kinds do
			hunts[kind] = id
		end
	end
	for id, field in NewMobs.fields do
		areas[id] = table.clone(field.area)
		for kind in field.points do
			hunts[kind] = id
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
	for _, field in NewMobs.fields do
		for kind, points in field.points do
			out[kind] = points
		end
	end
	return out
end

return NewMobs
