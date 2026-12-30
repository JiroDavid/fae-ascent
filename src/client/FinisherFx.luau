--!strict
-- the blow of a finisher in the one material of its race: fire, shadow, wind, claw marks, water, the crescent of the
-- scythe, rings of sound, rock, forge sparks. No common star and no light over the bodies. Everything here is made of the
-- effects of SkillFx, the claws, the lute and the hammer keep the impact of their own kit
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local FinisherFx = {}

local rgb, rad = Color3.fromRGB, math.rad
local UP = Vector3.yAxis

-- way: at the wound, looking into the body. floor: the ground under it. heavy: the last blow
type Blow = (way: CFrame, floor: Vector3, heavy: boolean) -> ()
local BLOWS: { [string]: Blow } = {
	cindren = function(way, _, heavy)
		Fx.jet(way * CFrame.Angles(0.3, 0, 0), if heavy then 5 else 3, if heavy then 3 else 2.2, 24, 26, 0.34)
		Fx.flames(way.Position, if heavy then 3 else 2, 0.42, if heavy then 4 else 2, 1.4)
		Fx.fling(way * CFrame.Angles(0.5, 0, 0), "ember", rgb(255, 112, 36), if heavy then 14 else 7, 5, 0.32, 40, 0.5)
	end,
	umbral = function(way, _, heavy)
		Fx.smokeAt(way.Position, rgb(44, 38, 64), if heavy then 3.4 else 2.4, 0.45)
		Fx.wisps(way.Position, rgb(28, 22, 46), if heavy then 6 else 4, 1.2, 5)
		-- the cut itself, two edges of dusk
		local size = if heavy then 2.6 else 1.8
		for _, turn in if heavy then { 35, -50 } else { 35 } do
			local line = way * CFrame.new(0, 0, 0.4) * CFrame.Angles(0, 0, rad(turn))
			Fx.line(
				line * Vector3.new(-size, 0, 0),
				line * Vector3.new(size, 0, 0),
				if heavy then 0.6 else 0.45,
				rgb(128, 108, 214),
				0.24
			)
		end
	end,
	zephyrin = function(way, floor, heavy)
		-- the air closes round the blade and runs out behind the body
		local ring = way * CFrame.Angles(rad(90), 0, 0)
		Fx.halo(ring, if heavy then 2.4 else 1.5, 0.4, rgb(56, 184, 112), 0.3, 0.35)
		if heavy then
			Fx.halo(ring * CFrame.new(0, -1.3, 0), 1.5, 0.3, rgb(150, 240, 184), 0.36, 0.4)
			Fx.dust(floor, 5, rgb(168, 186, 172), 0.45, 6)
		end
		Fx.fling(way, "leaf", rgb(150, 240, 184), if heavy then 9 else 4, if heavy then 6 else 4, 0.3, 45, 0.6)
	end,
	undra = function(way, _, heavy)
		local size = if heavy then 4 else 2.8
		Fx.splash(way.Position - UP * size * 0.3, rgb(120, 200, 250), size, 0.42)
		local back = way * CFrame.Angles(0.6, math.pi, 0)
		Fx.fling(back, "drop", rgb(48, 136, 245), if heavy then 14 else 8, if heavy then 6 else 4, 0.34, 55, 0.5)
		Fx.fling(back, "drop", rgb(196, 242, 255), if heavy then 8 else 4, if heavy then 5 else 3, 0.24, 65, 0.45)
	end,
	noxling = function(way, _, heavy)
		local size = if heavy then 1.6 else 1.1
		Fx.slash(way * CFrame.new(0, 0, 0.8) * CFrame.Angles(0, 0, rad(38)) * CFrame.Angles(rad(68), 0, 0), {
			radius = size * 2,
			width = size * 0.85,
			from = 105,
			to = -90,
			deep = rgb(30, 8, 52),
			body = rgb(110, 30, 165),
			edge = rgb(196, 140, 210),
			time = 0.32,
			stay = 0.09,
			grow = -0.3,
		})
		Fx.wisps(way.Position, rgb(84, 12, 116), if heavy then 4 else 2, 1, 4)
	end,
	terran = function(way, floor, heavy)
		local out = way * CFrame.Angles(0.35, math.pi, 0)
		Fx.fling(out, "chip", rgb(150, 118, 84), if heavy then 10 else 5, if heavy then 6 else 4, 0.6, 50, 0.6)
		Fx.fling(out, "splinter", rgb(112, 82, 56), if heavy then 7 else 4, 4, 0.4, 60, 0.5)
		Fx.dust(floor, if heavy then 6 else 3.5, rgb(176, 148, 112), 0.5, if heavy then 7 else 4)
		if heavy then
			Fx.crackMark(CFrame.lookAlong(floor, way.LookVector), 5, 5, rgb(66, 50, 38), 0.8)
		end
	end,
}

-- false for a race that strikes with the impact of its own kit
function FinisherFx.blow(race: string, at: Vector3, from: Vector3, floor: Vector3, heavy: boolean): boolean
	local blow = BLOWS[race]
	if not blow then
		return false
	end
	local flat = Vector3.new(at.X - from.X, 0, at.Z - from.Z)
	blow(if flat.Magnitude > 0.1 then CFrame.lookAlong(at, flat) else CFrame.new(at), floor, heavy)
	return true
end

-- a little of the same while the weapon stays in
local HOLDS: { [string]: (Vector3) -> () } = {
	cindren = function(at)
		Fx.flames(at, 1.1, 0.3, 1, 0.8)
	end,
	umbral = function(at)
		Fx.wisps(at, rgb(28, 22, 46), 2, 0.9, 2)
	end,
	undra = function(at)
		Fx.fling(CFrame.lookAlong(at, UP), "drop", rgb(48, 136, 245), 2, 2, 0.24, 60, 0.4)
	end,
	noxling = function(at)
		Fx.wisps(at, rgb(84, 12, 116), 1, 0.8, 2)
	end,
	forgekin = function(at)
		Fx.fling(CFrame.lookAlong(at, UP), "ember", rgb(255, 170, 70), 2, 2.5, 0.22, 60, 0.4)
	end,
	terran = function(at)
		Fx.fling(CFrame.lookAlong(at, UP), "chip", rgb(112, 82, 56), 1, 1.5, 0.3, 70, 0.4)
	end,
}
function FinisherFx.hold(race: string, at: Vector3)
	local hold = HOLDS[race]
	if hold then
		hold(at)
	end
end

return FinisherFx
