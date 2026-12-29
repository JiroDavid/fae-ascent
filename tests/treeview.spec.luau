local Skills = require("../src/shared/Data/Skills")
local SkillTree = require("../src/shared/Rules/SkillTree")
local TreeView = require("../src/shared/Rules/TreeView")

local BAR = 58
-- phone on its side, half a monitor, full monitors, a phone upright
local SHAPES = { { 640, 360 }, { 800, 339 }, { 954, 764 }, { 1366, 768 }, { 1920, 1080 }, { 3440, 1440 }, { 360, 780 } }

local function inside(box, wide: number, tall: number): boolean
	return box.x >= 0 and box.y >= 0 and box.x + box.w <= wide + 0.01 and box.y + box.h <= tall + 0.01
end
local function meets(a, b): boolean
	return a.x < b.x + b.w - 0.01 and b.x < a.x + a.w - 0.01 and a.y < b.y + b.h - 0.01 and b.y < a.y + a.h - 0.01
end
local function everySize(check: (number, number, string) -> ())
	for wide = 340, 3440, 61 do
		for tall = 330, 1440, 47 do
			check(wide, tall - BAR, `{wide} x {tall}`)
		end
	end
end

return {
	["the tree and its panel fill the height and never touch, in any window"] = function()
		everySize(function(wide, tall, size)
			local plan = TreeView.plan(wide, tall)
			assert(inside(plan.tree, wide, tall) and inside(plan.panel, wide, tall), size)
			assert(not meets(plan.tree, plan.panel), size)
			assert(not plan.journey or not meets(plan.journey, plan.tree), size)
			local low = math.max(plan.tree.y + plan.tree.h, plan.panel.y + plan.panel.h)
			assert(plan.tree.y <= 30 and tall - low <= 8 * plan.scale + 0.01, `{size}: empty sky`)
			assert(plan.panel.w >= 240 and plan.panel.h >= 100, `{size}: panel {plan.panel.w} x {plan.panel.h}`)
			assert(plan.tree.w >= 80, `{size}: tree {plan.tree.w}`)
		end)
	end,
	["words of the tree can be read where it opens"] = function()
		everySize(function(wide, tall, size)
			local plan = TreeView.plan(wide, tall)
			assert(plan.zoom * TreeView.LETTERS >= TreeView.SMALLEST - 0.01, size)
			assert(
				plan.fit * TreeView.WIDE <= plan.tree.w + 0.01 and plan.fit * TreeView.TALL <= plan.tree.h + 0.01,
				size
			)
		end)
	end,
	["the whole tree is seen at once from 954 x 764 on"] = function()
		for _, shape in SHAPES do
			local plan = TreeView.plan(shape[1], shape[2] - BAR)
			local whole = plan.zoom <= plan.fit
			assert(whole == (shape[1] >= 954), `{shape[1]} x {shape[2]}`)
			if whole then
				assert(plan.fit * TreeView.TALL > (shape[2] - BAR) * 0.88, `{shape[1]} x {shape[2]}: small tree`)
			end
		end
		assert(TreeView.plan(954, 706).beside and TreeView.plan(640, 302).beside)
		assert(not TreeView.plan(360, 722).beside)
	end,
	["no two skills of a race stand on each other"] = function()
		local byRace = {}
		for id, skill in Skills do
			local list = byRace[skill.race] or {}
			byRace[skill.race] = list
			local x, y = TreeView.at(skill.path, skill.rank, skill.twig == true, TreeView.WIDE)
			assert(x > 60 and x < TreeView.WIDE - 60 and y > 40 and y < TreeView.TALL - 40, id)
			for other, at in list do
				assert(math.abs(at.x - x) > 110 or math.abs(at.y - y) > 62, `{id} and {other}`)
			end
			list[id] = { x = x, y = y }
		end
	end,
	["looking at a skill never shows what is beside the sheet"] = function()
		assert(TreeView.look(300, 900, 450) == 300)
		assert(TreeView.look(300, 900, 20) == 0)
		assert(TreeView.look(300, 900, 890) == 600)
		assert(TreeView.look(900, 300, 100) == 0)
	end,
	["it opens on the first skill that can be learned"] = function()
		local state = SkillTree.new("cindren")
		local id = assert(TreeView.opens(state, "cindren", 5))
		assert(SkillTree.canUnlock(state, "cindren", 5, id) and Skills[id].rank == 1, id)
		assert(SkillTree.unlock(state, "cindren", 5, id))
		local after = assert(TreeView.opens(state, "cindren", 5))
		assert(after ~= id and SkillTree.canUnlock(state, "cindren", 5, after), after)
		-- without a point it is the next one on the way up
		local poor = assert(TreeView.opens(SkillTree.new("cindren"), "cindren", 1))
		assert(Skills[poor].rank == 1)
		SkillTree.max(state, "cindren")
		assert(SkillTree.isUltimate(assert(TreeView.opens(state, "cindren", 100))), "nothing left opens the ultimate")
		assert(TreeView.opens(state, "", 1) == nil, "without a race there is no tree")
	end,
}
