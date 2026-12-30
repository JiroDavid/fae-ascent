--!strict
-- the roots of the forest bosses: they break out along the whole lane of a blow the moment it lands, stand and sink
-- again. client/MobWarn calls it with the place of the mark, so they come up where it lay. The run of roots is a piece
-- of the infected forest (server/Map/InfectedBuild.share), the spikes are thorns of the skill kit; without the first
-- there are more of the second
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local FxMesh = require(Shared.FxMesh)
local Enemy = require(Shared.Rules.Enemy)
local Mobs = require(Shared.Data.Mobs)
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local GroundMark = require(script.Parent:WaitForChild("GroundMark"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))

local BARK, DARK = Color3.fromRGB(82, 58, 40), Color3.fromRGB(48, 38, 32)
-- seconds in which the lane opens from end to end, one piece comes up, all stand, and sink
local OPENS, RISES, STANDS, SINKS = 0.1, 0.07, 0.42, 0.35
local DEEP = 3.2
-- studs of a lane one run of roots covers, and the size it was modelled in
local PIECE, LONG, WIDE = 8, 12, 5
-- parts kept for the next lane, by what they are
local MOST = 60

type Part = { kind: string, part: BasePart, at: CFrame, up: Vector3, from: number }

local RootLane = {}
local active: { Part } = {}
local idle: { [string]: { BasePart } } = {}
local kept = 0
local holder: Folder? = nil
local running: RBXScriptConnection? = nil

local function home(): Folder
	local found = holder
	if found and found.Parent then
		return found
	end
	local made = Instance.new("Folder")
	made.Name = "RootLanes"
	made.Parent = workspace
	holder = made
	return made
end

local function template(name: string): MeshPart?
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local roots = meshes and meshes:FindFirstChild("Roots")
	local found = roots and roots:FindFirstChild(name)
	return if found and found:IsA("MeshPart") then found else nil
end

local function take(kind: string): BasePart?
	local spare = idle[kind]
	local part = spare and table.remove(spare)
	if part then
		kept -= 1
		return part
	end
	local made: BasePart?
	if kind == "thorn" then
		made = FxMesh.make("fx2_thorn", CFrame.identity, 1, BARK, Enum.Material.Wood, home())
	else
		local from = template(kind)
		made = if from then from:Clone() else nil
	end
	if made then
		made.Anchored, made.CanCollide, made.CanTouch, made.CanQuery = true, false, false, false
		made.CastShadow = false
		made.Parent = home()
	end
	return made
end

local function give(one: Part)
	if kept >= MOST or not one.part.Parent then
		one.part:Destroy()
		return
	end
	one.part.CFrame = CFrame.new(0, -400, 0)
	idle[one.kind] = idle[one.kind] or {}
	table.insert(idle[one.kind], one.part)
	kept += 1
end

local function step()
	local now = os.clock()
	for i = #active, 1, -1 do
		local one = active[i]
		local t = now - one.from
		if t > RISES + STANDS + SINKS then
			active[i] = active[#active]
			active[#active] = nil
			give(one)
			continue
		end
		local down = if t < 0
			then 1
			elseif t < RISES then (1 - t / RISES) ^ 2
			else math.clamp((t - RISES - STANDS) / SINKS, 0, 1) ^ 2
		one.part.CFrame = one.at - one.up * down * DEEP
	end
	if #active == 0 and running then
		running:Disconnect()
		running = nil
	end
end

local function put(kind: string, at: CFrame, size: Vector3, up: Vector3, from: number)
	local part = take(kind)
	if part then
		part.Size = size
		part.CFrame = at - up * DEEP
		table.insert(active, { kind = kind, part = part, at = at, up = up, from = from })
	end
end

-- one line of roots over the ground from a to b, half studs to each side
local function lane(a: Vector3, b: Vector3, half: number, rich: boolean)
	local far = (b - a).Magnitude
	local count = math.max(math.round(far / PIECE), 1)
	local bark, growth = template("VeinRunC_bark_a"), template("VeinRunC_growth_a")
	local now = os.clock()
	local before = GroundMark.floor(a)
	for i = 1, count do
		local after = GroundMark.floor(a:Lerp(b, i / count))
		local long = (after - before).Magnitude
		if long < 0.1 then
			continue
		end
		local along = CFrame.lookAt((before + after) / 2, after)
		local up, from = along.UpVector, now + OPENS * (i - 1) / count
		before = after
		-- every other piece lies the other way round, so the eye finds no pattern
		local base = along * CFrame.Angles(0, if i % 2 == 0 then math.pi else 0, 0)
		local scale = Vector3.new(half * 2 / WIDE, 1.9, long / LONG * 1.08)
		for _, mesh in { bark, if rich then growth else nil } :: { MeshPart? } do
			if mesh then
				local offset = (mesh:GetAttribute("Offset") or Vector3.zero) :: Vector3
				put(mesh.Name, base * CFrame.new(offset * scale), mesh.Size * scale, up, from)
			end
		end
		local spikes = if bark then (if rich then 2 else 1) else 4
		for k = 1, spikes do
			local side = if (i + k) % 2 == 0 then 1 else -1
			local z = long * (0.5 - (k - 0.5) / spikes)
			local tall = 1.5 + 0.45 * ((i * 2 + k) % 3)
			local stands = along
				* CFrame.new(side * half * 0.35, -0.2, z)
				* CFrame.Angles(math.rad(-24), side * 0.7, math.rad(side * -12))
			local at, size = FxMesh.fit("fx2_thorn", stands, Vector3.new(tall * 0.9, tall, tall * 0.9))
			put("thorn", at, size, up, from + 0.02 * k)
		end
		Fx.crackMark(along - along.Position + (along.Position + up * 0.02), long, half * 2.2, DARK, 1)
		if rich then
			Fx.fling(CFrame.lookAlong(along.Position, up, along.LookVector), "splinter", BARK, 4, 3.5, 0.5, 50)
		end
	end
end

-- foot: the place of the mark, facing the way of the body
function RootLane.burst(attack: Mobs.Attack, index: number, foot: CFrame)
	local shape: any = Enemy.blows(attack)[index].shape
	local turn = Enemy.turnOf(shape, index)
	if shape.kind == "strip" then
		for _, angle in shape.angles or { 0 } do
			local way = foot * CFrame.Angles(0, math.rad(angle) + turn, 0)
			-- the first of them would stand in his legs
			lane(
				(way * CFrame.new(0, 0, -2)).Position,
				(way * CFrame.new(0, 0, -shape.length)).Position,
				shape.half,
				true
			)
		end
	elseif shape.kind == "ring" then
		-- between the lines of the last blow, not on them
		local ways = 9
		for i = 1, ways do
			local way = foot * CFrame.Angles(0, (i + index * 0.5) / ways * 2 * math.pi, 0)
			lane(
				(way * CFrame.new(0, 0, -shape.inner)).Position,
				(way * CFrame.new(0, 0, -shape.radius)).Position,
				1.3,
				false
			)
		end
	end
	Sfx.play("deflect", { at = (foot * CFrame.new(0, 0, -6)).Position, volume = 0.4, pitch = 0.7 })
	if not running and #active > 0 then
		running = RunService.RenderStepped:Connect(step)
	end
end

return RootLane
