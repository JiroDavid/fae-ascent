local Graphics = require("../src/shared/Rules/Graphics")
local TreeLod = require("../src/shared/Rules/TreeLod")

local H = TreeLod.HYSTERESIS

return {
	["a near cell goes far only past the threshold plus the hysteresis"] = function()
		assert(TreeLod.want(500, false, 500) == false)
		assert(TreeLod.want(500 + H, false, 500) == false)
		assert(TreeLod.want(500 + H + 0.1, false, 500) == true)
	end,
	["a far cell stays far down to the threshold and comes back below it"] = function()
		assert(TreeLod.want(500 + 1, true, 500) == true)
		assert(TreeLod.want(500, true, 500) == true)
		assert(TreeLod.want(499.9, true, 500) == false)
	end,
	["no threshold keeps every cell near"] = function()
		assert(TreeLod.want(1e6, false, nil) == false and TreeLod.want(1e6, true, nil) == false)
		assert(TreeLod.margin(10, false, nil) == math.huge)
	end,
	["the margin is the camera travel that could reach the next switch"] = function()
		assert(TreeLod.margin(300, false, 500) == 500 + H - 300)
		assert(TreeLod.margin(800, true, 500) == 300)
		assert(TreeLod.margin(600, false, 500) == 0 and TreeLod.margin(400, true, 500) == 0)
		-- moving the camera by the margin can change the distance by at most the margin, so a skipped cell never
		-- misses its switch
		for _, d in { 0, 120, 539, 541, 2000 } do
			for _, far in { false, true } do
				local m = TreeLod.margin(d, far, 500)
				for _, step in { -1, 1 } do
					local moved = d + step * m * 0.999
					if moved >= 0 then
						assert(TreeLod.want(moved, far, 500) == far or m == 0)
					end
				end
			end
		end
	end,
	["box distance is zero inside and the straight-line gap outside"] = function()
		assert(TreeLod.boxDistance(0, 0, 0, 10, 10, 10, 5, 5, 5) == 0)
		assert(TreeLod.boxDistance(0, 0, 0, 10, 10, 10, 13, 14, 5) == 5)
		assert(TreeLod.boxDistance(0, 0, 0, 10, 10, 10, -3, 5, 5) == 3)
		assert(TreeLod.boxDistance(0, 0, 0, 10, 10, 10, 5, 110, 5) == 100)
	end,
	["trees in one cell share a key, neighbours differ, negative coordinates included"] = function()
		local c = TreeLod.CELL
		assert(TreeLod.key(1, 1) == TreeLod.key(c - 1, c - 1))
		assert(TreeLod.key(1, 1) ~= TreeLod.key(c + 1, 1) and TreeLod.key(1, 1) ~= TreeLod.key(1, c + 1))
		assert(TreeLod.key(-1, -1) ~= TreeLod.key(1, 1))
		assert(TreeLod.key(-5200, 900) == TreeLod.key(-5200 + 0.5, 900 + 0.5))
		assert(TreeLod.key(-5200, 900) ~= TreeLod.key(900, -5200))
	end,
	["only Elderwood tree kinds switch"] = function()
		for _, name in { "ETreeA", "ETreeB", "ETreeC", "ETreeD", "EFir", "EGiant" } do
			assert(TreeLod.MODELS[name])
		end
		assert(not TreeLod.MODELS.Flora and not TreeLod.MODELS.FloraBlossomA)
	end,
	["High keeps full tree detail unless validated, lower levels switch no farther than higher ones"] = function()
		local h, m, l = Graphics.PRESETS.High, Graphics.PRESETS.Medium, Graphics.PRESETS.Low
		assert(m.treeDetail ~= nil and l.treeDetail ~= nil)
		assert((l.treeDetail :: number) <= (m.treeDetail :: number))
		assert((m.treeDetail :: number) <= (h.treeDetail or math.huge))
		assert(h.treeDetail == nil or h.treeDetail >= 500)
	end,
}
