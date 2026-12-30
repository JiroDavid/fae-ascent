--!strict
-- the plan of the weighing hall (Assayer.server), without the engine so that tests/seat.spec can walk it. Studs from
-- its middle, where the throne stands and looks toward -z
return {
	middle = { 580, 0, 220 },
	floor = 66,
	arena = 60,
	-- the wall behind the throne, and the ledge on both sides of it: how high, and where it begins beside the throne
	back = 12,
	ledge = { high = 2.2, left = -10.6, right = 8.4 },
	-- degrees round the middle from the way in, how far out, how thick
	pillars = { angles = { -60, -25, 25, 60 }, out = 46, wide = 5 },
	-- where somebody is put down who comes in by the pad
	door = 44,
}
