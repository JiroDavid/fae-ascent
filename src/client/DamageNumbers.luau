--!strict
-- every hit throws out its own number, and hits that follow each other pile up into one big total
-- one flat colour for each kind of magic with a darker rim of the same colour, so they stay readable on top of each other
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

type Look = { fill: Color3, rim: Color3 }
type Figure = {
	gui: BillboardGui,
	fill: TextLabel,
	body: UIStroke,
	back: TextLabel,
	rim: UIStroke,
	pop: UIScale,
}
type Total = {
	anchor: BasePart,
	figure: Figure,
	count: Figure,
	flash: ImageLabel,
	shown: number,
	damage: number,
	hits: number,
	last: number,
}

local FACE = Font.new("rbxasset://fonts/families/Guru.json")
local FLASH = "rbxasset://textures/particles/sparkles_main.dds"
-- how long a total waits for the next hit, then how long it takes to fade
local HOLD, FADE = 0.9, 0.7
-- the engine draws no text bigger than 100
local MAX_SIZE = 100

local function look(r: number, g: number, b: number): Look
	local fill = Color3.fromRGB(r, g, b)
	local h, s, v = fill:ToHSV()
	return { fill = fill, rim = Color3.fromHSV(h, math.clamp(s * 1.5, 0.25, 0.95), v * 0.34) }
end
local LOOKS: { [string]: Look } = {
	plain = look(255, 255, 255),
	fire = look(255, 152, 56),
	burn = look(255, 124, 48),
	water = look(64, 196, 255),
	wind = look(118, 255, 206),
	earth = look(255, 206, 104),
	thunder = look(226, 158, 255),
	shadow = look(176, 168, 255),
	wild = look(255, 178, 92),
	sound = look(255, 138, 206),
	spark = look(255, 236, 96),
	dark = look(214, 132, 255),
	block = look(150, 220, 255),
}
local CRIT = look(255, 200, 72)

local totals: { [Instance]: Total } = {}

local DamageNumbers = {}

local function make(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class :: any) :: any
	for key, value in props do
		o[key] = value
	end
	o.Parent = parent
	return o
end

local function anchorAt(position: Vector3): BasePart
	return make("Part", {
		Anchored = true,
		CanCollide = false,
		CanQuery = false,
		CanTouch = false,
		Transparency = 1,
		Size = Vector3.one * 0.2,
		Position = position,
	}, workspace)
end

local function sizeFor(damage: number): number
	return math.min(14 + 4.6 * math.max(damage, 0) ^ 0.33, MAX_SIZE)
end

-- the font only comes thin, so the letters are drawn fatter with a line of their own colour
local function setSize(figure: Figure, size: number)
	local fat = size * 0.024
	figure.fill.TextSize, figure.back.TextSize = size, size
	figure.body.Thickness = fat
	figure.rim.Thickness = fat + math.clamp(size * 0.036, 1.2, 2.6)
end

local function paint(figure: Figure, colours: Look)
	figure.fill.TextColor3, figure.body.Color = colours.fill, colours.fill
	figure.back.TextColor3, figure.rim.Color = colours.rim, colours.rim
end

local function write(figure: Figure, text: string)
	figure.fill.Text, figure.back.Text = text, text
end

local function setGone(figure: Figure, gone: number)
	figure.fill.TextTransparency, figure.body.Transparency = gone, gone
	-- the rim leaves first, or the number turns dark while it fades
	local rim = math.min(1, gone * 1.8)
	figure.back.TextTransparency, figure.rim.Transparency = rim, rim
end

local function figureOn(anchor: BasePart, size: number, colours: Look): Figure
	local gui = make("BillboardGui", {
		Size = UDim2.fromOffset(700, 240),
		AlwaysOnTop = true,
		LightInfluence = 0,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	}, anchor)
	local holder = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
	}, gui)
	local function layer(index: number): (TextLabel, UIStroke)
		local label = make("TextLabel", {
			BackgroundTransparency = 1,
			FontFace = FACE,
			Size = UDim2.fromScale(1, 1),
			ZIndex = index,
		}, holder)
		return label, make("UIStroke", {}, label)
	end
	local back, rim = layer(2)
	local fill, body = layer(3)
	local figure = { gui = gui, fill = fill, body = body, back = back, rim = rim, pop = make("UIScale", {}, holder) }
	setSize(figure, size)
	paint(figure, colours)
	return figure
end

local function flashOn(gui: BillboardGui): ImageLabel
	return make("ImageLabel", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Image = FLASH,
		ImageTransparency = 1,
		Position = UDim2.fromScale(0.5, 0.5),
		ZIndex = 0,
	}, gui)
end

local function burst(flash: ImageLabel, colour: Color3, size: number)
	flash.ImageColor3, flash.ImageTransparency = colour, 0.25
	flash.Size = UDim2.fromOffset(size * 1.4, size * 1.4)
	TweenService:Create(flash, TweenInfo.new(0.35, Enum.EasingStyle.Quad), {
		ImageTransparency = 1,
		Size = UDim2.fromOffset(size * 4, size * 4),
	}):Play()
end

local function leave(anchor: BasePart, figure: Figure, stay: number)
	local began = os.clock()
	local connection: RBXScriptConnection
	connection = RunService.PreRender:Connect(function()
		local gone = math.clamp((os.clock() - began - stay) / 0.35, 0, 1)
		setGone(figure, gone)
		if gone >= 1 or not anchor.Parent then
			connection:Disconnect()
			anchor:Destroy()
		end
	end)
end

local function single(position: Vector3, text: string, size: number, colours: Look, crit: boolean, side: number)
	local camera = workspace.CurrentCamera
	local right = camera.CFrame.RightVector
	-- scattered all over the target, never neatly above it
	local at = position + right * side * (0.8 + math.random() * 2.2) + Vector3.new(0, math.random() * 3 - 0.4, 0)
	local anchor = anchorAt(at)
	local figure = figureOn(anchor, size, colours)
	write(figure, text)
	figure.pop.Scale = if crit then 2.1 else 1.6
	TweenService:Create(
		figure.pop,
		TweenInfo.new(if crit then 0.2 else 0.13, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Scale = 1 }
	):Play()
	if crit then
		burst(flashOn(figure.gui), colours.fill, size)
	end
	TweenService:Create(anchor, TweenInfo.new(1, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		Position = at + Vector3.new(0, 1.5, 0),
	}):Play()
	leave(anchor, figure, if crit then 0.75 else 0.5)
end

local function pile(key: Instance, position: Vector3, damage: number, colours: Look, crit: boolean)
	local total = totals[key]
	if not total then
		local anchor = anchorAt(position + Vector3.new(0, 4.6, 0))
		local figure = figureOn(anchor, sizeFor(0), colours)
		local count = figureOn(anchor, 16, colours)
		-- a running total always reads on top of the small numbers
		figure.gui.StudsOffset, count.gui.StudsOffset = Vector3.new(0, 0, 1), Vector3.new(0, 0, 1)
		figure.gui.Enabled, count.gui.Enabled = false, false
		total = {
			anchor = anchor,
			figure = figure,
			count = count,
			flash = flashOn(figure.gui),
			shown = 0,
			damage = 0,
			hits = 0,
			last = 0,
		}
		totals[key] = total
	end
	total.damage += damage
	total.hits += 1
	total.last = os.clock()
	if total.hits < 2 then
		return
	end
	local size = sizeFor(total.damage)
	paint(total.figure, colours)
	total.figure.gui.Enabled, total.count.gui.Enabled = true, true
	write(total.count, `{total.hits} hits`)
	total.figure.pop.Scale = if crit then 1.4 else 1.22
	TweenService
		:Create(total.figure.pop, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 })
		:Play()
	if crit or total.hits % 5 == 0 then
		burst(total.flash, colours.fill, size)
	end
end

local side = 1
-- kind is an element or "burn"; only your own hits pile up
function DamageNumbers.show(
	position: Vector3,
	damage: number,
	kind: string?,
	model: Instance?,
	mine: boolean,
	crit: boolean?
)
	local colours = LOOKS[kind or "plain"] or LOOKS.plain
	if crit and colours == LOOKS.plain then
		colours = CRIT
	end
	side = -side
	local size = sizeFor(damage) * (if crit then 1.25 elseif mine then 0.85 else 0.55)
	single(position, tostring(damage), math.clamp(size, 14, MAX_SIZE), colours, crit == true, side)
	if mine and model then
		pile(model, position, damage, colours, crit == true)
	end
end

function DamageNumbers.word(position: Vector3, text: string, kind: string, loud: boolean)
	side = -side
	single(position, text, if loud then 44 else 26, LOOKS[kind] or LOOKS.plain, loud, side)
end

RunService.PreRender:Connect(function(dt: number)
	local now = os.clock()
	for key, total in totals do
		-- the number races up to the new total instead of jumping
		total.shown += (total.damage - total.shown) * math.min(1, dt * 14)
		write(total.figure, tostring(math.round(total.shown)))
		local root = key:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") then
			total.anchor.Position =
				total.anchor.Position:Lerp(root.Position + Vector3.new(0, 4.6, 0), math.min(1, dt * 8))
		end
		-- the size follows the number on screen, so a total swells as it counts up
		local size = sizeFor(total.shown)
		setSize(total.figure, size)
		total.count.gui.SizeOffset = Vector2.new(0, -(size * 0.5 + 10) / 240)
		-- a hit during the fade brings the total back
		local gone = math.clamp((now - total.last - HOLD) / FADE, 0, 1)
		setGone(total.figure, gone)
		setGone(total.count, gone)
		if gone >= 1 then
			totals[key] = nil
			Debris:AddItem(total.anchor, 0)
		end
	end
end)

return DamageNumbers
