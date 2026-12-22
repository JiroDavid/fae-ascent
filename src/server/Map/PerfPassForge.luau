--!strict
-- Forge performance pass (docs/PERF.md, "Forge optimisation results"). Only flips flags that cannot change what a
-- player sees at High or what a player can touch, so it is safe to run after any Forge build. Idempotent.
-- Called at the end of ForgeVibeBuild.build; runs alone too:
--   require(game.ServerScriptService.Server.Map.PerfPassForge).run()
-- Old values: CastShadow and CanTouch changes leave Perf_CastShadow / Perf_CanTouch = true on the part, Box fidelity
-- leaves Perf_CollisionFidelity = the old enum name. revert() puts every one back.
local CollectionService = game:GetService("CollectionService")

local PerfPassForge = {}

PerfPassForge.ROOTS = { "ForgeVibe", "ForgeCity", "ForgeDock" }

export type Options = {
	hidden: boolean?,
	occluded: boolean?,
	small: number?,
	box: boolean?,
	touch: boolean?,
}

-- the settings that passed the before/after captures
PerfPassForge.DEFAULT = {
	hidden = true,
	occluded = true,
	small = 1,
	box = true,
	touch = true,
} :: Options

local CHUNK = 1000

-- the crucible ladle swings and fades on the client (CrucibleSway), waterwheels spin: moving parts keep their flags
local function moving(part: BasePart): boolean
	if CollectionService:HasTag(part, "Spin") then
		return true
	end
	local node = part.Parent
	while node and node ~= workspace do
		if node.Name == "Crucible" and node.Parent and node.Parent.Name == "ForgeVibe" then
			return true
		end
		if node:IsA("Model") and node:FindFirstChildWhichIsA("Humanoid") then
			return true
		end
		node = node.Parent
	end
	return false
end

-- parts whose shadow can never be seen carry Perf_Occluded = true, set by tools/perf_find_occluded_forge.luau: every
-- point of the part is shut off from every sun and moon direction of the day cycle and from every lamp that can cast
-- shadows, by walls, roofs, rock or terrain that still cast. A rebuild makes new parts without the attribute, so run
-- that tool again after ForgeVibeBuild.build (about an hour in Edit), then this pass.
local function occluded(part: BasePart): boolean
	return part:GetAttribute("Perf_Occluded") == true
end

-- a small part right beside a lamp throws a big shadow when LightShadows shadows that lamp, so it keeps its shadow
local LAMP_NEAR = 4
local CELL = 8
export type Lamps = { [Vector3]: { Vector3 } }

function PerfPassForge.lamps(): Lamps
	local grid: Lamps = {}
	for _, name in PerfPassForge.ROOTS do
		local root = workspace:FindFirstChild(name)
		if not root then
			continue
		end
		for _, d in root:GetDescendants() do
			if d:IsA("Light") then
				local h = d.Parent
				local p = if h and h:IsA("Attachment")
					then h.WorldPosition
					elseif h and h:IsA("BasePart") then h.Position
					else nil
				if p then
					local c = Vector3.new(p.X // CELL, p.Y // CELL, p.Z // CELL)
					grid[c] = grid[c] or {}
					table.insert(grid[c], p)
				end
			end
		end
	end
	return grid
end

local function nearLamp(part: BasePart, lamps: Lamps): boolean
	local p = part.Position
	local cx, cy, cz = p.X // CELL, p.Y // CELL, p.Z // CELL
	for dx = -1, 1 do
		for dy = -1, 1 do
			for dz = -1, 1 do
				for _, q in lamps[Vector3.new(cx + dx, cy + dy, cz + dz)] or {} do
					if (q - p).Magnitude < LAMP_NEAR then
						return true
					end
				end
			end
		end
	end
	return false
end

function PerfPassForge.noShadow(part: BasePart, opts: Options, lamps: Lamps): boolean
	if not part.CastShadow then
		return false
	end
	if opts.hidden and part.Transparency >= 1 then
		return true
	end
	local small = opts.small
	if small then
		local s = part.Size
		if s.X < small and s.Y < small and s.Z < small and not nearLamp(part, lamps) then
			return true
		end
	end
	return opts.occluded == true and occluded(part)
end

function PerfPassForge.wantsBox(part: BasePart): boolean
	return part:IsA("MeshPart")
		and not part.CanCollide
		and not part.CanQuery
		and not part.CanTouch
		and (part :: MeshPart).CollisionFidelity ~= Enum.CollisionFidelity.Box
end

-- no runtime script listens to Touched on Forge decor (ForgeHazard polls positions); seats keep theirs
function PerfPassForge.untouchable(part: BasePart): boolean
	return part.CanTouch and not part.CanCollide and not part:IsA("Seat") and not part:IsA("VehicleSeat")
end

function PerfPassForge.run(opts: Options?): { [string]: number }
	local o: Options = opts or PerfPassForge.DEFAULT
	local out = { parts = 0, shadow = 0, box = 0, touch = 0 }
	local lamps = PerfPassForge.lamps()
	local seen = 0
	for _, name in PerfPassForge.ROOTS do
		local root = workspace:FindFirstChild(name)
		if not root then
			continue
		end
		for _, d in root:GetDescendants() do
			if not d:IsA("BasePart") then
				continue
			end
			out.parts += 1
			seen += 1
			if seen % CHUNK == 0 then
				task.wait()
			end
			if moving(d) then
				continue
			end
			if PerfPassForge.noShadow(d, o, lamps) then
				if d:GetAttribute("Perf_CastShadow") == nil then
					d:SetAttribute("Perf_CastShadow", true)
				end
				d.CastShadow = false
				out.shadow += 1
			end
			if o.touch and PerfPassForge.untouchable(d) then
				if d:GetAttribute("Perf_CanTouch") == nil then
					d:SetAttribute("Perf_CanTouch", true)
				end
				d.CanTouch = false
				out.touch += 1
			end
			if o.box and PerfPassForge.wantsBox(d) then
				local mp = d :: MeshPart
				if mp:GetAttribute("Perf_CollisionFidelity") == nil then
					mp:SetAttribute("Perf_CollisionFidelity", mp.CollisionFidelity.Name)
				end
				mp.CollisionFidelity = Enum.CollisionFidelity.Box
				out.box += 1
			end
		end
	end
	return out
end

-- what = "shadow", "touch", "box" or nil for all three
function PerfPassForge.revert(what: string?): { [string]: number }
	local out = { shadow = 0, box = 0, touch = 0 }
	local seen = 0
	for _, name in PerfPassForge.ROOTS do
		local root = workspace:FindFirstChild(name)
		if not root then
			continue
		end
		for _, d in root:GetDescendants() do
			if not d:IsA("BasePart") then
				continue
			end
			seen += 1
			if seen % CHUNK == 0 then
				task.wait()
			end
			if (what == nil or what == "shadow") and d:GetAttribute("Perf_CastShadow") ~= nil then
				d.CastShadow = d:GetAttribute("Perf_CastShadow") == true
				d:SetAttribute("Perf_CastShadow", nil)
				out.shadow += 1
			end
			if (what == nil or what == "touch") and d:GetAttribute("Perf_CanTouch") ~= nil then
				d.CanTouch = d:GetAttribute("Perf_CanTouch") == true
				d:SetAttribute("Perf_CanTouch", nil)
				out.touch += 1
			end
			local fid = d:GetAttribute("Perf_CollisionFidelity")
			if (what == nil or what == "box") and d:IsA("MeshPart") and type(fid) == "string" then
				d.CollisionFidelity = (Enum.CollisionFidelity :: any)[fid]
				d:SetAttribute("Perf_CollisionFidelity", nil)
				out.box += 1
			end
		end
	end
	return out
end

return PerfPassForge
