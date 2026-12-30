--!strict
-- low mist over water, in Elderwood's woods and over infected ground (parts tagged "InfectedZone"), around the camera.
-- Rules/Mist decides which cells and how many cards; nothing is placed in the saved place
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Rules = ReplicatedStorage:WaitForChild("Shared").Rules
local Mist = require(Rules.Mist)
local Polish = require(Rules.Polish)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local CELL = Mist.CELL
-- CITY_WINE of art/city_palette.py
local SICK = Color3.fromRGB(140, 47, 58)
local GREEN = { [Enum.Material.Grass] = true, [Enum.Material.LeafyGrass] = true, [Enum.Material.Ground] = true }

type Ground = { kind: string?, at: Vector3 }
type Slot = { at: Attachment, emitter: ParticleEmitter, key: string?, free: number }

local known: { [string]: Ground } = {}
local knownCount = 0
local slots: { Slot } = {}

local ray = RaycastParams.new()
ray.FilterType = Enum.RaycastFilterType.Include
ray.FilterDescendantsInstances = { workspace.Terrain }
ray.IgnoreWater = false

local function infected(at: Vector3): boolean
	for _, zone in CollectionService:GetTagged("InfectedZone") do
		if zone:IsA("BasePart") then
			local p = zone.CFrame:PointToObjectSpace(at)
			local half = zone.Size / 2
			if math.abs(p.X) <= half.X and math.abs(p.Z) <= half.Z and math.abs(p.Y) <= half.Y + 12 then
				return true
			end
		end
	end
	return false
end

local function ground(ix: number, iz: number, height: number): Ground
	local layer = height // 64
	local key = `{ix},{iz},{layer}`
	local found = known[key]
	if found then
		return found
	end
	local x, z = (ix + 0.5) * CELL, (iz + 0.5) * CELL
	local hit = workspace:Raycast(Vector3.new(x, height + 50, z), Vector3.new(0, -220, 0), ray)
	local got: Ground = { kind = nil, at = Vector3.new(x, height, z) }
	if hit then
		got.at = hit.Position
		if infected(hit.Position) then
			got.kind = "infected"
		elseif hit.Material == Enum.Material.Water then
			got.kind = "water"
		elseif GREEN[hit.Material] and ((Lighting:GetAttribute("WElder") or 0) :: number) > 0.5 then
			got.kind = "forest"
		end
		if knownCount > 800 then
			table.clear(known)
			knownCount = 0
		end
		known[key] = got
		knownCount += 1
	end
	-- a miss is not remembered: the terrain may not be streamed in yet
	return got
end

local function slot(): Slot
	local at = Instance.new("Attachment")
	at.Name = "Mist"
	at.Parent = workspace.Terrain
	local e = Instance.new("ParticleEmitter")
	e.Texture = SMOKE
	e.Rate = 0
	e.LightInfluence = 1
	e.LightEmission = 0
	e.Speed = NumberRange.new(0.3, 1)
	e.SpreadAngle = Vector2.new(0, 180)
	e.EmissionDirection = Enum.NormalId.Right
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-4, 4)
	e.Parent = at
	local made = { at = at, emitter = e, key = nil, free = 0 }
	table.insert(slots, made)
	return made
end

local function dress(s: Slot, kind: Mist.Kind, colour: Color3, amount: number)
	local e = s.emitter
	local clear = 1 - (1 - kind.clear) * amount
	e.Color = ColorSequence.new(colour)
	e.Size = NumberSequence.new(kind.size * 0.7, kind.size)
	e.Lifetime = NumberRange.new(kind.life * 0.8, kind.life)
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.3, clear),
		NumberSequenceKeypoint.new(0.7, clear),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Rate = kind.cards / kind.life
end

local function refresh()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local on = Polish.on(workspace:GetAttribute(Polish.ATTRIBUTE))
	local eye = camera.CFrame.Position
	local cells: { Mist.Cell } = {}
	local where: { [string]: Ground } = {}
	if on and (Mist.CAP[GraphicsMode.level] or 0) > 0 then
		local span = math.ceil(Mist.REACH / CELL)
		for ix = eye.X // CELL - span, eye.X // CELL + span do
			for iz = eye.Z // CELL - span, eye.Z // CELL + span do
				-- every second cell, staggered, or the cards pile up into a wall
				if (ix + 2 * iz) % 3 == 0 then
					local g = ground(ix, iz, eye.Y)
					if g.kind then
						local key = `{ix},{iz}`
						where[key] = g
						table.insert(cells, { key = key, kind = g.kind, distance = (g.at - eye).Magnitude })
					end
				end
			end
		end
	end
	local now = os.clock()
	local wanted: { [string]: Mist.Cell } = {}
	for _, cell in Mist.plan(cells, GraphicsMode.level) do
		wanted[cell.key] = cell
	end
	local amount = Mist.amount(Lighting.ClockTime, (Lighting:GetAttribute("Rain") or 0) :: number)
	local air = Lighting:FindFirstChildOfClass("Atmosphere")
	local base = if air then air.Color else Color3.fromRGB(200, 212, 232)
	local alive = 0
	local held: { [string]: boolean } = {}
	for _, s in slots do
		local key = s.key
		if key and not wanted[key] then
			s.key = nil
			s.emitter.Rate = 0
			s.free = now + s.emitter.Lifetime.Max
			if not on then
				s.emitter:Clear()
			end
		end
		if s.key then
			held[s.key] = true
		end
		if s.key or now < s.free then
			alive += 1
		end
	end
	for key in wanted do
		if held[key] then
			continue
		end
		local use: Slot? = nil
		for _, s in slots do
			if not s.key and now >= s.free then
				use = s
				break
			end
		end
		if not use then
			-- fading slots still hold cards, so the pool never grows past what the cap can fill
			if alive >= (Mist.CAP[GraphicsMode.level] or 0) // 3 then
				continue
			end
			use = slot()
		end
		alive += 1
		local s = use :: Slot
		s.key = key
	end
	for _, s in slots do
		local key = s.key
		if key then
			local cell, g = wanted[key], where[key]
			local kind = Mist.KINDS[cell.kind]
			s.at.WorldPosition = g.at + Vector3.new(0, kind.height, 0)
			local colour = if cell.kind == "infected"
				then base:Lerp(SICK, 0.55)
				else base:Lerp(Color3.new(1, 1, 1), 0.25)
			dress(s, kind, colour, amount)
		end
	end
end

local clock = 0
RunService.Heartbeat:Connect(function(dt)
	clock += dt
	if clock >= 0.7 then
		clock = 0
		refresh()
	end
end)
