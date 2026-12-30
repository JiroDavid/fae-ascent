--!strict
-- draws the falling body of Rules/Ragdoll: a player with the six block body who is beaten (Beaten asks for it), and an
-- enemy who is made of the same six blocks (MobView asks). Every client works it out for himself, from the pose that was
-- on the screen, the speed he had and the blow that ended it (BeatenFrom and BeatenBlow, MobService). Nothing of it is
-- physical and the root does not move; once he lies still only the finished pose is handed on

local Players = game:GetService("Players")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Ragdoll = require(Shared.Rules.Ragdoll)
local Rest = require(Shared.Rules.Rest)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local MobBody = require(script.Parent:WaitForChild("MobBody"))

local Ragdoll6 = {}

type Fall = {
	rag: Ragdoll.Rag,
	cast: Ragdoll.Cast,
	-- a body far away only knows the height of the ground under it
	near: boolean,
	floor: number?,
	params: RaycastParams,
	left: number,
	-- steps that are still to be caught up with, for who comes by later
	late: number,
	at: number,
	pose: Body6.Pose?,
	root: CFrame,
	-- from the middle of a weapon's box to the fist
	grips: { [string]: CFrame },
	-- what he does not let go of
	worn: { [string]: CFrame },
}
type Seen = { pose: Body6.Pose, root: CFrame, v: Vector3, at: number, last: Body6.Pose?, dt: number }

-- seconds until such an enemy fades: the server keeps those who fight with a blade for 3.1 (MobService)
Ragdoll6.LIES = 2.4
-- rays only for bodies this close, in studs
local NEAR = 80
-- how far he may come to lie from where he died
local FAR = 25
local LIGHT, HEAVY = 15, 27
-- steps in one frame, while it keeps up and while it catches up
local STEPS, HURRY = 4, 40
-- how much the limbs keep of the way they were going
local KEEPS, LIMB = 0.6, 22
local BLOCKS = { "Torso", "Head", "RA", "LA", "RL", "LL" }
local STANDS: { [string]: CFrame } = {
	Torso = CFrame.identity,
	Head = CFrame.new(0, 1.5, 0),
	RA = CFrame.new(1.5, 0, 0),
	LA = CFrame.new(-1.5, 0, 0),
	RL = CFrame.new(0.5, -2, 0),
	LL = CFrame.new(-0.5, -2, 0),
}
local LIMB_OF = { R = "RA", L = "LA" }

local seen: { [Model]: Seen } = setmetatable({}, { __mode = "k" }) :: any
local falls: { [Model]: Fall } = setmetatable({}, { __mode = "k" }) :: any
local mobs: { [number]: Fall } = {}

local function plain(v: Vector3): vector
	return v :: any
end

local function frameOf(cf: CFrame): Ragdoll.Frame
	local axis, angle = cf:ToAxisAngle()
	local s = math.sin(angle / 2)
	return { p = plain(cf.Position), x = axis.X * s, y = axis.Y * s, z = axis.Z * s, w = math.cos(angle / 2) }
end

local function placed(fall: Fall, name: string): CFrame
	local rag = fall.rag
	local f = Ragdoll.at(rag.named[name], if rag.done then 1 else math.clamp(fall.left / Ragdoll.STEP, 0, 1))
	return CFrame.new(f.p.x, f.p.y, f.p.z, f.x, f.y, f.z, f.w)
end

-- a block in the space of the root. The last pose before the end is what was on the screen, with every layer on it
local function inRoot(pose: Body6.Pose, name: string): CFrame?
	local cf = pose.cf[name]
	if not cf or name == "Torso" then
		return cf
	end
	local held = pose.hold[name]
	if held == "N" then
		return cf
	end
	local limb = LIMB_OF[held]
	return if limb then pose.cf.Torso * pose.cf[limb] * cf else pose.cf.Torso * cf
end

Body6.layer("BodyRagdoll", function(at, pose)
	local known = seen[at.char]
	if known then
		known.last, known.pose, known.dt = known.pose, pose, at.dt
		known.root, known.at = at.root.CFrame, os.clock()
		if not at.root.Anchored then
			-- the server may nail him down a frame before it says that he is beaten
			known.v = at.root.AssemblyLinearVelocity
		end
	else
		seen[at.char] = {
			pose = pose,
			root = at.root.CFrame,
			v = at.root.AssemblyLinearVelocity,
			at = os.clock(),
			last = nil,
			dt = at.dt,
		}
	end
end)

-- the box round the weapon in one fist, as the fist sees it
local function boxOf(char: Model, grip: Instance): (Vector3?, Vector3)
	local low, high: Vector3? = Vector3.one * math.huge, nil
	for _, part in char:GetChildren() do
		local weld = part:FindFirstChildOfClass("Weld")
		if part:IsA("BasePart") and part.Name == "Weapon" and weld and weld.Part0 == grip then
			local cf, half = weld.C0 * weld.C1:Inverse(), part.Size / 2
			local x, y, z = cf.XVector * half.X, cf.YVector * half.Y, cf.ZVector * half.Z
			local wide = x:Abs() + y:Abs() + z:Abs()
			low, high = low:Min(cf.Position - wide), (high or cf.Position + wide):Max(cf.Position + wide)
		end
	end
	if not high then
		return nil, Vector3.zero
	end
	return (low + high) / 2, ((high - low) / 2):Max(Vector3.one * 0.08)
end

local function new(specs: { Ragdoll.Spec }, open: Vector3, root: CFrame): Fall
	local params = Fx.groundOnly()
	params.IgnoreWater = true
	local rag = Ragdoll.new(specs, plain(open))
	local fall: Fall
	fall = {
		rag = rag,
		near = true,
		floor = nil,
		params = params,
		left = 0,
		late = 0,
		at = os.clock(),
		pose = nil,
		root = root,
		grips = {},
		worn = {},
		cast = function(from: vector, by: vector): (vector?, vector?)
			if fall.near then
				local hit = workspace:Raycast(from :: any, by :: any, params)
				if hit then
					return plain(hit.Position), plain(hit.Normal)
				end
				return nil, nil
			end
			local floor = fall.floor
			if floor and by.y < 0 and from.y >= floor and from.y + by.y <= floor then
				return from + by * ((floor - from.y) / by.y), vector.create(0, 1, 0)
			end
			return nil, nil
		end,
	}
	local below = workspace:Raycast(open, Vector3.new(0, -Rest.DEEP, 0), params)
	if below then
		fall.floor = below.Position.Y
		rag.leash = { at = plain(below.Position), far = FAR }
	end
	local wet = Fx.groundOnly()
	wet.IgnoreWater = false
	local surface = workspace:Raycast(open + Vector3.new(0, 12, 0), Vector3.new(0, -FAR - 12, 0), wet)
	if surface and surface.Material == Enum.Material.Water then
		rag.water = surface.Position.Y
	end
	return fall
end

local function run(fall: Fall)
	local rag, now = fall.rag, os.clock()
	local dt = now - fall.at
	fall.at = now
	if rag.done then
		return
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	fall.near = (Vector3.new(rag.blocks[1].p.x, rag.blocks[1].p.y, rag.blocks[1].p.z) - eye).Magnitude < NEAR
	if dt > 0.5 then
		-- nobody drew him for a while
		fall.late += math.floor(math.min(dt, Ragdoll.LONGEST) / Ragdoll.STEP)
		dt = 0
	end
	fall.left += dt * ((workspace:GetAttribute("LabSpeed") :: number?) or 1)
	for _ = 1, math.min(fall.late, HURRY) do
		fall.late -= 1
		Ragdoll.step(rag, fall.cast)
	end
	for _ = 1, STEPS do
		if fall.left < Ragdoll.STEP then
			break
		end
		fall.left -= Ragdoll.STEP
		Ragdoll.step(rag, fall.cast)
	end
	-- a frame that took too long is not made up for
	fall.left = math.min(fall.left, Ragdoll.STEP)
end

local function blow(rag: Ragdoll.Rag, way: Vector3, speed: number)
	local flat = way * Vector3.new(1, 0, 1)
	flat = if flat.Magnitude > 0.05 then flat.Unit else Vector3.zAxis
	Ragdoll.push(rag, plain(flat * speed + Vector3.new(0, speed * 0.3, 0)))
end

---------------------------------------------------------------- players

local function begin(char: Model, root: BasePart, weapon: string?, late: number): Fall
	local known = seen[char]
	local fresh = known ~= nil and os.clock() - known.at < 0.25
	local pose: Body6.Pose = if known and fresh
		then known.pose
		else { cf = table.clone(STANDS), hold = {}, grip = 0, gripAt = 0.8 }
	local at, speed = root.CFrame, Vector3.zero
	if known and fresh then
		at, speed = known.root, known.v
	end
	local before = if known and fresh then known.last else nil
	local dt = if known then math.max(known.dt, 1 / 240) else 1
	local function moving(name: string): Vector3
		local a, b = before and inRoot(before, name), inRoot(pose, name)
		local own = if a and b then (b.Position - a.Position) / dt * KEEPS else Vector3.zero
		if own.Magnitude > LIMB then
			own = own.Unit * LIMB
		end
		return speed + at:VectorToWorldSpace(own)
	end
	local specs: { Ragdoll.Spec } = {}
	for _, name in BLOCKS do
		local cf = inRoot(pose, name) or STANDS[name]
		table.insert(specs, Ragdoll.six(name, frameOf(at * cf), plain(moving(name))))
	end
	local grips: { [string]: CFrame }, worn: { [string]: CFrame } = {}, {}
	for name, side in { RW = "Right", LW = "Left" } do
		local grip = char:FindFirstChild(side .. "Grip")
		local cf = inRoot(pose, name)
		if weapon == "claws" then
			-- they are strapped to the hands
			worn[name] = pose.cf[name]
		elseif grip then
			local middle, half = boxOf(char, grip)
			if middle then
				cf = cf or CFrame.new(if side == "Right" then 1.5 else -1.5, -0.8, 0)
				grips[name] = CFrame.new(-middle)
				table.insert(specs, {
					name = name,
					half = plain(half),
					mass = 0.5,
					at = frameOf(at * (cf :: CFrame) * CFrame.new(middle)),
					v = plain(moving(name)),
				})
			end
		end
	end
	local fall = new(specs, at.Position, root.CFrame)
	fall.grips, fall.worn = grips, worn
	fall.late = math.floor(math.min(late, Ragdoll.LONGEST) / Ragdoll.STEP)
	if fall.floor and char == (Players.LocalPlayer and Players.LocalPlayer.Character) then
		-- the server does the same a moment later. A root that still flew would drag the drawn body along
		root.Anchored = true
	end
	local from = char:GetAttribute("BeatenFrom")
	if typeof(from) == "Vector3" then
		blow(fall.rag, at.Position - from, if char:GetAttribute("BeatenBlow") == "heavy" then HEAVY else LIGHT)
	else
		-- nobody struck him: his knees give way
		blow(fall.rag, if speed.Magnitude > 2 then speed else at.LookVector, 5)
	end
	return fall
end

local function posed(fall: Fall, root: CFrame): Body6.Pose
	local base = placed(fall, "Torso")
	local out: Body6.Pose = { cf = {}, hold = {}, grip = 0, gripAt = 0.8 }
	out.cf.Torso = root:ToObjectSpace(base)
	for _, name in BLOCKS do
		if name ~= "Torso" then
			out.cf[name] = base:ToObjectSpace(placed(fall, name))
		end
	end
	for name, back in fall.grips do
		out.cf[name], out.hold[name] = root:ToObjectSpace(placed(fall, name) * back), "N"
	end
	for name, cf in fall.worn do
		out.cf[name], out.hold[name] = cf, if name == "RW" then "R" else "L"
	end
	return out
end

-- once a step for a player who is beaten. False when he has an ordinary body. late: seconds since it happened, for
-- somebody who has not seen it
function Ragdoll6.player(char: Model, root: BasePart, weapon: string?, late: number): boolean
	local rig = Body6.rig(char)
	if not rig then
		return false
	end
	local fall = falls[char]
	if not fall then
		fall = begin(char, root, weapon, late)
		falls[char] = fall
	end
	local still = fall.rag.done
	run(fall)
	local cf = root.CFrame
	local pose = fall.pose
	if not pose or not still or cf ~= fall.root then
		pose = posed(fall, cf)
		fall.pose, fall.root = pose, cf
	end
	Body6.give(rig, pose :: Body6.Pose)
	return true
end

---------------------------------------------------------------- enemies

local PARTS: { [string]: string } = {
	Torso = "UpperTorso",
	Head = "Head",
	RA = "RightArm",
	LA = "LeftArm",
	RL = "RightLeg",
	LL = "LeftLeg",
}
local SWORD = Vector3.new(0.12, 0.32, 2.7)
local SWORD_MIDDLE = CFrame.new(0, 0, -1.8)

-- is it made of the six blocks, with joints that say where a block is and not only how it is turned
local function blocky(body: MobBody.Body): boolean
	return body.jointed and #body.worn > 0 and body.pieces.RightArm ~= nil and body.pieces.Sword ~= nil
end

-- the pose of a dead enemy, and what is left of the jerk of the last blow. Any other body gets back what it came with.
-- t: seconds since it died; way: where the blow drove him, in his own space; share: how hard it was, 0 to 1
function Ragdoll6.mob(
	id: number,
	body: MobBody.Body,
	foot: CFrame,
	pose: MobBody.Pose,
	jerk: Vector3,
	t: number,
	way: Vector3,
	share: number
): (MobBody.Pose, Vector3)
	if not blocky(body) then
		return pose, jerk
	end
	local root = foot * CFrame.new(0, body.stand, 0)
	local fall = mobs[id]
	if not fall then
		local specs: { Ragdoll.Spec } = {}
		for _, name in BLOCKS do
			table.insert(specs, Ragdoll.six(name, frameOf(MobBody.whereis(body, foot, pose, PARTS[name]))))
		end
		table.insert(specs, {
			name = "RW",
			half = plain(SWORD),
			mass = 0.5,
			at = frameOf(MobBody.whereis(body, foot, pose, "Sword") * SWORD_MIDDLE),
		})
		fall = new(specs, root.Position, root)
		fall.grips.RW = SWORD_MIDDLE:Inverse()
		-- who has lain there since a finisher is not struck again
		if t < 0.4 then
			blow(fall.rag, foot:VectorToWorldSpace(way), LIGHT + (HEAVY - LIGHT) * math.clamp(share * 2, 0, 1))
		else
			fall.late = math.floor(math.min(t, Ragdoll.LONGEST) / Ragdoll.STEP)
		end
		mobs[id] = fall
	end
	run(fall)
	local base = placed(fall, "Torso")
	local turns: MobBody.Turns = { Torso = root:ToObjectSpace(base) }
	for _, name in BLOCKS do
		if name ~= "Torso" then
			turns[name] = base:ToObjectSpace(placed(fall, name))
		end
	end
	turns.Sword = placed(fall, "RA"):ToObjectSpace(placed(fall, "RW") * fall.grips.RW)
	return { turns = turns, root = CFrame.identity, squash = Vector3.one }, Vector3.zero
end

function Ragdoll6.falls(id: number): boolean
	return mobs[id] ~= nil
end

function Ragdoll6.forget(id: number)
	mobs[id] = nil
end

return Ragdoll6
