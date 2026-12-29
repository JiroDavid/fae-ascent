--!strict
-- the sealed gate in the round tower of the city wall, below the Plaza North Steps, next to Keeper Olwen: what is uploaded for it, where it stands and the places in
-- it that move. Built by server/Map/ArenaBuild with ArenasMode on, moved by client/TowerGate. The model is art/gate.
-- Every place is in the space of the gate: its front looks to -z, x to its right hand, y up from the paving
return {
	-- TowerGate.fbx and TowerGate.png of art/out/gate. While model is 0 there is no gate, and nothing asks for one
	kits = { TowerGate = { model = 89643869015479, map = 130353063390245 } },
	at = { 311, 143.18, -327 },
	-- degrees round y: its front looks south, up the steps to the plaza
	yaw = 180,
	-- half its width and half its depth with everything that sticks out
	half = { 7.7, 5 },
	-- the pins the leaves turn on
	hinge = { x = 4.06, z = -2.75 },
	-- the ring the chain of the lock hangs from
	chain = { y = 4.4, z = -4.2 },
	-- the room behind the bars: middle and size of what the mist fills
	mist = { at = { 0, 5.6, 0.5 }, size = { 8, 10.5, 2.4 } },
	-- dust comes from under the arch
	dust = { at = { 0, 12.1, -3.1 }, size = { 6, 0.4, 0.4 } },
	-- he is smaller here than in his court, or his arch would be in the roof. gate.py draws him the same
	golem = { size = 0.58, z = 0.55 },
	-- where the shard sits in the arch and where it comes to lie
	shard = { from = { -2.49, 12.1, -3.62 }, turn = 38, to = { -2.7, 0.35, -6.3 }, size = 0.55 },
	-- the curtain behind the bars. Dim, or it would bloom
	colour = {
		closed = { 7, 17, 19 },
		moving = { 30, 88, 91 },
		still = { 26, 75, 78 },
		golem = { 5, 9, 11 },
		eyes = { 214, 136, 50 },
		mist = { 64, 150, 154 },
		dust = { 206, 193, 170 },
	},
}
