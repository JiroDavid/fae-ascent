--!strict
-- what belongs to the things an enemy does at home (Data/HomeLife) besides its clip: the drum, the sparks of a blade
-- being ground, dirt and mud, and the blade the wendigo takes off its cord and hangs up again. MobView calls step once
-- a frame for everybody it has drawn, after the parts moved
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local MobClip = require(ReplicatedStorage:WaitForChild("Shared").Rules.MobClip)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local MobBeats = require(script.Parent:WaitForChild("MobBeats"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

type Blade = { part: BasePart, cord: Part, held: boolean }
type Life = { clip: string, t: number, blade: Blade? }

local MobHome = {}
local lives: { [number]: Life } = {}

local SEEN = 110
local HOT = Color3.fromRGB(255, 190, 104)
local CORD = Color3.fromRGB(96, 84, 68)
-- the cord a blade hangs on, and the height of a hand over the ground from which on it hangs straight down
local CORD_LONG = 2.3
local HIGH = 8.5

local function part(m: MobBeats.Moment, name: string): BasePart?
	local piece = m.body.pieces[name]
	return piece and piece.part
end

-- the end of a long part that is further from the hand
local function far(club: BasePart, hand: BasePart?): Vector3
	local size = club.Size
	local along = if size.Y >= size.X and size.Y >= size.Z
		then club.CFrame.UpVector * size.Y
		elseif size.Z >= size.X then club.CFrame.LookVector * size.Z
		else club.CFrame.RightVector * size.X
	local a, b = club.Position + along * 0.42, club.Position - along * 0.42
	return if hand and (a - hand.Position).Magnitude < (b - hand.Position).Magnitude then b else a
end

local function beat(m: MobBeats.Moment, what: string)
	local head, body = part(m, "Head"), m.body
	local function low(at: Vector3): Vector3
		return Vector3.new(at.X, m.floor, at.Z)
	end
	if what == "howl" and head then
		Sfx.play("voice_attack", { at = head, kind = body.kind, pitch = 0.62, volume = 1.3 })
	elseif what == "dirt" and head then
		MobBeats.puff(low(head.Position + head.CFrame.LookVector * 0.8), 1.8, 6)
	elseif what == "mud" then
		local chest = part(m, "Chest")
		if chest then
			MobBeats.puff(low(chest.Position), 2.4, 5)
		end
	elseif what == "bark" then
		local chest = part(m, "Chest")
		if chest then
			MobBeats.puff(chest.Position + chest.CFrame.RightVector * chest.Size.X * 0.5, 1.2, 4)
		end
	elseif what == "splash" then
		local jelly = part(m, "Body")
		if jelly then
			Fx.wisps(low(jelly.Position), MobBody.colour(body.kind), 8, 1.4, 2)
			Sfx.play("shot", { at = jelly, volume = 0.5, pitch = 0.8 })
		end
	else
		local club = part(m, "Club")
		if not club then
			return
		end
		local at = far(club, part(m, "RightHand"))
		if what == "drum" then
			Sfx.play("slam", { at = at, volume = 0.6, pitch = 1.25 })
		elseif what == "grind" then
			Fx.sparks(at, HOT, 6, 9)
			Sfx.play("deflect", { at = at, volume = 0.22, pitch = 0.8 })
		end
	end
end

local function forge(): Blade?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local held = meshes and meshes:FindFirstChild("HeldWeapons")
	local mesh = held and held:FindFirstChild("HW_blade_iron")
	if not mesh or not mesh:IsA("BasePart") then
		return nil
	end
	local blade = mesh:Clone()
	blade.Anchored, blade.CanCollide, blade.CanTouch, blade.CanQuery = true, false, false, false
	blade.Parent = workspace
	local cord = Instance.new("Part")
	cord.Anchored, cord.CanCollide, cord.CanTouch, cord.CanQuery = true, false, false, false
	cord.Size, cord.Color, cord.Material = Vector3.new(0.09, CORD_LONG, 0.09), CORD, Enum.Material.Fabric
	cord.Parent = workspace
	return { part = blade, cord = cord, held = false }
end

local function drop(life: Life)
	local blade = life.blade
	if blade then
		life.blade = nil
		Fx.fade(blade.cord, 0.2, {})
		Fx.fade(blade.part, 0.5, { CFrame = blade.part.CFrame * CFrame.new(0, 0, -3) })
	end
end

-- it dangles from the fingers and stays where they let go of it
local function carry(life: Life, m: MobBeats.Moment, now: number)
	local hand, take, give = part(m, "RightHand"), m.marks.take, m.marks.give
	if m.clip ~= "home_hang" or not hand or not take or not give then
		if life.blade and life.blade.held then
			drop(life)
		end
		return
	end
	local t = MobClip.at(m.clip, m.length, m.t)
	local held = t >= take and t <= give
	local blade = life.blade
	if not blade then
		if t > give then
			-- the hand is somewhere else by now
			return
		end
		blade = forge()
		life.blade = blade
		if not blade then
			return
		end
	elseif not held and not blade.held then
		return
	end
	local one = blade :: Blade
	one.held = held
	local top = hand.Position
	-- the higher the hand, the more it hangs. Lower down it lies across in front of the face
	local chest = part(m, "UpperTorso")
	local across = if chest then -chest.CFrame.RightVector else Vector3.xAxis
	across = (across * Vector3.new(1, 0, 1)).Unit
	local x = math.clamp((HIGH - (top.Y - m.floor)) / 2.5, 0, 1)
	local way = Vector3.new(0, -1, 0)
		:Lerp(across + Vector3.new(0, 0.35 + math.sin(now * 0.9) * 0.06, 0), x * x * (3 - 2 * x))
	-- the point of the mesh is its front, its grip is in the hand
	one.part.CFrame = CFrame.lookAlong(top + way.Unit * one.part.Size.Z * 0.42, way, across:Cross(Vector3.yAxis))
	one.cord.CFrame = CFrame.new(top + Vector3.new(0, CORD_LONG / 2, 0))
	one.cord.Transparency = if x > 0 then 1 else 0
end

function MobHome.step(m: MobBeats.Moment, now: number)
	local life = lives[m.id]
	if not life then
		life = { clip = "", t = 0, blade = nil }
		lives[m.id] = life
	end
	local from = if life.clip == m.clip and m.t >= life.t then life.t else m.t
	life.clip, life.t = m.clip, m.t
	if m.held then
		drop(life)
		return
	end
	if m.clip == "leap" or string.sub(m.clip, 1, 5) == "home_" or string.sub(m.clip, 1, 3) == "up_" then
		local chest = m.body.pieces[next(m.body.pieces) :: string]
		local near = chest
			and (chest.part.Position - workspace.CurrentCamera.CFrame.Position).Magnitude < SEEN
			and Players.LocalPlayer:GetAttribute("Effects") ~= false
		for _, name in if near then MobClip.beats(m.marks, m.clip, m.length, from, m.t) else {} do
			beat(m, string.match(name, "^%a+") :: string)
		end
	end
	carry(life, m, now)
end

function MobHome.forget(id: number)
	local life = lives[id]
	if life then
		if life.blade then
			life.blade.part:Destroy()
			life.blade.cord:Destroy()
		end
		lives[id] = nil
	end
end

return MobHome
