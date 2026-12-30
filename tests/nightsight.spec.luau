local roblox = require("@lune/roblox")
local Map = require("../src/shared/Data/MapLayout")
local MobEyes = require("../src/shared/Data/MobEyes")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs")
local NightSight = require("../src/shared/Rules/NightSight")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

return {
	["every field of Elderwood is lifted, the meadow by the city is not"] = function()
		for kind, name in Map.hunts do
			local a = Map.areas[name]
			assert(NightSight.field(a.x, a.z) == 1, kind)
			assert(NightSight.lift(a.x, a.z) == (if name == "meadow" then 0 else 1), name)
		end
		assert(NightSight.field(0, 0) == 0 and NightSight.lift(-5500, 0) == 0)
	end,
	["it comes slowly on the way in"] = function()
		local a = Map.areas.woods
		local last = 0
		for i = 0, 300 do
			local now = NightSight.lift(a.x - 300 + i, a.z)
			assert(now >= last - 1e-9 and now - last < 0.02)
			last = now
		end
		assert(last == 1)
	end,
	["nothing by day, and a wind-up stands out"] = function()
		for _, who in { "enemy", "windup", "player" } do
			local fill, line = NightSight.rim(who, 0)
			assert(fill == 0 and line == 0)
			fill, line = NightSight.rim(who, 1)
			-- a tint: the body keeps its own colours
			assert(fill > 0.05 and fill <= 0.25 and line > fill and line < 1)
		end
		assert(select(2, NightSight.rim("windup", 1)) > select(2, NightSight.rim("enemy", 1)) * 1.5)
		assert(NightSight.eyes(0, true) == 0 and NightSight.eyes(1, true) > NightSight.eyes(1, false))
	end,
	["the eyes sit in the part they belong to, one on each side"] = function()
		for kind, list in MobEyes do
			local rig = MobRigIndex[kind]
			local scale = rig.scale or 1
			local function hinge(c: { number })
				local at = CFrame.new(c[1] * scale, c[2] * scale, c[3] * scale)
				return if c[4] then at * CFrame.Angles(math.rad(c[4]), math.rad(c[5] or 0), math.rad(c[6] or 0)) else at
			end
			local rest: { [string]: any } = { HumanoidRootPart = CFrame.new(0, Mobs[kind].stand, 0) }
			for _, joint in rig.joints do
				rest[joint.part1] = rest[joint.part0] * hinge(joint.c0) * hinge(joint.c1):Inverse()
			end
			for _, eye in list do
				local size
				for _, part in rig.parts do
					if part.name == eye.part then
						size = part.size
					end
				end
				assert(size and rest[eye.part], `{kind} has no {eye.part}`)
				local sum = 0
				for _, at in eye.at do
					local p = rest[eye.part]:PointToObjectSpace(Vector3.new(at[1], at[2], at[3]) * scale) / scale
					assert(
						math.abs(p.X) <= size[1] / 2 and math.abs(p.Y) <= size[2] / 2 and math.abs(p.Z) <= size[3] / 2,
						`{kind} {eye.part}: {p}`
					)
					sum += at[1]
				end
				assert(#eye.at == 1 or sum == 0)
				-- tight: a spark and no lamp
				assert(eye.radius * scale <= 0.26, kind)
			end
		end
	end,
	["a gloomy place gets a faint cool rim by day, and the night is never made weaker by it"] = function()
		assert(NightSight.GLOOM.Redroot and NightSight.GLOOM.Warden)
		local fill, line = NightSight.rim("enemy", 0, 1)
		assert(fill > 0 and fill < 0.2 and line > 0.2 and line < 0.5)
		local nightFill, nightLine = NightSight.rim("enemy", 1)
		local bothFill, bothLine = NightSight.rim("enemy", 1, 1)
		assert(bothFill == nightFill and bothLine == nightLine)
		assert(NightSight.rim("enemy", 0) == 0)
	end,
}
