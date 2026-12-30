--!strict
-- lab only: Slagback's ground, on the field Spots lays for him. Broken slag underfoot and pillars of rock: they stand
-- between him and his flare (MobService only lands a blow along a clear line) and he breaks them when he slides
-- through. A broken one comes back after a while
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end

-- the middle of his field (Spots, ROW_BOSSES)
local ORIGIN = Vector3.new(440, 0, 220)
local PILLARS = { { -24, -18 }, { 22, -26 }, { 30, 12 }, { -30, 16 }, { -4, 32 }, { 4, -38 } }
-- studs a second: only the slide is this fast
local SLIDING = 12
local AHEAD, BESIDE = 16, 10
local BACK_AFTER = 45

local chance = Random.new(9)
local folder = Instance.new("Folder")
folder.Name = "LabSlagback"

local function stone(at: CFrame, size: Vector3, colour: Color3, solid: boolean): Part
	local part = Instance.new("Part")
	part.Anchored, part.Locked = true, true
	part.CanCollide, part.CanQuery, part.CanTouch = solid, solid, false
	part.Material = Enum.Material.Basalt
	part.Color = colour
	part.Size, part.CFrame = size, at
	part.Parent = folder
	return part
end

local function grey(): Color3
	local v = chance:NextInteger(48, 82)
	return Color3.fromRGB(v + 6, v + 2, v)
end

local function turned(most: number): CFrame
	local a = math.rad(most)
	return CFrame.Angles(chance:NextNumber(-a, a), chance:NextNumber(0, 2 * math.pi), chance:NextNumber(-a, a))
end

-- low enough to walk over, so nothing solid
for _ = 1, 170 do
	local far, round = math.sqrt(chance:NextNumber()) * 56, chance:NextNumber(0, 2 * math.pi)
	local wide = chance:NextNumber(1, 4.5)
	local at = ORIGIN + Vector3.new(math.cos(round) * far, 0.2, math.sin(round) * far)
	stone(
		CFrame.new(at) * turned(14),
		Vector3.new(wide, chance:NextNumber(0.2, 0.6), wide * chance:NextNumber(0.5, 1)),
		grey(),
		false
	)
end

type Pillar = { at: Vector3, parts: { Part }, broken: number? }
local pillars: { Pillar } = {}
for _, spot in PILLARS do
	local at = ORIGIN + Vector3.new(spot[1], 0, spot[2])
	local parts, height = {}, 0
	local wide = chance:NextNumber(6, 7.5)
	for i = 1, 4 do
		local tall = chance:NextNumber(3, 4)
		local lean = Vector3.new(chance:NextNumber(-0.5, 0.5), height + tall / 2 - 0.3, chance:NextNumber(-0.5, 0.5))
		local turn = CFrame.Angles(0, chance:NextNumber(0, 2 * math.pi), 0)
		local size = Vector3.new(wide, tall + 0.6, wide * chance:NextNumber(0.75, 1))
		table.insert(parts, stone(CFrame.new(at + lean) * turn, size, grey(), true))
		height += tall
		wide *= 0.84 - i * 0.02
	end
	table.insert(pillars, { at = at, parts = parts })
end
folder.Parent = workspace

local function shatter(pillar: Pillar)
	pillar.broken = os.clock()
	for _, part in pillar.parts do
		part.CanCollide, part.CanQuery, part.Transparency = false, false, 1
	end
	for _ = 1, 9 do
		local at = pillar.at + Vector3.new(chance:NextNumber(-5, 5), 0.5, chance:NextNumber(-5, 5))
		local size = chance:NextNumber(0.8, 2.4)
		local rubble = stone(CFrame.new(at) * turned(30), Vector3.one * size, grey(), false)
		task.delay(BACK_AFTER, function()
			rubble:Destroy()
		end)
	end
end

local last: Vector3? = nil
RunService.Heartbeat:Connect(function(dt)
	for _, pillar in pillars do
		if pillar.broken and os.clock() - pillar.broken > BACK_AFTER then
			pillar.broken = nil
			for _, part in pillar.parts do
				part.CanCollide, part.CanQuery, part.Transparency = true, true, 0
			end
		end
	end
	local mobs = workspace:FindFirstChild("Mobs")
	local body: BasePart? = nil
	for _, mob in if mobs then mobs:GetChildren() else {} do
		if mob:GetAttribute("Kind") == "slagback" then
			body = (mob :: Model).PrimaryPart
		end
	end
	if not body then
		last = nil
		return
	end
	local at = body.Position
	local moved = if last then (at - last) * Vector3.new(1, 0, 1) else Vector3.zero
	last = at
	-- a jump of many studs is him being put back, not a slide
	if dt <= 0 or moved.Magnitude / dt < SLIDING or moved.Magnitude > 8 then
		return
	end
	local way = moved.Unit
	for _, pillar in pillars do
		if not pillar.broken then
			local to = (pillar.at - at) * Vector3.new(1, 0, 1)
			local along = to:Dot(way)
			if along > 0 and along < AHEAD and (to - way * along).Magnitude < BESIDE then
				shatter(pillar)
			end
		end
	end
end)
