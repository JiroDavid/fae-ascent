--!strict
-- what the marks of a clip set off around somebody with a sword (Mobs.Duel): the glint before a blow, the ribbon of the
-- blade, dust under his feet and where he comes down. MobView calls step once a frame after the parts have moved
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local BladePath = require(Shared.Rules.BladePath)
local MobClip = require(Shared.Rules.MobClip)
local BladeTrail = require(script.Parent:WaitForChild("BladeTrail"))
local BossVoice = require(script.Parent:WaitForChild("BossVoice"))
local BossFx = require(script.Parent:WaitForChild("BossFx"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

type Steel = {
	clip: string,
	t: number,
	foot: CFrame,
	edge: BasePart?,
	at: CFrame,
	ribbon: BladeTrail.Ribbon?,
	tip: Vector3?,
}

local MobSteel = {}
local all: { [number]: Steel } = {}

local DUST, SPARK = Color3.fromRGB(150, 136, 114), Color3.fromRGB(255, 214, 150)
local SEEN = 110

local function shut(one: Steel)
	if one.ribbon then
		BladeTrail.shut(one.ribbon)
		one.ribbon, one.tip = nil, nil
	end
end

local function tipOf(one: Steel): Vector3
	local edge = one.edge
	return if edge then (edge.CFrame * CFrame.new(0, 0, -edge.Size.Z / 2)).Position else one.foot.Position
end

local function ground(at: Vector3, floor: number): Vector3
	return Vector3.new(at.X, floor, at.Z)
end

local function happens(one: Steel, body: MobBody.Body, what: string, index: number, attack: boolean)
	local floor = one.foot.Position.Y
	if BossFx.covers(body.kind) then
		-- their glints and blows are drawn there
		return
	end
	if what == "foot" then
		local leg = body.pieces[if index == 1 then "RightLeg" else "LeftLeg"]
			or body.pieces[if index == 1 then "RL" else "LL"]
		if leg and one.clip == "run" then
			Fx.dust(ground((leg.part.CFrame * CFrame.new(0, -1, 0)).Position, floor), 1.6, DUST, 0.4, 2)
		end
	elseif what == "glint" then
		Fx.burstStar(tipOf(one), 2.2, Color3.fromRGB(226, 232, 244), 0.16)
	elseif what == "hit" and attack then
		-- the foot he puts his weight on
		local leg = body.pieces.LeftLeg or body.pieces.LL
		if leg then
			Fx.dust(ground((leg.part.CFrame * CFrame.new(0, -1, 0)).Position, floor), 2.6, DUST, 0.5, 4)
		end
	elseif what == "slam" then
		local trunk = body.pieces.UpperTorso or body.pieces.Torso
		local at = if attack or not trunk then tipOf(one) else trunk.part.Position
		at = ground(at, floor)
		Fx.dust(at, if attack then 5 else 4, DUST, 0.6, if attack then 8 else 6)
		if attack then
			Fx.sparks(at + Vector3.new(0, 0.3, 0), SPARK, 12, 22)
			Fx.burstStar(at + Vector3.new(0, 0.5, 0), 3.4, SPARK, 0.12)
		end
		if not BossVoice.covers(body.kind) then
			Sfx.play("slam", { at = at, volume = if attack then 0.7 else 0.5 })
		end
	end
end

-- the windows in which the blade cuts: trail_on to trail_off, trail_on2 to trail_off2 and so on
local function cutting(marks: { [string]: number }, t: number): number?
	for i = 1, 3 do
		local n = if i == 1 then "" else tostring(i)
		local on, off = marks[`trail_on{n}`], marks[`trail_off{n}`]
		if on and off and t >= on and t <= off + 0.02 then
			return on
		end
	end
	return nil
end

function MobSteel.step(id: number, body: MobBody.Body, name: string, clip: MobClip.Clip?, t: number, foot: CFrame)
	local one = all[id]
	if not one then
		one = { clip = "", t = 0, foot = foot, edge = nil, at = CFrame.identity, ribbon = nil, tip = nil }
		for _, worn in body.worn do
			if worn.piece.part.Name == "Edge" then
				one.edge, one.at = worn.piece.part, worn.at
			end
		end
		-- the road band's swords are parts of the rig, the point at the front end
		if not one.edge and body.pieces.Sword then
			one.edge = body.pieces.Sword.part
		end
		all[id] = one
	end
	local same = one.clip == name and t >= one.t
	local from, before = if same then one.t else t, if same then one.foot else foot
	one.clip, one.t, one.foot = name, t, foot
	if not clip or (foot.Position - workspace.CurrentCamera.CFrame.Position).Magnitude > SEEN then
		shut(one)
		return
	end
	local attack = string.sub(name, 1, 7) == "attack_"
	for _, mark in MobClip.beats(clip.marks, name, clip.length, from, t) do
		local what, index = string.match(mark, "^(%a+)(%d+)$")
		if what then
			happens(one, body, what, tonumber(index) :: number, attack)
		end
	end
	local edge = one.edge
	local on = if edge then cutting(clip.marks, t) else nil
	if not on or not edge then
		shut(one)
		return
	end
	local ribbon = one.ribbon
	if not ribbon then
		ribbon = BladeTrail.open(edge, nil, false)
		one.ribbon, one.tip = ribbon, nil
		if not BossVoice.covers(body.kind) then
			Sfx.play(if attack then "swing_medium" else "swing_light", { at = edge })
		end
	end
	local start = math.max(from, on)
	if t <= start then
		return
	end
	local size = edge.Size.Z
	for _, moment in BladePath.times(start, t, BladePath.STEP) do
		local x = (moment - from) / math.max(t - from, 1e-6)
		local at = MobBody.whereis(body, before:Lerp(foot, x), MobBody.sample(body, clip, moment), "Sword") * one.at
		local point = (at * CFrame.new(0, 0, -size / 2)).Position
		local last = one.tip
		local speed = if last then (point - last).Magnitude / BladePath.STEP else 60
		BladeTrail.add(ribbon :: BladeTrail.Ribbon, at, size, t - moment, speed)
		one.tip = point
	end
end

-- a blow of the player rings off the flat of the blade
function MobSteel.parry(id: number, from: Vector3)
	local one = all[id]
	local edge = one and one.edge
	if not edge then
		return
	end
	local way = (from - edge.Position) * Vector3.new(1, 0, 1)
	local at = edge.Position + (if way.Magnitude > 0.1 then way.Unit * 0.5 else Vector3.zero)
	Fx.burstStar(at, 5, SPARK, 0.14)
	Fx.sparks(at, SPARK, 22, 34)
	Fx.dust(one.foot.Position, 2.4, DUST, 0.45, 4)
	Sfx.play("block_perfect", { at = at, volume = 0.7 })
end

function MobSteel.forget(id: number)
	local one = all[id]
	if one then
		shut(one)
		all[id] = nil
	end
end

return MobSteel
