--!strict
-- where the pieces of the HUD stand with a keyboard or a gamepad, for a window of any size. One place decides for all of
-- them, so none can grow into another: the map and the skills hold the lower corners, the sword gets what is between.
-- Every length runs on evenly with the window, so nothing jumps while somebody drags its edge.
-- Pixels, counted from the left and from below Roblox's top bar. tests/hudlayout.spec walks through the sizes

export type Box = { x: number, y: number, w: number, h: number }
export type Keys = {
	scale: number,
	map: Box,
	place: Box,
	sword: Box,
	swordScale: number,
	-- the length of the sword before its scale, from the pommel to the end of the longest blade
	swordLong: number,
	skills: Box,
	skillName: Box,
	-- the count and the damage under it
	combo: Box,
	-- the stones for what lasts on yourself, and the words of one of them
	lasting: Box,
	lastingTip: Box,
	-- the Tally at the right edge: the hunt, and in its place a slip (client/Slips)
	side: Box,
}
export type Shown = { boss: boolean?, step: boolean?, goal: boolean?, line: boolean? }
export type Top = {
	-- 0 in the lowest window, 1 from 760 px on
	room: number,
	boss: Box?,
	step: Box?,
	goal: Box?,
	line: Box?,
	widest: number,
}

local HudLayout = {}

HudLayout.BAR = 58
-- Roblox's own buttons at the left end of the top bar, and the row of runes at the right end
HudLayout.ROBLOX = 164
HudLayout.MENU = { w = 280, h = 50 }
-- the test buttons in Studio, client/RaceSwap. In the top bar, because an open chat covers everything below it
HudLayout.TESTING = { x = HudLayout.ROBLOX + 8, y = 4 - HudLayout.BAR, w = 180, h = 48 }
HudLayout.MAP = 156
HudLayout.SWORD, HudLayout.SWORD_HIGH = 346, 44
HudLayout.SKILLS = { w = 196, h = 128 }
HudLayout.COMBO = { w = 130, h = 74 }
-- the box of the hunt and of a slip
HudLayout.SIDE = { w = 260, h = 80 }
-- one stone of client/Lasting, and how far the next one stands from it
HudLayout.LASTING, HudLayout.LASTING_STEP, HudLayout.LASTING_MOST = 34, 44, 6
-- the lines at the top: heights in the lowest window and with all the room they want
HudLayout.STEP = 34
local BOSS, STEP, GOAL, LINE = { 36, 50 }, { 27, 34 }, { 24, 30 }, { 24, 28 }
local SIDE, GAP = 18, 12
-- the point of a blade reaches out of its frame, and the number of a blow stands above it
local TIP, BLOW = 9, 26

local function between(a: number, b: number, t: number): number
	return a + (b - a) * t
end

-- how large everything is drawn. Under 0.86 the letters on the stones would be smaller than 12 px
function HudLayout.scale(wide: number, tall: number): number
	local byHeight = if tall < 720 then tall / 720 else math.max(1, tall / 800)
	return math.clamp(math.min(byHeight, wide / 950), 0.86, 1.4)
end

function HudLayout.keys(wide: number, tall: number): Keys
	local floor = tall - HudLayout.BAR
	local scale = HudLayout.scale(wide, tall)
	local side = HudLayout.MAP * scale
	local map = { x = SIDE, y = floor - SIDE - side, w = side, h = side }
	-- the stone that points north stands half out of the frame
	local above = 14 * scale
	local place = {
		x = SIDE,
		y = map.y - above - 18,
		w = math.min(240, wide / 3 - SIDE - 4),
		h = 18,
	}
	local runes = HudLayout.SKILLS
	local skills = {
		x = wide - SIDE - runes.w * scale,
		y = floor - 16 - runes.h * scale,
		w = runes.w * scale,
		h = runes.h * scale,
	}
	local skillName = {
		x = wide - SIDE - 244 * scale,
		y = floor - 16 - 126 * scale,
		w = 240 * scale,
		h = 20 * scale,
	}
	local hits = HudLayout.COMBO
	local combo = {
		x = wide - 22 - hits.w * scale,
		y = floor - 16 - (134 + hits.h) * scale,
		w = hits.w * scale,
		h = hits.h * scale,
	}
	-- the sword stands in the middle of the window while it can, then in the middle of what is left, then it gets shorter
	local swordScale = scale * 1.1
	local from, till = map.x + map.w + GAP, skills.x - GAP
	local long = math.min(HudLayout.SWORD, (till - from) / swordScale - TIP)
	local across = (long + TIP) * swordScale
	local high = HudLayout.SWORD_HIGH * swordScale
	local swordX = math.clamp((wide - across) / 2, from, math.max(from, till - across))
	local swordY = floor - 12 - high - BLOW * swordScale
	local stone = HudLayout.LASTING * scale
	local lasting = {
		x = swordX,
		y = swordY - stone - 2,
		w = HudLayout.LASTING_STEP * HudLayout.LASTING_MOST * scale,
		h = stone,
	}
	-- under the deepest the lines at the top can reach, and narrow enough to leave the middle third alone
	local sideWide = math.min(HudLayout.SIDE.w * scale, wide / 3 - SIDE - 4)
	local column = {
		x = wide - SIDE - sideWide,
		y = between(140, 184, math.clamp((tall - 480) / 280, 0, 1)),
		w = sideWide,
		h = HudLayout.SIDE.h * scale,
	}
	return {
		side = column,
		scale = scale,
		map = map,
		place = place,
		sword = {
			x = swordX,
			y = swordY,
			w = across,
			h = high + BLOW * swordScale,
		},
		swordScale = swordScale,
		swordLong = long,
		skills = skills,
		skillName = skillName,
		combo = combo,
		lasting = lasting,
		lastingTip = { x = swordX, y = lasting.y - 42, w = math.min(across, 330, skillName.x - swordX - 4), h = 38 },
	}
end

-- the lines at the top centre from above to below, only the ones that are there. `widths` are what their words want
function HudLayout.top(wide: number, tall: number, shown: Shown, widths: { [string]: number }?): Top
	local room = math.clamp((tall - 480) / 280, 0, 1)
	local widest = wide - 160
	local out: Top = { room = room, widest = widest }
	local gap = between(4, 6, room)
	local y = between(2, 6, room)
	local function put(name: string, heights: { number }, want: number): Box
		local w = math.min((widths and widths[name]) or want, widest)
		local h = between(heights[1], heights[2], room)
		local box = { x = (wide - w) / 2, y = y, w = w, h = h }
		y += h + gap
		return box
	end
	if shown.boss then
		out.boss = put("boss", BOSS, math.min(520, wide * 0.42))
		y += between(0, 2, room)
	end
	if shown.step then
		out.step = put("step", STEP, widest)
	end
	-- the middle third of the window belongs to the fight: without room for both, the news takes the place of the objective
	local low = tall / 3 - HudLayout.BAR
	local both = between(GOAL[1], GOAL[2], room) + gap + between(LINE[1], LINE[2], room)
	if shown.goal and not (shown.line and y + both > low) then
		out.goal = put("goal", GOAL, widest)
	end
	if shown.line then
		out.line = put("line", LINE, widest)
	end
	return out
end

-- the victory card: a title, what it brought and who was there. It hangs from the top and ends above the middle third.
-- short: a low window or a phone, three thin rows without the line over the title
export type Card = { y: number, w: number, h: number, scale: number, short: boolean }
HudLayout.CARD, HudLayout.CARD_SHORT = 122, 60
function HudLayout.card(wide: number, tall: number, phone: boolean, touch: boolean, scale: number): Card
	local low = tall / 3 - HudLayout.BAR
	local y = if phone then 1 else between(2, 6, math.clamp((tall - 480) / 280, 0, 1))
	local fits = (low - y) / HudLayout.CARD
	-- under 0.86 its letters would be too small
	local short = phone or fits < 0.86
	local k = if short then 1 else math.min(scale, fits)
	return {
		y = y,
		-- on a tablet the map stands beside it
		w = wide - (if phone then 200 elseif touch then 40 + 240 * scale else 160),
		h = (if short then HudLayout.CARD_SHORT else HudLayout.CARD) * k,
		scale = k,
		short = short,
	}
end

return HudLayout
