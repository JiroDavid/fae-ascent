--!strict
-- the drawn body of one enemy: built from its rig (Data/MobRigIndex) or, while its meshes are missing, from a simple
-- stand-in, and put into a pose. Everything is anchored, local and moved in one go; MobView decides the pose
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Clip = require(Shared.Rules.Clip)
local MobClip = require(Shared.Rules.MobClip)
local MobEyes = require(Shared.Data.MobEyes)
local MobLooks = require(Shared.Data.MobLooks)
local MobRigIndex = require(Shared.Data.MobRigIndex)
local NewMobs = require(Shared.Data.NewMobs)
local Mobs = require(Shared.Data.Mobs)

export type Turns = { [string]: CFrame }
export type Pose = { turns: Turns, root: CFrame, squash: Vector3 }

type Joint = { name: string, from: string, to: string, c0: CFrame, c1: CFrame }
type Piece = { part: BasePart, size: Vector3, turn: CFrame?, faded: number, covered: boolean? }
export type Body = {
	kind: string,
	folder: Model,
	-- by the name in the rig; a stand-in hangs all of its pieces on the root
	pieces: { [string]: Piece },
	joints: { Joint },
	loose: { { piece: Piece, at: CFrame } },
	scale: number,
	flinch: { string },
	stand: number,
	jointed: boolean,
	squash: Vector3,
	lite: boolean,
	-- what glows at night (Data/MobEyes), how much of it shows and how much bigger than life it is
	-- what one sees of a body whose rig is only blocks (server/Services/MobWear), and where it is on them
	worn: { { piece: Piece, on: string, at: CFrame } },
	eyes: { { piece: Piece, on: string, at: CFrame, colour: Color3 } },
	lit: number,
	wide: number,
	-- they are closed
	lidded: boolean,
}

local MobBody = {}

local ONE = Vector3.one

---------------------------------------------------------------- building

local function vector(v: { number }, scale: number): Vector3
	return Vector3.new(v[1], v[2], v[3]) * scale
end

local function hinge(c: { number }, scale: number): CFrame
	local turn = CFrame.new(vector(c, scale))
	return if c[4] then turn * CFrame.Angles(math.rad(c[4]), math.rad(c[5] or 0), math.rad(c[6] or 0)) else turn
end

local function settle(part: BasePart, folder: Model)
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery = true, false, false, false
	part.Parent = folder
end

local function mesh(name: string?): MeshPart?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local mobs = meshes and meshes:FindFirstChild("Mobs")
	local found = name and mobs and mobs:FindFirstChild(name)
	return if found and found:IsA("MeshPart") then found:Clone() else nil
end

-- ApplyMesh stands still until the mesh is here, about 0.17 s for every part and 3.4 s for a boar. So the meshes of a
-- kind come in the background first, and its bodies keep what they wear until then
local fetched: { [string]: boolean } = {}
local function here(kind: string, lite: boolean): boolean
	local prefix = (MobLooks[kind] or kind) .. (if lite then "_lite_" else "_")
	local known = fetched[prefix]
	if known ~= nil then
		return known
	end
	fetched[prefix] = false
	local wanted: { Instance } = {}
	for _, spec in MobRigIndex[kind].parts do
		local found = mesh(prefix .. spec.name)
		if found then
			table.insert(wanted, found)
		end
	end
	task.spawn(function()
		pcall(function()
			ContentProvider:PreloadAsync(wanted)
		end)
		for _, part in wanted do
			part:Destroy()
		end
		fetched[prefix] = true
	end)
	return false
end

-- the same parts with fewer than half the triangles (Data/CombatMeshes, <kind>_lite_<part>), for far away and phones.
-- Says whether anything changed; a kind without light meshes keeps its full ones
function MobBody.lite(body: Body, on: boolean): boolean
	if not body.jointed or body.lite == on or not here(body.kind, on) then
		return false
	end
	body.lite = on
	local changed = false
	for name, piece in body.pieces do
		local part = piece.part
		local wanted = mesh((MobLooks[body.kind] or body.kind) .. (if on then "_lite_" else "_") .. name)
		if wanted and part:IsA("MeshPart") then
			local size = part.Size
			part:ApplyMesh(wanted)
			part.Size = size
			changed = true
		end
		if wanted then
			wanted:Destroy()
		end
	end
	return changed
end

local function ball(folder: Model, size: Vector3, colour: Color3, clear: number?): Piece
	local part = Instance.new("Part")
	part.Size, part.Color = size, colour
	part.Material = Enum.Material.SmoothPlastic
	part.Transparency = clear or 0
	local round = Instance.new("SpecialMesh")
	round.MeshType = Enum.MeshType.Sphere
	round.Parent = part
	settle(part, folder)
	return { part = part, size = size, faded = clear or 0 }
end

local COLOURS: { [string]: Color3 } = {
	slime = Color3.fromRGB(92, 203, 156),
	oni = Color3.fromRGB(150, 60, 54),
	cloister_oni = Color3.fromRGB(150, 60, 54),
	mire_slime = Color3.fromRGB(52, 128, 122),
	mire_slime_big = Color3.fromRGB(52, 128, 122),
	boar = Color3.fromRGB(112, 82, 60),
	bristle_boar = Color3.fromRGB(122, 90, 60),
	slagback = Color3.fromRGB(96, 90, 84),
	redroot_boar = Color3.fromRGB(140, 47, 58),
	redroot_growth = Color3.fromRGB(140, 47, 58),
	wolf = Color3.fromRGB(120, 126, 138),
	ridge_wolf = Color3.fromRGB(98, 104, 114),
	briar_lurker = Color3.fromRGB(66, 104, 60),
	wendigo = Color3.fromRGB(196, 188, 170),
	wendigo_new = Color3.fromRGB(96, 108, 72),
	spitter = Color3.fromRGB(96, 140, 70),
	bramble_witch = Color3.fromRGB(96, 66, 84),
	bramble_witch_new = Color3.fromRGB(48, 54, 40),
	thorn_golem = Color3.fromRGB(98, 88, 70),
	thorn_golem_new = Color3.fromRGB(150, 140, 118),
	bandit = Color3.fromRGB(96, 84, 70),
	-- also the colour of what it spits
	silk_grub = Color3.fromRGB(214, 202, 178),
}
NewMobs.dress(COLOURS)

-- who sleeps with its eyes painted open
local LIDS: { [string]: Color3 } = { wolf = Color3.fromRGB(42, 46, 66) }

function MobBody.colour(kind: string): Color3
	return COLOURS[kind] or Color3.fromRGB(150, 150, 150)
end

-- small balls of light where the eyes are painted. The rest pose of the rig says where that is on their part
local function addEyes(body: Body)
	local list = MobEyes[body.kind]
	if not list then
		return
	end
	local rest: { [string]: CFrame } = { HumanoidRootPart = CFrame.new(0, body.stand, 0) }
	for _, joint in body.joints do
		rest[joint.to] = rest[joint.from] * joint.c0 * joint.c1
	end
	for _, eye in list do
		local on = rest[eye.part]
		for _, at in if on then eye.at else {} do
			local part = Instance.new("Part")
			part.Name = "Eye"
			part.Shape = Enum.PartType.Ball
			part.Size = ONE * eye.radius * 2 * body.scale
			-- a little under the full colour, or it would bloom into a blob
			part.Color = Color3.fromRGB(eye.color[1], eye.color[2], eye.color[3]):Lerp(Color3.new(), 0.2)
			part.Material, part.CastShadow, part.Transparency = Enum.Material.Neon, false, 1
			settle(part, body.folder)
			-- in the body only while it glows: one that is not placed lies at the origin of the world and makes the body
			-- thousands of studs wide for everybody who measures it
			part.Parent = nil
			local spot: Vector3 = on:PointToObjectSpace(vector(at, body.scale))
			table.insert(body.eyes, {
				piece = { part = part, size = part.Size, faded = 0 },
				on = eye.part,
				at = CFrame.new(spot),
				colour = part.Color,
			})
		end
	end
end

-- share: how much of them shows, 0 to 1
function MobBody.glow(body: Body, share: number, wide: number)
	if body.lidded then
		body.lidded = false
		for _, eye in body.eyes do
			eye.piece.part.Color, eye.piece.part.Material = eye.colour, Enum.Material.Neon
		end
	end
	if math.abs(share - body.lit) < 0.01 and wide == body.wide then
		return
	end
	body.lit, body.wide = share, wide
	for _, eye in body.eyes do
		eye.piece.part.Transparency = 1 - share
		eye.piece.part.Size = eye.piece.size * wide
		eye.piece.part.Parent = if share > 0 then body.folder else nil
	end
end

-- a round body with two eyes, or the old oni in one piece
local function standIn(body: Body, data: Mobs.Mob)
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local old = body.kind == "oni" and meshes and meshes:FindFirstChild("Oni")
	if old and old:IsA("MeshPart") then
		local part = old:Clone()
		settle(part, body.folder)
		table.insert(body.loose, { piece = { part = part, size = part.Size, faded = 0 }, at = CFrame.identity })
		return
	end
	local size = Vector3.new(data.radius * 2, data.height, data.radius * 2)
	local colour = MobBody.colour(body.kind)
	table.insert(body.loose, {
		piece = ball(body.folder, size, colour, if body.kind == "slime" then 0.25 else 0),
		at = CFrame.identity,
	})
	for _, side in { -1, 1 } do
		table.insert(body.loose, {
			piece = ball(body.folder, ONE * data.radius * 0.3, Color3.fromRGB(20, 26, 28)),
			at = CFrame.new(side * data.radius * 0.35, data.height * 0.14, -data.radius * 0.86),
		})
	end
end

-- the clothes of a kind, nil until all of them have arrived
local function wardrobe(kind: string): Instance?
	local bodies = ReplicatedStorage:FindFirstChild("MobBodies")
	local own = bodies and bodies:FindFirstChild(kind)
	local count = own and own:GetAttribute("Count")
	return if own and type(count) == "number" and #own:GetChildren() >= count then own else nil
end

-- can its rig be built? Blocks are fine for parts that never had a mesh, but a mesh that is not here yet leaves a hole
function MobBody.ready(kind: string): boolean
	local parts = MobRigIndex[kind].parts
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local mobs = meshes and meshes:FindFirstChild("Mobs")
	for _, spec in parts do
		if spec.mesh and not (mobs and mobs:FindFirstChild(spec.mesh)) then
			return false
		end
	end
	return #parts > 0 and (not MobRigIndex[kind].worn or wardrobe(kind) ~= nil)
end

-- size: of the whole creature, for one that is drawn smaller than it is
function MobBody.new(kind: string, model: Model, size: number?): Body
	local data, rig = Mobs[kind], MobRigIndex[kind]
	local folder = Instance.new("Model")
	folder.Name = "Body"
	local scale = (rig.scale or 1) * (size or 1)
	local body: Body = {
		kind = kind,
		folder = folder,
		pieces = {},
		joints = {},
		loose = {},
		scale = scale,
		flinch = rig.flinch or {},
		stand = data.stand * (size or 1),
		jointed = false,
		squash = ONE,
		lite = false,
		worn = {},
		eyes = {},
		lit = 0,
		wide = 1,
		lidded = false,
	}
	if MobBody.ready(kind) then
		body.jointed = true
		for _, spec in rig.parts do
			local part: BasePart = mesh(spec.mesh) or Instance.new("Part")
			part.Name = spec.name
			part.Size = vector(spec.size, scale)
			if not (part:IsA("MeshPart") and part.TextureID ~= "") then
				part.Color = Color3.fromRGB(spec.color[1], spec.color[2], spec.color[3])
			end
			if spec.material then
				part.Material = (Enum.Material :: any)[spec.material]
			end
			if spec.clear then
				part.Transparency = spec.clear
			end
			if spec.unseen then
				part.Transparency, part.CastShadow = 1, false
			end
			settle(part, folder)
			local tint = (rig :: any).tint
			local look = tint and part:FindFirstChildOfClass("SurfaceAppearance")
			if look then
				-- without the tint it only looks like a grub, without a body nothing is drawn at all
				pcall(function()
					(look :: any).Color = Color3.fromRGB(tint[1], tint[2], tint[3])
				end)
			end
			local turn = spec.turn
			body.pieces[spec.name] = {
				part = part,
				size = part.Size,
				turn = if turn then CFrame.Angles(math.rad(turn[1]), math.rad(turn[2]), math.rad(turn[3])) else nil,
				faded = part.Transparency,
			}
		end
		-- the meshes of a later phase (rig.phase2) hang on the same joints, unseen until a fight shows them
		local later2: { any } = {}
		for name, spec in (rig :: any).phase2 or {} do
			local part = mesh(spec.mesh)
			for _, joint in rig.joints do
				if joint.part1 == name and part then
					local drawn = string.sub(spec.mesh, #kind + 2)
					part.Name, part.Size = drawn, vector(spec.size, scale)
					part.Transparency, part.CastShadow = 1, false
					settle(part, folder)
					body.pieces[drawn] = { part = part, size = part.Size, turn = nil, faded = 1 }
					local other = table.clone(joint :: any)
					other.part1, other.c1 = drawn, spec.c1
					table.insert(later2, other)
				end
			end
		end
		local hide = model:GetAttribute("Hide")
		for _, name in if type(hide) == "string" then string.split(hide, ",") else {} do
			local piece = body.pieces[name]
			if piece then
				piece.faded, piece.part.Transparency, piece.part.CastShadow = 1, 1, false
			end
		end
		-- drawing walks them in order, so each comes after the one it hangs on, however the rig lists them
		local known: { [string]: boolean } = { HumanoidRootPart = true }
		local waiting: { any } = table.clone(rig.joints :: any)
		table.move(later2, 1, #later2, #waiting + 1, waiting)
		while #waiting > 0 do
			local later = {}
			for _, joint in waiting do
				if not known[joint.part0] then
					table.insert(later, joint)
					continue
				end
				known[joint.part1] = true
				table.insert(body.joints, {
					name = joint.name,
					from = joint.part0,
					to = joint.part1,
					c0 = hinge(joint.c0, scale),
					c1 = hinge(joint.c1, scale):Inverse(),
				})
			end
			assert(#later < #waiting, `{kind}: a joint hangs on nothing`)
			waiting = later
		end
		addEyes(body)
		local clothes = if rig.worn then wardrobe(kind) else nil
		for _, source in if clothes then clothes:GetChildren() else {} do
			local part = source:Clone() :: BasePart
			local at = part.CFrame
			settle(part, folder)
			table.insert(body.worn, {
				piece = { part = part, size = part.Size, faded = part.Transparency },
				on = part:GetAttribute("On") :: string,
				at = at,
			})
		end
	else
		standIn(body, data)
	end
	folder.Parent = model
	return body
end

---------------------------------------------------------------- clips

type Track = { times: { number }, frames: { CFrame } }
type Loaded = { joints: { [string]: Track }, root: Track, squash: { times: { number }, sizes: { Vector3 } }? }
local loaded: { [MobClip.Clip]: Loaded } = {}

local function between(times: { number }, frames: { CFrame }, t: number): CFrame
	for i = 2, #times do
		if t <= times[i] then
			local gap = times[i] - times[i - 1]
			return frames[i - 1]:Lerp(frames[i], if gap > 0 then math.clamp((t - times[i - 1]) / gap, 0, 1) else 1)
		end
	end
	return frames[#frames]
end

local function merged(a: { number }, b: { number }): { number }
	local all = table.clone(a)
	table.move(b, 1, #b, #all + 1, all)
	table.sort(all)
	local out: { number } = {}
	for _, t in all do
		if #out == 0 or t - out[#out] > 1e-4 then
			table.insert(out, t)
		end
	end
	return out
end

local function load(clip: MobClip.Clip): Loaded
	local out: Loaded = { joints = {}, root = { times = clip.root.times, frames = {} }, squash = nil }
	for name, track in clip.joints do
		local frames = table.create(#track.values)
		for i, q in track.values do
			frames[i] = CFrame.new(0, 0, 0, q[1], q[2], q[3], q[4])
		end
		local places = clip.at[name]
		if places then
			-- turns and places may be keyed at different times: every time of both gets a frame
			local moves = table.create(#places.values)
			for i, p in places.values do
				moves[i] = CFrame.new(p[1], p[2], p[3])
			end
			local times = merged(track.times, places.times)
			local both = table.create(#times)
			for i, t in times do
				both[i] = CFrame.new(between(places.times, moves, t).Position)
					* between(track.times, frames, t).Rotation
			end
			out.joints[name] = { times = times, frames = both }
		else
			out.joints[name] = { times = track.times, frames = frames }
		end
	end
	for i, p in clip.root.values do
		out.root.frames[i] = CFrame.new(p[1], p[2], p[3])
	end
	if clip.scale then
		local sizes = {}
		for i, s in clip.scale.values do
			sizes[i] = Vector3.new(s[1], s[2], s[3])
		end
		out.squash = { times = clip.scale.times, sizes = sizes }
	end
	loaded[clip] = out
	return out
end

local function at(track: Track, t: number): CFrame
	local a, b, x = Clip.span(track.times, t)
	return if x == 0 then track.frames[a] else track.frames[a]:Lerp(track.frames[b], x)
end

-- one moment of a clip. The travel of the hips is in studs before the scale of the rig
function MobBody.sample(body: Body, clip: MobClip.Clip, t: number): Pose
	local keys = loaded[clip] or load(clip)
	local turns: Turns = {}
	for name, track in keys.joints do
		turns[name] = at(track, t)
	end
	local squash = ONE
	if keys.squash then
		local a, b, x = Clip.span(keys.squash.times, t)
		squash = keys.squash.sizes[a]:Lerp(keys.squash.sizes[b], x)
	end
	local hips = at(keys.root, t).Position * body.scale
	return { turns = turns, root = CFrame.new(hips), squash = squash }
end

-- the same pose with the joints of another clip in place of its own, x is how much of them. Its hips do not count
function MobBody.wear(pose: Pose, clip: MobClip.Clip, t: number, x: number): Pose
	local keys = loaded[clip] or load(clip)
	local turns = table.clone(pose.turns)
	for name, track in keys.joints do
		turns[name] = (turns[name] or CFrame.identity):Lerp(at(track, t), x)
	end
	return { turns = turns, root = pose.root, squash = pose.squash }
end

function MobBody.blend(from: Pose, to: Pose, x: number): Pose
	if x >= 1 then
		return to
	end
	local turns: Turns = {}
	for name, goal in to.turns do
		turns[name] = (from.turns[name] or CFrame.identity):Lerp(goal, x)
	end
	for name, start in from.turns do
		if not turns[name] then
			turns[name] = start:Lerp(CFrame.identity, x)
		end
	end
	return { turns = turns, root = from.root:Lerp(to.root, x), squash = from.squash:Lerp(to.squash, x) }
end

---------------------------------------------------------------- drawing

-- adds where every part belongs to the two lists. foot is the point on the ground under it, facing its way; lean is
-- the jerk of a blow in the space of the body, shared by the joints that bend
function MobBody.place(body: Body, foot: CFrame, pose: Pose, lean: Vector3, parts: { BasePart }, places: { CFrame })
	local squash = pose.squash
	local even = (squash - ONE).Magnitude < 1e-3
	if (squash - body.squash).Magnitude > 2e-3 then
		body.squash = squash
		for _, piece in body.pieces do
			piece.part.Size = piece.size * squash
		end
		for _, one in body.loose do
			one.piece.part.Size = one.piece.size * squash
		end
	end
	local far = lean.Magnitude
	local root = pose.root
	local hangs = CFrame.new(0, body.stand, 0)
	if far > 1e-3 and (not body.jointed or #body.flinch == 0) then
		root = CFrame.fromAxisAngle(lean / far, far) * root
		far = 0
	end
	local function put(piece: Piece, cf: CFrame)
		if not even then
			-- squeezed towards the ground it stands on
			cf = CFrame.new(cf.Position * squash) * cf.Rotation
		end
		cf = foot * cf
		table.insert(parts, piece.part)
		table.insert(places, if piece.turn then cf * piece.turn else cf)
	end
	if not body.jointed then
		for _, one in body.loose do
			put(one.piece, root * hangs * one.at)
		end
		return
	end
	local bend = if far > 1e-3 then CFrame.fromAxisAngle(lean / far, far / #body.flinch) else nil
	local frames: { [string]: CFrame } = { HumanoidRootPart = root * hangs }
	for _, joint in body.joints do
		local turn = pose.turns[joint.name] or CFrame.identity
		if bend and table.find(body.flinch, joint.name) then
			turn = bend * turn
		end
		local cf = frames[joint.from] * joint.c0 * turn * joint.c1
		frames[joint.to] = cf
		put(body.pieces[joint.to], cf)
	end
	for _, one in body.worn do
		put(one.piece, frames[one.on] * one.at)
	end
	if body.lit > 0 then
		for _, eye in body.eyes do
			put(eye.piece, frames[eye.on] * eye.at)
		end
	end
end

-- where one part would be in this pose
function MobBody.whereis(body: Body, foot: CFrame, pose: Pose, name: string): CFrame
	local frames: { [string]: CFrame } = { HumanoidRootPart = pose.root * CFrame.new(0, body.stand, 0) }
	for _, joint in body.joints do
		frames[joint.to] = frames[joint.from] * joint.c0 * (pose.turns[joint.name] or CFrame.identity) * joint.c1
	end
	return foot * frames[name]
end

-- closes the painted eyes with lids in the colour of its fur, where it has any
function MobBody.shut(body: Body)
	local fur = LIDS[body.kind]
	if not fur then
		MobBody.glow(body, 0, 1)
		return
	elseif body.lidded then
		return
	end
	MobBody.glow(body, 1, 1.35)
	body.lidded = true
	for _, eye in body.eyes do
		eye.piece.part.Color, eye.piece.part.Material = fur, Enum.Material.SmoothPlastic
	end
end

-- 0 is as it was built, 1 is gone
function MobBody.fade(body: Body, x: number)
	for _, piece in body.pieces do
		piece.part.Transparency = piece.faded + (1 - piece.faded) * x
	end
	for _, one in body.loose do
		one.piece.part.Transparency = one.piece.faded + (1 - one.piece.faded) * x
	end
	for _, one in body.worn do
		one.piece.part.Transparency = one.piece.faded + (1 - one.piece.faded) * x
	end
	for _, eye in body.eyes do
		eye.piece.part.Transparency = 1 - body.lit * (1 - x)
	end
end

return MobBody
