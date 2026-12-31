local fs = require("@lune/fs")

local Finisher = require("../src/shared/Rules/Finisher")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local FinisherShot = require("../src/shared/Rules/FinisherShot")

local HEIGHTS = { person = 7.5, big = 11, giant = 17 }

local function each(run)
	for weapon, kit in FinisherMoves.kits :: any do
		for _, version in { "break", "kill" } do
			for size, height in HEIGHTS do
				local found = kit[version] and kit[version][size]
				assert(found, `{weapon} has no {version} {size}`)
				run(found, `{weapon} {version} {size}`, version, height)
			end
		end
	end
end

local tests = {}

local function clips()
	local all = {}
	for _, file in fs.readDir("src/shared/Data") do
		local part = string.match(file, "^(Clips6Finish%a+)%.luau$")
		if part then
			for name, clip in (require :: any)(`../src/shared/Data/{part}`) do
				all[name] = clip
			end
		end
	end
	return all
end

local function close(a: number, b: number): boolean
	return math.abs(a - b) < 0.01
end

tests["every version and size has its beats in order, its blows and a clip of that length"] = function()
	local all = clips()
	each(function(found, name, version)
		local b = found.beats
		assert(b.meet < b.contact and b.contact < b.hold and b.hold < b.cut, `{name}: out of order`)
		assert(b.cut < b.free and b.free <= b.length, `{name}: out of order at the end`)
		local seconds = if version == "kill" then { 2.6, 3.3 } else { 2, 2.6 }
		assert(b.length >= seconds[1] and b.length <= seconds[2], `{name}: lasts {b.length}`)
		local whole = 0
		for _, blow in b.blows do
			whole += blow.part
		end
		assert(close(whole, 1) and close(b.blows[#b.blows].at, b.cut), `{name}: blows`)
		local clip = all[found.clip]
		assert(clip, `{name}: no clip {found.clip}`)
		assert(math.abs(clip.length - b.length) < 0.02, `{name}: the clip is {clip.length}`)
		local last = 0
		for _, event in found.events do
			assert(event.t >= last and event.t <= b.length, `{name}: event {event.what}`)
			last = event.t
		end
		assert(found.lock[1].t <= b.contact + 0.001 and found.lock[#found.lock].t >= b.hold - 0.001, `{name}: lock`)
	end)
end

tests["the wound stays on the blade from the blow to the rip"] = function()
	each(function(found, name, _, height)
		local b = found.beats
		local p = { 0.3, height * 0.55, -1.2 }
		local plan = FinisherShot.plan(found, p, height)
		for _, lock in found.lock do
			local t = math.clamp(lock.t, b.contact, b.hold)
			local frame = FinisherShot.struck(found, plan, b, p, t)
			local q = { p[1], p[2], p[3], 0, 0, 0, 1 }
			local x, y, z, w = frame[4], frame[5], frame[6], frame[7]
			local tx, ty, tz = 2 * (y * q[3] - z * q[2]), 2 * (z * q[1] - x * q[3]), 2 * (x * q[2] - y * q[1])
			local at = {
				frame[1] + q[1] + w * tx + y * tz - z * ty,
				frame[2] + q[2] + w * ty + z * tx - x * tz,
				frame[3] + q[3] + w * tz + x * ty - y * tx,
			}
			local goal =
				FinisherShot.from(plan, { found.wound[1] + lock.x, found.wound[2] + lock.y, found.wound[3] + lock.z })
			if close(lock.t, t) then
				assert(close(at[1], goal[1]) and close(at[3], goal[3]), `{name}: off the blade at {t}`)
			end
		end
		local start = FinisherShot.struck(found, plan, b, p, 0)
		assert(close(start[1], 0) and close(start[3], 0), `{name}: the boss moves before it is touched`)
	end)
end

tests["the lens stays above the floor"] = function()
	each(function(found, name, _, height)
		local plan = FinisherShot.plan(found, { 0, height * 0.55, -1.2 }, height)
		for i = 0, 60 do
			local t = found.beats.length * i / 60
			for _, side in { 1, -1 } do
				local shot = FinisherShot.lens(found, plan, t, side, FinisherShot.wide(height))
				assert(shot.from[2] >= 0.5, `{name}: the lens is in the floor at {t}`)
			end
		end
	end)
end

tests["a kit's finisher is picked by weapon, size and whether the boss is beaten"] = function()
	local beaten = FinisherMoves.BEATEN
	local entry, name = FinisherMoves.pick("greatsword", 17, beaten)
	assert(entry and name == "kill giant", name)
	local struck, other = FinisherMoves.pick("greatsword", 7.5, beaten + 100)
	assert(struck and other == "break person", other)
	assert(struck.beats.length == struck.kit.beats.length)
	assert(FinisherMoves.size(FinisherMoves.PERSON) == "big" and FinisherMoves.size(Finisher.GIANT) == "giant")
	assert(FinisherMoves.pick("no such weapon", 8, 100) == nil)
end

return tests
