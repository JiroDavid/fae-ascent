--!strict
-- plays a clip of Data/Clips on a body: samples it, lets the legs walk under it, blends in and out and writes the joints
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clip = require(Shared.Rules.Clip)
local Rig = require(script.Parent:WaitForChild("Rig"))

export type Turns = { [string]: CFrame }
-- what was last written to a body. The Animator overwrites Transform every frame, so blending has to start from this
export type Worn = { turns: Turns, at: number }

type Track = { times: { number }, frames: { CFrame } }
type Loaded = { joints: { [string]: Track }, root: Track }

local LEGS = { "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle" }

local ClipPlayer = {}
local loaded: { [Clip.Clip]: Loaded } = {}

local function load(clip: Clip.Clip): Loaded
	local out: Loaded = { joints = {}, root = { times = clip.root.times, frames = {} } }
	for name, track in clip.joints do
		local frames = table.create(#track.values)
		for i, q in track.values do
			frames[i] = CFrame.new(0, 0, 0, q[1], q[2], q[3], q[4])
		end
		out.joints[name] = { times = track.times, frames = frames }
	end
	for i, p in clip.root.values do
		out.root.frames[i] = CFrame.new(p[1], p[2], p[3])
	end
	return out
end

local function at(track: Track, t: number): CFrame
	local a, b, x = Clip.span(track.times, t)
	return if x == 0 then track.frames[a] else track.frames[a]:Lerp(track.frames[b], x)
end

function ClipPlayer.sample(clip: Clip.Clip, t: number): Turns
	local clips = loaded[clip]
	if not clips then
		clips = load(clip)
		loaded[clip] = clips
	end
	local out: Turns = {}
	for name, track in clips.joints do
		out[name] = at(track, t)
	end
	out.Root = at(clips.root, t) * out.Root
	return out
end

-- hands the legs over to walking: 0 keeps the clip, 1 walks. The chest keeps facing where the clip wants it
function ClipPlayer.walk(out: Turns, base: Turns, share: number)
	if share <= 0 then
		return
	end
	local chest = out.Root.Rotation * out.Waist
	out.Root = out.Root:Lerp(base.Root, share)
	out.Waist = out.Root.Rotation:Inverse() * chest
	for _, name in LEGS do
		out[name] = out[name]:Lerp(base[name], share)
	end
end

function ClipPlayer.blend(from: Turns, to: Turns, x: number): Turns
	if x >= 1 then
		return to
	end
	local out: Turns = {}
	for name, goal in to do
		local start = from[name]
		out[name] = if start then start:Lerp(goal, x) else goal
	end
	return out
end

function ClipPlayer.worn(): Worn
	return { turns = {}, at = -math.huge }
end

function ClipPlayer.write(rig: Rig.Rig, worn: Worn, out: Turns)
	for name, cf in out do
		rig.joints[name].instance.Transform = cf
		worn.turns[name] = cf
	end
	worn.at = os.clock()
end

-- what the body looked like a moment ago, nothing when somebody else posed it since
function ClipPlayer.snapshot(worn: Worn): Turns?
	return if os.clock() - worn.at < 0.1 then table.clone(worn.turns) else nil
end

return ClipPlayer
