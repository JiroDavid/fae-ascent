local BarView = require("../src/shared/Rules/BarView")
local CameraRules = require("../src/shared/Rules/CameraRules")
local EyeView = require("../src/shared/Rules/EyeView")

local FRAME = 1 / 60

return {
	["the spring arrives in time, never swings over and does not care about the frame rate"] = function()
		local ends = {}
		for _, dt in { 1 / 240, 1 / 60, 1 / 20 } do
			local at, speed = 0, 0
			for _ = 1, math.round(0.2 / dt) do
				local before = at
				at, speed = CameraRules.spring(at, speed, 1, 24, dt)
				assert(at > before and at <= 1)
			end
			table.insert(ends, at)
		end
		assert(ends[1] > 0.94 and math.abs(ends[1] - ends[2]) < 1e-6 and math.abs(ends[1] - ends[3]) < 1e-6)
		local at, speed = CameraRules.spring(0, 0, 1, 24, 10)
		assert(math.abs(at - 1) < 1e-6 and math.abs(speed) < 1e-6)
	end,
	["the camera stays close to a body that falls and settles softly when it lands"] = function()
		local at, speed, y = 0, 0, 0
		for _ = 1, 60 do
			y -= 100 * FRAME
			at, speed = CameraRules.trail(at, speed, y, 24, 1, FRAME)
			assert(math.abs(at - y) <= 1 + 1e-6)
		end
		for i = 1, 30 do
			local before = at
			at, speed = CameraRules.trail(at, speed, y, 24, 1, FRAME)
			assert(at >= y - 1e-6 and at <= before, `frame {i}`)
		end
		assert(at - y < 0.01)
	end,
	["a turn takes the short way"] = function()
		assert(math.abs(CameraRules.turn(math.rad(170), math.rad(-170)) - math.rad(20)) < 1e-6)
		assert(math.abs(CameraRules.turn(math.rad(-10), math.rad(30)) - math.rad(40)) < 1e-6)
	end,
	["the eyes leave out the bobbing and go along to the ground"] = function()
		assert(EyeView.share(0.2, false) <= 0.31 and EyeView.share(0.3, true) == 0)
		assert(EyeView.share(3, false) == 1 and EyeView.share(3, true) == 1)
		local last = 0
		for i = 0, 300 do
			local gone = i / 100 * EyeView.share(i / 100, false)
			assert(gone >= last, "further down is never higher up")
			last = gone
		end
	end,
	["the lens is never in the torso, standing or bent over"] = function()
		local hx, hy, hz = 1 + EyeView.MARGIN, 0.8 + EyeView.MARGIN, 0.5 + EyeView.MARGIN
		assert(EyeView.clear(0, EyeView.REST + EyeView.UP - 0.2, -0.25, hx, hy, hz) == 0, "standing it is free anyway")
		for y = -0.5, 1.1, 0.1 do
			for z = -0.8, 0.8, 0.1 do
				local out = EyeView.clear(0, y, z, hx, hy, hz)
				local ny, nz = y + EyeView.OUT[1] * out, z + EyeView.OUT[2] * out
				assert(out > 0 and (ny >= hy - 1e-6 or nz <= -hz + 1e-6))
			end
		end
	end,
	["a collar is in the way, a shoulder plate and a breastplate are not"] = function()
		assert(EyeView.collar(0, 0.2, 1.5, 0.8))
		assert(not EyeView.collar(1.4, 0, 1.4, 0.8))
		assert(not EyeView.collar(0, -0.3, 0.9, 0.8))
	end,
	["the bar stands clear of the arm and in the picture, goes from green to red and away when full"] = function()
		assert(BarView.side(-2.2, 11) == 2.6 and BarView.side(-2.2, 5) > 2.3 and BarView.side(-2.2, 3) == 2.3)
		assert(BarView.tint(1) == 0 and BarView.tint(0) == 2 and BarView.tint(0.4) == 1)
		local last = 0
		for i = 100, 0, -1 do
			local tint = BarView.tint(i / 100)
			assert(tint >= last and tint - last < 0.1)
			last = tint
		end
		local shown = 0
		for _ = 1, 10 do
			shown = BarView.seen(shown, 0, FRAME)
		end
		assert(shown == 1 and BarView.seen(shown, 0.2, FRAME) == 1)
		for _ = 1, 30 do
			shown = BarView.seen(shown, 1, FRAME)
		end
		assert(shown == 0)
	end,
}
