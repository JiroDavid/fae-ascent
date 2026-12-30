--!strict
-- the anvils, counters, seats and rocks that are really in the place, by their names (Rules/NpcFit), and which of them
-- a six block one can take: close to his post, at a height his clip can meet, floor under him and nothing in the way.
-- Looked for once, when the first of them asks
local NpcFit = require(game:GetService("ReplicatedStorage").Shared.Rules.NpcFit)

local NpcPlaces = {}

type Found = { thing: NpcFit.Thing, group: Instance, seat: Seat?, taken: boolean }
local found: { Found }? = nil
-- the folders people and monsters are in hold nothing of the place
local BODIES = { "Npcs", "Townsfolk", "LabNpcs", "Mobs", "Dummies" }

local function seen(p: BasePart): boolean
	return p.Transparency < 0.95
end

-- the parts of the group as boxes in the world
local function box(p: BasePart): (Vector3, Vector3)
	local c, s = p.CFrame, p.Size
	local r, u, l = c.RightVector, c.UpVector, c.LookVector
	local half = Vector3.new(
		math.abs(r.X) * s.X + math.abs(u.X) * s.Y + math.abs(l.X) * s.Z,
		math.abs(r.Y) * s.X + math.abs(u.Y) * s.Y + math.abs(l.Y) * s.Z,
		math.abs(r.Z) * s.X + math.abs(u.Z) * s.Y + math.abs(l.Z) * s.Z
	) / 2
	return c.Position - half, c.Position + half
end

local function measure(group: Instance, kind: string): NpcFit.Thing?
	local parts: { BasePart } = {}
	if group:IsA("BasePart") and seen(group) then
		table.insert(parts, group)
	end
	for _, d in group:GetDescendants() do
		if d:IsA("BasePart") and seen(d) then
			table.insert(parts, d)
		end
	end
	if #parts == 0 then
		return nil
	end
	local faces: { { top: number, area: number } } = {}
	local big: BasePart = parts[1]
	local most = 0
	for _, p in parts do
		local lo, hi = box(p)
		local area = (hi.X - lo.X) * (hi.Z - lo.Z)
		table.insert(faces, { top = hi.Y, area = area })
		if area > most then
			big, most = p, area
		end
	end
	local top = NpcFit.top(faces) :: number
	-- the longer flat side of the biggest part is the way the thing runs
	local c = big.CFrame
	local axes = {
		{ way = c.RightVector, size = big.Size.X },
		{ way = c.UpVector, size = big.Size.Y },
		{ way = c.LookVector, size = big.Size.Z },
	}
	table.sort(axes, function(a, b)
		local fa = a.size * Vector3.new(a.way.X, 0, a.way.Z).Magnitude
		local fb = b.size * Vector3.new(b.way.X, 0, b.way.Z).Magnitude
		return fa > fb
	end)
	local long, short = axes[1], axes[2]
	return {
		kind = kind,
		middle = Vector3.new(big.Position.X, top, big.Position.Z),
		axis = Vector3.new(long.way.X, 0, long.way.Z).Unit,
		long = long.size / 2,
		short = short.size / 2,
	}
end

local function scan(): { Found }
	local out: { Found } = {}
	local done: { [Instance]: boolean } = {}
	for _, d in workspace:GetDescendants() do
		if not (d:IsA("BasePart") or d:IsA("Model")) then
			continue
		end
		local top = d
		while top.Parent and top.Parent ~= workspace do
			top = top.Parent :: any
		end
		if table.find(BODIES, top.Name) then
			continue
		end
		if d:IsA("Seat") then
			local look = d.CFrame.LookVector
			table.insert(out, {
				thing = {
					kind = "seat",
					middle = d.Position + Vector3.new(0, d.Size.Y / 2, 0),
					axis = d.CFrame.RightVector,
					long = d.Size.X / 2,
					short = d.Size.Z / 2,
					look = look,
				},
				group = d.Parent :: Instance,
				seat = d,
				taken = false,
			})
			continue
		end
		local kind = NpcFit.kind(d.Name, false)
		if not kind then
			continue
		end
		-- a bench or stool with a Seat in it is that Seat
		if
			kind == "seat"
			and (d:FindFirstChildWhichIsA("Seat", true) or (d.Parent :: Instance):FindFirstChildOfClass("Seat"))
		then
			continue
		end
		-- the outermost thing of the name that was taken stands for all of it
		local inside = d.Parent
		while inside and inside ~= workspace and not done[inside] do
			inside = inside.Parent
		end
		if inside and done[inside] then
			continue
		end
		local thing = measure(d, kind)
		-- a whole street of benches is not one bench
		if thing and thing.long < 9 then
			table.insert(out, { thing = thing, group = d, seat = nil, taken = false })
			done[d] = true
		end
	end
	return out
end

local function open(at: CFrame, size: Vector3, ignore: { Instance }): boolean
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.RespectCanCollide = true
	return #workspace:GetPartBoundsInBox(at, size, params) == 0
end

-- the floor has to be his own, and he must not end up in a wall or a table
local function free(kind: string, spot: NpcFit.Spot, f: Found, ignore: { Instance }): boolean
	local all = table.clone(ignore)
	table.insert(all, f.group)
	if f.seat then
		table.insert(all, f.seat)
	end
	local at = CFrame.new(spot.stand) * CFrame.Angles(0, spot.yaw, 0)
	if kind == "seat" then
		-- the legs lie forward from the hips
		return open(at * CFrame.new(0, 2.2, -1.5), Vector3.new(1.8, 0.7, 1.4), all)
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.RespectCanCollide = true
	local hit = workspace:Raycast(spot.stand + Vector3.new(0, 1.5, 0), Vector3.new(0, -3, 0), params)
	if not hit or math.abs(hit.Position.Y - spot.stand.Y) > 0.35 then
		return false
	end
	return open(at * CFrame.new(0, 2.8, 0), Vector3.new(1.6, 3.4, 0.9), all)
end

-- the nearest of the kind that can be taken from that floor point, claimed for whoever asks
function NpcPlaces.take(kind: string, from: Vector3, ignore: { Instance }): NpcFit.Spot?
	found = found or scan()
	local near: { { f: Found, far: number } } = {}
	for _, f in found :: { Found } do
		if f.thing.kind == kind and not f.taken and f.group.Parent then
			local off = f.thing.middle - from
			local far = Vector3.new(off.X, 0, off.Z).Magnitude
			if far <= NpcFit.SEARCH[kind] and math.abs(off.Y) < 5 then
				table.insert(near, { f = f, far = far })
			end
		end
	end
	table.sort(near, function(a, b)
		return a.far < b.far
	end)
	for _, one in near do
		for _, spot in NpcFit.spots(one.f.thing, from) do
			if free(kind, spot, one.f, ignore) then
				one.f.taken = true
				-- his now: no player sits down in his lap
				if one.f.seat then
					one.f.seat.Disabled = true
					local prompt = one.f.seat:FindFirstChild("SitPrompt")
					if prompt and prompt:IsA("ProximityPrompt") then
						prompt.Enabled = false
					end
				end
				return spot
			end
		end
	end
	return nil
end

-- the lab takes its row away and builds it again
function NpcPlaces.forget()
	found = nil
end

return NpcPlaces
