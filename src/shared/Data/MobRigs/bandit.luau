--!strict
-- six stiff blocks and the sword on a joint of its own. The joints have no length, the clips (art/combat/r6/bandit6.py)
-- move them as well as turn them. What one sees of him: server/Services/MobWear
local CLOTH = { 74, 66, 58 }
local function block(name: string, x: number, y: number, z: number)
	return { name = name, size = { x, y, z }, color = CLOTH, unseen = true }
end
local function joint(name: string, from: string, to: string)
	return { name = name, part0 = from, part1 = to, c0 = { 0, 0, 0 }, c1 = { 0, 0, 0 } }
end

return {
	worn = true,
	flinch = { "Torso", "Head" },
	parts = {
		block("UpperTorso", 2, 2, 1),
		block("Head", 1.2, 1.2, 1.2),
		block("RightArm", 1, 2, 1),
		block("LeftArm", 1, 2, 1),
		block("RightLeg", 1, 2, 1),
		block("LeftLeg", 1, 2, 1),
		block("Sword", 0.2, 0.2, 1),
	},
	joints = {
		joint("Torso", "HumanoidRootPart", "UpperTorso"),
		joint("Head", "UpperTorso", "Head"),
		joint("RA", "UpperTorso", "RightArm"),
		joint("LA", "UpperTorso", "LeftArm"),
		joint("RL", "UpperTorso", "RightLeg"),
		joint("LL", "UpperTorso", "LeftLeg"),
		joint("Sword", "RightArm", "Sword"),
	},
}
