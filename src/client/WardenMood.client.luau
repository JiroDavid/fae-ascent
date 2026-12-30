--!strict
-- the air of the Warden's post and the infected forest, all this client's own: flames, embers and their light on the
-- parts tagged "WardenFlame" (attribute Size), low mist in the "WardenMist" boxes (attribute Color) and a few leaves
-- falling in the "WardenLeaves" boxes. Mist and leaves are off at Graphics Low; flames stay, they are the practical lights' source
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local DayCycle = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Rules.DayCycle)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))
local LookZones = require(script.Parent:WaitForChild("LookZones"))

local FIRE = "rbxasset://textures/particles/fire_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
-- our own single leaf and ember (Data/BossFx.TEXTURES), white and grey on alpha
local LEAF = "rbxassetid://79466350653366"
local EMBER = "rbxassetid://104281435410746"

-- fires that light a whole place, brighter the darker it is
local far: { PointLight } = {}
local function burn()
	local bright = 0.5 + 1.7 * DayCycle.nightness(Lighting.ClockTime)
	for _, light in far do
		light.Brightness = bright
	end
end
Lighting:GetPropertyChangedSignal("ClockTime"):Connect(burn)

local extra: { [ParticleEmitter]: number } = {}

local function emitter(parent: Instance, rate: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Rate = rate
	e.Parent = parent
	return e
end

local function fade(a: number, b: number, c: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, a),
		NumberSequenceKeypoint.new(0.4, b),
		NumberSequenceKeypoint.new(1, c),
	})
end

local function flame(part: BasePart)
	local size = (part:GetAttribute("Size") :: number? or 1) * 1.8
	local e = emitter(part, 24)
	e.Texture = FIRE
	e.Color = ColorSequence.new(Color3.fromRGB(255, 190, 90), Color3.fromRGB(222, 66, 16))
	e.LightEmission = 0.75
	e.LightInfluence = 0
	e.Brightness = 2
	e.Size = NumberSequence.new(size, size * 0.2)
	e.Transparency = fade(0.1, 0.25, 1)
	e.Lifetime = NumberRange.new(0.5, 0.85)
	e.Speed = NumberRange.new(size * 1.1, size * 2)
	e.SpreadAngle = Vector2.new(8, 8)
	e.Rotation = NumberRange.new(-20, 20)

	local sparks = emitter(part, 4)
	sparks.Texture = EMBER
	sparks.Color = ColorSequence.new(Color3.fromRGB(255, 164, 70), Color3.fromRGB(200, 60, 20))
	sparks.LightEmission = 1
	sparks.LightInfluence = 0
	sparks.Size = NumberSequence.new(0.16, 0.05)
	sparks.Transparency = fade(0, 0.1, 1)
	sparks.Lifetime = NumberRange.new(1.1, 2.2)
	sparks.Speed = NumberRange.new(2, 3.5)
	sparks.SpreadAngle = Vector2.new(22, 22)
	sparks.Acceleration = Vector3.new(0.3, 1.2, 0.2)
	sparks.Drag = 0.6

	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(255, 150, 70)
	-- a place that has no other light says how far its fires carry
	local reach = part:GetAttribute("Reach")
	light.Range = reach or 5 + size * 2
	light.Brightness = 1.6
	light.Shadows = false
	light.Parent = part
	if reach then
		table.insert(far, light)
		light.Destroying:Once(function()
			table.remove(far, table.find(far, light))
		end)
		burn()
	end
end

local function mist(part: BasePart)
	local e = emitter(part, 0)
	e.Texture = SMOKE
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Color = ColorSequence.new(part:GetAttribute("Color") :: Color3? or Color3.fromRGB(190, 186, 180))
	e.LightInfluence = 1
	e.Size = NumberSequence.new(12, 16)
	e.Transparency = fade(1, 0.82, 1)
	e.Lifetime = NumberRange.new(9, 13)
	e.Speed = NumberRange.new(0.2, 0.6)
	e.SpreadAngle = Vector2.new(180, 8)
	extra[e] = 0.9
end

-- Leaves are pictures of our own, not particles: a particle cannot fade by its distance to the camera, and a leaf
-- passing close by the lens fills the screen
local NEAR, CLEAR = 8, 12
local DEPTH = 18
local PER_BOX = 60

type Leaf = {
	at: Attachment,
	image: ImageLabel,
	gui: BillboardGui,
	from: Vector3,
	speed: number,
	spin: number,
	seed: number,
	size: number,
}

local falling: { [BasePart]: { Leaf } } = {}
local random = Random.new()

local function colour(): Color3
	local roll = random:NextNumber()
	if roll < 0.125 then
		return Color3.fromRGB(124, 34, 30)
	end
	return if roll < 0.62 then Color3.fromRGB(214, 158, 56) else Color3.fromRGB(168, 88, 38)
end

local function somewhere(part: BasePart, height: number): Vector3
	local half = part.Size / 2
	return Vector3.new(random:NextNumber(-half.X, half.X), -height, random:NextNumber(-half.Z, half.Z))
end

local function leaves(part: BasePart)
	local list: { Leaf } = {}
	for _ = 1, PER_BOX do
		local at = Instance.new("Attachment")
		at.Parent = part
		local gui = Instance.new("BillboardGui")
		gui.Adornee = at
		gui.LightInfluence = 1
		gui.Enabled = false
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.Image = LEAF
		image.ImageColor3 = colour()
		image.AnchorPoint = Vector2.new(0.5, 0.5)
		image.Position = UDim2.fromScale(0.5, 0.5)
		image.Parent = gui
		gui.Parent = at
		table.insert(list, {
			at = at,
			image = image,
			gui = gui,
			from = somewhere(part, random:NextNumber(0, DEPTH)),
			speed = random:NextNumber(0.7, 1.4),
			spin = random:NextNumber(-140, 140),
			seed = random:NextNumber(0, 100),
			size = random:NextNumber(0.35, 0.6),
		})
	end
	falling[part] = list
end

RunService.RenderStepped:Connect(function(dt: number)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	local now = os.clock()
	for part, list in falling do
		local show = GraphicsMode.level ~= "Low" and (part.Position - eye).Magnitude < 160
		local share = if GraphicsMode.level == "Medium" then 2 else 1
		for i, leaf in list do
			if not show or i % share ~= 0 then
				leaf.gui.Enabled = false
				continue
			end
			local p = leaf.from + Vector3.new(0.12, -leaf.speed, 0.05) * dt
			if p.Y < -DEPTH then
				p = somewhere(part, 0)
			end
			leaf.from = p
			local sway = Vector3.new(math.sin(now * 1.3 + leaf.seed), 0, math.cos(now * 1.1 + leaf.seed)) * 0.6
			leaf.at.Position = p + sway
			local far = (part.CFrame:PointToWorldSpace(leaf.at.Position) - eye).Magnitude
			local seen = math.clamp((far - NEAR) / (CLEAR - NEAR), 0, 1)
			leaf.gui.Enabled = seen > 0
			if seen > 0 then
				-- turning over: its face, then its edge
				local turn = math.abs(math.sin(now * 2.2 + leaf.seed))
				leaf.gui.Size = UDim2.fromScale(leaf.size, leaf.size)
				leaf.image.Size = UDim2.fromScale(0.2 + 0.8 * turn, 1)
				leaf.image.Rotation = (now * leaf.spin + leaf.seed * 37) % 360
				leaf.image.ImageTransparency = 1 - seen
			end
		end
	end
end)

-- the fill lights of a place with a look (LookZones.PLACES), this client's own, so the lab and the map get them from
-- the same tagged part
local lit: { [string]: boolean } = {}
local function fill(part: BasePart)
	local own = LookZones.PLACES[part:GetAttribute("Look") :: string]
	local spec: any = own and own.fill
	-- once per place, even if streaming hands the part over again
	if not spec or lit[tostring(part.Position)] then
		return
	end
	lit[tostring(part.Position)] = true
	local lamps: { { any } } = {}
	for _, at in spec.at or {} do
		local to = spec.toward[1]
		table.insert(lamps, { Vector3.new(at[1], at[2], at[3]), Vector3.new(to[1], to[2], to[3]) })
	end
	-- three lamps round each fighting ground: x, y, z of its middle and how far out
	for _, group in spec.groups or {} do
		local middle = Vector3.new(group[1], group[2], group[3])
		for k = 0, 2 do
			local a = k / 3 * 2 * math.pi
			table.insert(lamps, { middle + Vector3.new(math.cos(a), 0, math.sin(a)) * group[4], middle })
		end
	end
	for _, lamp in lamps do
		local holder = Instance.new("Part")
		holder.Name = "FillLamp"
		holder.Anchored = true
		holder.CanCollide, holder.CanQuery, holder.CanTouch = false, false, false
		holder.Transparency = 1
		holder.Size = Vector3.one * 0.2
		holder.CFrame = CFrame.lookAt(part.CFrame:PointToWorldSpace(lamp[1]), part.CFrame:PointToWorldSpace(lamp[2]))
		local light = Instance.new("SpotLight")
		light.Face = Enum.NormalId.Front
		light.Angle = spec.angle
		light.Range = spec.range
		light.Color = spec.colour
		light.Shadows = false
		-- the workspace attribute FillK turns them all up or down while playing
		local function set()
			light.Brightness = spec.brightness * (workspace:GetAttribute("FillK") :: number? or 1)
		end
		set()
		workspace:GetAttributeChangedSignal("FillK"):Connect(set)
		light.Parent = holder
		holder.Parent = workspace
	end
end

local function settle()
	local share = if GraphicsMode.level == "Low" then 0 elseif GraphicsMode.level == "Medium" then 0.5 else 1
	for e, rate in extra do
		e.Rate = rate * share
	end
end

for tag, build in { WardenFlame = flame, WardenMist = mist, WardenLeaves = leaves, LookPlace = fill } do
	local function add(it: Instance)
		if it:IsA("BasePart") then
			build(it)
			settle()
		end
	end
	CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	for _, it in CollectionService:GetTagged(tag) do
		add(it)
	end
end
GraphicsMode.onChanged(settle)
