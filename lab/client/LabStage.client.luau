--!strict
-- lab only: one creature alone on a clear floor, playing its clips with the code that draws mobs in the game (MobBody,
-- MobBeats, MobClip), before it has a fight on the server. Attributes on Workspace, from either view:
--   LabStage       kind ("red_cradle"), "" puts it away
--   LabClip        a clip, "all" for every one in turn, "" is idle. Loops go on, the others hold and give way to idle
--   LabStageSpeed  1 is game speed, 0.25 a quarter of it
--   LabRepeat      true plays a clip that does not loop again and again
--   LabPhase       2 and up lays the clip phaseN over everything, as the fight does
--   LabHide        parts not drawn, "Head,BandUpper"
-- It is drawn where you are sent; walk round it. Nothing here moves it over the floor: a lunge is the server's part
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Creatures = require(Shared.Data.Creatures)
local MobClip = require(Shared.Rules.MobClip)
local MobClipIndex = require(Shared.Data.MobClipIndex)
local MobRigIndex = require(Shared.Data.MobRigIndex)
local Mobs = require(Shared.Data.Mobs)
local MobBeats = require(script.Parent:WaitForChild("MobBeats"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))

-- far from everything that fights
local AT = CFrame.new(-420, 0, -40)
local HOLD, BLEND, QUICK = 1.2, 0.16, 0.06
local ORDER = {
	"idle",
	"walk",
	"run",
	"turn",
	"alert",
	"wake",
	"roar",
	"attack",
	"hit",
	"stagger",
	"kneel",
	"rise",
	"downed",
	"phase",
	"finisher",
	"victim",
	"death",
}

type Stage = {
	kind: string,
	body: MobBody.Body,
	folder: Folder,
	text: TextLabel,
	clip: string,
	t: number,
	pose: MobBody.Pose?,
	from: MobBody.Pose?,
	since: number,
	blend: number,
	queue: { string },
	index: number,
	heard: string,
	beat: MobBeats.Moment,
	blocks: boolean,
}
local stage: Stage? = nil

local function attribute(name: string): any
	return workspace:GetAttribute(name)
end

-- the lowest corner of the rest pose, for a kind that has no height written down yet
local function height(kind: string): number
	local known = Creatures[kind]
	if Mobs[kind] then
		return Mobs[kind].stand
	elseif known then
		return known.stand
	end
	local rig = MobRigIndex[kind]
	local function at(c: { number }): CFrame
		return CFrame.new(c[1], c[2], c[3])
			* CFrame.Angles(math.rad(c[4] or 0), math.rad(c[5] or 0), math.rad(c[6] or 0))
	end
	local places: { [string]: CFrame } = { HumanoidRootPart = CFrame.identity }
	for _, joint in rig.joints do
		places[joint.part1] = (places[joint.part0] or CFrame.identity) * at(joint.c0) * at(joint.c1):Inverse()
	end
	local low = 0
	for _, part in rig.parts do
		local place = places[part.name]
		if place and not part.unseen then
			local _, _, _, _, _, _, a, b, c = place:GetComponents()
			local half = (math.abs(a) * part.size[1] + math.abs(b) * part.size[2] + math.abs(c) * part.size[3]) / 2
			low = math.min(low, place.Y - half)
		end
	end
	return -low * (rig.scale or 1)
end

-- MobBody asks Data/Mobs and the rig. Both are tables of this screen only, so the stage may fill what is missing
local function prepare(kind: string): boolean
	if not Mobs[kind] then
		(Mobs :: any)[kind] = { stand = height(kind), radius = 3, height = 10, attacks = {} }
	end
	if MobBody.ready(kind) then
		return false
	end
	-- its meshes are not in the place yet: blocks of their sizes and colours move the same way
	local rig = table.clone(MobRigIndex[kind])
	rig.worn = nil
	rig.parts = {}
	for i, part in MobRigIndex[kind].parts do
		local own = table.clone(part)
		own.mesh = nil
		rig.parts[i] = own
	end
	MobRigIndex[kind] = rig
	return true
end

local function clear()
	if stage then
		MobBeats.forget(-1)
		stage.body.folder:Destroy()
		stage.folder:Destroy()
		stage = nil
	end
end

local function slab(folder: Folder, size: Vector3, at: CFrame, color: Color3): Part
	local part = Instance.new("Part")
	part.Size, part.CFrame, part.Color = size, at, color
	part.Anchored, part.Material = true, Enum.Material.Slate
	part.Parent = folder
	return part
end

local function names(kind: string): { string }
	local out = {}
	for name in MobClipIndex.raw[kind] or {} do
		table.insert(out, name)
	end
	local function rank(name: string): number
		for i, start in ORDER do
			if string.sub(name, 1, #start) == start then
				return i
			end
		end
		return #ORDER + 1
	end
	table.sort(out, function(a: string, b: string): boolean
		local x, y = rank(a), rank(b)
		return if x == y then a < b else x < y
	end)
	return out
end

local function has(name: string): boolean
	return stage ~= nil and MobClipIndex.has(stage.kind, name)
end

local function play(name: string)
	local s = stage
	if not s then
		return
	end
	s.from, s.since, s.blend = s.pose, 0, if name == "idle" then BLEND else QUICK
	s.clip, s.t, s.heard = name, 0, ""
end

local function choose()
	local s = stage
	if not s then
		return
	end
	local wanted = attribute("LabClip")
	table.clear(s.queue)
	s.index = 0
	if wanted == "all" then
		s.queue = names(s.kind)
		s.index = 1
		play(s.queue[1] or "")
	elseif type(wanted) == "string" and has(wanted) then
		play(wanted)
	else
		if type(wanted) == "string" and wanted ~= "" then
			warn(`LabStage: {s.kind} has no clip {wanted}. It has: {table.concat(names(s.kind), " ")}`)
		end
		play("idle")
	end
end

local function hide()
	local s = stage
	if not s then
		return
	end
	local gone = {}
	for name in string.gmatch(tostring(attribute("LabHide") or ""), "[%w_]+") do
		gone[name] = true
		if not s.body.pieces[name] then
			warn(`LabStage: {s.kind} has no part {name}`)
		end
	end
	for name, piece in s.body.pieces do
		piece.part.Transparency = if gone[name] then 1 else piece.faded
	end
end

local function show()
	clear()
	local kind = attribute("LabStage")
	if type(kind) ~= "string" or kind == "" then
		return
	elseif not MobRigIndex[kind] then
		warn(`LabStage: no rig for {kind}`)
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "LabStage"
	slab(folder, Vector3.new(120, 1, 120), AT * CFrame.new(0, -0.5, 0), Color3.fromRGB(112, 108, 102))
	-- a player's height for scale
	slab(folder, Vector3.new(2, 5, 1), AT * CFrame.new(-14, 2.5, 0), Color3.fromRGB(150, 152, 160))
	local post = slab(folder, Vector3.new(0.4, 3, 0.4), AT * CFrame.new(12, 1.5, -6), Color3.fromRGB(70, 56, 44))
	local gui = Instance.new("BillboardGui")
	gui.Size, gui.StudsOffset, gui.MaxDistance = UDim2.fromScale(12, 4), Vector3.new(0, 3.6, 0), 160
	local text = Instance.new("TextLabel")
	text.Size, text.BackgroundTransparency, text.TextScaled = UDim2.fromScale(1, 1), 1, true
	text.Font, text.TextColor3, text.TextStrokeTransparency = Enum.Font.Oswald, Color3.fromRGB(238, 230, 212), 0.3
	text.Parent, gui.Parent = gui, post
	folder.Parent = workspace
	local blocks = prepare(kind)
	local model = Instance.new("Model")
	model.Name = kind
	model.Parent = folder
	local body = MobBody.new(kind, model)
	stage = {
		kind = kind,
		body = body,
		folder = folder,
		text = text,
		clip = "",
		t = 0,
		pose = nil,
		from = nil,
		since = 0,
		blend = BLEND,
		queue = {},
		index = 0,
		heard = "",
		beat = { id = -1, body = body, clip = "", marks = {}, length = 0, t = 0, floor = AT.Y, held = false },
		blocks = blocks,
	}
	choose()
	hide()
	-- it faces -Z, so you are put there looking at it
	local character = Players.LocalPlayer.Character
	if character then
		character:PivotTo(CFrame.lookAt((AT * CFrame.new(0, 4, -34)).Position, (AT * CFrame.new(0, 4, 0)).Position))
	end
end

local function step(dt: number)
	local s = stage
	if not s then
		return
	end
	local speed = tonumber(attribute("LabStageSpeed")) or 1
	s.t += dt * speed
	s.since += dt * speed
	local raw = MobClipIndex.raw[s.kind] and MobClipIndex.raw[s.kind][s.clip]
	local clip = MobClipIndex.get(s.kind, s.clip)
	local looping = raw ~= nil and MobClip.at(s.clip, raw.length, raw.length * 1.5) < raw.length * 0.75
	if raw then
		if s.index > 0 then
			-- in a run of all, a loop goes round twice and is looked at for three seconds at least
			local enough = if looping then math.max(raw.length * 2, 3) else raw.length + HOLD * 0.7
			if s.t > enough then
				s.index = s.index % #s.queue + 1
				play(s.queue[s.index])
				return
			end
		elseif not looping and s.t > raw.length + HOLD then
			play(if attribute("LabRepeat") then s.clip elseif s.clip == "idle" then s.clip else "idle")
			return
		end
	end
	local pose: MobBody.Pose = if clip
		then MobBody.sample(s.body, clip, MobClip.at(s.clip, clip.length, s.t))
		else { turns = {}, root = CFrame.identity, squash = Vector3.one }
	local phase = tonumber(attribute("LabPhase")) or 1
	local dress = if clip and clip.marks.own then nil else MobClip.dress(phase, has)
	local over = dress and MobClipIndex.get(s.kind, dress)
	if dress and over then
		pose = MobBody.wear(pose, over, MobClip.at(dress, over.length, s.t), 1)
	end
	if s.from and s.since < s.blend then
		local x = s.since / s.blend
		pose = MobBody.blend(s.from, pose, x * x * (3 - 2 * x))
	end
	s.pose = pose
	local parts: { BasePart }, places: { CFrame } = {}, {}
	MobBody.place(s.body, AT, pose, Vector3.zero, parts, places)
	workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)

	local marks = if clip then clip.marks else {}
	local length = if clip then clip.length else 0
	s.beat.clip, s.beat.marks, s.beat.length, s.beat.t = s.clip, marks, length, s.t
	MobBeats.step(s.beat, workspace:GetServerTimeNow(), dt)
	-- the last mark passed, so a blow can be read off the sign
	local last = -1
	local now = MobClip.at(s.clip, length, s.t)
	s.heard = ""
	for mark, at in marks do
		if at <= now and at > last and mark ~= "stride" and mark ~= "own" then
			last, s.heard = at, mark
		end
	end
	local note = if not clip then "no clips yet" elseif s.blocks then "blocks: meshes not in the place" else ""
	s.text.Text = `{s.kind}: {s.clip}\n{string.format("%.2f / %.2f s", now, length)}  {s.heard}\n{note}`
end

workspace:GetAttributeChangedSignal("LabStage"):Connect(show)
workspace:GetAttributeChangedSignal("LabClip"):Connect(choose)
workspace:GetAttributeChangedSignal("LabHide"):Connect(hide)
RunService.PreRender:Connect(step)
-- the meshes come after the script
task.defer(function()
	local meshes = ReplicatedStorage:WaitForChild("Meshes", 10)
	if meshes then
		meshes:WaitForChild("Mobs", 10)
	end
	show()
end)
