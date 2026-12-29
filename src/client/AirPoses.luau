--!strict
-- dash, glide, wall run and the air as degrees per joint: what your own body swings towards on springs (Movement.client)
-- and other players are put in directly. Clips of Data/MoveSet take over from these as they are drawn
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))

local AirPoses = {}

AirPoses.JOINTS = {
	"Root",
	"Waist",
	"Neck",
	"RightShoulder",
	"RightElbow",
	"LeftShoulder",
	"LeftElbow",
	"RightHip",
	"RightKnee",
	"LeftHip",
	"LeftKnee",
}
-- how long the turn of a second jump takes
AirPoses.FLIP = 0.45

export type Look = {
	-- 1 or -1: the wall is on the right or the left
	side: number,
	-- the way of a dash as the body sees it
	way: Vector3,
	-- runs with the legs
	phase: number,
}

local function V(x: number, y: number, z: number): Vector3
	return Vector3.new(x, y, z)
end

function AirPoses.target(state: string, look: Look): { [string]: Vector3 }
	local clock, phase = os.clock(), look.phase
	local s, c = math.sin(phase), math.cos(phase)
	if state == "glide" then
		local w = math.sin(clock * 7) * 4
		return {
			Root = V(-62, 0, w * 0.6),
			Waist = V(8, 0, 0),
			Neck = V(48, 0, 0),
			RightShoulder = V(-10, 0, 92 + w),
			RightElbow = V(8, 0, 0),
			LeftShoulder = V(-10, 0, -92 + w),
			LeftElbow = V(8, 0, 0),
			RightHip = V(-6 + w, 0, 8),
			RightKnee = V(-18, 0, 0),
			LeftHip = V(14 - w, 0, -8),
			LeftKnee = V(-55, 0, 0),
		}
	elseif state == "rise" then
		return {
			Root = V(-8, 0, 0),
			Neck = V(10, 0, 0),
			RightShoulder = V(20, 0, 55),
			RightElbow = V(35, 0, 0),
			LeftShoulder = V(20, 0, -55),
			LeftElbow = V(35, 0, 0),
			RightHip = V(55, 0, 4),
			RightKnee = V(-95, 0, 0),
			LeftHip = V(-12, 0, -4),
			LeftKnee = V(-25, 0, 0),
		}
	elseif state == "fall" then
		return {
			Root = V(-12, 0, 0),
			Neck = V(-6, 0, 0),
			RightShoulder = V(10, 0, 118),
			RightElbow = V(20, 0, 0),
			LeftShoulder = V(10, 0, -118),
			LeftElbow = V(20, 0, 0),
			RightHip = V(20, 0, 14),
			RightKnee = V(-45, 0, 0),
			LeftHip = V(-8, 0, -14),
			LeftKnee = V(-30, 0, 0),
		}
	elseif state == "dash" then
		if math.abs(look.way.X) > math.abs(look.way.Z) then
			-- side step: lean into it, lead leg reaches out, trail leg tucks
			local side = math.sign(look.way.X)
			return {
				Root = V(-10, 0, -side * 30),
				Waist = V(-6, 0, -side * 8),
				Neck = V(6, 0, side * 24),
				RightShoulder = V(-20, 0, if side > 0 then 25 else 70),
				RightElbow = V(20, 0, 0),
				LeftShoulder = V(10, 0, if side > 0 then -70 else -25),
				LeftElbow = V(30, 0, 0),
				RightHip = V(10, 0, if side > 0 then 42 else -12),
				RightKnee = V(if side > 0 then -10 else -85, 0, 0),
				LeftHip = V(10, 0, if side < 0 then -42 else 12),
				LeftKnee = V(if side < 0 then -10 else -85, 0, 0),
			}
		elseif look.way.Z > 0 then
			return {
				Root = V(24, 0, 0),
				Waist = V(-14, 0, 0),
				Neck = V(-14, 0, 0),
				RightShoulder = V(55, 0, 25),
				RightElbow = V(30, 0, 0),
				LeftShoulder = V(70, 0, -20),
				LeftElbow = V(30, 0, 0),
				RightHip = V(55, 0, 4),
				RightKnee = V(-70, 0, 0),
				LeftHip = V(-20, 0, -4),
				LeftKnee = V(-55, 0, 0),
			}
		end
		return {
			Root = V(-42, 0, 0),
			Neck = V(36, 0, 0),
			RightShoulder = V(-55, 0, 22),
			RightElbow = V(12, 0, 0),
			LeftShoulder = V(-65, 0, -22),
			RightHip = V(62, 0, 3),
			RightKnee = V(-95, 0, 0),
			LeftHip = V(-32, 0, -3),
			LeftKnee = V(-25, 0, 0),
		}
	elseif state == "wall" then
		local out = look.side
		return {
			Root = V(-15, 0, out * 22),
			Neck = V(15, out * 15, -out * 12),
			RightShoulder = V(-35, 0, if out < 0 then 95 else 20),
			LeftShoulder = V(-35, 0, if out > 0 then -95 else -20),
			RightHip = V(15 + s * 55, 0, 0),
			RightKnee = V(-20 - math.max(0, c) * 80, 0, 0),
			LeftHip = V(15 - s * 55, 0, 0),
			LeftKnee = V(-20 - math.max(0, -c) * 80, 0, 0),
		}
	elseif state == "land" then
		return {
			Root = V(-22, 0, 0),
			Neck = V(18, 0, 0),
			RightShoulder = V(25, 0, 45),
			LeftShoulder = V(40, 0, -30),
			RightHip = V(95, 0, 14),
			RightKnee = V(-115, 0, 0),
			LeftHip = V(-15, 0, -14),
			LeftKnee = V(-100, 0, 0),
		}
	end
	return {}
end

-- lift moves the hips, spin is how far through the turn of a second jump, 0 to 1
function AirPoses.turns(pose: { [string]: Vector3 }, lift: number, spin: number): ClipPlayer.Turns
	local out: ClipPlayer.Turns = {}
	for _, name in AirPoses.JOINTS do
		local p = pose[name] or Vector3.zero
		out[name] = CFrame.fromEulerAnglesYXZ(math.rad(p.X), math.rad(p.Y), math.rad(p.Z))
	end
	out.Root = CFrame.new(0, lift, 0) * out.Root * CFrame.Angles(-spin * math.pi * 2, 0, 0)
	return out
end

return AirPoses
