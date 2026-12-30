--!strict
-- what the marks of a clip set off around a heavy body: footfalls, dust under its fists, the strokes of the clock in its
-- chest and the stone in its hand. MobView calls step once a frame for everybody it has drawn, after the parts moved
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local MobClip = require(Shared.Rules.MobClip)
local MobClipIndex = require(Shared.Data.MobClipIndex)
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local BossVoice = require(script.Parent:WaitForChild("BossVoice"))
local BossFx = require(script.Parent:WaitForChild("BossFx"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local Steps = require(script.Parent:WaitForChild("Steps"))

export type Moment = {
	id: number,
	body: MobBody.Body,
	clip: string,
	marks: { [string]: number },
	length: number,
	-- seconds into the clip. They run on where a loop starts over
	t: number,
	-- the height of the ground under it
	floor: number,
	-- a finisher moves the body, so its own clip is not what one sees
	held: boolean,
}
type Hand = { part: BasePart, last: Vector3, low: number, puffed: number, skimmed: number }
type Beat = {
	clip: string,
	t: number,
	heavy: boolean,
	hands: { Hand },
	stone: BasePart?,
	heart: BasePart?,
	light: PointLight?,
	ball: BasePart?,
	level: number,
}

local MobBeats = {}
local beats: { [number]: Beat } = {}

-- studs in which a footfall is felt, and in which dust is drawn at all
local FELT, SEEN = 40, 130
local DUST = Color3.fromRGB(172, 158, 134)
local STONE = Color3.fromRGB(112, 104, 94)
local GLOW = Color3.fromRGB(255, 150, 74)
local FEET = { "LeftFoot", "RightFoot" }

MobBeats.STONE = STONE

local function puff(at: Vector3, size: number, count: number)
	if Players.LocalPlayer:GetAttribute("Effects") == false then
		return
	elseif (at - workspace.CurrentCamera.CFrame.Position).Magnitude > SEEN then
		return
	end
	local spot = Instance.new("Attachment")
	spot.WorldPosition = at + Vector3.new(0, 0.2, 0)
	local dust = Instance.new("ParticleEmitter")
	dust.Texture = "rbxasset://textures/particles/smoke_main.dds"
	dust.Color = ColorSequence.new(DUST)
	dust.Transparency = NumberSequence.new(0.5, 1)
	dust.Size = NumberSequence.new(size * 0.35, size)
	dust.Lifetime, dust.Speed = NumberRange.new(0.45, 0.8), NumberRange.new(size * 2, size * 4)
	dust.SpreadAngle, dust.Drag = Vector2.new(78, 78), 5
	dust.Rotation, dust.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-40, 40)
	-- it takes the light of the place, by night it must not shine
	dust.LightInfluence = 1
	dust.Rate = 0
	local own = BossFx.texture("smoke_puff_4x4")
	if own then
		dust.Texture = own
		dust.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		dust.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		dust.Rotation, dust.RotSpeed = NumberRange.new(-10, 10), NumberRange.new(-4, 4)
	end
	dust.Parent = spot
	spot.Parent = workspace.Terrain
	dust:Emit(count)
	Debris:AddItem(spot, 1)
end
MobBeats.puff = puff

-- half the height of a turned box
local function half(part: BasePart): number
	local cf, size = part.CFrame, part.Size / 2
	return math.abs(cf.RightVector.Y) * size.X + math.abs(cf.UpVector.Y) * size.Y + math.abs(cf.LookVector.Y) * size.Z
end

local function footfall(m: Moment, index: number)
	local piece = m.body.pieces[FEET[index]]
	if not piece then
		return
	end
	local foot = piece.part.Position
	local at = Vector3.new(foot.X, m.floor, foot.Z)
	local run = m.clip == "run"
	if not BossVoice.covers(m.body.kind) then
		Sfx.play("footfall", { at = at, volume = if run then 1.2 else 0.9 })
	end
	puff(at, if run then 3.4 else 2.6, if run then 9 else 6)
	local char = Players.LocalPlayer.Character
	if char then
		local near = 1 - (char:GetPivot().Position - at).Magnitude / FELT
		if near > 0 then
			ShoulderCamera.trauma((if run then 0.3 else 0.22) * math.sqrt(near))
		end
	end
end

-- a fist that goes into the ground, turns in it with a blow or tears along close over it
local function fists(beat: Beat, m: Moment, blow: boolean, now: number, dt: number)
	local attack = string.sub(m.clip, 1, 7) == "attack_"
	for _, hand in beat.hands do
		local at = hand.part.Position
		local low = at.Y - half(hand.part) - m.floor
		local speed = (at - hand.last).Magnitude / math.max(dt, 1e-3)
		local under = Vector3.new(at.X, m.floor, at.Z)
		if attack and low < 0.6 and (hand.low >= 0.6 or blow) and now - hand.puffed > 0.15 then
			hand.puffed = now
			puff(under, 5, 16)
		elseif attack and low >= 0.6 and low < 3.2 and speed > 60 and now - hand.skimmed > 0.035 then
			hand.skimmed = now
			puff(under, 3.2, 5)
		end
		hand.last, hand.low = at, low
	end
end

-- the stone it throws: torn out with the mark grab, in the right hand until it flies
function MobBeats.stone(cf: CFrame, across: number): BasePart
	-- the mesh is about 1.65 across at a scale of 1
	local found: BasePart? = Fx.mesh("fx_boulder", cf, across / 1.65, STONE, Enum.Material.Slate)
	if found then
		return found
	end
	local ball = Fx.neon(Vector3.one * across, cf, STONE, Enum.PartType.Ball)
	ball.Material = Enum.Material.Slate
	return ball
end

local function drop(beat: Beat)
	local stone = beat.stone
	if stone then
		beat.stone = nil
		Fx.fade(stone, 0.35, { CFrame = stone.CFrame * CFrame.new(0, -1, 0) })
	end
end

local function carry(beat: Beat, m: Moment)
	local grab, hand = m.marks.grab, m.body.pieces.RightHand
	local over = m.marks.hit1 or m.marks.release
	-- the word that it flies may come a little late
	if not grab or not over or not hand or m.held or m.t < grab or m.t > over + 0.3 then
		drop(beat)
		return
	end
	local size = hand.part.Size
	local across = size.X * 0.85
	local cf = hand.part.CFrame * CFrame.new(0, -size.Y * 0.4 - across * 0.35, 0)
	local stone = beat.stone
	if not stone then
		if m.t > over then
			-- it has flown already
			return
		end
		stone = MobBeats.stone(cf, across)
		beat.stone = stone
	end
	(stone :: BasePart):PivotTo(cf)
end

-- the stone leaves the hand. Whoever draws its flight takes it over
function MobBeats.throw(id: number): BasePart?
	local beat = beats[id]
	local stone = beat and beat.stone
	if stone then
		beat.stone = nil
	end
	return stone
end

local function dim(beat: Beat)
	if beat.ball then
		beat.ball:Destroy()
	end
	beat.ball, beat.light = nil, nil
end

local function heart(beat: Beat, m: Moment, dt: number)
	local part = beat.heart
	if not part then
		return
	end
	local goal = if m.held then 0 else MobClip.beating(m.marks, m.t)
	beat.level += (goal - beat.level) * (1 - math.exp(-dt * (if goal > beat.level then 40 else 12)))
	if beat.level < 0.02 then
		dim(beat)
		return
	end
	if not beat.ball then
		local ball = Fx.neon(Vector3.one, part.CFrame, GLOW, Enum.PartType.Ball)
		local light = Instance.new("PointLight")
		light.Color, light.Shadows, light.Parent = GLOW, false, ball
		beat.ball, beat.light = ball, light
	end
	local ball, light = beat.ball :: BasePart, beat.light :: PointLight
	local wide = math.max(part.Size.X, part.Size.Y, part.Size.Z)
	ball.Size = Vector3.one * wide * (0.95 + 0.25 * beat.level)
	ball.CFrame = part.CFrame
	ball.Transparency = 0.92 - 0.5 * beat.level
	-- short and close, it lights his own chest and not the court
	light.Range, light.Brightness = 7 + 7 * beat.level, 2.2 * beat.level
end

function MobBeats.step(m: Moment, now: number, dt: number)
	BossVoice.step(m, now)
	local beat = beats[m.id]
	if not beat then
		local walk = MobClipIndex.get(m.body.kind, "walk")
		local pieces = m.body.pieces
		local core = pieces.Heart
		beat = {
			clip = "",
			t = 0,
			heavy = walk ~= nil and walk.marks.step1 ~= nil,
			hands = {},
			stone = nil,
			heart = if core then core.part else nil,
			light = nil,
			ball = nil,
			level = 0,
		}
		for _, name in { "LeftHand", "RightHand" } do
			local piece = pieces[name]
			if piece then
				table.insert(
					beat.hands,
					{ part = piece.part, last = piece.part.Position, low = 9, puffed = 0, skimmed = 0 }
				)
			end
		end
		beats[m.id] = beat
	end
	BossFx.step(m, now, dt)
	if not beat.heavy then
		local left, right = m.body.pieces.LeftFoot, m.body.pieces.RightFoot
		local quiet = m.held or BossVoice.covers(m.body.kind)
		if left and right and not quiet and (m.clip == "walk" or m.clip == "run") then
			Steps.mob(m.body.folder, left.part, right.part, m.floor, dt)
		end
		return
	end
	local from = if beat.clip == m.clip and m.t >= beat.t then beat.t else m.t
	beat.clip, beat.t = m.clip, m.t
	local blow = false
	if not m.held then
		for _, name in MobClip.beats(m.marks, m.clip, m.length, from, m.t) do
			local what, index = string.match(name, "^(%a+)(%d+)$")
			if what == "step" then
				footfall(m, tonumber(index) :: number)
			elseif what == "stroke" and beat.heart and not BossVoice.covers(m.body.kind) then
				Sfx.play("toll", { at = beat.heart, pitch = MobClip.toll(tonumber(index) :: number) })
			elseif what == "hit" then
				blow = true
			end
		end
		if not BossFx.covers(m.body.kind) then
			fists(beat, m, blow, now, dt)
		end
	end
	carry(beat, m)
	heart(beat, m, dt)
end

function MobBeats.forget(id: number)
	BossVoice.forget(id)
	BossFx.forget(id)
	local beat = beats[id]
	if beat then
		if beat.stone then
			beat.stone:Destroy()
		end
		dim(beat)
		beats[id] = nil
	end
end

return MobBeats
