--!strict
-- the drawing of a warning on the ground: a thin bright line round it, a soft band inside of that, a faint interior and
-- a fill that grows until the blow. The shapes come from Rules/WarnShape. Lines follow the ground, the rest lies on it
-- like a board
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local WarnShape = require(Shared.Rules.WarnShape)

type Bar = { line: BasePart, soft: BasePart }
type Flat = { part: BasePart, face: number, index: number }
export type Mark = {
	folder: Instance,
	loops: { WarnShape.Loop },
	faces: { WarnShape.Face },
	bars: { { Bar } },
	flats: { Flat },
	fills: { Flat },
	base: CFrame?,
	foot: CFrame?,
	shown: number,
}

local GroundMark = {}

local function rgb(c: { number }): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end
GroundMark.RIM, GroundMark.GOLD = rgb(WarnShape.RIM), rgb(WarnShape.GOLD)
local FILL, FACE = rgb(WarnShape.FILL), rgb(WarnShape.FACE)
-- above the ground: what is higher is drawn over what is lower
local FACE_UP, FILL_UP, LINE_UP = 0.1, 0.15, 0.2
local THIN = 0.06
local CLEAR = { line = 0.12, soft = 0.72, face = 0.8, fill = 0.66 }

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true
local filtered = -math.huge

-- the ground under a point, or the height that was asked about
local function floor(at: Vector3): Vector3
	if os.clock() - filtered > 0.5 then
		filtered = os.clock()
		local through: { Instance } = {}
		for _, name in { "Mobs", "Dummies", "Npcs", "Fields", "MobWarnings" } do
			local found = workspace:FindFirstChild(name)
			if found then
				table.insert(through, found)
			end
		end
		for _, player in game:GetService("Players"):GetPlayers() do
			if player.Character then
				table.insert(through, player.Character)
			end
		end
		params.FilterDescendantsInstances = through
	end
	local hit = workspace:Raycast(at + Vector3.new(0, 6, 0), Vector3.new(0, -14, 0), params)
	return if hit then Vector3.new(at.X, hit.Position.Y, at.Z) else at
end
GroundMark.floor = floor

local function sheet(folder: Instance, colour: Color3, class: string?, neon: boolean?): BasePart
	local part = Instance.new(class or "Part") :: BasePart
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = true, false, false, false, false
	part.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	part.Color, part.Transparency = colour, 1
	part.Size = Vector3.one * 0.05
	part.Parent = folder
	return part
end

-- gold: this one wants to be struck, not only avoided
function GroundMark.new(parent: Instance, loops: { WarnShape.Loop }, faces: { WarnShape.Face }, colour: Color3?): Mark
	local folder = Instance.new("Folder")
	local rim = colour or GroundMark.RIM
	local mark: Mark = {
		folder = folder,
		loops = loops,
		faces = faces,
		bars = {},
		flats = {},
		fills = {},
		base = nil,
		foot = nil,
		shown = 0,
	}
	for i, loop in loops do
		mark.bars[i] = {}
		for j in loop do
			mark.bars[i][j] = { line = sheet(folder, rim, nil, true), soft = sheet(folder, rim) }
		end
	end
	for i, face in faces do
		for j, piece in WarnShape.pieces(face) do
			for _, list in { mark.flats, mark.fills } do
				local part = sheet(folder, if list == mark.flats then FACE else FILL, piece.class)
				if piece.round then
					(part :: Part).Shape = Enum.PartType.Cylinder
				end
				table.insert(list, { part = part, face = i, index = j })
			end
		end
	end
	folder.Parent = parent
	return mark
end

local function lay(flats: { Flat }, faces: { WarnShape.Face }, share: number, base: CFrame, up: number)
	local last, pieces = 0, nil :: any
	for _, flat in flats do
		if flat.face ~= last then
			last = flat.face
			pieces = WarnShape.pieces(WarnShape.grown(faces[flat.face], share))
		end
		local piece = pieces[flat.index]
		local s, m = piece.size, piece.at
		flat.part.Size = Vector3.new(s[1], s[2], s[3])
		flat.part.CFrame = base * CFrame.new(0, up, 0) * CFrame.new(table.unpack(m))
	end
end

-- lines alone, for a ring that runs outwards. tall: how high they stand
function GroundMark.line(bars: { BasePart }, loop: WarnShape.Loop, foot: CFrame, tall: number, wide: number)
	local points = table.create(#loop)
	for i, p in loop do
		points[i] = floor((foot * CFrame.new(p[1], 0, p[2])).Position)
	end
	for i, bar in bars do
		local a, b = points[i], points[i % #points + 1]
		local far = (b - a).Magnitude
		if far > 0.01 then
			bar.Size = Vector3.new(wide, tall, far + wide * 0.5)
			bar.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, tall / 2 + LINE_UP, 0)
		end
	end
end

-- lays it down where the attack starts from. Only costs something when that has moved
local function settle(mark: Mark, foot: CFrame)
	local old = mark.foot
	if old and (old.Position - foot.Position).Magnitude < 0.04 and old.LookVector:Dot(foot.LookVector) > 0.99995 then
		return
	end
	mark.foot = foot
	-- the board: tilted like the ground at its four ends
	local far = 1
	for _, loop in mark.loops do
		for _, p in loop do
			far = math.max(far, math.abs(p[1]), math.abs(p[2]))
		end
	end
	local half = far * 0.6
	local front = floor((foot * CFrame.new(0, 0, -half)).Position)
	local back = floor((foot * CFrame.new(0, 0, half)).Position)
	local right = floor((foot * CFrame.new(half, 0, 0)).Position)
	local left = floor((foot * CFrame.new(-half, 0, 0)).Position)
	local middle = floor(foot.Position)
	local up = (right - left):Cross(front - back)
	local flat = if up.Magnitude > 1e-3 then up.Unit else Vector3.yAxis
	if flat.Y < 0.6 then
		-- one end hangs over an edge or against a wall
		flat = Vector3.yAxis
	end
	local side = foot.LookVector:Cross(flat).Unit
	local base = CFrame.fromMatrix(middle, side, flat)
	mark.base = base
	lay(mark.flats, mark.faces, 1, base, FACE_UP)
	for i, loop in mark.loops do
		local points = table.create(#loop)
		for j, p in loop do
			points[j] = floor((foot * CFrame.new(p[1], 0, p[2])).Position)
		end
		local inward = WarnShape.inward(mark.loops, i)
		for j, bar in mark.bars[i] do
			local a, b = points[j], points[j % #points + 1]
			local long = (b - a).Magnitude
			if long < 0.01 then
				continue
			end
			local at = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, LINE_UP, 0)
			bar.line.Size = Vector3.new(WarnShape.LINE, THIN, long + WarnShape.LINE * 0.5)
			bar.line.CFrame = at
			bar.soft.Size = Vector3.new(WarnShape.SOFT, THIN * 0.5, long)
			bar.soft.CFrame = at * CFrame.new(inward * WarnShape.SOFT / 2, -0.03, 0)
		end
	end
end

-- share: how much of the time until the blow has gone. shown: 0 invisible, 1 as it should be
function GroundMark.place(mark: Mark, foot: CFrame, share: number, shown: number)
	settle(mark, foot)
	local base = mark.base
	if base then
		lay(mark.fills, mark.faces, math.max(share, 0.02), base, FILL_UP)
	end
	if math.abs(shown - mark.shown) > 0.01 then
		mark.shown = shown
		for _, loop in mark.bars do
			for _, bar in loop do
				bar.line.Transparency = 1 - (1 - CLEAR.line) * shown
				bar.soft.Transparency = 1 - (1 - CLEAR.soft) * shown
			end
		end
		for _, flat in mark.flats do
			flat.part.Transparency = 1 - (1 - CLEAR.face) * shown
		end
		for _, flat in mark.fills do
			flat.part.Transparency = 1 - (1 - CLEAR.fill) * shown
		end
	end
end

function GroundMark.remove(mark: Mark)
	mark.folder:Destroy()
end

GroundMark.sheet = sheet

return GroundMark
