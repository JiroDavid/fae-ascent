local fs = require("@lune/fs")
local task = require("@lune/task")
local Controls = require("../src/shared/Data/Controls")
local Features = require("../src/shared/Features")
local KitIndex = require("../src/shared/Data/KitIndex")
local Loadout = require("../src/shared/Rules/Loadout")
local MapLayout = require("../src/shared/Data/MapLayout")
local Mobs = require("../src/shared/Data/Mobs")
local Moves = require("../src/shared/Data/Moves") :: any
local Progression = require("../src/shared/Rules/Progression")
local Races = require("../src/shared/Data/Races")
local Items = require("../src/shared/Data/Items") :: any
local Stats = require("../src/shared/Rules/Stats")
local Training = require("../src/shared/Rules/Training")
local Trainings = require("../src/shared/Data/Trainings")
local Engine = require("./fake/engine")

local Vector3, CFrame = Engine.Vector3, Engine.CFrame

local function flags(...: string): any
	local on = { ... }
	return {
		FindFirstChild = function(_, wanted)
			return table.find(on, wanted)
					and {
						Value = true,
						IsA = function()
							return true
						end,
					}
				or nil
		end,
	}
end

local function seconds(bout: any): number
	return bout.seconds
end

---------------------------------------------------------------- a server with him on it

local TRAINER, PIP = Vector3.new(2000, 50, -3000), Vector3.new(300, 173, 22)

-- how: what is different this time
local function play(how: any?): any
	how = how or {}
	local world = Engine.world()
	local t: any = { partners = {}, removed = 0, allowed = 0, steps = {}, events = {} }
	local rolls = {}
	local profile = Progression.newProfile() :: any
	profile.race = how.race or "cindren"
	profile.weapon.id = Races[profile.race].training
	profile.quests.opening = true
	profile.quests.active.first_blade = 0
	t.profile = profile
	local mobs = {
		duel = function(player, kind, at, data)
			local model = Engine.instance("Model", "Partner")
			local hum = Engine.instance("Humanoid")
			hum.Health, hum.MaxHealth = data.health, data.health
			rawset(hum, "HealthChanged", Engine.signal())
			hum.Parent = model
			local one = { player = player, kind = kind, at = at, data = data, hum = hum, model = model }
			table.insert(t.partners, one)
			t.partner = one
			return model
		end,
		act = function() end,
		remove = function(model)
			if t.partner and t.partner.model == model then
				t.partner = nil
			end
			t.removed += 1
		end,
		position = function()
			return t.partner and t.partner.at
		end,
	}
	local server = Engine.server(world, {
		lab = how.lab,
		stubs = {
			Features = { Lab = how.lab == true, Combat = true, Quests = true, TrainingMode = how.off ~= true },
			AnalyticsLog = {
				step = function(_, name)
					table.insert(t.steps, name)
				end,
				event = function(_, name, _, more)
					table.insert(t.events, more[1])
				end,
			},
			DodgeService = {
				onRoll = function(fn)
					table.insert(rolls, fn)
				end,
			},
			MoveGuard = {
				allow = function()
					t.allowed += 1
				end,
			},
			NpcRigService = {
				lab = function(id, at, _, _, folder)
					t.built = (t.built or 0) + 1
					t.stands = at
					Engine.wait(0)
					local model = Engine.instance("Model", id)
					rawset(model, "Destroy", function(self)
						self.Parent = nil
					end)
					model.Parent = folder
				end,
				position = function(id)
					if how.empty or id == how.gone then
						return nil
					end
					return if id == "guide" then PIP else TRAINER
				end,
			},
			PlayerDataService = {
				get = function()
					return profile
				end,
				changed = function() end,
			},
			Walls = {
				floor = function(at)
					if how.dais and ((at - TRAINER) * Vector3.new(1, 0, 1)).Magnitude < 32 then
						return 60
					end
					return if how.sea and at.X > 1000 then nil else if at.X > 1000 then 50 else 173
				end,
				wet = function()
					return false
				end,
				room = function(_, _, distance)
					return distance
				end,
				hit = function()
					return nil
				end,
			},
		},
		globals = {
			Instance = {
				new = function(class)
					local made = Engine.instance(class)
					rawset(made, "Destroy", function(self)
						self.Parent = nil
					end)
					return made
				end,
			},
		},
	})
	local service = server.service("TrainingService")
	service.start(mobs)
	local player = server.join(7)
	local function dress(char)
		local root, hum = char.children.HumanoidRootPart, char.children.Humanoid
		root.CFrame = CFrame.new(100, 176, 0)
		root.Size = Vector3.new(2, 2, 1)
		hum.HipHeight = 2
		rawset(char, "PivotTo", function(_, at)
			root.CFrame = at
		end)
	end
	rawset(player, "RequestStreamAroundAsync", function()
		if how.stream then
			error("no stream")
		end
	end)
	dress(player.Character)
	player:SetAttribute("Mana", 100)
	t.server, t.service, t.player = server, service, player

	function t.root()
		return player.Character.children.HumanoidRootPart
	end
	function t.hum()
		return player.Character.children.Humanoid
	end
	function t.newBody()
		local char = Engine.instance("Model", "Body2")
		Engine.instance("Part", "HumanoidRootPart").Parent = char
		local hum = Engine.instance("Humanoid")
		hum.Health, hum.MaxHealth, hum.Parent = 100, 100, char
		player.Character = char
		dress(char)
	end
	function t.lesson()
		return player:GetAttribute("Training")
	end
	function t.til(lesson)
		return Engine.til(lesson, function()
			return t.lesson() == lesson
		end, 120)
	end
	function t.strike(damage)
		local hum = t.partner.hum
		-- the engine tells of every change, this one only when it is asked
		hum.HealthChanged:Fire(hum.Health)
		hum.Health = math.max(0, hum.Health - damage)
		hum.HealthChanged:Fire(hum.Health)
	end
	function t.roll()
		for _, fn in rolls do
			fn(player)
		end
	end
	function t.cast()
		player:SetAttribute("Mana", player:GetAttribute("Mana") - 18)
	end
	-- a blow of the partner lands, the way MobService asks for its damage
	function t.blow()
		return t.partner.data.damage
	end
	function t.log()
		local out = {}
		for _, one in server.remotes.Training.sent do
			table.insert(out, `{one[1]} {one[2]} {one[3]}`)
		end
		return table.concat(out, "; ")
	end
	function t.said(what)
		local out = 0
		for _, one in server.remotes.Training.sent do
			if one[1] == what then
				out += 1
			end
		end
		return out
	end
	-- he starts, and how it is going is in t.over
	function t.go()
		t.plan = service.plan(player, how.lab == true)
		if t.plan then
			task.spawn(function()
				service.run(player, t.plan)
				t.over = true
			end)
		end
		return t.plan
	end
	function t.finish(limit)
		Engine.til("the end", function()
			return t.over
		end, limit or 120)
	end
	-- back beside Pip, free to go, with nothing left behind
	function t.safe()
		assert(t.over, "it never ended")
		local far = (t.root().Position - PIP).Magnitude
		assert(far < 10, `{far} studs from Pip`)
		assert(not t.root().Anchored, "nailed to the air")
		assert(t.lesson() == nil and t.partner == nil, "something was left behind")
		assert(player.Character.children.TrainingShield == nil, "still shielded")
		assert(t.said("off") > 0 and t.said("light") > 0, "his screen is still taken")
		assert(#server.errors == 0, server.errors[1])
		assert(profile.quests.active.first_blade == 0, "the first job is gone")
	end
	return t
end

-- plays a lesson as it is meant
local function pass(t: any)
	t.til("combo")
	for _ = 1, 5 do
		t.strike(5)
		Engine.wait(0.5)
	end
	t.til("skill")
	t.cast()
	Engine.wait(0.4)
	t.strike(20)
	t.til("defend")
	Engine.wait(1)
	for _ = 1, 2 do
		t.roll()
		Engine.wait(0.3)
		assert(t.blow() > 0)
		Engine.wait(2)
	end
	t.til("bout")
	Engine.wait(1)
	t.strike(t.partner.hum.MaxHealth * 0.65)
end

return {
	["it has a switch of its own that needs the opening"] = function()
		assert(not Features.read(nil).TrainingMode)
		assert(not Features.read(flags("CombatMode", "QuestsMode", "TrainingMode")).TrainingMode, "without the opening")
		assert(not Features.read(flags("CombatMode", "QuestsMode", "OpeningMode")).TrainingMode, "it is off by itself")
		assert(Features.read(flags("CombatMode", "QuestsMode", "OpeningMode")).OpeningMode)
		assert(Features.read(flags("CombatMode", "QuestsMode", "OpeningMode", "TrainingMode")).TrainingMode)
		assert(Features.read(flags("LabMode")).TrainingMode)
		local project = require("@lune/serde").decode("json", fs.readFile("default.project.json"))
		local flag = project.tree.ReplicatedStorage.TrainingMode
		assert(flag["$className"] == "BoolValue" and flag["$properties"].Value == false)
	end,
	["every race has a trainer of its own race who lives in its homeland"] = function()
		local cast = fs.readFile("src/shared/Data/NpcCast.luau")
		local looks = fs.readFile("src/shared/Data/NpcLooks.luau")
		local docks = {}
		for _, dock in MapLayout.docks do
			docks[dock.id] = true
		end
		local taken = {}
		for race in Races do
			local data = Trainings[race]
			assert(data, `{race} has no training`)
			assert(docks[data.dock], data.dock)
			assert(not taken[data.trainer], `{data.trainer} teaches two races`)
			taken[data.trainer] = true
			assert(string.find(cast, `id = "{data.trainer}"`, 1, true), `{data.trainer} is not in the cast`)
			local look = string.match(looks, "\n\t" .. data.trainer .. " = {(.-)\n\t}") :: string
			assert(look and string.find(string.lower(look), `"{race}"`, 1, true), `{data.trainer} is no {race}`)
		end
	end,
	["it teaches the skill he really has, by its name"] = function()
		for race, data in Trainings do
			local kit = Loadout.kit(race, Races[race].training) :: any
			assert(kit and Loadout.open("Q", 1) and not Loadout.open("E", 1), race)
			local move = Moves[kit.slots.Q]
			assert(string.find(data.skill.task, move.name, 1, true), `{race}: {move.name}`)
			assert(string.find(data.skill.line, move.name, 1, true), `{race}: {move.name}`)
		end
	end,
	["the words are plain and fit a phone"] = function()
		for race, data in Trainings do
			assert(#data.hello == 2, race)
			local lines = { data.skill.line, data.defend.line, data.bout.line, data.farewell }
			table.move(data.hello, 1, 2, 5, lines)
			for _, line in lines do
				assert(#`{data.called}: "{line}"` <= 84, `{race}: {#line} letters: {line}`)
			end
			table.insert(lines, data.skill.task)
			assert(#data.skill.task <= 50, data.skill.task)
			for _, line in lines do
				assert(not string.find(line, "[\128-\255]") and not string.find(line, " - ", 1, true), line)
				assert(not string.find(line, "%f[%a][Ff]oe") and not string.find(line, "%f[%a][Pp]rey"), line)
				local last = ""
				for word in string.gmatch(string.lower(line), "[%a']+") do
					assert(word ~= last, line)
					last = word
				end
			end
		end
		assert(Items[Training.PRIZE].kind == "food" and Training.PRIZES <= 3)
	end,
	["no blow of a beginner kills a partner who is not yet giving in"] = function()
		for race, data in Trainings do
			local attack = Stats.ATTACK.wood
			local health = Training.health(1, attack, seconds(data.bout))
			local kit = KitIndex.kits[race] or Loadout.kit(race, Races[race].training) :: any
			local worst = 0
			local ids = table.clone(kit.combo)
			table.insert(ids, kit.slots.Q)
			for _, id in ids do
				worst =
					math.max(worst, Moves[id].multiplier + (if Moves[id].burn then Moves[id].burn.multiplier else 0))
			end
			-- twice for a lucky hit
			local blow = worst * (Stats.power(1, 0) + attack) * 2
			assert(blow < health * Training.YIELD, `{race}: {blow} of {health}`)
		end
	end,
	["it takes three to five minutes and never much more"] = function()
		local most = Training.HELLO + Training.LINE + 2 * (Training.FADE + Training.HOLD)
		for _, lesson in Training.ORDER do
			most += Training.MOST[lesson] + Training.REST
		end
		assert(most > 180 and most <= 300, most)
	end,
	["a lesson ends when it is learned, or kindly"] = function()
		assert(Training.next(nil) == "combo" and Training.next("combo") == "skill" and Training.next("bout") == nil)
		assert(Training.stands("combo", 4, 10) == nil and Training.stands("combo", 5, 10) == "learned")
		assert(Training.stands("defend", 1, Training.MOST.defend) == "late")
	end,
	["a blow is met by the guard or by a roll just before it"] = function()
		assert(Training.met(5, true, math.huge) and not Training.met(40, true, math.huge), "a guard far away")
		assert(Training.met(20, false, 0.5) and not Training.met(5, false, 2) and not Training.met(5, false, math.huge))
	end,
	["the yard is clear, dry and near the trainer"] = function()
		local function ask(over: any): any
			local world: any = {
				floor = function()
					return 10
				end,
				wet = function()
					return false
				end,
				room = function(_, _, _, _, _, distance)
					return distance
				end,
				open = function()
					return true
				end,
				sees = function()
					return true
				end,
			}
			for key, value in over do
				world[key] = value
			end
			return world
		end
		local points = { { at = { x = 0, y = 10, z = 0 }, on = false }, { at = { x = 500, y = 10, z = 0 }, on = true } }
		local spot = Training.spot(ask({}), points) :: any
		assert(math.sqrt(spot.x ^ 2 + spot.z ^ 2) < 12 and spot.y == 10)
		-- ahead of him when he looks somewhere, and where nothing hides him
		points[1].look = { x = 0, z = -1 }
		spot = Training.spot(ask({}), points) :: any
		assert(math.abs(spot.x) < 0.1 and spot.z == -10, `{spot.x}, {spot.z}`)
		spot = Training.spot(
			ask({
				sees = function(from)
					return from.z > 3
				end,
			}),
			points
		) :: any
		assert(spot.z > 3 and spot.x ^ 2 + spot.z ^ 2 < 101)
		-- a dais of twelve studs under him, as in the yards of the forge
		spot = Training.spot(
			ask({
				floor = function(x, _, z)
					return if math.abs(x) < 8 and math.abs(z) < 6 then 10 else 7.8
				end,
			}),
			points
		) :: any
		assert(spot.y == 7.8 and spot.x ^ 2 + spot.z ^ 2 < 125, "too far from a trainer on a dais")
		-- water all round him: the next point
		spot = Training.spot(
			ask({
				wet = function(x)
					return x < 400
				end,
			}),
			points
		) :: any
		assert(spot.x == 500)
		-- a slope of one in three is no yard, and neither is a roof or a wall
		local slope = {
			floor = function(x)
				return 10 + x / 3
			end,
		}
		assert(Training.spot(ask(slope), points) == nil)
		assert(Training.spot(
			ask({
				open = function()
					return false
				end,
			}),
			points
		) == nil)
		assert(Training.spot(
			ask({
				room = function()
					return 3
				end,
			}),
			points
		) == nil)
	end,
	["the whole of it: taught by doing, rewarded, and back beside Pip"] = function()
		local t = play()
		assert(t.go())
		Engine.wait(1)
		t.server.send(t.player, "Training", "ashore")
		Engine.wait(1)
		local far = ((t.root().Position - TRAINER) * Vector3.new(1, 0, 1)).Magnitude
		assert(far >= 10 and far <= 13, `{far} studs from his trainer`)
		local ahead = t.partner == nil and t.root().CFrame.LookVector
		assert(ahead and ahead:Dot((TRAINER - t.root().Position).Unit) > 0.9, "he looks away")
		assert(not t.root().Anchored and t.allowed == 1)
		pass(t)
		t.finish(60)
		t.safe()
		assert(t.profile.inventory[Training.PRIZE] == Training.PRIZES, "no salve")
		assert(table.concat(t.steps, " ") == "training start training done", table.concat(t.steps, " "))
		assert(t.events[1] == "End - learned", t.events[1])
		assert(#t.partners == 2 and t.partners[1].kind == "road_cutter")
		assert(t.said("late") == 0 and t.said("learned") == 4, t.log())
	end,
	["a skill that strikes nobody counts when it is cast"] = function()
		local t = play({ race = "undra" })
		t.go()
		t.til("combo")
		for _ = 1, 5 do
			t.strike(5)
			Engine.wait(0.2)
		end
		t.til("skill")
		t.strike(5)
		Engine.wait(1)
		assert(t.lesson() == "skill", "a plain blow is no skill")
		t.cast()
		Engine.wait(1)
		assert(t.said("learned") == 2)
	end,
	["a guard raised at the blow counts, one raised in the air does not"] = function()
		local t = play({ race = "terran" })
		t.go()
		t.til("defend")
		Engine.wait(1)
		assert(t.said("step") > 0)
		local before = t.said("step")
		t.blow()
		Engine.wait(1)
		assert(t.said("step") == before, "he did nothing")
		-- facing the partner is how he was put down
		local root = t.root()
		local at = t.partner.at
		root.CFrame = CFrame.lookAt(root.Position, Vector3.new(at.X, root.Position.Y, at.Z))
		t.player:SetAttribute("BlockFrom", t.server.now())
		t.player:SetAttribute("BlockSince", t.server.now())
		Engine.wait(0.2)
		t.blow()
		Engine.wait(1)
		assert(t.said("step") == before + 1, "the guard was not seen")
		-- a roll that did not save him
		t.roll()
		t.player:SetAttribute("BlockFrom", nil)
		t.blow()
		t.hum().Health = 50
		Engine.wait(1)
		assert(t.said("learned") == 0 and t.lesson() == "defend", "he was hit")
	end,
	["a partner of a lesson gets up again and is never beaten"] = function()
		local t = play()
		t.go()
		t.til("combo")
		local hum = t.partner.hum
		t.strike(hum.MaxHealth * 0.7)
		assert(hum.Health == hum.MaxHealth)
	end,
	["whoever does nothing is through in five minutes, with everything"] = function()
		local t = play()
		t.go()
		t.finish(310)
		t.safe()
		assert(t.said("late") == 4 and t.profile.inventory[Training.PRIZE])
	end,
	["a trainer too far from the yard gets a stand-in for as long as he teaches"] = function()
		for _, at in { 1, 30 } do
			local t = play({ dais = true })
			assert(t.go() and t.plan.double, "no stand-in")
			Engine.wait(at)
			local function there()
				return t.server.workspace.children.TrainingPeople.children.hilda
			end
			assert(there() and t.built == 1)
			local line = (t.stands.Position - t.plan.yard) * Vector3.new(1, 0, 1)
			assert(math.abs(line.Magnitude - Training.BY) < 0.1 and line.Unit:Dot(t.plan.way) > 0.99)
			assert(t.stands.LookVector:Dot(line.Unit) < -0.99, "he looks away")
			t.server.send(t.player, "Training", "skip")
			t.finish(25)
			t.safe()
			assert(not there(), "he is still there")
		end
		local near = play()
		assert(near.go() and near.plan.double == nil)
	end,
	["he can skip it at any moment"] = function()
		for _, at in { 0.2, 1, 9, 20, 60, 130, 200 } do
			local t = play()
			t.go()
			Engine.wait(at)
			t.server.send(t.player, "Training", "skip")
			t.finish(25)
			t.safe()
			assert(t.profile.inventory[Training.PRIZE] == nil and t.events[1] == "End - skipped", t.events[1])
		end
	end,
	["nonsense from a client does nothing"] = function()
		local t = play()
		t.server.send(t.player, "Training", "skip")
		t.go()
		Engine.wait(12)
		for _, what in { 5, {}, "done", "combo", false } :: { any } do
			t.server.send(t.player, "Training", what)
		end
		Engine.wait(5)
		assert(t.lesson() == "combo" and t.said("learned") == 0)
	end,
	["whoever falls there wakes up and is brought back to Pip"] = function()
		local t = play()
		t.go()
		t.til("combo")
		t.hum().Health = 0
		Engine.wait(6)
		assert(not t.over)
		t.newBody()
		t.finish(20)
		t.safe()
		assert(t.events[1] == "End - fell")
	end,
	["whoever walks away is brought back, a few steps are fine"] = function()
		local t = play()
		t.go()
		t.til("combo")
		local yard = t.plan.yard
		t.root().CFrame = CFrame.new(yard + Vector3.new(80, 3, 0))
		Engine.wait(2)
		t.root().CFrame = CFrame.new(yard + Vector3.new(20, 3, 0))
		Engine.wait(6)
		assert(t.lesson() == "combo", "he came back by himself")
		t.root().CFrame = CFrame.new(yard + Vector3.new(80, 3, 0))
		t.finish(25)
		t.safe()
		assert(t.events[1] == "End - walked off")
	end,
	["whoever leaves in the middle leaves nothing behind"] = function()
		for _, at in { 0.3, 3, 15, 100 } do
			local t = play()
			t.go()
			Engine.wait(at)
			t.server.leave(t.player)
			t.finish(20)
			assert(t.partner == nil and #t.server.errors == 0, t.server.errors[1])
			assert(t.profile.quests.active.first_blade == 0 and t.profile.quests.opening)
		end
	end,
	["a place without the homeland, the trainer or the ground keeps him where he is"] = function()
		assert(play({ empty = true }).go() == nil)
		assert(play({ gone = "hilda" }).go() == nil)
		assert(play({ sea = true }).go() == nil)
		assert(play({ off = true }).go() == nil)
	end,
	["without Pip he comes back to where he was, and streaming may fail"] = function()
		local t = play({ gone = "guide", stream = true })
		t.go()
		Engine.wait(12)
		t.server.send(t.player, "Training", "skip")
		t.finish(25)
		assert((t.root().Position - Vector3.new(100, 176, 0)).Magnitude < 4 and not t.root().Anchored)
	end,
	["the lab plays it when it is asked"] = function()
		local t = play({ lab = true })
		t.server.workspace:SetAttribute("LabTraining", true)
		t.til("combo")
		assert(math.abs(t.root().Position.X + 120) < 10)
	end,
	["the opening sends him on only when he has his first job, and Pip has the last word"] = function()
		local source = fs.readFile("src/server/Services/OpeningService.luau")
		for how in string.gmatch(source, 'onward%(player, "(%a+)"') do
			local at = string.find(source, `onward(player, "{how}"`, 1, true) :: number
			assert(string.find(string.sub(source, at - 120, at), "finish(player)", 1, true), how)
		end
		local client = fs.readFile("src/client/Opening.client.luau")
		assert(string.find(client, 'what == "away"', 1, true) and string.find(client, 'what == "back"', 1, true))
		local init = fs.readFile("src/server/init.server.luau")
		assert(string.find(init, "Services.TrainingService", 1, true))
	end,
	["a calm partner never strikes, however long he waits"] = function()
		-- the lessons on him take their attacks out of reach, MobService then finds none
		local t = play()
		t.go()
		t.til("combo")
		for id, attack in t.partner.data.attacks do
			assert(attack.from > 1000 and Mobs.road_cutter.attacks[id].from < 100, id)
		end
		t.til("defend")
		assert(t.partner.data.attacks == Mobs.road_cutter.attacks)
	end,
	["the way out is on every device"] = function()
		for _, row in Controls.rows do
			if row.name == "Skip the training" then
				assert(#row.keys == 1 and #row.pad == 1)
				return
			end
		end
		error("no key to skip it")
	end,
}
