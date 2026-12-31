local Looks = require("../src/shared/Data/Looks")
local WeaponStandIns = require("../src/shared/Data/WeaponStandIns")
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local AimPoses = require("../src/shared/Data/AimPoses")
local HeldWeapons = require("../src/shared/Data/HeldWeapons")
local WeaponTypes = require("../src/shared/Data/WeaponTypes")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local BOTH = { claws = true, dual_blades = true }

local function vec(v)
	return Vector3.new(v[1], v[2], v[3])
end
-- as client/Rig does it: -z of the hand is where the weapon points, -y where the knuckles push
local function grasp(at, aim, push)
	local z = -aim.Unit
	local y = -push
	y = (y - z * y:Dot(z)).Unit
	return CFrame.fromMatrix(at, y:Cross(z), y, z)
end
local function handOf(spec, sign: number)
	local at = vec(spec[1])
	return grasp(at, vec(spec[2]), if spec[3] then vec(spec[3]) else at - Vector3.new(sign, 0.75, 0))
end

-- client/ShoulderCamera while aiming: root, up to the head, back by the distance, over the shoulder
local UP, DISTANCE, WIDE = 1.1, 6.8, math.tan(math.rad(30))
local function camera(up: number, aspect: number)
	local side = math.clamp(WIDE * aspect * DISTANCE * 0.5, 2.1, 2.9)
	return CFrame.new(0, 1.5, 0) * CFrame.Angles(math.rad(up), 0, 0) * CFrame.new(side, UP, DISTANCE)
end

-- calls each with every point of what this weapon type holds, in studs from the middle of the body
local function points(kind: string, key, each: (any) -> ())
	-- borrowed models, and those built of parts, see Data/WeaponStandIns and Data/Looks
	local models = HeldWeapons.types[WeaponStandIns.meshes[kind] or kind] or { Looks.weapons[kind].pieces }
	for _, set in models do
		for _, mesh in set do
			-- a part turned a quarter about y lies with its x along the weapon
			local turned = (mesh :: any).turn
			local size = if turned and turned[2] == 90 then { mesh.size[3], mesh.size[2], mesh.size[1] } else mesh.size
			local lefty = mesh.left == true or kind == "fan"
			for _, left in if BOTH[kind] then { true, false } else { lefty } do
				local hand = handOf(if left then key.left else key.right, if left then -1 else 1)
				for a = -1, 1 do
					for b = -1, 1 do
						for c = -1, 1, 0.1 do
							each(
								hand
									* Vector3.new(
										mesh.at[1] + a * size[1] / 2,
										mesh.at[2] + b * size[2] / 2,
										mesh.at[3] + c * size[3] / 2
									)
							)
						end
					end
				end
			end
		end
	end
end

-- the share of a weapon that lies in the middle 40 percent of the picture, both ways
local function middle(kind: string, name: string, up: number, aspect: number): number
	local eye = camera(up, aspect)
	local inside, all = 0, 0
	points(kind, AimPoses.key(name, kind, up), function(point)
		local seen = eye:PointToObjectSpace(point)
		all += 1
		if seen.Z < -0.1 then
			local x, y = seen.X / -seen.Z / WIDE / aspect, seen.Y / -seen.Z / WIDE
			inside += if math.abs(x) < 0.4 and math.abs(y) < 0.4 then 1 else 0
		end
	end)
	return inside / all
end

return {
	["nothing that is held lies in the middle of the picture while aiming, for all nine races"] = function()
		local races, bad = {}, {}
		for kind, spec in WeaponTypes do
			if spec.race then
				races[spec.race] = true
			end
			for _, name in { "hold", "shot" } do
				for _, aspect in { 4 / 3, 16 / 9, 19.5 / 9 } do
					for up = -40, 30, 5 do
						local share = middle(kind, name, up, aspect)
						-- looking steeply down on somebody the very tip of a long one may touch the edge
						local most = if up < -20 or up > 20 then 0.03 else 0
						if share > most then
							table.insert(
								bad,
								`{kind} {name}: {math.round(share * 100)}% at {up} degrees, picture {aspect}`
							)
						end
					end
				end
			end
		end
		assert(#bad == 0, table.concat(bad, "\n"))
		local count = 0
		for _ in races do
			count += 1
		end
		assert(count == 9)
	end,
	["a hanging weapon stays over the floor and in reach of the arm"] = function()
		for kind in WeaponTypes do
			for _, name in { "hold", "shot" } do
				for up = -40, 30, 10 do
					local key = AimPoses.key(name, kind, up)
					points(kind, key, function(point)
						assert(point.Y > -3.02, `{kind} {name} is {-3 - point.Y} under the floor`)
					end)
					local side = if kind == "fan" then -1 else 1
					local turn = CFrame.Angles(0, math.rad(key.body[5] + key.chest[2]), 0)
					local shoulder = turn * Vector3.new(side, 0.75, 0)
					local hand = vec((if side == 1 then key.right else key.left)[1])
					local far = (hand - shoulder).Magnitude
					assert(far < 2.1, `{kind} {name}: the hand is {far} from the shoulder`)
				end
			end
		end
	end,
	["the camera of this test is the one of the game"] = function()
		local source = fs.readFile("src/client/ShoulderCamera.luau")
		assert(string.find(source, `AIM_UP, AIM_DISTANCE = {UP}, {DISTANCE}`, 1, true))
		assert(string.find(source, "math.clamp(wide * AIM_DISTANCE * 0.5, 2.1, 2.9)", 1, true))
		assert(string.find(fs.readFile("src/client/AimMode.luau"), "AimPoses.key(", 1, true))
	end,
}
