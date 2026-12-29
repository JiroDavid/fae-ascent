--!strict
-- how the skill tree fills a window of any shape. The tree is drawn once on a sheet of WIDE x TALL and gets as large as
-- the window lets it; the panel of the picked skill stands beside or under it, whichever leaves the larger tree.
-- Pixels, counted from the left and from below Roblox's top bar
local SkillTree = require("./SkillTree")
local Skills = require("../Data/Skills")

export type Box = { x: number, y: number, w: number, h: number }
export type Plan = {
	-- size of letters and buttons around the tree
	scale: number,
	-- the bars to the next rank, when the top bar has no room for them
	journey: Box?,
	tree: Box,
	panel: Box,
	beside: boolean,
	-- the whole tree fits at `fit`; it opens at `zoom`, where its words can be read
	fit: number,
	zoom: number,
	-- trees of other races on each side of your own
	others: number,
}

local TreeView = {}

TreeView.WIDE, TreeView.TALL = 840, 924
-- the tree of another race, and the gap before it
TreeView.SIDE, TreeView.GAP = 84, 6
TreeView.LETTERS = 17
TreeView.SMALLEST = 12
TreeView.CLOSEST = 1.7
-- what the title, the bars and the buttons need in the top bar right of Roblox's own buttons
TreeView.STRIP = 730
local BAR, ROBLOX = 58, 164
local BAND, FIRST, GOD, ROOT = 90, 794, 48, 880

function TreeView.row(rank: number): number
	return FIRST - (rank - 1) * BAND
end

-- where a skill stands on a sheet this wide. path 0 is the root or the god, a twig grows beside its branch
function TreeView.at(path: number, rank: number, twig: boolean, wide: number): (number, number)
	if path == 0 then
		return wide / 2, if rank == 1 then ROOT else GOD
	end
	local out = path - 2
	-- no branch grows perfectly straight
	local sway = math.sin(rank * 1.7 + path * 2.1) * wide * 0.007
	local x = wide * (0.5 + out * 0.355) + sway
	if twig then
		return x + wide * 0.177 * (if out == 0 then 1 else -out), TreeView.row(rank) - 16
	end
	return x, TreeView.row(rank)
end

function TreeView.readable(): number
	return TreeView.SMALLEST / TreeView.LETTERS
end

function TreeView.plan(wide: number, tall: number): Plan
	local scale = math.clamp(math.min((tall + BAR) / 760, wide / 950), 1, 1.6)
	local gap = 8 * scale
	local journey: Box? = nil
	local top = 4
	if wide - ROBLOX < TreeView.STRIP * scale then
		journey = { x = gap, y = 2, w = wide - gap * 2, h = 24 }
		top = 30
	end
	local low = tall - top - gap
	local function fitOf(w: number, h: number): number
		return math.min(w / TreeView.WIDE, h / TreeView.TALL, TreeView.CLOSEST)
	end
	local column = (if wide < 760 then 244 elseif wide / scale > 1250 then 340 else 300) * scale
	local shelf = math.min(230 * scale, low * 0.45)
	local across = wide - gap * 3 - column
	local under = low - shelf - gap
	local beside = fitOf(across, low) >= fitOf(wide - gap * 2, under)
	local tree: Box = if beside
		then { x = gap, y = top, w = across, h = low }
		else { x = gap, y = top, w = wide - gap * 2, h = under }
	local fit = fitOf(tree.w, tree.h)
	local lane = (TreeView.SIDE + TreeView.GAP) * fit
	local others = if fit < TreeView.readable()
		then 0
		else math.clamp(math.floor((tree.w - TreeView.WIDE * fit) / 2 / lane), 0, 4)
	-- what is left over goes to both sides, so the tree and its panel stand together
	local used = TreeView.WIDE * fit + others * 2 * lane
	if beside and fit >= TreeView.readable() then
		local spare = math.max(0, tree.w - used)
		tree.x += spare / 2
		tree.w = used
	end
	return {
		scale = scale,
		journey = journey,
		tree = tree,
		panel = if beside
			then { x = tree.x + tree.w + gap, y = top, w = column, h = low }
			else { x = gap, y = top + under + gap, w = wide - gap * 2, h = shelf },
		beside = beside,
		fit = fit,
		zoom = math.max(fit, TreeView.readable()),
		others = others,
	}
end

-- the corner of the sheet that is shown, with `x, y` of the sheet in the middle of the box
function TreeView.look(box: number, sheet: number, at: number): number
	return math.clamp(at - box / 2, 0, math.max(0, sheet - box))
end

-- the skill the tree opens on: the first one that can be learned, or else the next one on the way up. Who has them all
-- looks at his ultimate
function TreeView.opens(state: SkillTree.State, race: string, level: number): string?
	local best: string? = nil
	local rate = math.huge
	for id, skill in Skills do
		if skill.race == race and not state.unlocked[id] then
			local ok = SkillTree.canUnlock(state, race, level, id)
			local mine = (if ok then 0 else 1000) + skill.rank * 10 + (if skill.twig then 5 else 0) + skill.path
			if mine < rate then
				best, rate = id, mine
			end
		end
	end
	for id, skill in Skills do
		if not best and skill.race == race and SkillTree.isUltimate(id) then
			return id
		end
	end
	return best
end

return TreeView
