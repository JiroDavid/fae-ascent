-- just enough of Roblox to run the server's own services in lune: players, remotes, attributes, a data store with a
-- delay and messages between servers. A world is one universe with its saves, and any number of servers open in it.
-- Time only passes when a test waits, so every run is the same. What it cannot show: the real limits and failures of the data stores of Roblox
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local task = require("@lune/task")

-- seconds a call to the data store takes, and one frame
local DELAY, FRAME = 0.3, 1 / 60

local Engine = {}

---------------------------------------------------------------- time

type Sleeper = { at: number, order: number, wake: () -> () }
local now, order = 1000, 0
local sleepers: { [Sleeper]: boolean } = {}

local function clock(): number
	return now
end

local function later(seconds: number, wake: () -> ()): Sleeper
	order += 1
	local one = { at = now + math.max(seconds, 0), order = order, wake = wake }
	sleepers[one] = true
	return one
end

-- for the game itself: the thread goes to sleep until a test lets the time pass
local function sleep(seconds: number?): number
	local before, thread = now, coroutine.running()
	later(math.max(seconds or 0, FRAME), function()
		task.spawn(thread)
	end)
	coroutine.yield()
	return now - before
end

-- wakes the next one who is due before til, false when there is none
local function step(til: number): boolean
	local first: Sleeper? = nil
	for one in sleepers do
		if not first or one.at < first.at or (one.at == first.at and one.order < first.order) then
			first = one
		end
	end
	if not first or first.at > til then
		return false
	end
	sleepers[first] = nil
	now = math.max(now, first.at)
	first.wake()
	return true
end

-- for the tests: lets so many seconds pass
function Engine.wait(seconds: number)
	local til = now + seconds
	while step(til) do
	end
	now = til
end

-- lets the time pass until something is true, at most so many seconds
function Engine.til(what: string, fn: () -> any, seconds: number?): any
	local last = now + (seconds or 60)
	while true do
		local value = fn()
		if value then
			return value
		end
		assert(step(last), `waited in vain for {what}`)
	end
end

---------------------------------------------------------------- signals and instances

local function signal(): any
	local list: { any } = {}
	local s = {}
	function s:Connect(fn)
		local c = { Connected = true }
		function c:Disconnect()
			c.Connected = false
			local at = table.find(list, c)
			if at then
				table.remove(list, at)
			end
		end
		c.fn = fn
		table.insert(list, c)
		return c
	end
	function s:Once(fn)
		local c
		c = s:Connect(function(...)
			c:Disconnect()
			fn(...)
		end)
		return c
	end
	function s:Fire(...)
		for _, c in table.clone(list) do
			if c.Connected then
				task.spawn(c.fn, ...)
			end
		end
	end
	function s:Wait()
		local thread = coroutine.running()
		s:Once(function(...)
			task.spawn(thread, ...)
		end)
		return coroutine.yield()
	end
	return s
end

local EVENTS = { Triggered = true, OnServerEvent = true, Died = true, CharacterAdded = true, Event = true }
local IS_PART = { Part = true, BasePart = true }
local methods = {}
local Instance_ = {}

function Instance_.new(class: string, name: string?): any
	-- what is set before anybody sets it
	local props = if class == "ProximityPrompt" then { Enabled = true } else {}
	local self =
		{ ClassName = class, Name = name or class, attributes = {}, watched = {}, children = {}, props = props }
	return setmetatable(self, {
		fake = true,
		__index = function(t, key)
			if key == "Parent" then
				return rawget(t, "parent")
			elseif methods[key] then
				return methods[key]
			elseif key == "Position" and t.props.CFrame then
				return t.props.CFrame.Position
			elseif EVENTS[key] then
				local s = signal()
				rawset(t, key, s)
				return s
			end
			return t.props[key] or t.children[key]
		end,
		__newindex = function(t, key, value)
			if key == "Parent" then
				if t.parent then
					t.parent.children[t.Name] = nil
				end
				rawset(t, "parent", value)
				if value then
					value.children[t.Name] = t
				end
			else
				t.props[key] = value
			end
		end,
	})
end

function methods:IsA(class)
	return self.ClassName == class or (class == "BasePart" and IS_PART[self.ClassName] == true)
end
function methods:FindFirstChild(name)
	return self.children[name]
end
function methods:FindFirstChildOfClass(class)
	for _, child in self.children do
		if child.ClassName == class then
			return child
		end
	end
	return nil
end
function methods:GetAttribute(name)
	return self.attributes[name]
end
function methods:SetAttribute(name, value)
	if self.attributes[name] ~= value then
		self.attributes[name] = value
		if self.watched[name] then
			self.watched[name]:Fire()
		end
	end
end
function methods:GetAttributeChangedSignal(name)
	self.watched[name] = self.watched[name] or signal()
	return self.watched[name]
end
function methods:GetPivot()
	return self.props.CFrame or roblox.CFrame.new(self.children.HumanoidRootPart.props.Position)
end
function methods:FireClient(player, ...)
	table.insert(self.sent, { player = player, ... })
end
function methods:FireAllClients(...)
	table.insert(self.sent, { ... })
end

function methods:SetExperimentalFeatures() end

---------------------------------------------------------------- the data store

-- a copy the way Roblox keeps it: anything that would not survive the way there is an error
local function stored(value: any): any
	if type(value) ~= "table" then
		assert(type(value) ~= "function" and type(value) ~= "userdata", `a {type(value)} cannot be saved`)
		assert(value == value and value ~= math.huge, "a number that is none cannot be saved")
		return value
	end
	local out, kind = {}, nil
	for key, one in value do
		kind = kind or type(key)
		assert(type(key) == kind, "names and numbers in one table cannot be saved")
		out[key] = stored(one)
	end
	return out
end

function Engine.world(): any
	-- whoever still sleeps in the last one never wakes up
	table.clear(sleepers)
	return { saves = {}, rooms = {}, servers = 0, writes = {} }
end

-- puts a save into the store as an earlier version of the game may have left it
function Engine.put(world: any, userId: number, data: any)
	world.saves.PlayerData_v1 = world.saves.PlayerData_v1 or {}
	world.saves.PlayerData_v1[tostring(userId)] = {
		Data = data,
		MetaData = { ProfileCreateTime = 0, SessionLoadCount = 1 },
		RobloxMetaData = {},
		UserIds = {},
		GlobalUpdates = { 0, {} },
	}
end

-- the save of somebody as it lies in the store, nil when there is none
function Engine.saved(world: any, userId: number): any
	local entry = world.saves.PlayerData_v1 and world.saves.PlayerData_v1[tostring(userId)]
	return entry and entry.Data
end

local function dataStore(world: any, name: string): any
	world.saves[name] = world.saves[name] or {}
	local keys = world.saves[name]
	local info = {
		GetUserIds = function()
			return {}
		end,
		GetMetadata = function()
			return {}
		end,
		CreatedTime = 0,
		UpdatedTime = 0,
		Version = "1",
	}
	return {
		UpdateAsync = function(_, key, change)
			table.insert(world.writes, { key = key, at = now })
			sleep(DELAY)
			assert(not world.down, "the data stores are down")
			local new = change(stored(keys[key]), info)
			if new ~= nil then
				keys[key] = stored(new)
			end
			return stored(keys[key]), info
		end,
		GetAsync = function(_, key)
			sleep(DELAY)
			return stored(keys[key]), info
		end,
	}
end

---------------------------------------------------------------- one server

local code: { [string]: string } = {}
local shared: { [string]: any } = {}

-- stubs, services, globals: what a test puts in place of modules, or adds because only its service needs it
export type Options = {
	studio: boolean?,
	lab: boolean?,
	stubs: { [string]: any }?,
	services: { [string]: any }?,
	globals: { [string]: any }?,
}

function Engine.server(world: any, options: Options?): any
	local how: any = options or {}
	world.servers += 1
	local server: any = { analytics = {}, remotes = {}, closing = {}, errors = {}, kicked = {} }

	local players = Instance_.new("Players")
	rawset(players, "PlayerAdded", signal())
	rawset(players, "PlayerRemoving", signal())
	local inside: { any } = {}
	rawset(players, "GetPlayers", function()
		return table.clone(inside)
	end)
	rawset(players, "GetPlayerByUserId", function(_, id)
		for _, player in inside do
			if player.UserId == id then
				return player
			end
		end
		return nil
	end)

	-- everything that is sent to Roblox, in the order it was sent
	local analytics = {}
	for _, name in { "LogCustomEvent", "LogEconomyEvent", "LogFunnelStepEvent", "LogOnboardingFunnelStepEvent" } do
		analytics[name] = function(_, player, ...)
			table.insert(server.analytics, { name = name, player = player, args = { ... } })
		end
	end

	local services: any = {
		Players = players,
		AnalyticsService = analytics,
		RunService = {
			IsStudio = function()
				return how.studio == true
			end,
			IsServer = function()
				return true
			end,
			IsClient = function()
				return false
			end,
			Heartbeat = signal(),
		},
		HttpService = {
			GenerateGUID = function()
				world.ids = (world.ids or 0) + 1
				return `id-{world.ids}`
			end,
		},
		MessagingService = {
			SubscribeAsync = function(_, room, fn)
				sleep(DELAY)
				world.rooms[room] = world.rooms[room] or signal()
				return world.rooms[room]:Connect(fn)
			end,
			PublishAsync = function(_, room, data)
				sleep(DELAY)
				if world.rooms[room] then
					world.rooms[room]:Fire({ Data = stored(data), Sent = 0 })
				end
			end,
		},
		DataStoreService = {
			GetDataStore = function(_, name)
				return dataStore(world, name)
			end,
		},
		ServerStorage = Instance_.new("ServerStorage"),
		StarterPlayer = Instance_.new("StarterPlayer"),
	}

	for name, service in how.services or {} do
		services[name] = service
	end

	-- places in the tree of the game are paths of files
	local nodes: { [string]: any } = {}
	local function node(path: string): any
		nodes[path] = nodes[path]
			or setmetatable({}, {
				__index = function(_, key)
					if key == "path" then
						return path
					elseif key == "Name" then
						return string.match(path, "[^/]+$")
					elseif key == "Parent" then
						return node(string.match(path, "^(.*)/") :: string)
					end
					return node(`{path}/{key}`)
				end,
			})
		return nodes[path]
	end
	services.ReplicatedStorage = { Shared = node("src/shared") }
	services.ServerScriptService = { Vendor = node("vendor"), Server = node("src/server") }

	local function remote(name: string): any
		if not server.remotes[name] then
			local made = Instance_.new("RemoteEvent", name)
			rawset(made, "sent", {})
			server.remotes[name] = made
		end
		return server.remotes[name]
	end

	local stubs: any = {
		Features = {
			Lab = how.lab == true,
			Combat = true,
			Quests = true,
			Routes = false,
			Arenas = false,
		},
		Net = { event = remote, unreliable = remote },
		CharacterService = { refresh = function() end },
		NpcRigService = {
			TALK = 10,
			position = function()
				return roblox.Vector3.zero
			end,
			onTalk = function() end,
		},
		Ground = function()
			return 0
		end,
	}
	for name, stub in how.stubs or {} do
		-- false: the real one
		stubs[name] = if stub == false then nil else stub
	end

	local world_ = Instance_.new("Workspace")
	rawset(world_, "GetServerTimeNow", function()
		return clock()
	end)
	local env: any
	local loaded: { [string]: any } = {}
	local function load(place: any): any
		local stub = stubs[place.Name]
		if stub ~= nil then
			return stub
		end
		local path = place.path
		if string.sub(path, 1, 10) == "src/shared" then
			shared[path] = shared[path] or require(`../../{path}`)
			return shared[path]
		end
		if loaded[path] == nil then
			local own = table.clone(env)
			own.script = place
			code[path] = code[path] or luau.compile(fs.readFile(path .. ".luau"))
			loaded[path] = luau.load(code[path], {
				debugName = path,
				environment = own,
				injectGlobals = true,
			})()
		end
		return loaded[path]
	end
	env = {
		require = load,
		workspace = world_,
		Vector3 = roblox.Vector3,
		CFrame = roblox.CFrame,
		Color3 = roblox.Color3,
		Instance = Instance_,
		Enum = setmetatable({}, {
			__index = function(_, kind)
				return setmetatable({}, {
					__index = function(_, name)
						return { Name = name, EnumType = kind }
					end,
				})
			end,
		}),
		game = {
			PlaceId = 1,
			JobId = `server-{world.servers}`,
			GetService = function(_, name)
				return assert(services[name], name)
			end,
			BindToClose = function(_, fn)
				table.insert(server.closing, fn)
			end,
		},
		typeof = function(value)
			local meta = if type(value) == "table" then getmetatable(value) else nil
			return if type(meta) == "table" and meta.fake then "Instance" else typeof(value)
		end,
		os = {
			clock = clock,
			time = function()
				return 1800000000 + math.floor(now)
			end,
			date = os.date,
		},
		task = {
			wait = sleep,
			delay = function(seconds, fn, ...)
				local args = table.pack(...)
				return later(seconds, function()
					task.spawn(fn, table.unpack(args, 1, args.n))
				end)
			end,
			defer = function(fn, ...)
				local args = table.pack(...)
				return later(0, function()
					task.spawn(fn, table.unpack(args, 1, args.n))
				end)
			end,
			spawn = task.spawn,
			cancel = function(one)
				sleepers[one] = nil
			end,
		},
		warn = function(...)
			table.insert(server.errors, table.concat({ tostring((...)) }, " "))
		end,
		print = function() end,
	}

	for name, value in how.globals or {} do
		env[name] = value
	end

	server.workspace, server.services, server.now = world_, services, clock
	-- the things to gather
	function server.nodes(): any
		return world_.children.GatherNodes.children
	end

	function server.service(name: string): any
		return load(node(`src/server/Services/{name}`))
	end

	function server.join(userId: number): any
		local player = Instance_.new("Player", `Name{userId}`)
		player.UserId, player.DisplayName = userId, `Display{userId}`
		local char = Instance_.new("Model", "Body")
		local root = Instance_.new("Part", "HumanoidRootPart")
		root.Position = roblox.Vector3.zero
		root.Parent = char
		local hum = Instance_.new("Humanoid")
		hum.Health, hum.MaxHealth = 100, 100
		hum.Parent = char
		player.Character = char
		rawset(player, "parent", players)
		rawset(player, "Kick", function(_, why)
			if player.Parent == players then
				server.kicked[userId] = why or true
				later(0, function()
					server.leave(player)
				end)
			end
		end)
		table.insert(inside, player)
		players.PlayerAdded:Fire(player)
		return player
	end

	function server.leave(player: any)
		local at = table.find(inside, player)
		if at then
			table.remove(inside, at)
			players.PlayerRemoving:Fire(player)
			rawset(player, "parent", nil)
		end
	end

	-- what a player's client sends
	function server.send(player: any, name: string, ...: any)
		remote(name).OnServerEvent:Fire(player, ...)
	end

	-- Roblox puts everybody out and waits for what the game still has to do
	function server.close()
		for _, player in table.clone(inside) do
			later(0, function()
				server.leave(player)
			end)
		end
		local open = #server.closing
		for _, fn in server.closing do
			task.spawn(function()
				fn()
				open -= 1
			end)
		end
		Engine.til("the server to close", function()
			return open == 0
		end, 30)
	end

	return server
end

Engine.instance, Engine.signal = Instance_.new, signal
Engine.Vector3, Engine.CFrame = roblox.Vector3, roblox.CFrame

return Engine
