--!strict
-- the drawing of a warning on the ground: a bright line round it and a fill that grows until the blow. What answers the
-- blow is in the form (WarnShape.Form): to roll through an area with a soft edge, to leave one with a double edge, to
-- jump no area at all but a low band that runs out, to parry only a thin line. The shapes come from Rules/WarnShape.
-- Lines follow the ground, the rest lies on it like a board
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local WarnShape = require(Shared.Rules.WarnShape)

type Bar = { line: BasePart, soft: BasePart?, second: BasePart? }
type Flat = { part: BasePart, face: number, index: number }
export type Mark = {
	folder: Instance,
	form: WarnShape.Form,
	-- the second edge of an area to leave
	inner: { WarnShape.Loop },
	-- the band to jump over, piece after piece
	front: { { BasePart } },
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
-- how wide the line of a form is and how much is seen through its parts, 1 for a part it does not have
local LOOK: { [string]: { wide: number, line: number, soft: number, face: number, fill: number } } = {
	roll = { wide = 0.2, line = 0.12, soft = 0.72, face = 0.8, fill = 0.66 },
	out = { wide = 0.36, line = 0.06, soft = 1, face = 0.8, fill = 0.66 },
	jump = { wide = 0.14, line = 0.55, soft = 1, face = 1, fill = 1 },
	parry = { wide = 0.12, line = 0.4, soft = 1, face = 1, fill = 0.9 },
}
-- the band to jump over: how high it stands, how wide it is, and how much is seen through it
local BAND_TALL, BAND_WIDE, BAND_CLEAR = 0.7, 0.32, 0.06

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

-- inner: the same lines further in. front: the band as it will run (WarnShape.front), only for its number of pieces
function GroundMark.new(
	parent: Instance,
	loops: { WarnShape.Loop },
	faces: { WarnShape.Face },
	form: WarnShape.Form,
	inner: { WarnShape.Loop }?,
	front: { WarnShape.Loop }?
): Mark
	local folder = Instance.new("Folder")
	local rim, look = GroundMark.RIM, LOOK[form]
	local mark: Mark = {
		folder = folder,
		form = form,
		inner = inner or {},
		front = {},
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
			mark.bars[i][j] = {
				line = sheet(folder, rim, nil, true),
				soft = if look.soft < 1 then sheet(folder, rim) else nil,
				second = if mark.inner[i] then sheet(folder, rim, nil, true) else nil,
			}
		end
	end
	for i, loop in front or {} do
		mark.front[i] = {}
		for j = 1, #loop - 1 do
			mark.front[i][j] = sheet(folder, rim, nil, true)
		end
	end
	for i, face in faces do
		for j, piece in WarnShape.pieces(face) do
			for _, list in { mark.flats, mark.fills } do
				if (if list == mark.flats then look.face else look.fill) >= 1 then
					continue
				end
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
		local wide = LOOK[mark.form].wide
		local inner, seconds = mark.inner[i], {}
		for j, p in inner or {} do
			seconds[j] = floor((foot * CFrame.new(p[1], 0, p[2])).Position)
		end
		for j, bar in mark.bars[i] do
			local second = bar.second
			if second and seconds[j] then
				local from, to = seconds[j], seconds[j % #seconds + 1]
				local far = (to - from).Magnitude
				if far > 0.01 then
					second.Size = Vector3.new(WarnShape.LINE, THIN, far + WarnShape.LINE * 0.5)
					second.CFrame = CFrame.lookAt((from + to) / 2, to) * CFrame.new(0, LINE_UP, 0)
				end
			end
			local a, b = points[j], points[j % #points + 1]
			local long = (b - a).Magnitude
			if long < 0.01 then
				continue
			end
			local at = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, LINE_UP, 0)
			bar.line.Size = Vector3.new(wide, THIN, long + wide * 0.5)
			bar.line.CFrame = at
			local soft = bar.soft
			if soft then
				soft.Size = Vector3.new(WarnShape.SOFT, THIN * 0.5, long)
				soft.CFrame = at * CFrame.new(inward * WarnShape.SOFT / 2, -0.03, 0)
			end
		end
	end
end

-- share: how much of the time until the blow has gone. shown: 0 invisible, 1 as it should be. front: where the band to
-- jump over is by now
function GroundMark.place(mark: Mark, foot: CFrame, share: number, shown: number, front: { WarnShape.Loop }?)
	settle(mark, foot)
	for i, loop in front or {} do
		if mark.front[i] then
			GroundMark.line(mark.front[i], loop, foot, BAND_TALL, BAND_WIDE)
		end
	end
	local base = mark.base
	if base then
		lay(mark.fills, mark.faces, math.max(share, 0.02), base, FILL_UP)
	end
	if math.abs(shown - mark.shown) > 0.01 then
		mark.shown = shown
		local look = LOOK[mark.form]
		for _, loop in mark.bars do
			for _, bar in loop do
				bar.line.Transparency = 1 - (1 - look.line) * shown
				if bar.soft then
					bar.soft.Transparency = 1 - (1 - look.soft) * shown
				end
				if bar.second then
					bar.second.Transparency = 1 - (1 - look.line) * shown
				end
			end
		end
		for _, band in mark.front do
			for _, bar in band do
				bar.Transparency = 1 - (1 - BAND_CLEAR) * shown
			end
		end
		for _, flat in mark.flats do
			flat.part.Transparency = 1 - (1 - look.face) * shown
		end
		for _, flat in mark.fills do
			flat.part.Transparency = 1 - (1 - look.fill) * shown
		end
	end
end

function GroundMark.remove(mark: Mark)
	mark.folder:Destroy()
end

GroundMark.sheet = sheet

return GroundMark
