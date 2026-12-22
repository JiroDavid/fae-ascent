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
	["a teleport is a camera move longer than the jump distance in one frame"] = function()
		assert(TreeLod.JUMP >= 200 and TreeLod.JUMP <= 400)
		assert(not TreeLod.jumped(TreeLod.JUMP) and TreeLod.jumped(TreeLod.JUMP + 1))
		assert(not TreeLod.jumped(30))
		assert(TreeLod.RESTORE_MAX >= 20 and TreeLod.RESTORE_TIME <= 0.0005)
	end,
	["restores always come before conversions, stale entries are dropped"] = function()
		local near, far = TreeLod.newQueue(), TreeLod.newQueue()
		local cells = {}
		-- a row of cells along x, camera at the origin, threshold 1000
		for k = 1, 30 do
			local x = k * 100
			local c = TreeLod.newCell(x, 0, 0, x + 50, 50, 50)
			cells[k] = c
		end
		for _, c in cells do
			TreeLod.evaluate(c, -5000, 0, 0, 1000, 0, true, near, far)
		end
		assert(TreeLod.size(far) == 30 and TreeLod.size(near) == 0)
		-- convert half of them
		for _ = 1, 15 do
			local c, restore = TreeLod.nextCell(near, far)
			assert(c and not restore)
			TreeLod.finish(c :: any, restore, near, far)
		end
		-- the camera comes back near the row: cells 1..9 are within 1000 of the origin
		for _, c in cells do
			TreeLod.evaluate(c, 0, 0, 0, 1000, 5000, true, near, far)
		end
		local restores, seenFar = 0, false
		while true do
			local c, restore = TreeLod.nextCell(near, far)
			if not c then
				break
			end
			if restore then
				assert(not seenFar, "a restore came after a conversion")
				assert(not c.far)
				restores += 1
			else
				seenFar = true
				assert(c.far)
			end
			TreeLod.finish(c, restore, near, far)
		end
		assert(restores == 9, `restores {restores}`)
		assert(TreeLod.size(near) == 0 and TreeLod.size(far) == 0)
		assert(near.head == 1 and near.tail == 0 and next(near.items) == nil and next(far.items) == nil)
		for _, c in cells do
			assert(not c.inNear and not c.inFar)
		end
	end,
	["a cell that flips far then near before it was converted is never converted"] = function()
		local near, far = TreeLod.newQueue(), TreeLod.newQueue()
		local c = TreeLod.newCell(0, 0, 0, 10, 10, 10)
		assert(TreeLod.evaluate(c, 3000, 0, 0, 1000, 0, false, near, far) == 1)
		assert(TreeLod.evaluate(c, 0, 0, 0, 1000, 3000, false, near, far) == -1)
		local got, restore = TreeLod.nextCell(near, far)
		assert(got == c and restore)
		TreeLod.finish(c, restore, near, far)
		assert(TreeLod.nextCell(near, far) == nil)
	end,
	["without force a cell waits for its recheck travel, a teleport re-measures it at once"] = function()
		local near, far = TreeLod.newQueue(), TreeLod.newQueue()
		local c = TreeLod.newCell(0, 0, 0, 10, 10, 10)
		TreeLod.evaluate(c, 3000, 0, 0, 1000, 0, false, near, far)
		assert(c.far and c.recheck == 3000 - 10 - 1000)
		-- the camera jumped next to the cell, but the summed travel was not yet added
		assert(TreeLod.evaluate(c, 5, 5, 5, 1000, 0, false, near, far) == 0 and c.far)
		assert(TreeLod.evaluate(c, 5, 5, 5, 1000, 0, true, near, far) == -1 and not c.far)
	end,
	["after a teleport the restores run nearest first, from any queue position"] = function()
		local near, far = TreeLod.newQueue(), TreeLod.newQueue()
		local cells = {}
		for k, x in { 900, 100, 500, 0, 700, 300 } do
			cells[k] = TreeLod.newCell(x, 0, 0, x + 10, 10, 10)
			TreeLod.evaluate(cells[k], 5000, 0, 0, 1000, 0, true, near, far)
		end
		while TreeLod.nextCell(near, far) do
			local c, restore = TreeLod.nextCell(near, far)
			TreeLod.finish(c :: any, restore, near, far)
		end
		-- a stale entry ahead of the real ones, so head is not 1 after it is dropped
		local stale = TreeLod.newCell(-50, 0, 0, -40, 10, 10)
		TreeLod.enqueue(stale, near, far)
		stale.far = true
		for _, c in cells do
			TreeLod.evaluate(c, -2000, 0, 0, 1000, 1e4, true, near, far)
		end
		assert(TreeLod.size(near) == 1)
		for _, c in cells do
			TreeLod.evaluate(c, 0, 0, 0, 1000, 2e4, true, near, far)
		end
		assert(TreeLod.size(near) == 7)
		TreeLod.nextCell(near, far)
		assert(near.head == 2)
		TreeLod.nearestFirst(near)
		assert(near.head == 1 and near.tail == 6 and near.items[7] == nil)
		local prev = -1
		for _ = 1, 6 do
			local c, restore = TreeLod.nextCell(near, far)
			assert(c and restore and c.dist >= prev)
			prev = c.dist
			TreeLod.finish(c, restore, near, far)
		end
		assert(prev == 900 and TreeLod.size(near) == 0)
	end,
	["restoring every cell inside the threshold fits in a few frames"] = function()
		-- Elderwood has about 6,200 leaves; the largest view within 1000 studs holds fewer than 2,500
		local frames = math.ceil(2500 / TreeLod.RESTORE_MAX)
		assert(frames <= 90, `{frames} frames`)
	end,
	["High keeps full tree detail unless validated, lower levels switch no farther than higher ones"] = function()
		local h, m, l = Graphics.PRESETS.High, Graphics.PRESETS.Medium, Graphics.PRESETS.Low
		assert(m.treeDetail ~= nil and l.treeDetail ~= nil)
		assert((l.treeDetail :: number) <= (m.treeDetail :: number))
		assert((m.treeDetail :: number) <= (h.treeDetail or math.huge))
		assert(h.treeDetail == nil or h.treeDetail >= 500)
	end,
}
