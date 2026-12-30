--!strict
-- the two great hands of a boss that fights with them (the Drowned Toll). Where a blow of a hand is placed in the world,
-- where a hand is at any moment, and how much it takes before it falls slack. No engine types, so the server, the client
-- and the tests reckon the same. Heights are above the floor of the arena
export type Side = "L" | "R"
export type Path = "fall" | "clap" | "sweep"
export type Move = {
	side: Side,
	path: Path,
	-- where the middle of the hand comes down, and the way the fingers then point
	x: number,
	z: number,
	yaw: number,
	-- of a hand that comes down beside the spot (two hands at once): this far to the side
	off: number,
	show: number,
	blow: number,
	-- it lies there this long, to be struck
	open: number,
}
-- pitch: 0 lies flat, 90 hangs with the fingers down. roll: 90 stands on its edge
export type Pose = { x: number, y: number, z: number, yaw: number, pitch: number, roll: number, curl: number }
export type Boss = { x: number, z: number, yaw: number }
export type Bars = { left: { [string]: number }, limp: { [string]: number } }

local Hands = {}

Hands.LONG, Hands.WIDE, Hands.THICK = 20, 13, 5
-- of the boss's full health one hand takes before it falls slack, and for how long
Hands.SHARE, Hands.LIMP = 0.12, 10
-- the bell lies this long once both are slack
Hands.DOWN = 6
-- at rest: this far out to its side and ahead of the bell, this high
local REST_SIDE, REST_AHEAD, REST_HIGH = 24, 8, 14
-- it hangs this high over its mark, and falls for this long
local HANG, FALL, BACK = 26, 0.22, 1.1
local CLAP_WIDE, CLAP_SHUT, CLAP_HIGH = 24, 3.5, 6
local SWEEP_AT, SWEEP_HALF, SWEEP_BEFORE, SWEEP_AFTER = 26, 80, 0.16, 0.24

local function look(yaw: number): (number, number, number, number)
	local fx, fz = -math.sin(yaw), -math.cos(yaw)
	return fx, fz, -fz, fx
end

local function sign(side: Side): number
	return if side == "L" then -1 else 1
end

-- where a blow goes down. aim: "under" and "flat" on the one it is for, "front" between it and him
function Hands.spot(
	aim: string,
	boss: Boss,
	tx: number,
	tz: number,
	homeX: number,
	homeZ: number,
	arena: number
): (number, number, number)
	local dx, dz = tx - boss.x, tz - boss.z
	local far = math.sqrt(dx * dx + dz * dz)
	if far < 0.1 then
		local fx, fz = look(boss.yaw)
		dx, dz, far = fx, fz, 1
	end
	local yaw = math.atan2(-dx, -dz)
	local x, z = tx, tz
	if aim == "front" then
		local at = math.clamp(far, 14, 24)
		x, z = boss.x + dx / far * at, boss.z + dz / far * at
	end
	local ox, oz = x - homeX, z - homeZ
	local out = math.sqrt(ox * ox + oz * oz)
	local most = math.max(arena - 4, 0)
	if out > most then
		x, z = homeX + ox / out * most, homeZ + oz / out * most
	end
	return x, z, yaw
end

-- where a hand waits beside the bell. It breathes
function Hands.rest(side: Side, boss: Boss, t: number): Pose
	local fx, fz, rx, rz = look(boss.yaw)
	local s = sign(side)
	local bob = math.sin(t * 1.3 + s) * 1.4
	return {
		x = boss.x + rx * REST_SIDE * s + fx * REST_AHEAD,
		y = REST_HIGH + bob,
		z = boss.z + rz * REST_SIDE * s + fz * REST_AHEAD,
		yaw = boss.yaw,
		pitch = 68 + math.sin(t * 0.9 + 2 * s) * 6,
		roll = 0,
		curl = 0.3 + math.sin(t * 1.7 + s) * 0.12,
	}
end

-- slack, palm down on the floor beside the bell
function Hands.lie(side: Side, boss: Boss): Pose
	local fx, fz, rx, rz = look(boss.yaw)
	local s = sign(side)
	return {
		x = boss.x + rx * REST_SIDE * s + fx * REST_AHEAD * 1.5,
		y = Hands.THICK / 2,
		z = boss.z + rz * REST_SIDE * s + fz * REST_AHEAD * 1.5,
		yaw = boss.yaw - s * 0.35,
		pitch = 0,
		roll = 0,
		curl = 0.55,
	}
end

local function smooth(k: number): number
	k = math.clamp(k, 0, 1)
	return k * k * (3 - 2 * k)
end

local function turn(a: number, b: number, k: number): number
	return a + ((b - a + math.pi) % (2 * math.pi) - math.pi) * k
end

local function mix(a: Pose, b: Pose, k: number): Pose
	local function n(x: number, y: number): number
		return x + (y - x) * k
	end
	return {
		x = n(a.x, b.x),
		y = n(a.y, b.y),
		z = n(a.z, b.z),
		yaw = turn(a.yaw, b.yaw, k),
		pitch = n(a.pitch, b.pitch),
		roll = n(a.roll, b.roll),
		curl = n(a.curl, b.curl),
	}
end

-- the pose it goes up to, the one it strikes in and the one it lies in
local function keys(m: Move, boss: Boss): (Pose, (number) -> Pose)
	local s = sign(m.side)
	local _, _, rx, rz = look(m.yaw)
	if m.path == "clap" then
		local function at(wide: number, high: number): Pose
			return {
				x = m.x + rx * wide * s,
				y = high,
				z = m.z + rz * wide * s,
				yaw = m.yaw,
				pitch = 0,
				roll = 90 * s,
				curl = 0,
			}
		end
		return at(CLAP_WIDE, CLAP_HIGH + 3),
			function(t: number): Pose
				local k = math.clamp((t - (m.blow - FALL)) / FALL, 0, 1)
				return at(CLAP_WIDE + (CLAP_SHUT - CLAP_WIDE) * k * k * k, CLAP_HIGH)
			end
	elseif m.path == "sweep" then
		-- from its own side across to the other
		local function at(deg: number): Pose
			local yaw = m.yaw + math.rad(deg)
			local fx, fz = look(yaw)
			return {
				x = boss.x + fx * SWEEP_AT,
				y = Hands.THICK / 2,
				z = boss.z + fz * SWEEP_AT,
				yaw = yaw,
				pitch = 0,
				roll = 0,
				curl = 0.1,
			}
		end
		local from = -SWEEP_HALF * s
		return at(from * 1.1),
			function(t: number): Pose
				local k = math.clamp((t - (m.blow - SWEEP_BEFORE)) / (SWEEP_BEFORE + SWEEP_AFTER), 0, 1)
				return at(from - 2 * from * smooth(k))
			end
	end
	local x, z = m.x + rx * m.off * s, m.z + rz * m.off * s
	local high: Pose = { x = x, y = HANG, z = z, yaw = m.yaw, pitch = -14, roll = 0, curl = 0 }
	local low: Pose = { x = x, y = Hands.THICK / 2, z = z, yaw = m.yaw, pitch = 0, roll = 0, curl = 0.05 }
	return high,
		function(t: number): Pose
			local k = math.clamp((t - (m.blow - FALL)) / FALL, 0, 1)
			return mix(high, low, k * k * k)
		end
end

-- where a hand is. moves: all that are still known, in any order. A later one takes it from where the earlier left it
function Hands.pose(moves: { Move }, side: Side, boss: Boss, t: number): Pose
	local best: Move? = nil
	for _, m in moves do
		if m.side == side and m.show <= t and (not best or m.show > best.show) then
			best = m
		end
	end
	if not best then
		return Hands.rest(side, boss, t)
	end
	local m: Move = best
	local high, strike = keys(m, boss)
	if t >= m.blow + m.open then
		local k = (t - m.blow - m.open) / BACK
		if k >= 1 then
			return Hands.rest(side, boss, t)
		end
		return mix(strike(m.blow + m.open), Hands.rest(side, boss, t), smooth(k))
	end
	-- the sweep is under way before its blow lands
	local goes = m.blow - (if m.path == "sweep" then SWEEP_BEFORE else FALL)
	if t >= goes then
		return strike(t)
	end
	local earlier = {}
	for _, other in moves do
		if other ~= m and other.show < m.show then
			table.insert(earlier, other)
		end
	end
	local from = Hands.pose(earlier, side, boss, m.show)
	-- slowly up, then it hangs there
	local k = smooth((t - m.show) / math.max((goes - m.show) * 0.75, 0.1))
	local out = mix(from, high, k)
	if m.path == "fall" then
		out.y += math.sin(k * math.pi) * 6
		if k >= 1 then
			out.y += math.sin(t * 40) * 0.25
		end
	end
	return out
end

-- low enough to be struck by somebody on the floor
function Hands.low(pose: Pose): boolean
	return pose.y <= Hands.THICK / 2 + 3 and math.abs(pose.pitch) < 40
end

-- the point of a hand nearest to somebody, on the floor plan
function Hands.near(pose: Pose, x: number, z: number): (number, number)
	local fx, fz, rx, rz = look(pose.yaw)
	local dx, dz = x - pose.x, z - pose.z
	local along = math.clamp(dx * fx + dz * fz, -(Hands.LONG / 2 - 1), Hands.LONG / 2 - 1)
	local across = math.clamp(dx * rx + dz * rz, -(Hands.WIDE / 2 - 1), Hands.WIDE / 2 - 1)
	return pose.x + fx * along + rx * across, pose.z + fz * along + rz * across
end

function Hands.new(): Bars
	return { left = { L = 1, R = 1 }, limp = {} }
end

function Hands.limp(bars: Bars, side: Side, now: number): boolean
	local til = bars.limp[side]
	if til and now >= til then
		bars.limp[side], bars.left[side] = nil, 1
		til = nil
	end
	return til ~= nil
end

-- share: what the blow takes, as a part of the boss's full health. True when it is this blow that leaves it slack
function Hands.hit(bars: Bars, side: Side, share: number, now: number): boolean
	if Hands.limp(bars, side, now) then
		return false
	end
	bars.left[side] -= share / Hands.SHARE
	if bars.left[side] > 1e-6 then
		return false
	end
	bars.left[side], bars.limp[side] = 0, now + Hands.LIMP
	return true
end

function Hands.restore(bars: Bars)
	bars.left.L, bars.left.R = 1, 1
	table.clear(bars.limp)
end

return Hands
