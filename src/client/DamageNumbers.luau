--!strict
-- every hit throws out its own number, and hits that follow each other pile up into one big total
-- one flat colour for each kind of magic with a darker rim of the same colour, so they stay readable on top of each other
-- Your own blow shows its number in the frame it touches (expect), worked out here; the server's answer then puts the
-- right one in its place (show). They are drawn on the screen and not in the world, so nothing can stand before them.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

type Look = { fill: Color3, rim: Color3 }
type Figure = {
	holder: Frame,
	fill: TextLabel,
	body: UIStroke,
	back: TextLabel,
	rim: UIStroke,
	pop: UIScale,
	-- how much too big it is, runs back to 0
	over: number,
	fast: number,
}
type Single = {
	figure: Figure,
	at: Vector3,
	drift: Vector3,
	age: number,
	stay: number,
	size: number,
	-- an own blow the server has not answered yet
	model: Instance?,
	waits: boolean,
	colours: Look,
}
type Total = { figure: Figure, at: Vector3, high: number, shown: number, damage: number, hits: number, last: number }

local FACE = Font.new("rbxasset://fonts/families/Guru.json")
-- how long a total waits for the next hit, then how long it takes to fade
local HOLD, FADE = 0.9, 0.7
-- the engine draws no text bigger than 100
local MAX_SIZE = 100
-- a blow the server says nothing about did not count, its number goes after this
local UNANSWERED = 0.6
-- the smallest number of each strength, in pixels
local LEAST: { [string]: number } = { light = 30, heavy = 42, finisher = 54 }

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

local singles: { Single } = {}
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

local screen: ScreenGui? = nil
local function home(): ScreenGui
	local found = screen
	if found then
		return found
	end
	local new = make("ScreenGui", {
		Name = "DamageNumbers",
		ResetOnSpawn = false,
		DisplayOrder = -1,
		ScreenInsets = Enum.ScreenInsets.None,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	}, Players.LocalPlayer:WaitForChild("PlayerGui")) :: ScreenGui
	screen = new
	return new
end

local function sizeFor(damage: number): number
	return math.min(14 + 4.6 * math.max(damage, 0) ^ 0.33, MAX_SIZE)
end

-- the font only comes thin, so the letters are drawn fatter with a line of their own colour
local function setSize(figure: Figure, size: number)
	local fat = size * 0.024
	figure.fill.TextSize, figure.back.TextSize = size, size
	figure.body.Thickness = fat
	figure.rim.Thickness = fat + math.clamp(size * 0.06, 1.6, 3.6)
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

local function figureOf(size: number, colours: Look, order: number): Figure
	local holder = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(400, 140),
		Visible = false,
		ZIndex = order,
	}, home())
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
	local figure: Figure = {
		holder = holder,
		fill = fill,
		body = body,
		back = back,
		rim = rim,
		pop = make("UIScale", {}, holder),
		over = 0,
		fast = 0.13,
	}
	setSize(figure, size)
	paint(figure, colours)
	return figure
end

local function place(figure: Figure, at: Vector3)
	local point = workspace.CurrentCamera:WorldToViewportPoint(at)
	figure.holder.Visible = point.Z > 0
	figure.holder.Position = UDim2.fromOffset(point.X, point.Y)
end

-- drift is how far it travels, in studs
local function single(at: Vector3, text: string, size: number, colours: Look, loud: boolean, drift: Vector3): Single
	local figure = figureOf(size, colours, 1)
	write(figure, text)
	figure.over, figure.fast = if loud then 1.1 else 0.7, if loud then 0.2 else 0.13
	figure.pop.Scale = 1 + figure.over
	local new: Single = {
		figure = figure,
		at = at,
		drift = drift,
		age = 0,
		stay = if loud then 0.75 else 0.5,
		size = size,
		model = nil,
		waits = false,
		colours = colours,
	}
	table.insert(singles, new)
	-- in this very picture, not in the next one
	place(figure, at)
	return new
end

local function pile(key: Instance, position: Vector3, damage: number, colours: Look, crit: boolean)
	local total = totals[key]
	if not total then
		local high = 4.6
		if key:IsA("Model") then
			high = math.clamp(key:GetExtentsSize().Y / 2 + 1.8, 3.2, 12)
		end
		total = {
			-- a running total always reads on top of the small numbers
			figure = figureOf(sizeFor(0), colours, 5),
			at = position + Vector3.new(0, high, 0),
			high = high,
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
	paint(total.figure, colours)
	total.figure.over, total.figure.fast = if crit then 0.4 else 0.22, 0.18
end

local side = 1
local function scatter(position: Vector3): Vector3
	side = -side
	-- beside the target, never neatly above it
	local right = workspace.CurrentCamera.CFrame.RightVector
	return position + right * side * (0.8 + math.random() * 1.4) + Vector3.new(0, 0.4 + math.random() * 1.6, 0)
end
local UP = Vector3.new(0, 1.5, 0)

local function coloursOf(kind: string?, crit: boolean?): Look
	local colours = LOOKS[kind or "plain"] or LOOKS.plain
	return if crit and colours == LOOKS.plain then CRIT else colours
end

-- your own blow, the moment it touches at a place: strength is Rules/Impact's, way is where the cut went
function DamageNumbers.expect(
	model: Instance,
	at: Vector3,
	damage: number,
	kind: string?,
	strength: string,
	way: Vector3
)
	local colours = coloursOf(kind)
	local size = math.clamp(math.max(sizeFor(damage), LEAST[strength] or 0), 14, MAX_SIZE)
	-- it flies on where the blade went, a little above the cut so the sparks do not cover it
	local start = at + Vector3.new(0, 1.3, 0) + way * 0.8
	local new = single(start, tostring(damage), size, colours, strength ~= "light", way * 2.2 + UP)
	new.model, new.waits = model, true
end

-- kind is an element or "burn"; only your own hits pile up
function DamageNumbers.show(
	position: Vector3,
	damage: number,
	kind: string?,
	model: Instance?,
	mine: boolean,
	crit: boolean?
)
	local colours = coloursOf(kind, crit)
	local known = false
	if mine and model then
		for _, one in singles do
			if one.waits and one.model == model then
				known, one.waits = true, false
				write(one.figure, tostring(damage))
				if crit then
					paint(one.figure, colours)
					one.size = math.min(one.size * 1.25, MAX_SIZE)
					setSize(one.figure, one.size)
					one.figure.over, one.figure.fast = 0.8, 0.2
					one.stay = math.max(one.stay, one.age + 0.5)
				end
				break
			end
		end
	end
	if not known then
		local size = sizeFor(damage) * (if crit then 1.25 elseif mine then 1 else 0.6)
		single(scatter(position), tostring(damage), math.clamp(size, 16, MAX_SIZE), colours, crit == true, UP)
	end
	if mine and model then
		pile(model, position, damage, colours, crit == true)
	end
end

function DamageNumbers.word(position: Vector3, text: string, kind: string, loud: boolean)
	single(scatter(position), text, if loud then 44 else 26, LOOKS[kind] or LOOKS.plain, loud, UP)
end

local function settle(figure: Figure, dt: number)
	figure.over = math.max(0, figure.over - figure.over * math.min(1, dt / figure.fast * 3) - dt * 0.2)
	figure.pop.Scale = 1 + figure.over
end

RunService.PreRender:Connect(function(dt: number)
	local now = os.clock()
	for i = #singles, 1, -1 do
		local one = singles[i]
		one.age += dt
		if one.waits and one.age > UNANSWERED then
			one.waits, one.stay = false, math.min(one.stay, one.age - 0.2)
		end
		local gone = math.clamp((one.age - one.stay) / 0.35, 0, 1)
		-- away quickly at first, like something that was knocked loose
		local x = math.clamp(one.age / 0.85, 0, 1)
		place(one.figure, one.at + one.drift * (1 - (1 - x) ^ 3))
		settle(one.figure, dt)
		setGone(one.figure, gone)
		if gone >= 1 then
			one.figure.holder:Destroy()
			table.remove(singles, i)
		end
	end
	for key, total in totals do
		-- the number races up to the new total instead of jumping
		total.shown += (total.damage - total.shown) * math.min(1, dt * 14)
		write(total.figure, tostring(math.round(total.shown)))
		local root = key:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") then
			total.at = total.at:Lerp(root.Position + Vector3.new(0, total.high, 0), math.min(1, dt * 8))
		end
		if total.hits >= 2 then
			place(total.figure, total.at)
		end
		-- the size follows the number on screen, so a total swells as it counts up
		setSize(total.figure, sizeFor(total.shown))
		settle(total.figure, dt)
		-- a hit during the fade brings the total back
		local gone = math.clamp((now - total.last - HOLD) / FADE, 0, 1)
		setGone(total.figure, gone)
		if gone >= 1 then
			totals[key] = nil
			total.figure.holder:Destroy()
		end
	end
end)

return DamageNumbers
