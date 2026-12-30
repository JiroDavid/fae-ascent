--!strict
-- what stands between the camera and your body: poles, rails, leaves and enemies fade, only real walls push the camera
-- in (Rules/CameraRules.solid says which is which). Whole crowns and bushes are CrownFade's. ShoulderCamera asks and
-- steps it.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local CameraRules = require(Shared.Rules.CameraRules)
local CrownFade = require(script.Parent:WaitForChild("CrownFade"))

local CameraClear = {}

-- how see-through something in the way becomes. A body is many layers over each other, so an enemy goes further
local CLEAR, GHOST = 0.72, 0.94
local EVERY = 0.05
-- a body this wide or tall is not hidden as a whole: only the limbs that lie across the view go, and less far, or the
-- boss would be gone whenever you stand close to him
local GIANT, LIMB, MARGIN = 9, 0.86, 0.9
-- a boss of any size is treated like that: he is who you have to watch. What is right at the lens goes nearly altogether
local BOSS, TOUCHES, ROOM = 0.7, 1.6, 1.1
local LEAVES = { [Enum.Material.Grass] = true, [Enum.Material.LeafyGrass] = true }
local NAMES = { "leaf", "leaves", "foliage", "canopy", "blossom", "bush", "ivy", "petal", "vine", "fern" }

type Faded = { now: number, goal: number, til: number }
local faded: { [BasePart]: Faded } = {}
local leafy: { [BasePart]: boolean } = setmetatable({}, { __mode = "k" }) :: any
local since = 0

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local function isLeafy(part: BasePart): boolean
	local known = leafy[part]
	if known == nil then
		local name = string.lower(part.Name)
		known = LEAVES[part.Material] == true
		for _, word in NAMES do
			known = known or string.find(name, word, 1, true) ~= nil
		end
		leafy[part] = known
	end
	return known
end

function CameraClear.solid(part: BasePart): boolean
	if part:IsA("Terrain") then
		return true
	end
	-- the pillars of a hall one fights in are thick, but the view must not jump in at every one of them
	if part:HasTag("CameraFades") then
		return false
	end
	local s = part.Size
	return CameraRules.solid(s.X, s.Y, s.Z, part.CanCollide, part.Transparency, isLeafy(part))
end

-- bodies never push the camera, an enemy that jumps behind you would throw the view about
function CameraClear.bodies(char: Model): { Instance }
	local out: { Instance } = { char }
	for _, name in { "Npcs", "Mobs", "Dummies", "Performer", "BossKeeps" } do
		local found = workspace:FindFirstChild(name)
		if found then
			table.insert(out, found)
		end
	end
	return out
end

local function fade(part: BasePart, goal: number, now: number)
	if part.Transparency >= 1 then
		return
	end
	local f = faded[part]
	if not f then
		f = { now = 0, goal = goal, til = 0 }
		faded[part] = f
	end
	f.goal, f.til = goal, now + EVERY * 2.5
end

local function look(eye: Vector3, char: Model, points: { Vector3 }, now: number)
	local people: { Instance } = { char }
	for _, point in points do
		local ignore = table.clone(people)
		local way = eye - point
		for _ = 1, 8 do
			params.FilterDescendantsInstances = ignore
			local hit = workspace:Raycast(point, way, params)
			local part = hit and hit.Instance
			if not part or not part:IsA("BasePart") or part:IsA("Terrain") then
				break
			end
			local model = part:FindFirstAncestorOfClass("Model")
			if model and model:FindFirstChildOfClass("Humanoid") then
				table.insert(ignore, model)
				continue
			elseif CameraClear.solid(part) then
				-- the camera is already on this side of a wall
				break
			end
			local around = part.Parent
			if part.Name == "BossKeep" and around and around:IsA("BasePart") then
				-- the unseen block in the throne of a boss (client/BossSeat)
				fade(around, CLEAR, now)
			elseif not CrownFade.hide(part, now) then
				fade(part, CLEAR, now)
			end
			table.insert(ignore, part)
		end
	end
end

-- an enemy that stands or runs between the camera and you
type Foe = {
	root: BasePart,
	size: Vector3,
	parts: { BasePart },
	-- the outlines drawn round it, and those that were put out with it
	lines: { Highlight },
	out: { [Highlight]: boolean },
	fresh: number,
	at: Vector3,
	velocity: Vector3,
	hidden: boolean,
	til: number,
	now: number,
}
local foes: { [Model]: Foe } = {}
-- somebody who has to be seen whatever he stands in front of: the victim of a finisher (client/Finishers)
CameraClear.spare = function(_: Model): boolean
	return false
end
-- how much enemies crowd the camera, 0 to 1. ShoulderCamera goes up and aside for it
CameraClear.crowd = 0

local function numbers(v: Vector3): { number }
	return { v.X, v.Y, v.Z }
end

local function sizeOf(root: BasePart, parts: { BasePart }): Vector3
	local boxes = {}
	for _, part in parts do
		if part.Transparency < 1 then
			local cf, s = root.CFrame:ToObjectSpace(part.CFrame), part.Size / 2
			local r, u, l, at = cf.RightVector * s.X, cf.UpVector * s.Y, cf.LookVector * s.Z, cf.Position
			table.insert(boxes, {
				at.X,
				at.Y,
				at.Z,
				math.abs(r.X) + math.abs(u.X) + math.abs(l.X),
				math.abs(r.Y) + math.abs(u.Y) + math.abs(l.Y),
				math.abs(r.Z) + math.abs(u.Z) + math.abs(l.Z),
			})
		end
	end
	return Vector3.new(CameraRules.size(boxes))
end

-- how large a body is as it is posed now, in the frame of its root: wide, tall and deep
CameraClear.sizeOf = sizeOf

local function across(part: BasePart, eye: Vector3, body: Vector3): boolean
	if (part.Position - eye).Magnitude > (body - eye).Magnitude + part.Size.Magnitude / 2 then
		return false
	end
	local a, b = part.CFrame:PointToObjectSpace(eye), part.CFrame:PointToObjectSpace(body)
	local half = part.Size / 2
	for i = 0, 7 do
		-- up to just before the body: what he stands against stays
		local at = a:Lerp(b, i / 8)
		if (at - at:Min(half):Max(-half)).Magnitude < MARGIN then
			return true
		end
	end
	return false
end

local function gap(part: BasePart, at: Vector3): number
	local p, half = part.CFrame:PointToObjectSpace(at), part.Size / 2
	return (p - p:Min(half):Max(-half)).Magnitude
end

-- whether the lens would be in or at one of these
function CameraClear.within(parts: { BasePart }, at: Vector3): boolean
	for _, part in parts do
		if part.Transparency < 1 and gap(part, at) < ROOM then
			return true
		end
	end
	return false
end

local function watch(eye: Vector3, body: Vector3, now: number, dt: number, inside: boolean)
	local near = math.huge
	for _, name in { "Mobs", "Dummies" } do
		local folder = workspace:FindFirstChild(name)
		for _, model in if folder then folder:GetChildren() else {} do
			local root = model:FindFirstChild("HumanoidRootPart")
			if not (model:IsA("Model") and root and root:IsA("BasePart")) then
				continue
			end
			local at = root.Position
			local f = foes[model]
			if not f then
				if (at - eye).Magnitude > 60 then
					continue
				end
				f = {
					root = root,
					size = Vector3.zero,
					parts = {},
					lines = {},
					out = {},
					fresh = -math.huge,
					at = at,
					velocity = Vector3.zero,
					hidden = false,
					til = 0,
					now = 0,
				}
				foes[model] = f
			end
			if now - f.fresh > (if f.hidden then 0.1 else 0.5) then
				-- bodies are built late and change what they wear
				f.fresh = now
				table.clear(f.parts)
				table.clear(f.lines)
				for _, part in model:GetDescendants() do
					if part:IsA("BasePart") then
						table.insert(f.parts, part)
					elseif part:IsA("Highlight") then
						table.insert(f.lines, part)
					end
				end
				f.size = sizeOf(root, f.parts)
			end
			local moved = (at - f.at) / math.max(dt, 1e-3)
			-- a jump to another place is no speed
			f.velocity = if moved.Magnitude > 150 then Vector3.zero else f.velocity:Lerp(moved, math.min(1, dt * 20))
			f.at = at
			-- the size counts horns and a club held out, the middle of the body is what hides somebody
			local half = f.size.Y / 2
			local radius = math.min(math.max(f.size.X, f.size.Z) / 2, half * 0.8)
			local apart = math.huge
			for _, t in if inside then {} else { 0, 0.5, 1 } do
				local place = at + f.velocity * CameraRules.AHEAD * t
				apart = math.min(apart, CameraRules.between(numbers(eye), numbers(body), numbers(place), radius, half))
			end
			if CameraClear.spare(model :: Model) then
				-- solid at once, or the blow would land on a shadow
				f.hidden, f.til, f.now = false, 0, math.min(f.now, 0.3)
			elseif model:GetAttribute("BossMiddle") then
				f.hidden = false
				for _, part in if inside then {} else f.parts do
					if part.Transparency >= 1 then
						continue
					elseif gap(part, eye) < TOUCHES then
						fade(part, GHOST, now)
					elseif apart < CameraRules.LEAVE and across(part, eye, body) then
						fade(part, BOSS, now)
					end
				end
			elseif math.max(f.size.X, f.size.Y, f.size.Z) > GIANT then
				f.hidden = false
				if apart < CameraRules.LEAVE then
					for _, part in f.parts do
						if part.Transparency < 1 and across(part, eye, body) then
							fade(part, LIMB, now)
						end
					end
				end
			elseif apart < CameraRules.ENTER then
				f.hidden, f.til = true, now + CameraRules.STAY
			elseif apart > CameraRules.LEAVE and now > f.til then
				f.hidden = false
			end
			if f.hidden then
				near = math.min(near, apart)
			end
		end
	end
	local crowded = math.clamp(1 - near / CameraRules.LEAVE, 0, 1)
	local time = if crowded > CameraClear.crowd then 0.12 else 0.4
	CameraClear.crowd += (crowded - CameraClear.crowd) * CameraRules.follow(dt, time)
	for model, f in foes do
		if not model.Parent or not f.root.Parent then
			foes[model] = nil
			continue
		end
		local goal = if f.hidden then GHOST else 0
		if goal == 0 and f.now == 0 then
			if (f.at - eye).Magnitude > 70 then
				foes[model] = nil
			end
			continue
		end
		f.now = if goal > f.now then math.min(goal, f.now + dt / 0.07) else math.max(goal, f.now - dt / 0.25)
		for _, part in f.parts do
			part.LocalTransparencyModifier = f.now
		end
		-- an outline goes with the body it is drawn round, or it hangs in the air by itself
		local empty = f.now > 0.4
		if empty then
			for _, line in f.lines do
				if line.Enabled then
					line.Enabled, f.out[line] = false, true
				end
			end
		elseif next(f.out) then
			for line in f.out do
				line.Enabled = true
			end
			table.clear(f.out)
		end
	end
end

-- the body and the enemies closest to it that are in the picture: no crown may hang in front of them
local SEEN, FAR = 3, 40
local function sights(eye: Vector3, body: Vector3): { Vector3 }
	local out = { body }
	local ahead = body - eye
	local near: { { at: Vector3, far: number } } = {}
	for _, f in foes do
		local far = (f.at - body).Magnitude
		if far < FAR and (f.at - eye):Dot(ahead) > 0 then
			table.insert(near, { at = f.at, far = far })
		end
	end
	table.sort(near, function(a: { at: Vector3, far: number }, b: { at: Vector3, far: number })
		return a.far < b.far
	end)
	for i = 1, math.min(SEEN, #near) do
		table.insert(out, near[i].at)
	end
	return out
end

-- studs from the lens to the body from which the own weapon is in the way
local CLOSE = 5.5
-- once a frame. eye is where the camera stands, points are the parts of the body that must be seen. inside: it is his own
-- eye, so nobody stands between them
function CameraClear.step(dt: number, eye: Vector3, char: Model, points: { Vector3 }, inside: boolean?)
	local now = os.clock()
	watch(eye, points[1], now, dt, inside == true)
	CrownFade.step(dt, eye, sights(eye, points[1]))
	since += dt
	if since >= EVERY then
		since = 0
		look(eye, char, points, now)
	end
	-- in a tunnel the lens is right behind him and the weapon on his back would fill the picture
	if inside ~= true and (eye - points[#points]).Magnitude < CLOSE then
		for _, part in char:GetChildren() do
			if (part.Name == "Weapon" or part.Name == "Blade") and part:IsA("BasePart") then
				local f = faded[part]
				if f then
					f.goal, f.til = GHOST, now + 0.1
				elseif part.LocalTransparencyModifier < 0.99 then
					faded[part] = { now = 0, goal = GHOST, til = now + 0.1 }
				end
			end
		end
	end
	for part, f in faded do
		local goal = if now < f.til then f.goal else 0
		local move = dt / 0.1
		f.now = if goal > f.now then math.min(goal, f.now + move) else math.max(goal, f.now - move)
		if not part.Parent then
			faded[part] = nil
		else
			part.LocalTransparencyModifier = f.now
			if f.now <= 0 and goal <= 0 then
				faded[part] = nil
			end
		end
	end
end

return CameraClear
