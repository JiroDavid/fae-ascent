-- walks positions round the seats of The Assayer and of Aurel: nobody gets beside or behind them or is caught in a
-- corner, and from everywhere one can stand the lens has both the player and the head of the giant in the picture
local HallPlan = require("../lab/server/HallPlan")
local BossFights = require("../src/shared/Data/BossFights")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs") :: any
local BossKeep = require("../src/shared/Rules/BossKeep")
local BossScene = require("../src/shared/Rules/BossScene")
local CameraRules = require("../src/shared/Rules/CameraRules")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local FinisherShot = require("../src/shared/Rules/FinisherShot")

local BODY = 1
local row = BossFights.assayer
local plan = HallPlan
local closed = row.closed :: BossKeep.Closed
local box = BossKeep.box(closed, plan.arena)

local function victim(clip: any): FinisherShot.Victim
	return {
		stand = row.stand,
		radius = row.radius,
		height = row.height,
		throw = 99,
		rig = (MobRigIndex :: any).assayer,
		clip = clip,
		keys = {},
	}
end

local pillars = {}
for _, degrees in plan.pillars.angles do
	local a = math.rad(degrees)
	table.insert(pillars, { math.sin(a) * plan.pillars.out, -math.cos(a) * plan.pillars.out })
end

local function stands(x: number, z: number): boolean
	if not BossKeep.free(box, x, z, BODY) or math.sqrt(x * x + z * z) > plan.arena then
		return false
	end
	for _, p in pillars do
		if math.sqrt((x - p[1]) ^ 2 + (z - p[2]) ^ 2) < plan.pillars.wide / 2 + BODY then
			return false
		end
	end
	return true
end

local tests = {}

tests["nobody stands beside or behind the throne"] = function()
	for a = 0, 359, 3 do
		for r = 0, plan.arena, 1 do
			local x, z = math.sin(math.rad(a)) * r, -math.cos(math.rad(a)) * r
			if stands(x, z) then
				assert(z < closed.front, `{x} {z}`)
			end
		end
	end
	-- and no stone of the seat stands out of the block, where one could walk into it
	local parts = FinisherShot.enemy(victim(MobClipIndex.get("assayer", "idle")), 0)
	local at, size = parts.Plinth, nil
	for _, part in (MobRigIndex :: any).assayer.parts do
		size = if part.name == "Plinth" then part.size else size
	end
	assert(at[3] - size[3] / 2 >= closed.front, `{at[3] - size[3] / 2}`)
	assert(plan.back <= box.z + box.deep / 2 and box.wide / 2 >= plan.floor - 0.01)
end

tests["a dash cannot carry anybody through the block, and it is higher than any jump"] = function()
	-- the longest step of a body between two pictures, at a dash and ten pictures a second
	assert(box.deep > 200 / 10)
	assert(box.tall >= 50)
end

tests["the ways in are in front, on the floor"] = function()
	for _, away in { plan.door, 40 } do
		assert(stands(0, -away), tostring(away))
	end
end

tests["whoever finishes it is let go outside of the block"] = function()
	for _, race in { "melodin", "forgekin", "zephyrin", "terran", "umbral", "noxling", "felyn", "cindren", "undra" } do
		local entry = FinisherMoves.get(race, row.height, true)
		if entry then
			local stop =
				FinisherShot.mark(entry, { radius = row.radius, height = row.height }, Mobs[entry.made], math.huge)
			assert(BossKeep.free(box, stop[1], stop[3], BODY), `{race} {stop[3]}`)
		end
	end
end

tests["from every free place there is a way back to the door"] = function()
	local STEP = 1
	local seen, open, total = {}, { { 0, -plan.door } }, 0
	local function key(x: number, z: number): string
		return `{x},{z}`
	end
	seen[key(0, -plan.door)] = true
	while #open > 0 do
		local p = table.remove(open) :: { number }
		for _, d in { { STEP, 0 }, { -STEP, 0 }, { 0, STEP }, { 0, -STEP } } do
			local x, z = p[1] + d[1], p[2] + d[2]
			if not seen[key(x, z)] and stands(x, z) then
				seen[key(x, z)] = true
				table.insert(open, { x, z })
			end
		end
	end
	for x = -plan.arena, plan.arena, STEP do
		for z = -plan.arena, plan.arena, STEP do
			if stands(x, z) then
				total += 1
				assert(seen[key(x, z)], `caught at {x} {z}`)
			end
		end
	end
	assert(total > 3000)
end

tests["one walks round the throne of Aurel and never into it"] = function()
	local seat = BossKeep.seat(1.6, 3.72, 6.41, 2.91)
	assert(not BossKeep.free(seat, 0, 1.6, BODY))
	for a = 0, 345, 15 do
		local x, z = math.sin(math.rad(a)) * 3.6, 1.6 + math.cos(math.rad(a)) * 3.6
		assert(BossKeep.free(seat, x, z, BODY), tostring(a))
	end
end

---------------------------------------------------------------- the picture

local FOV, HEAD, TRUNK = 70, 4.6, 3
local ASPECT = 16 / 9

-- where the lens of ShoulderCamera comes to rest, and what it then sees
local function sees(px: number, pz: number, off: number, pitch: number, zoom: number, giant: number, size: number)
	local away = math.sqrt(px * px + pz * pz)
	local factor, higher = BossScene.giant(size, 24, away)
	local back, up = BossScene.frame(row.height, away)
	back = math.max(back, zoom * (factor - 1), BossScene.HALL.back - zoom)
	up = math.max(up, higher, BossScene.HALL.up)
	local dist = math.min(zoom + back, CameraRules.FURTHEST + 10)
	local side = BossScene.shoulder(dist, ASPECT)
	-- along: toward the boss, turned aside by off
	local yaw = math.atan2(-px, -pz) + off
	local ax, az = math.sin(yaw), math.cos(yaw)
	local rx, rz = -az, ax
	local c, s = math.cos(pitch), math.sin(pitch)
	local along, dy = BossScene.lower(c * dist, -s * dist + up)
	local dx, dz = -ax * along + rx * side, -az * along + rz * side
	-- the floor stops it
	local share = if HEAD + dy < 0.5 then (HEAD - 0.5) / -dy else 1
	local lx, ly, lz = px + dx * share, HEAD + dy * share, pz + dz * share
	local function seen(x: number, y: number, z: number): (number, number)
		local vx, vy, vz = x - lx, y - ly, z - lz
		return math.deg(math.atan2(vy, vx * ax + vz * az)), vx * rx + vz * rz
	end
	local above, aboveX = seen(0, giant + 1.5, -1)
	local below, belowX = seen(px, TRUNK - 1, pz)
	local look = math.deg(pitch)
	look += BossScene.both(above, below, look, FOV / 2)
	local half = math.tan(math.rad(FOV / 2))
	local function inside(angle: number, x: number, ty: number, tx: number, tz: number): (boolean, number)
		local far = math.sqrt(((tx - lx) * ax + (tz - lz) * az) ^ 2 + (ty - ly) ^ 2)
		local depth = far * math.cos(math.rad(angle - look))
		return math.abs(angle - look) < FOV / 2 and depth > 0 and math.abs(x) < depth * half * ASPECT,
			math.abs(angle - look)
	end
	local a, da = inside(above, aboveX, giant + 1.5, 0, -1)
	local b, db = inside(below, belowX, TRUNK - 1, px, pz)
	return a, b, ly, math.max(da, db)
end

tests["the head of the giant and the player are both in the picture from everywhere"] = function()
	local bad, all, worst = 0, 0, ""
	for _, name in
		{
			"idle",
			"attack_sweep",
			"attack_pan_drop",
			"attack_coins",
			"attack_sweep2",
			"attack_pan_drop2",
			"attack_court2",
		}
	do
		local clip = MobClipIndex.get("assayer", name)
		for t = 0, clip.length, 0.5 do
			local high = FinisherShot.enemy(victim(clip), t).Head[2]
			local size = if high > 20 then 34 else 24
			for x = -54, 54, 6 do
				for z = -57, -9.5, 4 do
					if not stands(x, z) then
						continue
					end
					for _, off in { -30, -15, 0, 15, 30 } do
						for _, pitch in { -75, -45, -25, -10, 0, 20 } do
							for _, zoom in { 4.5, 8.5, 13.5 } do
								all += 1
								local a, b = sees(x, z, math.rad(off), math.rad(pitch), zoom, high, size)
								if not (a and b) then
									bad += 1
									worst = `{name} {t} at {x} {z}, {off} aside, pitch {pitch}, zoom {zoom}: {a} {b}`
								end
							end
						end
					end
				end
			end
		end
	end
	assert(bad == 0, `{bad} of {all}: {worst}`)
end

tests["the view comes round to it within half a second when the mouse rests, and never against the mouse"] = function()
	assert(BossScene.face(math.rad(170), 0.1, 1 / 60) == 0)
	assert(BossScene.face(math.rad(25), 5, 1 / 60) == 0)
	for _, from in { 170, -120, 60 } do
		local off, t = math.rad(from), 0
		while math.abs(off) > math.rad(38) and t < 2 do
			t += 1 / 60
			off -= BossScene.face(off, 1, 1 / 60)
		end
		assert(t < 0.5, `{from}: {t}`)
	end
end

return tests
