-- the devices and the screens stage.luau can show
local scenes = { sent = {} }

-- screen, notch at each side, top bar and home bar, from the Studio Device Simulator presets
scenes.steps = {}
scenes.devices = {
	phone = { width = 800, height = 360, side = 47, top = 58, bottom = 21, input = "Touch" },
	tablet = { width = 1180, height = 820, side = 0, top = 58, bottom = 0, input = "Touch" },
	laptop = { width = 1366, height = 768, side = 0, top = 58, bottom = 0, input = "KeyboardAndMouse" },
	desktop = { width = 1920, height = 1080, side = 0, top = 58, bottom = 0, input = "KeyboardAndMouse" },
	-- on their side and upright
	low = { width = 640, height = 360, side = 0, top = 58, bottom = 0, input = "Touch" },
	upright = { width = 390, height = 844, side = 0, top = 58, bottom = 34, input = "Touch" },
	iphone = { width = 874, height = 402, side = 62, top = 58, bottom = 21, input = "Touch" },
	fire = { width = 960, height = 600, side = 0, top = 58, bottom = 0, input = "Touch" },
	-- a Studio window with its panels open
	studio = { width = 954, height = 764, side = 0, top = 58, bottom = 0, input = "KeyboardAndMouse" },
	qhd = { width = 2560, height = 1440, side = 0, top = 58, bottom = 0, input = "KeyboardAndMouse" },
	gamepad = { width = 1366, height = 768, side = 0, top = 58, bottom = 0, input = "Gamepad" },
	-- a television: Roblox wants 5% of it empty on every side
	tv = { width = 1920, height = 1080, side = 0, top = 58, bottom = 0, input = "Gamepad", tv = true },
}

-- properties the engine has and the stage does not lay out
scenes.extra = {}
for _, name in
	{
		"ResetOnSpawn",
		"ZIndexBehavior",
		"Font",
		"FontFace",
		"AutoButtonColor",
		"IgnoreGuiInset",
		"ImageContent",
		"ScaleType",
		"ScrollingDirection",
		"ElasticBehavior",
		"SelectionImageObject",
		"NextSelectionUp",
		"NextSelectionDown",
		"SelectionGroup",
		"ScrollBarInset",
		"VerticalScrollBarInset",
		"ClipToDeviceSafeArea",
		"SafeAreaCompatibility",
		"Ambient",
		"LightColor",
		"LightDirection",
		"CurrentCamera",
		"Adornee",
		"AlwaysOnTop",
		"StudsOffsetWorldSpace",
		"Size",
		"MaxDistance",
		"LightInfluence",
		"FillDirectionMaxCells",
		"StartCorner",
		"VerticalAlignment",
		"Modal",
		"ScrollingEnabled",
		"BottomImage",
		"TopImage",
		"MidImage",
		"LineJoinMode",
		"Interactable",
		"Offset",
		"FieldOfView",
		"CFrame",
		"AbsolutePosition",
		"AbsoluteSize",
		"TextDirection",
	}
do
	scenes.extra[name] = true
end

local function profile(stage, change)
	local Progression = stage.shared("Rules/Progression")
	local p = Progression.newProfile()
	Progression.setRace(p, "cindren")
	p.level, p.xp, p.coins = 9, 700, 1284
	p.weapon = { id = "iron_greatsword", upgrade = 2 }
	p.weapons = { training_greatsword = 3, iron_blade = 0, iron_daggers = 0, iron_hammer = 0 }
	p.inventory = {
		slime_gel = 14,
		boar_tusk = 5,
		wolf_pelt = 3,
		iron_bar = 6,
		copper_ore = 2,
		carrot = 3,
		pier_stew = 1,
		mint_salve = 2,
		briar_seed = 8,
		oni_horn = 1,
		street_wanderer = 1,
		shadow_rogue = 1,
		pip_letter = 1,
		gate_shard = 1,
	}
	p.armour = "street_wanderer"
	for _, id in
		{ "first_blade", "sharper_edge", "earn_supper", "shadow_at_gate", "iron_over_wood", "tusks_on_the_path" }
	do
		p.quests.done[id] = true
	end
	p.quests.active.frayed_ropes = 4
	p.bounties.active = { daily_wolves = 2, daily_carrots = 3, daily_oni = 0, weekly_wilds = 23 }
	p.skills.rank, p.skills.rankXp = 3, 320
	if change then
		change(p, stage)
	end
	return p
end
local function send(stage, change)
	local p = profile(stage, change)
	local account = stage.shared("Rules/Progression").newAccount()
	account.slots[1] = p
	stage.remote("ProfileChanged").OnClientEvent:Fire({ character = p, account = account })
	stage.wait(0.05)
	return p
end

local FIGHT = { Mana = 74, MaxMana = 120, Stamina = 58, Race = "cindren", WeaponType = "greatsword" }

local function kit(stage)
	local bar = stage.require("SkillBar")
	local Index = stage.shared("Data/KitIndex")
	local moves = Index.kits.cindren
	bar.colour(stage.color(255, 112, 36))
	for _, key in { "Q", "E", "R", "C", "X" } do
		local move = moves.moves[moves.slots[key]]
		bar.set(key, { name = move.name, icon = bar.iconOf(moves.slots[key]) })
	end
	bar.set("Attack", { name = "Combo", icon = "greatsword" })
	bar.set("Aim", { name = "Aim", icon = "aim" })
	bar.update("Q", 0, 6, true)
	bar.update("E", 3.4, 12, true)
	bar.update("R", 0, 12, true)
	bar.update("C", 0, 12, false)
	bar.set("X", { name = "Falling Sun", icon = "comet", locked = 10 })
	bar.combo(7, 0.7, true, 1240)
end

local ALL = { "Hud", "Hero", "Menu", "Inventory", "Quests", "SkillTree", "RaceSelect", "Lasting", "Drinks" }
scenes.list = {
	hudonly = {
		scripts = { "Hud", "MenuBar" },
		attributes = FIGHT,
		at = { -4822, 872 },
		act = function(stage)
			send(stage)
			kit(stage)
		end,
	},
	fight = {
		scripts = ALL,
		attributes = FIGHT,
		at = { -4822, 872 },
		act = function(stage)
			send(stage)
			kit(stage)
		end,
	},
	ready = {
		scripts = ALL,
		attributes = { Mana = 120, MaxMana = 120, Stamina = 100, Race = "cindren" },
		health = 240,
		act = function(stage)
			send(stage)
			kit(stage)
			stage.require("SkillBar").combo(0, 0, true, 1240)
			for _, key in { "Q", "E", "R", "C" } do
				stage.require("SkillBar").update(key, 0, 1, true)
			end
			stage.require("SkillBar").set("X", { name = "Falling Sun", icon = "comet" })
		end,
	},
	low = {
		scripts = ALL,
		attributes = { Mana = 12, MaxMana = 120, Stamina = 9, Race = "cindren" },
		health = 38,
		at = { -4822, 872 },
		act = function(stage)
			send(stage)
			kit(stage)
		end,
	},
}
local function screen(name, action, after, change)
	scenes.list[name] = {
		scripts = ALL,
		attributes = FIGHT,
		act = function(stage)
			send(stage, change)
			kit(stage)
			stage.press(action)
			stage.wait(0.1)
			if after then
				after(stage)
			end
		end,
	}
end
screen("bag", "Bag")
screen("bag_items", "Bag", function(stage)
	stage.tap("Items")
end)
screen("bag_armour", "Bag", function(stage)
	stage.tap("Armour")
end)
screen("bag_looks", "Bag", function(stage)
	stage.tap("Looks")
end, function(p)
	p.inventory.belt_lantern, p.inventory.outfit_bridge, p.inventory.temper_dew = 1, 1, 1
end)
screen("bag_empty", "Bag", function(stage)
	stage.tap("Looks")
end)
screen("skills", "Skills")
screen("skill_pick", "Skills", function(stage)
	for id, skill in stage.shared("Data/Skills") do
		if skill.race == "cindren" and skill.kind == "attack" and skill.rank == 2 then
			stage.tap(id)
			break
		end
	end
end)
screen("skills_test", "Skills")
scenes.list.skills_test.studio = true
screen("quests", "Quests")
screen("map", "Map")
screen("map_elder", "Map", function(stage)
	stage.tap("Elderwood")
end)
screen("map_forge", "Map", function(stage)
	stage.tap("Forge")
end)
screen("map_moon", "Map", function(stage)
	stage.tap("Moonmere")
end)
for _, name in { "map", "map_elder", "map_forge", "map_moon" } do
	local plain = table.clone(scenes.list[name])
	plain.plain = true
	scenes.list[name .. "_plain"] = plain
end
-- the minimap at one place of every sort, on every island
for name, at in
	{
		mini_plaza = { 300, 60 },
		mini_meadow = { -950, -330 },
		mini_ridge = { -5913, -530 },
		mini_woods = { -4760, 800 },
		mini_cloister = { -6740, 120 },
		mini_hollow = { -6190, 350 },
		mini_town = { -5272, 800 },
		mini_elderdock = { -4300, 5 },
		mini_forgedock = { 1610, -3110 },
		mini_forge = { 1900, -3560 },
		mini_quarry = { 2500, -3290 },
		mini_harbour = { 2140, 5200 },
		mini_lake = { 2430, 3660 },
	}
do
	scenes.list[name] = { scripts = { "Hud" }, attributes = FIGHT, at = at, act = send }
end
screen("menu", "Menu")
screen("settings", "Menu", function(stage)
	stage.tap("Settings")
end)
screen("controls", "Menu", function(stage)
	stage.tap("Controls")
end)
-- the Tally: its pages, a hunt at the side, and the slips
local function hunting(p)
	p.book.felled = { slime = 31, boar = 12, wolf = 12 }
	p.book.found = { slime_gel = true, boar_tusk = true, wolf_pelt = true, training_greatsword = true }
	p.book.misses = { wolf = 12 }
	p.book.relics = { boar = 2, slime = 5 }
	p.book.worn = "boar"
	p.book.pin = "relic:wolf"
	p.armour = ""
end
local TALLY = table.clone(ALL)
table.insert(TALLY, "Book")
for name, tab in { tally = "Creatures", tally_relics = "Relics", tally_weapons = "Weapons", tally_things = "Things" } do
	scenes.list[name] = {
		scripts = TALLY,
		attributes = FIGHT,
		act = function(stage)
			send(stage, hunting)
			kit(stage)
			stage.press("Tally")
			stage.wait(0.1)
			stage.tap(tab)
			stage.wait(0.1)
		end,
	}
end
for name, what in
	{
		hunt = false,
		find = {},
		page = {},
		levelup = {},
	} :: { [string]: any }
do
	scenes.list[name] = {
		scripts = TALLY,
		attributes = FIGHT,
		act = function(stage)
			send(stage, hunting)
			kit(stage)
			if not what then
				return
			elseif name == "find" then
				stage
					.remote("BookFind").OnClientEvent
					:Fire(stage.workspace.Jiro.HumanoidRootPart.Position, "wolf", 1, 0.04, 13)
			elseif name == "page" then
				stage.remote("BookNews").OnClientEvent:Fire("page", "wolf")
			else
				send(stage, function(p)
					hunting(p)
					p.level += 1
				end)
			end
			stage.wait(1.6)
		end,
	}
end
scenes.list.race = {
	scripts = ALL,
	act = function(stage)
		send(stage, function(p)
			p.race = ""
		end)
	end,
}
for name, npc in { talk = "elf_weaver", smith = "blacksmith", shop = "cook" } do
	scenes.list[name] = {
		scripts = ALL,
		attributes = FIGHT,
		act = function(stage)
			send(stage, function(p)
				if npc == "elf_weaver" then
					p.quests.active.frayed_ropes = 6
				end
			end)
			stage.remote("Dialogue").OnClientEvent:Fire(npc)
			stage.wait(0.1)
			if name == "shop" then
				stage.tap("Buy")
			end
		end,
	}
end

-- the counter answers: the button says so, can be pressed again meanwhile, and says its own word again
for name, plan in
	{
		bought = { "cook", "Buy", "Bought", "Carrot", "carrot" },
		made = { "elf_weaver", "Make", "Made", "", "" },
	}
do
	scenes.list[name] = {
		scripts = ALL,
		attributes = FIGHT,
		act = function(stage)
			local coins, extra = 1031, 0
			local function snapshot()
				send(stage, function(p)
					p.level = 9
					p.coins = coins
					for _, item in { "fae_dust", "wolf_pelt", "wendigo_antler", "briar_seed", "carrot", "oni_horn" } do
						p.inventory[item] = 9
					end
					if name == "bought" then
						p.inventory.carrot = 9 + extra
					else
						p.weapon.upgrade = extra
					end
				end)
			end
			snapshot()
			stage.remote("Dialogue").OnClientEvent:Fire(plan[1])
			stage.wait(0.1)
			stage.tap(plan[2])
			stage.wait(0.1)
			local function button()
				for _, o in stage.gui:GetDescendants() do
					if o:IsA("TextButton") and o.Name == plan[2] and o.Active and o.Text ~= plan[2] then
						return o
					end
				end
				return nil
			end
			for time = 1, 2 do
				for _, o in stage.gui:GetDescendants() do
					if o:IsA("TextButton") and o.Name == plan[2] and o.Active and o.Parent.Parent.Name == "List" then
						o.Activated:Fire()
						break
					end
				end
				extra, coins = time, coins - 40
				snapshot()
				local b = button()
				assert(b and b.Text == plan[3], `the button does not say {plan[3]}`)
			end
			if name == "made" then
				stage.wait(0.6)
				assert(not button(), "the button keeps its answer")
			end
		end,
	}
end

-- what a keeper sells or makes, with the last row open: render.py warns about words that are cut off
for _, npc in { "blacksmith", "elf_weaver", "cook", "tamsin", "selune" } do
	for _, page in { "Buy", "Make" } do
		scenes.list[`{page}_{npc}`] = {
			scripts = ALL,
			attributes = FIGHT,
			act = function(stage)
				send(stage, function(p)
					p.level = 7
				end)
				stage.remote("Dialogue").OnClientEvent:Fire(npc)
				stage.wait(0.1)
				if stage.gui:FindFirstChild(page, true) then
					stage.tap(page)
				end
				stage.wait(0.1)
				local rows = {}
				for _, o in stage.gui:GetDescendants() do
					if o.Name == "Pick" then
						table.insert(rows, o)
					end
				end
				if #rows > 1 then
					rows[#rows].Activated:Fire()
				end
				stage.wait(0.1)
			end,
		}
	end
end

screen("hero", "Hero")
scenes.list.drinks = {
	scripts = ALL,
	attributes = FIGHT,
	act = function(stage)
		send(stage)
		local counter = stage.new("Part", { Name = "Counter", Parent = stage.workspace })
		counter.Position = stage.workspace.Jiro.HumanoidRootPart.Position
		local rows = {}
		for _, id in { "ember_ale", "runewine", "hot_broth", "dewleaf_tea" } do
			local drink = stage.shared("Data/Drinks")[id]
			table.insert(rows, {
				id = id,
				name = drink.name,
				price = drink.price,
				heal = drink.heal,
				text = drink.text,
				kind = drink.kind,
			})
		end
		table.insert(rows, {
			id = "round",
			name = "A Round for the House",
			price = 60,
			heal = 0,
			text = "For everybody here: 5% more damage dealt, 3% less damage taken, for 8 minutes",
			kind = "drink",
		})
		stage.remote("DrinkMenu").OnClientEvent:Fire(counter, rows)
		stage.wait(0.1)
	end,
}
scenes.list.drinks_full = {
	scripts = ALL,
	attributes = FIGHT,
	act = function(stage)
		local hum = stage.workspace.Jiro.Humanoid
		hum.Health = hum.MaxHealth
		scenes.list.drinks.act(stage)
	end,
}
-- the longest thing anybody says about a quest
scenes.list.talk_long = {
	scripts = ALL,
	attributes = FIGHT,
	act = function(stage)
		send(stage, function(p)
			for id in stage.shared("Data/Quests") do
				p.quests.done[id] = id ~= "the_thorn_golem" or nil
			end
			p.quests.active = {}
		end)
		stage.remote("Dialogue").OnClientEvent:Fire("elf_elder")
		stage.wait(0.1)
	end,
}
-- somebody of the town with the longest line there is
scenes.list.chat = {
	scripts = { "NpcTalk", table.unpack(ALL) },
	attributes = FIGHT,
	act = function(stage)
		send(stage)
		local who, most = nil, 0
		local npcs, named = stage.shared("Data/Npcs"), stage.shared("Data/NpcLines").named
		for id, lines in named do
			if not npcs[id] and stage.shared("Data/NpcCast").byId[id] and #lines[1] > most then
				who, most = id, #lines[1]
			end
		end
		local model = stage.new("Model", { Name = who, Parent = stage.workspace })
		local root = stage.new("Part", { Name = "HumanoidRootPart", Parent = model })
		root.Position = stage.workspace.Jiro.HumanoidRootPart.Position
		local prompt = stage.new("ProximityPrompt", { Parent = root })
		prompt:SetAttribute("NpcId", who)
		stage.service("ProximityPromptService").PromptTriggered:Fire(prompt, stage.player)
		stage.wait(0.1)
	end,
}
-- everything that can last on yourself at once, with the words of the first one
local function lasting(boon)
	return function(stage)
		send(stage, function(p)
			p.boon = { id = boon, left = 12 }
		end)
		kit(stage)
		local now = stage.workspace:GetServerTimeNow()
		local char = stage.workspace.Jiro
		for stat, amount in { damage = 0.2, haste = 0.15, speed = 0.3 } do
			char:SetAttribute(`S_{stat}`, amount)
			char:SetAttribute(`S_{stat}_until`, now + 8)
		end
		char:SetAttribute("Shield", 40)
		char:SetAttribute("ShieldUntil", now + 6)
		stage.player:SetAttribute("GuardUntil", now + 5)
		stage.service("RunService").Heartbeat:Fire(0.3)
		stage.tap(boon)
		stage.wait(0.1)
	end
end
scenes.list.lasting = { scripts = ALL, attributes = FIGHT, at = { -4822, 872 }, act = lasting("stirrup") }
scenes.list.lasting_round = { scripts = ALL, attributes = FIGHT, at = { -4822, 872 }, act = lasting("round") }
scenes.list.ferry = {
	scripts = ALL,
	attributes = FIGHT,
	act = function(stage)
		send(stage)
		stage.require("FerryMenu").open(stage.shared("Data/MapLayout").docks[1], 9, function() end)
		stage.wait(0.1)
	end,
}
for name, on in { step_roll = "roll", step_aim = "aim", step_done = "done" } do
	scenes.list[name] = {
		scripts = ALL,
		attributes = FIGHT,
		act = function(stage)
			send(stage)
			kit(stage)
			local line = stage.require("TopLine")
			local caps
			if stage.device.input == "Touch" then
				caps = if on == "roll" then { { glyph = "roll" } } else { { glyph = "aim" }, { glyph = "greatsword" } }
			elseif stage.device.input == "Gamepad" then
				caps = if on == "roll"
					then { { code = stage.key("ButtonL1") } }
					else { { code = stage.key("ButtonL2") }, { code = stage.key("ButtonR2") } }
			else
				caps = if on == "roll" then { { text = "Ctrl" } } else { { text = "Alt" }, { text = "Click" } }
			end
			if on == "done" then
				line.step({}, "Rolled through", true)
			else
				line.step(
					caps,
					if on == "roll" then "Red ground: roll through the blow" else "Hold to aim, then strike"
				)
			end
		end,
	}
end
-- the real client/FirstSteps from the first second to the roll: it stops with a problem when the wrong line shows
scenes.list.guide = {
	scripts = { "Hud", "FirstSteps" },
	attributes = { Learned = 0, FirstSteps = true, Race = "cindren", Armed = true, Mana = 74, MaxMana = 120 },
	act = function(stage)
		send(stage)
		kit(stage)
		-- one that rests counts as used
		stage.require("SkillBar").update("E", 0, 12, true)
		local char = stage.workspace.Jiro
		local root, hum = char.HumanoidRootPart, char.Humanoid
		hum.FloorMaterial = stage.enum.Material.Air
		for owner, actions in
			{
				Movement = { Sprint = { "LeftShift", "ButtonL3" }, Roll = { "LeftControl" }, Evade = { "ButtonL1" } },
				Combat = { Attack = { "MouseLeftButton", "ButtonR2" }, Q = { "Q", "ButtonX" } },
			}
		do
			local context = stage.new("InputContext", { Name = "InputContext", Parent = stage.client[owner] })
			for name, keys in actions do
				local action = stage.new("InputAction", { Name = name, Parent = context })
				for _, key in keys do
					stage.new("InputBinding", { KeyCode = stage.key(key), Parent = action })
				end
			end
		end
		local function run(seconds, speed)
			hum.MoveDirection = stage.vector(if speed then 1 else 0, 0, 0)
			for _ = 1, seconds * 10 do
				root.Position += stage.vector((speed or 0) / 10, 0, 0)
				stage.service("RunService").Heartbeat:Fire(0.2)
				stage.wait()
			end
		end
		local function expect(words)
			local seen = {}
			for _, o in stage.gui:GetDescendants() do
				if o.Name == "Part" and o.ClassName == "TextLabel" then
					table.insert(seen, o.Text)
				end
			end
			seen = table.concat(seen, " ")
			assert(string.find(seen, words, 1, true), `wanted "{words}", there is "{seen}"`)
		end
		local touch = stage.device.input == "Touch"
		stage.wait(0.3)
		run(1.5)
		expect(if touch then "Drag on the left side to walk" else "Walk")
		run(1, 24)
		expect("Walking")
		stage.wait(1.2)
		run(3, 24)
		if not touch then
			expect("sprint")
		end
		stage.player:SetAttribute("Motion", "sprint")
		run(1, 30)
		stage.player:SetAttribute("Motion", "idle")
		stage.wait(1.2)
		local mobs = stage.workspace:FindFirstChild("Mobs")
			or stage.new("Folder", { Name = "Mobs", Parent = stage.workspace })
		local mob = stage.new("Model", { Name = "Boar", Parent = mobs })
		local body = stage.new(
			"Part",
			{ Name = "HumanoidRootPart", Position = root.Position + stage.vector(8, 0, 0), Parent = mob }
		)
		stage.new("Humanoid", { Name = "Humanoid", Health = 50, MaxHealth = 50, Parent = mob })
		run(1)
		expect(if touch then "Tap to strike" else "Strike, hold")
		for _ = 1, 3 do
			stage.press("Attack")
		end
		expect("Strike")
		stage.wait(1.2)
		local warnings = stage.new("Folder", { Name = "MobWarnings", Parent = stage.workspace })
		local warning = stage.new("Folder", { Name = "Warning", Parent = warnings })
		local stone = stage.new("BillboardGui", { Name = "Stone", Adornee = body, Parent = warning })
		stage.new("Frame", { Name = "Gem", BackgroundColor3 = stage.color(230, 30, 30), Parent = stone })
		run(1)
		expect("Red ground")
		stage.player:SetAttribute("Motion", "roll")
		stage.wait(0.8)
		run(0.2)
		expect("Rolled through")
		stage.wait(1.2)
		warnings:Destroy()
		run(1)
		expect("Use a skill of your race")
		stage.player:SetAttribute("FirstSteps", false)
		run(0.5)
		assert(not stage.gui:FindFirstChild("Step", true).Visible, "switched off and still there")
		stage.player:SetAttribute("FirstSteps", true)
		run(0.5)
		expect("Use a skill of your race")
	end,
}
-- one step to the right from the bag, as R1 does it
scenes.list.shoulder = {
	scripts = ALL,
	attributes = FIGHT,
	act = function(stage)
		send(stage)
		kit(stage)
		stage.press("Bag")
		stage.service("UserInputService").InputBegan:Fire({ KeyCode = stage.key("ButtonR1") }, false)
		stage.wait(0.1)
	end,
}
-- the same after somebody dragged the window to 683 x 764, whatever it was before
scenes.list.dragged = {
	scripts = { "BossBar", "RaceSwap", table.unpack(ALL) },
	attributes = FIGHT,
	studio = true,
	apart = true,
	at = { -4822, 872 },
	frames = 8,
	settle = 0,
	act = function(stage)
		scenes.list.crowd.act(stage)
		local width, height = stage.device.width, stage.device.height
		for i = 1, 10 do
			local part = i / 10
			stage.device.width = math.round(width + (683 - width) * part)
			stage.device.height = math.round(height + (764 - height) * part)
			stage.workspace.CurrentCamera.ViewportSize = stage.size(stage.device.width, stage.device.height)
			stage.wait()
		end
	end,
}
-- the window of the smith closes on whoever hops away, is hit or falls, the bag does not
scenes.list.leave = {
	scripts = ALL,
	attributes = FIGHT,
	act = function(stage)
		send(stage)
		local char = stage.workspace.Jiro
		local root, hum = char.HumanoidRootPart, char.Humanoid
		hum.FloorMaterial = stage.enum.Material.Grass
		local npcs = stage.workspace:FindFirstChild("Npcs")
			or stage.new("Folder", { Name = "Npcs", Parent = stage.workspace })
		local smith = stage.new("Model", { Name = "blacksmith", Parent = npcs })
		local home = root.Position
		stage.new("Part", { Name = "HumanoidRootPart", Position = home + stage.vector(5, 0, 0), Parent = smith })
		local function run(seconds)
			for _ = 1, seconds * 10 do
				stage.service("RunService").Heartbeat:Fire(0.1001)
			end
		end
		local function open(): boolean
			return stage.player:GetAttribute("UIOpen")
		end
		local function talk()
			root.Position, hum.FloorMaterial = home, stage.enum.Material.Grass
			stage.remote("Dialogue").OnClientEvent:Fire("blacksmith")
			run(1)
			assert(open() == true, "his window does not open or does not stay")
		end
		talk()
		root.Position = home - stage.vector(8, 0, 0)
		run(1)
		assert(open() == true, "13 studs are near enough")
		root.Position = home - stage.vector(60, -20, 0)
		run(0.2)
		assert(open() == false, "still open six roofs away")
		talk()
		stage.hurt(12)
		run(0.2)
		assert(open() == false, "still open after a blow")
		talk()
		hum.FloorMaterial = stage.enum.Material.Air
		run(1)
		assert(open() == false, "still open in a fall")
		stage.press("Bag")
		stage.hurt(12)
		root.Position = home - stage.vector(60, 0, 0)
		run(2)
		assert(open() == true, "the bag belongs to nobody and stays")
		stage.press("Skills")
		assert(open() == true and stage.steps().StandBehindWindow, "nobody walks behind the skill tree")
		stage.hurt(12)
		run(0.3)
		assert(open() == false and not stage.steps().StandBehindWindow, "a blow closes the skill tree")
	end,
}
-- a gamepad in every window: something has the focus, still after the list is written anew, and B closes
scenes.list.pad = {
	scripts = { "NpcTalk", table.unpack(ALL) },
	attributes = FIGHT,
	act = function(stage)
		local gui = stage.service("GuiService")
		local function key(name)
			stage.service("UserInputService").InputBegan:Fire({ KeyCode = stage.key(name) }, false)
		end
		local function check(name)
			stage.wait(0.1)
			assert(stage.player:GetAttribute("UIOpen") == true, `{name} does not open`)
			local first = gui.SelectedObject
			assert(first and first:IsDescendantOf(stage.gui), `{name} has no focus`)
			assert(first.Name ~= "Close", `{name} begins on the way out`)
			assert(not first:IsA("ScrollingFrame"), `{name} begins on a whole list`)
			send(stage)
			gui.SelectedObject = nil
			stage.wait(0.1)
			assert(gui.SelectedObject and gui.SelectedObject.Parent, `{name} loses the focus`)
		end
		local function close(name)
			key("ButtonB")
			assert(stage.player:GetAttribute("UIOpen") == false, `B does not close {name}`)
		end
		send(stage)
		stage.press("Bag")
		for _, name in { "Bag", "Attributes", "Skills", "Quests", "Map", "Menu" } do
			check(name)
			key("ButtonR1")
		end
		check("Bag again")
		stage.tap("Armour")
		stage.wait(0.1)
		for _, o in stage.gui.Inventory:GetDescendants() do
			assert(not (o:IsA("ScrollingFrame") and o.Selectable), "an empty list takes the focus")
		end
		close("the bag")
		stage.remote("Dialogue").OnClientEvent:Fire("cook")
		check("a talk")
		close("a talk")
		scenes.list.drinks.act(stage)
		check("a counter")
		close("a counter")
		stage.require("FerryMenu").open(stage.shared("Data/MapLayout").docks[1], 9, function() end)
		check("the ferry")
		close("the ferry")
		scenes.list.chat.act(stage)
		check("small talk")
		close("small talk")
	end,
}
screen("skills_done", "Skills", nil, function(p, stage)
	p.level = 100
	stage.shared("Rules/SkillTree").max(p.skills, "cindren")
end)
screen("skills_training", "Skills", function(stage)
	stage.tap("cindren_flarebrand")
end)
-- everything the hud can show at once, for render.py to look for pieces that touch
scenes.list.crowd = {
	scripts = { "BossBar", "RaceSwap", table.unpack(ALL) },
	attributes = FIGHT,
	studio = true,
	apart = true,
	at = { -4822, 872 },
	frames = 8,
	settle = 0,
	act = function(stage)
		scenes.list.boss.act(stage)
		local line = stage.require("TopLine")
		line.step({ { text = "Alt" }, { text = "Click" } }, "Hold to aim, then strike")
		line.say("The gate of the Ruined Cloister is open", nil, 60)
	end,
}
scenes.list.empty = {
	scripts = {},
	act = function(stage)
		for _, d in stage.gui:GetDescendants() do
			if d.Name == "DASH" or d.Name == "ROLL" then
				d.Visible = false
			end
		end
	end,
}
scenes.list.boss = {
	scripts = { "BossBar", table.unpack(ALL) },
	attributes = FIGHT,
	frames = 8,
	settle = 0,
	act = function(stage)
		send(stage)
		kit(stage)
		stage.require("SkillBar").loadout("cindren", "iron_greatsword", {}, 5)
		local mobs = stage.new("Folder", { Name = "Mobs", Parent = stage.workspace })
		local golem = stage.new("Model", { Name = "golem", Parent = mobs })
		local hum = stage.new("Humanoid", { Health = 7000, MaxHealth = 10000, Parent = golem })
		for k, v in
			{
				Kind = "thorn_golem",
				BossStage = "on",
				BossArena = 1e5,
				BossMarks = "0.65,0.3",
				BossPhase = 1,
				BossStance = 0.66,
			}
		do
			golem:SetAttribute(k, v)
		end
		golem:SetAttribute("BossMiddle", stage.vector(0, 0, 0))
		stage.frames(40)
		hum.Health = 5400
		golem:SetAttribute("BossPhase", 2)
	end,
}
-- the name of a boss as it stands over the fight when it wakes
scenes.list.boss_wakes = {
	scripts = scenes.list.boss.scripts,
	attributes = FIGHT,
	frames = 8,
	settle = 0,
	act = function(stage)
		scenes.list.boss.act(stage)
		stage.require("BossTitle").show("Vaelith", "the Fallen Warden", false, 60)
		stage.frames(60)
	end,
}
-- a boss falls: his blade runs empty and breaks, then the card, the level, the skill and the lesson, one after the other
local function fell(names, times, upTo)
	return function(stage)
		scenes.list.boss.act(stage)
		stage.frames(20)
		local golem = stage.workspace.Mobs.golem
		golem.Humanoid.Health = 0
		golem:SetAttribute("BossStage", "over")
		stage.remote("Victory").OnClientEvent:Fire({
			boss = "thorn_golem",
			times = times,
			names = names,
			xp = 500,
			coins = 600,
			rankXp = 80,
			items = { { id = "golem_heart", count = 1 }, { id = "fae_dust", count = 4 } },
		})
		send(stage, function(p)
			p.level, p.quests.active.frayed_ropes = 10, nil
		end)
		stage.require("TopLine").say("The gate of the Ruined Cloister is open", nil, 60)
		local gui = stage.gui
		local function text(name)
			for _, o in gui.TopLine:GetDescendants() do
				if o:IsA("TextLabel") and o.Parent.Name == "Line" and o.Parent.Visible then
					return o.Text
				end
			end
			return if gui.Victory.Enabled then "card" elseif gui.BossBar.Enabled then "bar" else name
		end
		stage.frames(if upTo == "break" then 29 else 45)
		assert((text("") == "bar") == (upTo == "break"), `the blade and the card at the wrong time: {text("nothing")}`)
		if upTo == "break" then
			return
		end
		stage.wait(0.5)
		assert(text("") == "card", `no card but {text("nothing")}`)
		local function next(what, seconds)
			local till = os.clock() + seconds
			while not string.find(text(""), what) do
				assert(os.clock() < till, `{what} does not come, but {text("nothing")}`)
				stage.wait(0.05)
			end
		end
		if upTo == "level" or upTo == "all" then
			next("^Level 10", 5)
		end
		if upTo == "all" then
			next("^New skill", 4)
			next("^The gate", 14)
		elseif upTo == "menu" then
			stage.player:SetAttribute("UIOpen", true)
			stage.wait(0.25)
			assert(not gui.Victory.Enabled, "the card stays behind a window")
			stage.player:SetAttribute("UIOpen", false)
			next("^Level 10", 1)
		end
	end
end
local FIVE = { "Marlowe_the_Great", "Jiro", "Ash", "xXShadowKnightXx", "Bea", "SilverwindRanger", "Tom" }
for name, how in
	{
		victory = { { "Jiro" }, 1, "card" },
		victory_five = { FIVE, 12, "card" },
		victory_break = { { "Jiro" }, 1, "break" },
		victory_level = { { "Jiro" }, 1, "level" },
		victory_all = { { "Jiro" }, 1, "all" },
		victory_menu = { { "Jiro" }, 1, "menu" },
	}
do
	scenes.list[name] = {
		scripts = { "BossBar", "Victory", table.unpack(ALL) },
		attributes = FIGHT,
		apart = true,
		frames = 0,
		settle = 0,
		at = { -4822, 872 },
		act = fell(how[1], how[2], how[3]),
	}
end
-- windows and a scene that has the screen: what is switched off meanwhile stays off, and nothing opens unseen
scenes.list.cleared = {
	scripts = ALL,
	attributes = FIGHT,
	act = function(stage)
		send(stage)
		local clear, screens = stage.require("ScreenClear"), stage.require("Screens")
		local shade, window = stage.gui.SheetShade, stage.gui.Inventory:FindFirstChild("Window", true)
		stage.press("Bag")
		assert(shade.Enabled, "the bag has no shade")
		clear.hide("test", {})
		assert(not shade.Enabled, "the shade stays in the scene")
		screens.hide(window)
		stage.press("Bag")
		assert(stage.player:GetAttribute("UIOpen") == false, "the bag opens where nobody sees it")
		clear.show("test")
		assert(not shade.Enabled, "the shade comes back without a window")
		assert(stage.gui.TopLine.Enabled, "the lines stay away")
		stage.press("Bag")
		assert(shade.Enabled and window.Visible, "the bag does not open any more")
		stage.press("Bag")
	end,
}
scenes.list.hurt = {
	frames = 8,
	settle = 0,
	scripts = ALL,
	attributes = FIGHT,
	act = function(stage)
		send(stage)
		kit(stage)
		stage.frames(40)
		stage.hurt(52)
	end,
}

return scenes
