-- runs the real client scripts against a stand-in for the engine and writes the gui tree they build to json
-- lune run tools/ui_preview/stage.luau <scene> <device> <out.json>; tools/ui_preview/render.py turns that into a picture
-- it checks layout and that the scripts run. It is not Roblox: play testing in Studio still decides
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local task = require("@lune/task")

local sceneName, deviceName, out = process.args[1], process.args[2], process.args[3]
local scenes = require("./scenes")
local scene = assert(scenes.list[sceneName], "no such scene")
local wide, tall = string.match(deviceName, "^(%d+)x(%d+)$")
local device = if wide
	then { width = tonumber(wide), height = tonumber(tall), side = 0, top = 58, bottom = 0, input = "KeyboardAndMouse" }
	else assert(scenes.devices[deviceName], "no such device")

local Enum = roblox.Enum :: any
local V2, UD2 = roblox.Vector2, roblox.UDim2
local WHITE = roblox.Color3.new(1, 1, 1)

local EVENTS = {}
for _, name in
	{
		"Activated",
		"MouseEnter",
		"MouseLeave",
		"MouseButton1Click",
		"InputBegan",
		"HealthChanged",
		"DescendantRemoving",
		"InputEnded",
		"InputChanged",
		"TouchPinch",
		"PromptTriggered",
		"ChildAdded",
		"ChildRemoved",
		"DescendantAdded",
		"Destroying",
		"OnClientEvent",
		"Event",
		"Pressed",
		"Released",
		"StateChanged",
		"PreRender",
		"PreSimulation",
		"PostSimulation",
		"Heartbeat",
		"RenderStepped",
		"Stepped",
		"PlayerAdded",
		"PlayerRemoving",
		"CharacterAdded",
		"Completed",
		"LastInputTypeChanged",
		"FocusLost",
		"SelectionGained",
		"SelectionLost",
		"PromptShown",
		"PromptHidden",
		"Died",
		"SecondaryActivated",
	}
do
	EVENTS[name] = true
end

local problems = {}
local function signal()
	local list = {}
	local self = {}
	function self:Connect(f)
		local entry = { f = f }
		table.insert(list, entry)
		return {
			Connected = true,
			Disconnect = function()
				local i = table.find(list, entry)
				if i then
					table.remove(list, i)
				end
			end,
		}
	end
	function self:Once(f)
		local c
		c = self:Connect(function(...)
			c:Disconnect()
			f(...)
		end)
		return c
	end
	function self:Wait()
		task.wait(0.01)
	end
	function self:Fire(...)
		for _, entry in table.clone(list) do
			task.spawn(function(...)
				local ok, problem = pcall(entry.f, ...)
				if not ok then
					table.insert(problems, tostring(problem))
				end
			end, ...)
		end
	end
	return self
end

local GUI = {
	AnchorPoint = V2.new(0, 0),
	Position = UD2.new(),
	Size = UD2.new(0, 0, 0, 0),
	Rotation = 0,
	Visible = true,
	ZIndex = 1,
	LayoutOrder = 0,
	BackgroundColor3 = roblox.Color3.fromRGB(163, 162, 165),
	BackgroundTransparency = 0,
	BorderSizePixel = 1,
	ClipsDescendants = false,
	AutomaticSize = Enum.AutomaticSize.None,
	Active = false,
	Selectable = false,
	SizeConstraint = Enum.SizeConstraint.RelativeXY,
}
local TEXT = {
	Text = "Label",
	TextSize = 14,
	TextColor3 = roblox.Color3.new(0, 0, 0),
	TextTransparency = 0,
	TextStrokeTransparency = 1,
	TextStrokeColor3 = roblox.Color3.new(0, 0, 0),
	TextWrapped = false,
	TextScaled = false,
	RichText = false,
	LineHeight = 1,
	TextXAlignment = Enum.TextXAlignment.Center,
	TextYAlignment = Enum.TextYAlignment.Center,
	TextTruncate = Enum.TextTruncate.None,
	MaxVisibleGraphemes = -1,
}
local IMAGE = { Image = "", ImageColor3 = WHITE, ImageTransparency = 0 }
local DEFAULTS: { [string]: any } = {
	ScreenGui = {
		Enabled = true,
		DisplayOrder = 0,
		IgnoreGuiInset = false,
		ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets,
	},
	BillboardGui = { Enabled = true },
	UIStroke = {
		Color = roblox.Color3.new(0, 0, 0),
		Thickness = 1,
		Transparency = 0,
		Enabled = true,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual,
	},
	UICorner = { CornerRadius = roblox.UDim.new(0, 8) },
	UIScale = { Scale = 1 },
	UIGradient = {
		Color = roblox.ColorSequence.new(WHITE),
		Transparency = roblox.NumberSequence.new(0),
		Rotation = 0,
		Enabled = true,
	},
	UIListLayout = {
		Padding = roblox.UDim.new(0, 0),
		FillDirection = Enum.FillDirection.Vertical,
		HorizontalAlignment = Enum.HorizontalAlignment.Left,
		VerticalAlignment = Enum.VerticalAlignment.Top,
		SortOrder = Enum.SortOrder.Name,
		Wraps = false,
	},
	UIGridLayout = {
		CellSize = UD2.fromOffset(100, 100),
		CellPadding = UD2.fromOffset(5, 5),
		SortOrder = Enum.SortOrder.Name,
		HorizontalAlignment = Enum.HorizontalAlignment.Left,
	},
	UIPadding = {
		PaddingLeft = roblox.UDim.new(0, 0),
		PaddingRight = roblox.UDim.new(0, 0),
		PaddingTop = roblox.UDim.new(0, 0),
		PaddingBottom = roblox.UDim.new(0, 0),
	},
	UISizeConstraint = { MinSize = V2.new(0, 0), MaxSize = V2.new(math.huge, math.huge) },
	Camera = {
		ViewportSize = V2.new(device.width - device.side * 2, device.height - device.bottom),
		CFrame = roblox.CFrame.new(),
		FieldOfView = 70,
	},
}
for _, class in
	{
		"Frame",
		"ScrollingFrame",
		"CanvasGroup",
		"TextLabel",
		"TextButton",
		"TextBox",
		"ImageLabel",
		"ImageButton",
		"ViewportFrame",
	}
do
	local d = table.clone(GUI)
	d.Active = string.find(class, "Button") ~= nil
	d.Selectable = d.Active
	if string.sub(class, 1, 4) == "Text" then
		for k, v in TEXT do
			d[k] = v
		end
	elseif string.sub(class, 1, 5) == "Image" or class == "ViewportFrame" then
		for k, v in IMAGE do
			d[k] = v
		end
	elseif class == "CanvasGroup" then
		d.GroupTransparency, d.GroupColor3 = 0, WHITE
	elseif class == "ScrollingFrame" then
		d.CanvasSize, d.CanvasPosition, d.ScrollBarThickness = UD2.fromScale(0, 2), V2.new(0, 0), 12
		d.ScrollBarImageColor3, d.ScrollBarImageTransparency = roblox.Color3.new(0, 0, 0), 0
		d.Selectable = true
		d.AutomaticCanvasSize, d.ClipsDescendants = Enum.AutomaticSize.None, true
	end
	DEFAULTS[class] = d
end

local raw: { [any]: any } = setmetatable({}, { __mode = "k" }) :: any
local new: (string, any?) -> any
local methods: { [string]: any } = {}
local meta = {}

local function safeSize()
	return V2.new(device.width - device.side * 2, device.height - device.bottom - device.top)
end
-- close enough for scripts that measure: exact layout happens in render.py
local function absolute(o: any): any
	local r = raw[o]
	if r.class == "ScreenGui" then
		local insets = o.ScreenInsets
		if o.IgnoreGuiInset or insets == Enum.ScreenInsets.None then
			return V2.new(device.width, device.height)
		elseif insets == Enum.ScreenInsets.TopbarSafeInsets then
			return V2.new(device.width - device.side * 2 - 164, device.top)
		elseif insets == Enum.ScreenInsets.DeviceSafeInsets then
			return V2.new(device.width - device.side * 2, device.height - device.bottom)
		end
		return safeSize()
	end
	if not r.parent or not r.props.Size and not DEFAULTS[r.class] then
		return V2.new(0, 0)
	end
	local outer = absolute(r.parent)
	local s = o.Size
	return V2.new(outer.X * s.X.Scale + s.X.Offset, outer.Y * s.Y.Scale + s.Y.Offset)
end

function meta.__index(self, key)
	local r = raw[self]
	if methods[key] then
		return methods[key]
	elseif key == "ClassName" then
		return r.class
	elseif key == "Parent" then
		return r.parent
	elseif r.props[key] ~= nil then
		return r.props[key]
	elseif EVENTS[key] then
		r.signals[key] = r.signals[key] or signal()
		return r.signals[key]
	elseif key == "AbsoluteSize" or key == "AbsoluteCanvasSize" then
		return absolute(self)
	elseif key == "AbsolutePosition" then
		return V2.new(0, 0)
	elseif key == "TextFits" then
		return true
	elseif DEFAULTS[r.class] and DEFAULTS[r.class][key] ~= nil then
		return DEFAULTS[r.class][key]
	end
	for _, child in r.children do
		if raw[child].props.Name == key then
			return child
		end
	end
	if r.fallback then
		return r.fallback(self, key)
	end
	return nil
end
function meta.__newindex(self, key, value)
	local r = raw[self]
	if key == "Parent" then
		if r.parent then
			local list = raw[r.parent].children
			local i = table.find(list, self)
			if i then
				table.remove(list, i)
			end
		end
		r.parent = value
		if value then
			table.insert(raw[value].children, self)
			value.ChildAdded:Fire(self)
		end
		return
	end
	local known = DEFAULTS[r.class]
	if known and known[key] == nil and key ~= "Name" and not scenes.extra[key] then
		error(`{key} is not a property of {r.class} known to the stage`, 2)
	end
	local before = self[key]
	if known and known[key] ~= nil and typeof(known[key]) ~= typeof(value) then
		error(`{r.class}.{key} wants {typeof(known[key])}, got {typeof(value)}`, 2)
	end
	r.props[key] = value
	if before ~= value and r.changed[key] then
		r.changed[key]:Fire()
	end
end
meta.__tostring = function(self)
	return raw[self].props.Name or raw[self].class
end

function new(class, props)
	local self = {}
	raw[self] = {
		class = class,
		props = { Name = class },
		children = {},
		signals = {},
		changed = {},
		attributes = {},
		attributeChanged = {},
	}
	setmetatable(self, meta)
	for k, v in props or {} do
		self[k] = v
	end
	return self
end

function methods:IsA(class)
	local own = raw[self].class
	if own == class or class == "Instance" then
		return true
	elseif class == "GuiObject" then
		return DEFAULTS[own] ~= nil and DEFAULTS[own].AnchorPoint ~= nil
	elseif class == "GuiButton" then
		return own == "TextButton" or own == "ImageButton"
	elseif class == "BasePart" then
		return own == "Part" or own == "MeshPart"
	end
	return false
end
function methods:GetChildren()
	return table.clone(raw[self].children)
end
function methods:GetDescendants()
	local list = {}
	local function walk(o)
		for _, c in raw[o].children do
			table.insert(list, c)
			walk(c)
		end
	end
	walk(self)
	return list
end
function methods:FindFirstChild(name, deep)
	for _, c in if deep then self:GetDescendants() else raw[self].children do
		if raw[c].props.Name == name then
			return c
		end
	end
	return nil
end
function methods:GetPivot()
	return self:FindFirstChild("HumanoidRootPart").CFrame
end
function methods:FindFirstChildOfClass(class)
	for _, c in raw[self].children do
		if raw[c].class == class then
			return c
		end
	end
	return nil
end
methods.FindFirstChildWhichIsA = methods.FindFirstChildOfClass
function methods:WaitForChild(name, patience)
	local found = self:FindFirstChild(name)
	if found then
		return found
	elseif raw[self].remotes then
		return new("RemoteEvent", { Name = name, Parent = self })
	end
	-- a scene may bring it a little later
	if patience then
		local till = os.clock() + patience
		while os.clock() < till do
			task.wait(0.05)
			found = self:FindFirstChild(name)
			if found then
				return found
			end
		end
		return nil
	end
	-- like the engine: nothing comes, so the script stops here
	coroutine.yield()
end
function methods:Destroy()
	raw[self].destroyed = true
	self.Parent = nil
end
function methods:ClearAllChildren()
	for _, c in self:GetChildren() do
		c:Destroy()
	end
end
function methods:Clone()
	local copy = new(raw[self].class, raw[self].props)
	for _, c in raw[self].children do
		c:Clone().Parent = copy
	end
	return copy
end
function methods:SetAttribute(name, value)
	local r = raw[self]
	local before = r.attributes[name]
	r.attributes[name] = value
	if before ~= value and r.attributeChanged[name] then
		r.attributeChanged[name]:Fire()
	end
end
function methods:GetAttribute(name)
	return raw[self].attributes[name]
end
function methods:GetAttributeChangedSignal(name)
	local r = raw[self]
	r.attributeChanged[name] = r.attributeChanged[name] or signal()
	return r.attributeChanged[name]
end
function methods:GetPropertyChangedSignal(name)
	local r = raw[self]
	r.changed[name] = r.changed[name] or signal()
	return r.changed[name]
end
function methods:FireServer(...)
	table.insert(scenes.sent, { raw[self].props.Name, ... })
end
function methods:Fire(...)
	self.Event:Fire(...)
end
function methods:GetState()
	return if raw[self].class == "Humanoid" then Enum.HumanoidStateType.Running else false
end
function methods:IsDescendantOf(other)
	local at = self
	while at do
		if at == other then
			return true
		end
		at = raw[at].parent
	end
	return false
end

-- services ----------------------------------------------------------------------------------------------------------
local game = new("DataModel", { Name = "Game" })
local services: { [string]: any } = {}
local function service(name: string)
	if not services[name] then
		services[name] = new(name, { Name = name, Parent = game })
	end
	return services[name]
end
methods.GetService = function(_, name)
	return service(name)
end
methods.IsLoaded = function()
	return true
end
local RunService, Uis, Tween = service("RunService"), service("UserInputService"), service("TweenService")
methods.IsGamepadButtonDown = function()
	return false
end
methods.IsStudio = function()
	return scene.studio == true
end
methods.IsClient = function()
	return true
end
methods.IsServer = function()
	return false
end
raw[Uis].props.PreferredInput = Enum.PreferredInput[device.input]
raw[Uis].props.MouseBehavior = Enum.MouseBehavior.Default
raw[Uis].props.MouseIconEnabled = true
raw[Uis].props.TouchEnabled = device.input == "Touch"
methods.GetMouseLocation = function()
	return V2.new(-100, -100)
end
methods.GetStringForKeyCode = function(_, key)
	return if #key.Name == 1 then key.Name else ""
end
methods.IsTenFootInterface = function()
	return device.tv == true
end
methods.GetImageForKeyCode = function(_, key)
	return "gamepad:" .. key.Name
end
methods.Create = function(_, o, info, goal)
	local tween = { Completed = signal() }
	function tween.Play()
		-- loops stay on their first frame, everything else is shown finished
		if info.RepeatCount and info.RepeatCount < 0 then
			return
		end
		task.delay(if scene.freeze then 100 else 0, function()
			for k, v in goal do
				o[k] = v
			end
			tween.Completed:Fire()
		end)
	end
	function tween.Cancel() end
	function tween.Pause() end
	return tween
end
local gs = service("GuiService")
raw[gs].props.TopbarInset = roblox.Rect.new(164, 0, device.width - device.side * 2, device.top)
raw[gs].props.ReducedMotionEnabled = false
raw[gs].props.SelectedObject = nil
raw[gs].props.TouchControlsEnabled = true
methods.Select = function() end
methods.GetGuiInset = function()
	return V2.new(0, device.top), V2.new(0, 0)
end
methods.SetCoreGuiEnabled = function() end
methods.BindToRenderStep = function(_, name, _, step)
	scenes.steps[name] = step
end
methods.UnbindFromRenderStep = function(_, name)
	scenes.steps[name] = nil
end
methods.GetCoreGuiEnabled = function()
	return true
end
methods.GetTagged = function()
	return {}
end
methods.GetInstanceAddedSignal = function()
	return signal()
end
methods.GetInstanceRemovedSignal = methods.GetInstanceAddedSignal
methods.FindFirstAncestorOfClass = function(self, class)
	local up = self.Parent
	while up and up.ClassName ~= class do
		up = up.Parent
	end
	return up
end
methods.GetServerTimeNow = function()
	return 1000
end
methods.Raycast = function()
	return nil
end
methods.Spherecast = methods.Raycast
methods.GetPlayers = function()
	return { services.Players.LocalPlayer }
end
methods.CreateEditableImage = function(_, options)
	-- the published place does not allow them, so a scene can go without
	assert(not scene.plain, "EditableImage is not accessible")
	local size = options.Size
	local pixels = buffer.create(size.X * size.Y * 4)
	return {
		WritePixelsBuffer = function(_, at, part, data)
			for y = 0, part.Y - 1 do
				buffer.copy(pixels, ((at.Y + y) * size.X + at.X) * 4, data, y * part.X * 4, part.X * 4)
			end
		end,
		ReadPixelsBuffer = function()
			return pixels
		end,
		Destroy = function() end,
		pixels = pixels,
		size = size,
	}
end

-- files -------------------------------------------------------------------------------------------------------------
local paths: { [any]: string } = {}
local function folder(path: string, parent: any)
	for _, name in fs.readDir(path) do
		local whole = `{path}/{name}`
		if fs.isDir(whole) then
			folder(whole, new("Folder", { Name = name, Parent = parent }))
		else
			local short = string.match(name, "^(.-)%.luau$") or name
			local client = string.match(short, "^(.*)%.client$")
			local module =
				new(if client then "LocalScript" else "ModuleScript", { Name = client or short, Parent = parent })
			paths[module] = whole
		end
	end
end
local storage = service("ReplicatedStorage")
folder("src/shared", new("Folder", { Name = "Shared", Parent = storage }))
raw[new("Folder", { Name = "Remotes", Parent = storage })].remotes = true
new("RemoteEvent", { Name = "ChangeLook", Parent = storage })
for _, flag in { "LabMode", "QuestsMode" } do
	new("BoolValue", { Name = flag, Value = scene[flag] ~= false, Parent = storage })
end
local starter = new("Folder", { Name = "Client" })
folder("src/client", starter)

local players = service("Players")
local player = new("Player", { Name = "Jiro", DisplayName = "Jiro", UserId = 1, Parent = players })
raw[players].props.LocalPlayer = player
local playerGui = new("PlayerGui", { Name = "PlayerGui", Parent = player })
local workspace = new("Workspace", { Name = "Workspace", Parent = game })
raw[workspace].props.CurrentCamera = new("Camera", { Parent = workspace })
new("Terrain", { Name = "Terrain", Parent = workspace })
local char = new("Model", { Name = "Jiro", Parent = workspace })
raw[player].props.Character = char
local at = scene.at or { 300, 60 }
new("Part", {
	Name = "HumanoidRootPart",
	Position = roblox.Vector3.new(at[1], 10, at[2]),
	CFrame = roblox.CFrame.new(at[1], 10, at[2]),
	Parent = char,
})
new("Humanoid", { Name = "Humanoid", Health = scene.health or 188, MaxHealth = 240, Parent = char })
for k, v in scene.attributes or {} do
	player:SetAttribute(k, v)
end
if device.input == "Touch" then
	local touch = new("ScreenGui", { Name = "TouchGui", Parent = playerGui })
	local small = math.min(safeSize().X, safeSize().Y) <= 500
	local s, right, bottom = if small then 70 else 120, if small then 25 else 50, if small then 20 else 90
	local jump = new("ImageButton", {
		Name = "JumpButton",
		Size = UD2.fromOffset(s, s),
		Position = UD2.new(1, -right - s, 1, -bottom - s),
		Parent = touch,
	})
	jump.BorderSizePixel, jump.BackgroundTransparency = 0, 0.6
	new("UICorner", { CornerRadius = roblox.UDim.new(1, 0), Parent = jump })
	local size = safeSize()
	raw[jump].props.AbsolutePosition = V2.new(size.X - right - s, size.Y - bottom - s)
	raw[jump].props.AbsoluteSize = V2.new(s, s)
	local dash = new("ScreenGui", { Name = "TouchDash", Parent = playerGui })
	for i, name in { "DASH", "ROLL" } do
		new("TextButton", {
			Name = name,
			Text = name,
			Size = UD2.fromOffset(64, 64),
			AnchorPoint = V2.new(1, 1),
			Position = UD2.new(1, -110 - (i - 1) * 76, 1, -110),
			Parent = dash,
		})
	end
end

local cache: { [string]: any } = {}
local BUSY = {}
local run: (string, any) -> any
local function find(from: string, asked: string): string
	local parts = string.split(from, "/")
	table.remove(parts)
	for _, piece in string.split(asked, "/") do
		if piece == ".." then
			table.remove(parts)
		elseif piece ~= "." then
			table.insert(parts, piece)
		end
	end
	return table.concat(parts, "/") .. ".luau"
end
function run(path: string, script: any)
	local env = {
		game = game,
		workspace = workspace,
		script = script,
		Enum = Enum,
		task = task,
		Instance = {
			new = function(class, parent)
				local o = new(class)
				if parent then
					o.Parent = parent
				end
				return o
			end,
		},
		Content = {
			fromObject = function(o)
				return o
			end,
		},
		typeof = function(v)
			return if raw[v] then "Instance" else typeof(v)
		end,
		warn = function(...)
			print("warn", ...)
		end,
		require = function(what)
			local target = if type(what) == "string" then find(path, what) else paths[what]
			-- a module that still waits for something is not started a second time
			while cache[target] == BUSY do
				task.wait()
			end
			if cache[target] == nil then
				cache[target] = BUSY
				cache[target] = run(target, if type(what) == "string" then nil else what)
			end
			return cache[target]
		end,
	}
	for _, name in
		{
			"UDim2",
			"UDim",
			"Vector2",
			"Vector3",
			"Color3",
			"ColorSequence",
			"ColorSequenceKeypoint",
			"NumberSequence",
			"NumberSequenceKeypoint",
			"Font",
			"CFrame",
			"Rect",
			"BrickColor",
			"NumberRange",
		}
	do
		env[name] = (roblox :: any)[name]
	end
	env.Random = {
		new = function(seed)
			local state = seed or 1
			local function step()
				state = (state * 16807) % 2147483647
				return state / 2147483647
			end
			return {
				NextNumber = function(_, low, high)
					return (low or 0) + step() * ((high or 1) - (low or 0))
				end,
				NextInteger = function(_, low, high)
					return low + math.floor(step() * (high - low + 1))
				end,
			}
		end,
	}
	env.RaycastParams = {
		new = function()
			return {}
		end,
	}
	env.TweenInfo = {
		new = function(time, style, direction, count)
			return { Time = time, RepeatCount = count }
		end,
	}
	local source = fs.readFile(path)
	if string.find(path, "MapSheets", 1, true) and not scene.plain then
		-- the painted maps as if they were uploaded
		for _, id in { "aster", "elderwood", "forge", "moonmere" } do
			source = string.gsub(
				source,
				id .. " = { sheet = %d+, ground = %d+ }",
				`{id} = \{ sheet = "{id}", ground = "{id}_ground" \}`
			)
		end
	end
	return luau.load(source, { debugName = path, environment = env, injectGlobals = true })()
end

local loading = #scene.scripts
for _, name in scene.scripts do
	local module = starter:FindFirstChild(name)
	assert(module, `no client script {name}`)
	task.spawn(function()
		local ok, problem = pcall(run, paths[module], module)
		if not ok then
			table.insert(problems, `{name}: {problem}`)
		end
		loading -= 1
	end)
end

local stage = {
	hurt = function(amount)
		local hum = workspace.Jiro.Humanoid
		hum.Health -= amount
	end,
	player = player,
	enum = Enum,
	device = device,
	service = service,
	key = function(name)
		return roblox.Enum.KeyCode[name]
	end,
	gui = playerGui,
	storage = storage,
	client = starter,
	workspace = workspace,
	problems = problems,
	remote = function(name)
		return storage.Remotes:WaitForChild(name)
	end,
	require = function(name)
		local module = starter:FindFirstChild(name)
		if cache[paths[module]] == nil then
			cache[paths[module]] = run(paths[module], module)
		end
		return cache[paths[module]]
	end,
	shared = function(path)
		return run(`src/shared/{path}.luau`, nil)
	end,
	press = function(action)
		for _, script in starter:GetChildren() do
			for _, o in script:GetDescendants() do
				if o.ClassName == "InputAction" and o.Name == action then
					o.Pressed:Fire()
				end
			end
		end
	end,
	-- every button with this text or name that can be seen
	tap = function(text)
		for _, o in playerGui:GetDescendants() do
			if o:IsA("GuiButton") and (o.Text == text or o.Name == text) then
				o.Activated:Fire()
				return true
			end
		end
		error(`nothing called {text} to tap`)
	end,
	frames = function(n)
		for _ = 1, n do
			RunService.PreRender:Fire(1 / 30)
			task.wait()
		end
	end,
	wait = task.wait,
	color = roblox.Color3.fromRGB,
	vector = roblox.Vector3.new,
	size = V2.new,
	new = new,
	steps = function()
		return scenes.steps
	end,
}
task.wait(0.05)
local steps = 0
while steps < 400 or (loading > 0 and steps < 6000) do
	steps += 1
	task.wait()
end
local ok, problem = pcall(scene.act, stage)
if not ok then
	table.insert(problems, `scene: {problem}`)
end
stage.frames(scene.frames or 40)
task.wait(scene.settle or 0.3)

-- the tree -----------------------------------------------------------------------------------------------------------
local function plain(value: any): any
	local t = typeof(value)
	if t == "UDim2" then
		return { value.X.Scale, value.X.Offset, value.Y.Scale, value.Y.Offset }
	elseif t == "UDim" then
		return { value.Scale, value.Offset }
	elseif t == "Vector2" then
		return { math.min(value.X, 1e6), math.min(value.Y, 1e6) }
	elseif t == "Color3" then
		return { math.round(value.R * 255), math.round(value.G * 255), math.round(value.B * 255) }
	elseif t == "EnumItem" then
		return value.Name
	elseif t == "Font" then
		return { family = value.Family, weight = value.Weight.Name, style = value.Style.Name }
	elseif t == "ColorSequence" then
		local list = {}
		for _, k in value.Keypoints do
			table.insert(list, { k.Time, plain(k.Value) })
		end
		return list
	elseif t == "NumberSequence" then
		local list = {}
		for _, k in value.Keypoints do
			table.insert(list, { k.Time, k.Value })
		end
		return list
	elseif t == "table" and value.pixels then
		return { image = serde.encode("json", { 1 }) and value.size.X, data = (serde :: any).hash and nil }
	elseif t == "number" and (value ~= value or math.abs(value) == math.huge) then
		return 1e6
	elseif t == "string" or t == "number" or t == "boolean" then
		return value
	end
	return nil
end
local images = 0
local function dump(o: any): any
	local r = raw[o]
	local props = {}
	for k, v in DEFAULTS[r.class] or {} do
		props[k] = plain(v)
	end
	for k, v in r.props do
		if k == "ImageContent" and type(v) == "table" then
			images += 1
			local file = `{out}.{images}.rgba`
			fs.writeFile(file, buffer.tostring(v.pixels))
			props.ImageContent = { file = file, width = v.size.X, height = v.size.Y }
		else
			props[k] = plain(v)
		end
	end
	local children = {}
	for _, c in r.children do
		table.insert(children, dump(c))
	end
	return { class = r.class, props = props, attributes = {}, children = children }
end
local guis = {}
for _, g in playerGui:GetChildren() do
	if g.ClassName == "ScreenGui" and g.Enabled then
		table.insert(guis, dump(g))
	end
end
fs.writeFile(
	out,
	serde.encode("json", {
		window = player:GetAttribute("UIOpen") == true,
		device = device,
		scene = sceneName,
		night = scene.night,
		apart = scene.apart,
		guis = guis,
	})
)
for _, problem in problems do
	print(`PROBLEM {problem}`)
end
process.exit(if #problems > 0 then 1 else 0)
