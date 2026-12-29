--!strict
-- how any body looks in an act of Rules/Act, your own (Acts) or somebody else's (OtherPlayers): the clip over it, what
-- it holds, and its weapon out of the way
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clips = require(Shared.Data.Clips.life) :: any
local Act = require(Shared.Rules.Act)
local Clip = require(Shared.Rules.Clip)
local ActProps = require(script.Parent:WaitForChild("ActProps"))
local ClipPlayer = require(script.Parent:WaitForChild("ClipPlayer"))
local MoveSampler = require(script.Parent:WaitForChild("MoveSampler"))
local Rig = require(script.Parent:WaitForChild("Rig"))

local ActBody = {}

export type Playing = { name: string, time: number, rate: number }
export type Body = {
	char: Model,
	-- the weapon parts that are out of sight, and their lights and glints, to be lit again
	away: { [BasePart]: boolean },
	dimmed: { Instance },
	prop: ActProps.Built?,
	propName: string?,
	-- the arm, chest and head of what was shown last, and how much of it
	arm: Playing?,
	much: number,
}

local ARM = { "Shoulder", "Elbow", "Wrist" }
local IN, OUT = 0.14, 0.18

local function drawn(name: string): any
	return Clips[Act.SPECS[name].clip or name]
end

local clips: { [string]: Clip.Clip } = {}
function ActBody.clip(name: string): Clip.Clip
	local clip = clips[name] or Clip.decode(drawn(name))
	clips[name] = clip
	return clip
end
function ActBody.mark(name: string, what: string): number?
	local marks = drawn(name).marks
	return marks and marks[what]
end
local mark = ActBody.mark

function ActBody.new(char: Model): Body
	return { char = char, away = {}, dimmed = {}, prop = nil, propName = nil, arm = nil, much = 0 }
end

-- how fast a loop runs along with the body
function ActBody.rate(name: string, velocity: Vector3): number
	if name == "swim" then
		return math.clamp(velocity.Magnitude / Clips.swim.speed, 0.5, 1.5)
	elseif name == "climb" then
		return math.clamp(math.abs(velocity.Y) * ActBody.clip("climb").length / Clips.climb.climb, 0.4, 2)
	end
	return 1
end

---------------------------------------------------------------- what he holds, and the weapon that is out of the way

-- what comes out of it, in the hand once it is done
local CATCH: { [string]: string } = {}
for item, name in Act.GATHER do
	CATCH[name] = item
end

local function hold(body: Body, names: { string }, armed: boolean, lefty: boolean)
	local key = if #names > 0 then table.concat(names, " ") else nil
	if body.propName ~= key then
		body.propName = key
		if body.prop then
			body.prop.folder:Destroy()
		end
		body.prop = if key then ActProps.build(body.char, names, armed, lefty) else nil
	end
	if body.prop then
		ActProps.move(body.prop, os.clock())
	end
end

local function putAway(body: Body, which: string?, free: string)
	local away, dimmed = body.away, body.dimmed
	for part in away do
		local weld = part:FindFirstChildOfClass("Weld")
		local hand = weld and weld.Part0
		if not which or (which == "free" and hand and hand.Name ~= free) then
			part.LocalTransparencyModifier = 0
			away[part] = nil
		else
			-- the camera script of Roblox shows a body again whenever something is added to it, a tool in the hand for one
			part.LocalTransparencyModifier = 1
		end
	end
	if not next(away) then
		for _, light in dimmed do
			(light :: any).Enabled = true
		end
		table.clear(dimmed)
	end
	if not which then
		return
	end
	for _, part in body.char:GetChildren() do
		if (part.Name == "Weapon" or part.Name == "Blade") and part:IsA("BasePart") and not away[part] then
			local weld = part:FindFirstChildOfClass("Weld")
			local hand = weld and weld.Part0
			if which == "all" or (hand and hand.Name == free) then
				away[part] = true
				part.LocalTransparencyModifier = 1
				for _, d in part:GetChildren() do
					if (d:IsA("Light") or d:IsA("ParticleEmitter")) and d.Enabled then
						d.Enabled = false
						table.insert(dimmed, d)
					end
				end
			end
		end
	end
end

-- his hands: what he holds for it, and the weapon away. Nothing brings everything back
function ActBody.hands(body: Body, it: Playing?, weapon: string?)
	local left = weapon == "lute"
	local free = if left then "Right" else "Left"
	local spec = if it then Act.SPECS[it.name] else nil
	putAway(body, spec and spec.hides, free .. "Hand")
	local names: { string } = {}
	if it and spec then
		local t, done = it.time, mark(it.name, "done") or math.huge
		if spec.prop and t >= (mark(it.name, "show") or 0) and t < (mark(it.name, "hide") or done) then
			table.insert(names, spec.prop)
		end
		if CATCH[it.name] and t >= done then
			table.insert(names, CATCH[it.name])
		elseif it.name == "fish" and t >= (mark(it.name, "strike") or done) then
			table.insert(names, "netted_fish")
		end
	end
	hold(body, names, spec ~= nil and spec.part == "arm", left)
end

function ActBody.sample(it: Playing, weapon: string?): ClipPlayer.Turns
	local clip = ActBody.clip(it.name)
	local t = if drawn(it.name).loop then it.time % clip.length else math.min(it.time, clip.length)
	local turns = ClipPlayer.sample(clip, t)
	return if weapon == "lute" then MoveSampler.mirror(turns) else turns
end

-- the free arm of what plays, laid over the pose the joints have now, or the pose given
function ActBody.over(
	body: Body,
	rig: Rig.Rig,
	on: Playing?,
	base: ClipPlayer.Turns?,
	weapon: string?,
	dt: number
): ClipPlayer.Turns?
	local want = if on and Act.SPECS[on.name].part == "arm" then on else nil
	if want then
		body.arm = want
	end
	body.much = math.clamp(body.much + (if want then dt / IN else -dt / OUT), 0, 1)
	local it, much = body.arm, body.much
	if much <= 0 or not it then
		body.arm = nil
		return base
	end
	local x = much * much * (3 - 2 * much)
	local turns = ActBody.sample(it, weapon)
	local out: ClipPlayer.Turns = if base then table.clone(base) else {}
	local function before(name: string): CFrame
		return (base and base[name]) or rig.joints[name].instance.Transform
	end
	for _, joint in ARM do
		local name = (if weapon == "lute" then "Right" else "Left") .. joint
		out[name] = before(name):Lerp(turns[name], x)
	end
	for _, name in { "Waist", "Neck" } do
		out[name] = before(name) * CFrame.new():Lerp(turns[name], x)
	end
	return out
end

return ActBody
