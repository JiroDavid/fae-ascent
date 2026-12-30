local Enemy = require("../src/shared/Rules/Enemy")
local Mobs = require("../src/shared/Data/Mobs")
local WarnShape = require("../src/shared/Rules/WarnShape")
local BossFights = require("../src/shared/Data/BossFights")
local BossFx = require("../src/shared/Rules/BossFx")
local Hazard = require("../src/shared/Rules/Hazard")

local function inside(loop, x: number, z: number): boolean
	local odd = false
	for i, a in loop do
		local b = loop[i % #loop + 1]
		if (a[2] > z) ~= (b[2] > z) and x < (b[1] - a[1]) * (z - a[2]) / (b[2] - a[2]) + a[1] then
			odd = not odd
		end
	end
	return odd
end

-- how bright a colour is and how far two are apart, as the eye sees it (CIE Lab)
local function lab(c: { number }): { number }
	local v = {}
	for i = 1, 3 do
		local x = c[i] / 255
		v[i] = if x > 0.04045 then ((x + 0.055) / 1.055) ^ 2.4 else x / 12.92
	end
	local function f(t: number): number
		return if t > 0.008856 then t ^ (1 / 3) else 7.787 * t + 16 / 116
	end
	local x = f((0.4124 * v[1] + 0.3576 * v[2] + 0.1805 * v[3]) / 0.9505)
	local y = f(0.2126 * v[1] + 0.7152 * v[2] + 0.0722 * v[3])
	local z = f((0.0193 * v[1] + 0.1192 * v[2] + 0.9505 * v[3]) / 1.089)
	return { 116 * y - 16, 500 * (x - y), 200 * (y - z) }
end

return {
	["what is drawn on the ground is what hurts"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				if attack.style == "ranged" or attack.zones then
					continue
				end
				for index, blow in Enemy.blows(attack) do
					local long = if attack.sweep then select(3, Enemy.landing(attack, index, 20)) else 0
					local loops = WarnShape.loops(attack, index, long)
					assert(#loops > 0, `{kind} {id} has no line`)
					local turn = Enemy.turnOf(blow.shape, index)
					local wrong, count = 0, 0
					for x = -56, 56, 1.1 do
						for z = -56, 56, 1.1 do
							local drawn = false
							for _, loop in loops do
								local here = inside(loop, x, z)
								if blow.shape.kind == "ring" then
									drawn = drawn ~= here
								else
									drawn = drawn or here
								end
							end
							local hurts
							if attack.sweep then
								local near = z - math.clamp(z, -long, 0)
								hurts = x * x + near * near <= attack.sweep.radius ^ 2
							else
								hurts = Enemy.inShape(blow.shape, turn, x, z, 0)
							end
							count += if hurts then 1 else 0
							-- under its own body nobody is safe from a cone, that is not drawn
							wrong += if drawn ~= hurts and x * x + z * z > 2.3 then 1 else 0
						end
					end
					-- round lines are drawn with straight pieces
					assert(wrong <= math.max(count * 0.05, 4), `{kind} {id} {index}: {wrong} of {count} points differ`)
				end
			end
		end
	end,
	["a mark lies where the blow lands, and lies there in time"] = function()
		local problems = {}
		local function check(kind: string, id: string, distance: number, angle: number, frame: number)
			local data = Mobs[kind]
			local attack = data.attacks[id]
			local b = Enemy.new(kind, 1, 3, -7, 0)
			b.yaw = 0.7
			local fight = (data :: any).fight
			if fight then
				b.memory, b.phase = { same = 0, pressure = 0, streak = 0, restUntil = 0, side = 1, sideUntil = 0 }, 1
			end
			local fx, fz = Enemy.look(b.yaw + angle)
			local sense = {
				target = { x = b.x + fx * distance, z = b.z + fz * distance, seen = true },
				corner = nil,
				ask = function()
					return true
				end,
				room = function(_, _, far)
					return far
				end,
				roll = function()
					return 0.5
				end,
				slow = 0,
				pushX = 0,
				pushZ = 0,
			}
			Enemy.become(b, "telegraph", 0)
			b.attack, b.fired, b.locked, b.reach, b.last, b.planted = id, 0, false, 0, 0, 0
			b.fromX, b.fromZ = b.x, b.z
			if (attack :: any).moves then
				b.reach = 1
			end
			-- what the clients were told: MobService sends it whenever version changes
			local told, version = { x = b.x, z = b.z, yaw = b.yaw, reach = 0, locked = false }, -1
			local marks: { [number]: { x: number, z: number, yaw: number, since: number } } = {}
			local seen = {}
			local t = 0
			while t < attack.duration + 0.2 and b.attack == id do
				t += frame
				local events = Enemy.step(b, sense :: any, t, frame)
				local function mark(at: number)
					local index = Enemy.nextBlow(attack, at)
					local blow = index and Enemy.blows(attack)[index]
					if not index or not blow or not told.locked or at < blow.settled then
						return
					end
					local ahead, right = Enemy.landing(attack, index, told.reach)
					local lx, lz = Enemy.look(told.yaw)
					local x, z = told.x + lx * ahead - lz * right, told.z + lz * ahead + lx * right
					local old = marks[index]
					if not old or math.abs(old.x - x) + math.abs(old.z - z) + math.abs(old.yaw - told.yaw) > 0.05 then
						marks[index] = { x = x, z = z, yaw = told.yaw, since = at }
					end
				end
				-- drawn from what was known a frame ago
				mark(t - frame)
				for _, event in events do
					if event.type == "hit" then
						local at = marks[event.index]
						local x, z = b.x + (event.dx or 0), b.z + (event.dz or 0)
						local label = `{kind} {id} {event.index} at {distance}`
						seen[event.index] = true
						if not at then
							table.insert(problems, `{label}: no mark`)
						elseif
							math.abs(at.x - x) + math.abs(at.z - z) > 0.05
							or math.abs(at.yaw - (event.yaw or 0)) > 0.01
						then
							table.insert(
								problems,
								`{label}: off by {at.x - x}, {at.z - z}, {at.yaw - (event.yaw or 0)}`
							)
						elseif not attack.plain and attack.hits[event.index] - at.since < 0.1 then
							table.insert(problems, `{label}: only there {attack.hits[event.index] - at.since}`)
						end
					elseif event.type == "sweep" then
						-- the body never leaves its lane
						local at = marks[event.index]
						local _, _, long = Enemy.landing(attack, event.index, told.reach)
						local lx, lz = Enemy.look(b.yaw)
						if not at then
							table.insert(problems, `{kind} {id}: runs without a mark`)
							continue
						end
						local along = (b.x - at.x) * lx + (b.z - at.z) * lz
						local across = (b.x - at.x) * -lz + (b.z - at.z) * lx
						if along < -0.5 or along > long + 2 or math.abs(across) > 0.1 then
							table.insert(problems, `{kind} {id}: {along} of {long}, {across} aside`)
						end
						seen[event.index] = true
					end
				end
				if b.version ~= version then
					version = b.version
					local x, z = Enemy.origin(b)
					told = { x = x, z = z, yaw = b.yaw, reach = b.reach, locked = b.locked }
				end
			end
			for index in Enemy.blows(attack) do
				if not (attack.style == "ranged" or attack.zones) and not seen[index] then
					table.insert(problems, `{kind} {id}: blow {index} never came`)
				end
			end
		end
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				for _, distance in { math.max(attack.from, 3), (attack.from + math.min(attack.to, 40)) / 2 } do
					for _, frame in { 1 / 60, 1 / 23 } do
						check(kind, id, distance, 0.3, frame)
					end
				end
			end
		end
		table.sort(problems)
		assert(#problems == 0, "\n" .. table.concat(problems, "\n", 1, math.min(#problems, 40)))
	end,
	["how far a body goes is known when it aims"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				for _, step in (attack :: any).moves or {} do
					assert(not step.reach or step.from >= attack.track, `{kind} {id}`)
					assert(not step.aim or step.aim < step.from, `{kind} {id}`)
				end
			end
		end
	end,
	["the fill is as big as the line when the blow lands, and hardly there at the start"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				for index, blow in Enemy.blows(attack) do
					assert(WarnShape.filled(attack, blow.at - 1e-6) > 0.999, `{kind} {id}`)
					local before = Enemy.blows(attack)[index - 1]
					local from = math.max(blow.settled, if before then before.til + 1e-6 else 0)
					assert(WarnShape.filled(attack, from) < 0.01, `{kind} {id}`)
					for _, face in WarnShape.faces(attack, index, 8) do
						assert(#WarnShape.pieces(face) == #WarnShape.pieces(WarnShape.grown(face, 0)), `{kind} {id}`)
						for _, piece in WarnShape.pieces(WarnShape.grown(face, 0.3)) do
							assert(#piece.at == 12 and math.min(table.unpack(piece.size)) > 0, `{kind} {id}`)
						end
					end
				end
			end
		end
	end,
	["every part of an interior lies inside of its line"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				for index in Enemy.blows(attack) do
					local loops = WarnShape.loops(attack, index, 10)
					for _, face in WarnShape.faces(attack, index, 10) do
						for _, piece in WarnShape.pieces(face) do
							local x, z = piece.at[1], piece.at[3]
							local seen = false
							for _, loop in loops do
								-- the middle of a wedge lies on its slanted side, which is the line itself
								seen = seen or inside(loop, x - 0.05, z) or inside(loop, x + 0.05, z)
							end
							assert(seen, `{kind} {id}: {x}, {z}`)
						end
					end
				end
			end
		end
	end,
	["the form of a mark says how to answer, and the sound says the same"] = function()
		local wrong = {}
		local letter = { parry = "[Pp]", dodge = "[Dd]", jump = "[Jj]", out = "W" }
		for kind, row in BossFights do
			for id in row.attacks do
				local attack = Mobs[kind].attacks[id]
				local word = BossFx.answer(kind, id)
				for index, blow in Enemy.blows(attack) do
					if blow.law or attack.style == "ranged" then
						continue
					end
					local answers = blow.answers or ""
					local form = WarnShape.form(attack, index)
					if not string.find(answers, letter[word]) then
						table.insert(wrong, `{kind} {id} {index}: sounds like {word}, but only {answers} helps`)
					end
					local means = { parry = "P", roll = "D", jump = "J", out = "W" }
					if not string.find(string.upper(answers), means[form]) then
						table.insert(wrong, `{kind} {id} {index}: drawn as {form}, but only {answers} helps`)
					end
				end
			end
		end
		table.sort(wrong)
		assert(#wrong == 0, "\n" .. table.concat(wrong, "\n"))
	end,
	["the second edge lies inside of the first, and the band to jump ends on it"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				for index in Enemy.blows(attack) do
					if attack.style == "ranged" or attack.zones then
						continue
					end
					local form = WarnShape.form(attack, index)
					local loops = WarnShape.loops(attack, index, 0)
					if form == "out" and #loops ~= 2 then
						for i, loop in WarnShape.loops(attack, index, 0, WarnShape.double(attack, index)) do
							for _, p in loop do
								assert(inside(loops[i], p[1], p[2]), `{kind} {id} {index}: {p[1]}, {p[2]}`)
							end
						end
					elseif form == "jump" then
						local start, full = WarnShape.front(attack, index, 0), WarnShape.front(attack, index, 1)
						for i, line in full do
							assert(#line == #start[i], `{kind} {id}`)
							for _, p in line do
								local near = math.huge
								for _, loop in loops do
									for j, a in loop do
										local c = loop[j % #loop + 1]
										local x, z = c[1] - a[1], c[2] - a[2]
										local k =
											math.clamp(((p[1] - a[1]) * x + (p[2] - a[2]) * z) / (x * x + z * z), 0, 1)
										near = math.min(near, (a[1] + x * k - p[1]) ^ 2 + (a[2] + z * k - p[2]) ^ 2)
									end
								end
								assert(near < 0.1, `{kind} {id} {index}: {near}`)
							end
						end
					end
				end
			end
		end
	end,
	["every patch says what comes out of the ground"] = function()
		for kind, mob in Mobs do
			for id, attack in mob.attacks do
				assert(not attack.zones or Hazard.GROUNDS[attack.zones.ground], `{kind} {id}`)
			end
		end
	end,
	["the line stands out on grass, stone and dark ground, by day and at night"] = function()
		local grounds = {
			grass = { 86, 125, 70 },
			stone = { 118, 124, 112 },
			pavement = { 164, 150, 120 },
			dark = { 40, 38, 42 },
			moss = { 52, 70, 48 },
		}
		local rim = lab(WarnShape.RIM)
		for name, ground in grounds do
			for _, light in { 1, 0.45 } do
				local g = lab({ ground[1] * light, ground[2] * light, ground[3] * light })
				local far = math.sqrt((rim[1] - g[1]) ^ 2 + (rim[2] - g[2]) ^ 2 + (rim[3] - g[3]) ^ 2)
				assert(far > 45, `{name}: {far}`)
			end
		end
	end,
}
