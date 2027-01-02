--!nonstrict
-- the weapons and the body of this game in the terms of PoseKit, and a pose of PoseKit in the terms of Body6. Nothing
-- here needs Body6, which needs it itself (KitSwing)
local PoseKit = require(script.Parent:WaitForChild("PoseKit"))

local KitShape = {}

-- every weapon mesh has the hand at 0 and the tip along -Z (Data/HeldWeapons). EDGE is right for the two edged ones too
local TIP, EDGE = -Vector3.zAxis, -Vector3.yAxis
-- the blades with one sharp side have it here (art/weapons: kit +x); the left dagger is mirrored, the scythe is not
local SPINED = Vector3.yAxis

-- length: hand to tip, studs. offhand: between the two fists. tipRadius: half the head of a hammer.
-- flyCentre: the middle of a thrown weapon. edgeAxis: what goes first, where that is not the edge: the hammer has a
-- spike on that side and hits with the blunt face
KitShape.weapons = {
	blade = { kit = "blade", length = 4.3 },
	greatsword = { kit = "greatsword", length = 7.1, offhand = 1.25, edgeAxis = SPINED },
	light_greatsword = { kit = "lightGreatsword", length = 6.2, offhand = 0.95, edgeAxis = SPINED },
	katana = { kit = "katana", length = 5.2, offhand = 1.05, edgeAxis = SPINED },
	rapier = { kit = "rapier", length = 4.85 },
	claws = { kit = "claws", length = 2.4, both = true },
	umbrella = { kit = "umbrella", length = 5.6, flyCentre = 1.8 },
	scythe = { kit = "scythe", length = 6.3, offhand = 1.7, flyCentre = 2 },
	fan = { kit = "fan", length = 3.25 },
	-- the shield: its face looks away from the arm, its top is up
	sword_shield = { kit = "swordShield", length = 3.5, both = true, bladeAxis2 = -Vector3.xAxis, edgeAxis2 = Vector3.yAxis },
	hammer = { kit = "hammer", length = 5.2, offhand = 1.2, tipRadius = 1.8, edgeAxis = Vector3.yAxis },
	dual_blades = { kit = "dualBlades", length = 2.6, both = true, edgeAxis = SPINED, edgeAxis2 = EDGE },
}

-- the joints of a standard R6 body; PoseKit only reads C0 and C1. The fist is where Body6 has it
local function joint(c0, c1)
	return { C0 = CFrame.new(c0), C1 = CFrame.new(c1) }
end
local V = Vector3.new
function KitShape.new(weaponType)
	local w = KitShape.weapons[weaponType]
	return {
		root = joint(V(), V()),
		neck = joint(V(0, 1, 0), V(0, -0.5, 0)),
		rs = joint(V(1, 0.5, 0), V(-0.5, 0.5, 0)),
		ls = joint(V(-1, 0.5, 0), V(0.5, 0.5, 0)),
		rh = joint(V(1, -1, 0), V(0.5, 1, 0)),
		lh = joint(V(-1, -1, 0), V(-0.5, 1, 0)),
		grip = joint(V(0, -0.8, 0), V()),
		grip2 = if w.both then joint(V(0, -0.8, 0), V()) else nil,
		bladeAxis = TIP,
		edgeAxis = w.edgeAxis or EDGE,
		bladeAxis2 = w.bladeAxis2,
		edgeAxis2 = w.edgeAxis2,
		offhand = w.offhand,
		length = w.length,
		tipRadius = w.tipRadius,
		flyCentre = w.flyCentre,
	}
end

-- a PoseKit pose in the terms of Body6: limbs seen from the torso, a weapon seen from the arm that holds it
function KitShape.pose(rig, pose)
	local _, at = PoseKit.solve(rig, pose)
	local back = at.root:Inverse()
	local out = { cf = { Torso = at.root }, hold = { RW = "R" }, grip = 0, gripAt = 0.8 }
	for name, part in { Head = "neck", RA = "rs", LA = "ls", RL = "rh", LL = "lh" } do
		out.cf[name] = back * at[part]
	end
	out.cf.RW = at.rs:Inverse() * at.grip
	if at.grip2 then
		out.cf.LW, out.hold.LW = at.ls:Inverse() * at.grip2, "L"
	end
	return out
end


return KitShape
