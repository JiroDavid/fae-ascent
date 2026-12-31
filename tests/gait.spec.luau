local WeaponStandIns = require("../src/shared/Data/WeaponStandIns")
local Gait = require("../src/shared/Rules/Gait")
local Gaits = require("../src/shared/Data/Gaits")
local WeaponTypes = require("../src/shared/Data/WeaponTypes")

local DIRECTIONS = { { 0, -1 }, { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0.7, -0.7 } }
local PARTS = { "body", "chest", "rightFoot", "leftFoot" }

local function each(run)
	for name, style in Gaits.styles do
		for _, pace in { "walk", "run" } do
			for _, dir in DIRECTIONS do
				run(`{name} {pace}`, style[pace], dir[1], dir[2])
			end
		end
	end
end

return {
	["every weapon has its own way to stand, walk and run"] = function()
		for id in WeaponTypes do
			local style = assert(Gaits.styles[id], id)
			assert(#style.acts >= 1, id)
			-- a borrowed weapon walks like its donor until it has a gait, see Data/WeaponStandIns
			local donor = WeaponStandIns.moves[id]
			if donor then
				assert(style == Gaits.styles[donor], id)
				continue
			end
			for other, theirs in Gaits.styles do
				if WeaponStandIns.moves[other] then
					continue
				end
				assert(other == id or (theirs.walk ~= style.walk and theirs.run ~= style.run), id)
			end
		end
	end,
	["only a felyn runs on all fours"] = function()
		assert(Gaits.of("claws", "felyn").run.paws and not Gaits.of("claws", "umbral").run.paws)
		assert(Gaits.of(nil, "") == Gaits.styles.blade)
	end,
	["steps never jump, not even where a cycle starts over"] = function()
		each(function(name, stride, x, z)
			local before = Gait.step(stride, 0, x, z, 1)
			for i = 1, 400 do
				local now = Gait.step(stride, i / 200, x, z, 1)
				for _, part in PARTS do
					for k, value in now[part] do
						local most = if k > 3 or part == "chest" then 3 else 0.12
						assert(math.abs(value - before[part][k]) < most, `{name} {part} {k} at {i / 200}`)
					end
				end
				for _, hand in { "right", "left" } do
					for k, value in now[hand][1] do
						assert(math.abs(value - before[hand][1][k]) < 0.12, `{name} {hand} at {i / 200}`)
					end
				end
				before = now
			end
		end)
	end,
	["feet, paws and a dragged blade stay on top of the ground"] = function()
		each(function(name, stride, x, z)
			for i = 0, 60 do
				local key = Gait.step(stride, i / 60, x, z, 1)
				assert(key.rightFoot[3] >= 0 and key.leftFoot[3] >= 0, name)
				assert(key.right[1][2] > -2.9 and key.left[1][2] > -2.9, name)
				if stride.drag then
					assert(math.abs(key.right[1][2] + key.right[2][2] * stride.drag + 2.92) < 0.02, name)
				end
			end
		end)
	end,
	["feet push against the ground the way the body goes"] = function()
		each(function(name, stride, x, z)
			if stride.hover then
				return
			end
			local a = Gait.step(stride, 0.02, x, z, 1).rightFoot
			local b = Gait.step(stride, stride.duty * 0.6, x, z, 1).rightFoot
			assert((b[1] - a[1]) * x + (b[2] - a[2]) * z < -0.5, name)
		end)
	end,
	["at every speed a foot on the ground stays where it is"] = function()
		for name, style in Gaits.styles do
			for pace, usual in { walk = 18, run = 36 } do
				if style[pace].hover then
					continue
				end
				for _, speed in { 6, 12, 18, 27, 36, 42 } do
					local size = math.clamp(speed / usual, 0.35, 1)
					local stride, rate = Gait.match(style[pace], size, speed)
					local a = Gait.step(stride, 0.02, 0, -1, size).rightFoot
					local b = Gait.step(stride, stride.duty * 0.9, 0, -1, size).rightFoot
					local back = (b[2] - a[2]) / (stride.duty * 0.9 - 0.02) * rate
					assert(math.abs(back - speed) < 0.5, `{name} {pace} at {speed}: {back}`)
					assert(rate <= 4.5 and stride.stride <= math.max(style[pace].stride, 3.2), name)
				end
			end
		end
	end,
	["both legs reach their feet all the way through a step, and front paws are as fast as the ground"] = function()
		for name, style in Gaits.styles do
			for pace, speed in { walk = 18, run = 36 } do
				if style[pace].hover then
					continue
				end
				local stride, rate = Gait.match(style[pace], 1, speed)
				for _, dir in DIRECTIONS do
					for i = 0, 99 do
						local key = Gait.step(stride, i / 100, dir[1], dir[2], 1)
						assert(Gait.dip(key.body, { key.rightFoot, key.leftFoot }) < 0.02, `{name} {pace} {i}`)
					end
				end
				if stride.paws then
					-- the right one comes down at 0.54 of a cycle
					local a = Gait.step(stride, 0.55, 0, -1, 1).right[1][3]
					local b = Gait.step(stride, 0.65, 0, -1, 1).right[1][3]
					assert(math.abs((b - a) / 0.1 * rate - speed) < 1, `{name}: {(b - a) / 0.1 * rate}`)
				end
			end
		end
	end,
	["idle acts start and end standing still, with their moments in order"] = function()
		for name, style in Gaits.styles do
			for _, act in style.acts do
				local last = -1
				for _, key in act.keys do
					assert(key.t > last, `{name} {key.t}`)
					last = key.t
				end
				assert(last == act.duration and act.keys[#act.keys].body == style.idle.body, name)
			end
		end
	end,
}
