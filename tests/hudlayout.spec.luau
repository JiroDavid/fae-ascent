local HudLayout = require("../src/shared/Rules/HudLayout")

-- every size a window can be dragged to, in steps that share no factor with the numbers of the layout, and the corners
local WIDE, TALL = {}, {}
for wide = 640, 3440, 37 do
	table.insert(WIDE, wide)
end
for _, wide in { 683, 800, 949, 950, 951, 954, 1024, 1366, 1920, 2560, 3440 } do
	table.insert(WIDE, wide)
end
for tall = 480, 1440, 23 do
	table.insert(TALL, tall)
end
for _, tall in { 498, 719, 720, 760, 764, 768, 800, 1080, 1440 } do
	table.insert(TALL, tall)
end

local function sizes(check: (number, number, string) -> ())
	for _, wide in WIDE do
		for _, tall in TALL do
			check(wide, tall, `{wide} x {tall}`)
		end
	end
end

local function meets(a, b): boolean
	return a.x < b.x + b.w and b.x < a.x + a.w and a.y < b.y + b.h and b.y < a.y + a.h
end

-- everything at once: lesson, quest line, news, boss, count, damage, name of a skill, a blow over the sword
local function pieces(wide: number, tall: number, shown)
	local keys, top = HudLayout.keys(wide, tall), HudLayout.top(wide, tall, shown)
	local bar = HudLayout.BAR
	local list = {
		map = keys.map,
		place = keys.place,
		sword = keys.sword,
		skills = keys.skills,
		combo = keys.combo,
		lasting = keys.lasting,
		side = keys.side,
		lastingTip = keys.lastingTip,
		boss = top.boss,
		step = top.step,
		goal = top.goal,
		line = top.line,
		buttons = { x = 0, y = -bar, w = HudLayout.ROBLOX, h = bar - 4 },
		menu = { x = wide - 6 - HudLayout.MENU.w, y = -bar + 4, w = HudLayout.MENU.w, h = HudLayout.MENU.h },
		testing = HudLayout.TESTING,
	}
	return list, keys
end

local FLAGS = {}
for i = 0, 15 do
	table.insert(FLAGS, {
		boss = bit32.btest(i, 1),
		step = bit32.btest(i, 2),
		goal = bit32.btest(i, 4),
		line = bit32.btest(i, 8),
	})
end

return {
	["no two pieces of the hud touch, whatever is shown, in any window"] = function()
		sizes(function(wide, tall, size)
			for _, shown in FLAGS do
				local list, keys = pieces(wide, tall, shown)
				for a, one in list do
					for b, other in list do
						assert(a >= b or not meets(one, other), `{size}: {a} and {b}`)
					end
					-- the name of a skill stands in the free corner over its stones
					assert(a == "skills" or not meets(one, keys.skillName), `{size}: {a} and the name of a skill`)
				end
			end
		end)
	end,
	["everything stays inside the window"] = function()
		sizes(function(wide, tall, size)
			for name, box in pieces(wide, tall, FLAGS[16]) do
				assert(box.x >= 0 and box.x + box.w <= wide, `{size}: {name} leaves the side`)
				assert(box.y >= -HudLayout.BAR and box.y + box.h <= tall - HudLayout.BAR, `{size}: {name} leaves`)
			end
		end)
	end,
	["the middle third stays free with everything on"] = function()
		sizes(function(wide, tall, size)
			local middle = { x = wide / 3, y = tall / 3 - HudLayout.BAR, w = wide / 3, h = tall / 3 }
			for _, shown in FLAGS do
				local list, keys = pieces(wide, tall, shown)
				list.skillName = keys.skillName
				for name, box in list do
					assert(not meets(box, middle), `{size}: {name} is in the middle`)
				end
			end
		end)
	end,
	["what is asked for is there, only the news may stand in for the objective"] = function()
		sizes(function(wide, tall, size)
			for _, shown in FLAGS do
				local top = HudLayout.top(wide, tall, shown)
				for _, name in { "boss", "step", "line" } do
					assert(((top :: any)[name] ~= nil) == (shown :: any)[name], `{size}: {name}`)
				end
				assert((top.goal ~= nil) == shown.goal or shown.line, `{size}: goal`)
			end
			assert(tall < 700 or HudLayout.top(wide, tall, FLAGS[16]).goal, `{size}: room for both`)
		end)
	end,
	["nothing gets too small to read and the sword keeps its length"] = function()
		sizes(function(wide, tall, size)
			local keys = HudLayout.keys(wide, tall)
			assert(14 * keys.scale >= 12, `{size}: letters`)
			assert(keys.swordLong >= 230, `{size}: sword {keys.swordLong}`)
			assert(keys.swordLong == HudLayout.SWORD or wide < 1100, `{size}: short sword`)
		end)
	end,
	["dragging the edge moves everything a little at a time"] = function()
		local function near(a, b, size)
			for name, box in a do
				if type(box) == "table" then
					for side, value in box do
						assert(math.abs(value - b[name][side]) < 2.5, `{size}: {name} jumps`)
					end
				end
			end
		end
		local shown = { boss = true, step = true, line = true }
		for _, tall in { 480, 764, 1080 } do
			for wide = 640, 3439 do
				near(HudLayout.keys(wide, tall), HudLayout.keys(wide + 1, tall), wide)
				near(HudLayout.top(wide, tall, shown), HudLayout.top(wide + 1, tall, shown), wide)
			end
		end
		for _, wide in { 640, 954, 2560 } do
			for tall = 480, 1439 do
				near(HudLayout.keys(wide, tall), HudLayout.keys(wide, tall + 1), tall)
				near(HudLayout.top(wide, tall, shown), HudLayout.top(wide, tall + 1, shown), tall)
			end
		end
	end,
	["what can be pressed at the top stays clear of Roblox's chat and player list, open or closed"] = function()
		sizes(function(wide, tall, size)
			local list = pieces(wide, tall, FLAGS[16])
			-- the largest they are: the chat goes to 0.4 of the window, the list has a column of 210
			local chat = { x = 8, y = 12, w = math.min(wide * 0.4, 475), h = tall }
			local names = { x = wide - 214, y = 0, w = 214, h = tall / 2 }
			for _, name in { "menu", "testing" } do
				assert(not meets(list[name], chat) and not meets(list[name], names), `{size}: {name}`)
			end
		end)
	end,
}
