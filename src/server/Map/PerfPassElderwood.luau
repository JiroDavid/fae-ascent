--!strict
-- Elderwood performance pass (docs/PERF.md, "Elderwood optimisation results"). Only flips flags that cannot change
-- what a player sees at High or what a player can touch, so it is safe to run after any Elderwood build. Idempotent.
-- ElderVibeBuild.build calls it last; it runs alone too (tools/perf_apply_elderwood.luau):
--   require(game.ServerScriptService.Server.Map.PerfPassElderwood).run()
-- Old values: CastShadow and CanTouch changes leave Perf_CastShadow / Perf_CanTouch = true on the part. The Box
-- fidelity needs no record: Elderwood had no Box meshes before this pass (2026-12-22), so revert() puts Default back
-- on every Box mesh that nothing can collide with, query or touch.
local PerfPassElderwood = {}

-- workspace paths; LandFalls.Elder is the Elderwood half of the LandFalls folder
PerfPassElderwood.ROOTS = {
	{ "ElderVibe" },
	{ "ElderHarbour" },
	{ "ElderwoodDock" },
	{ "ElderwoodDockRoute" },
	{ "LandFalls", "Elder" },
}

export type Options = {
	hidden: boolean?,
	small: number?,
	box: boolean?,
	touch: boolean?,
}

-- the settings that passed the before/after captures
PerfPassElderwood.DEFAULT = {
	hidden = true,
	small = 1,
	box = true,
	touch = true,
} :: Options

local CHUNK = 1000

local function roots(): { Instance }
	local list = {}
	for _, path in PerfPassElderwood.ROOTS do
		local node: Instance? = workspace
		for _, name in path do
			node = node and node:FindFirstChild(name)
		end
		if node then
			table.insert(list, node)
		end
	end
	return list
end

local function inRig(part: Instance): boolean
	local m = part:FindFirstAncestorWhichIsA("Model")
	while m do
		if m:FindFirstChildWhichIsA("Humanoid") then
			return true
		end
		m = m:FindFirstAncestorWhichIsA("Model")
	end
	return false
end

-- a part that can never put a visible shadow anywhere: fully transparent (no Elderwood script fades one in), or
-- smaller than `small` studs every way
function PerfPassElderwood.noShadow(part: BasePart, opts: Options): boolean
	if not part.CastShadow then
		return false
	end
	if opts.hidden and part.Transparency >= 1 then
		return true
	end
	local small = opts.small
	if small then
		local s = part.Size
		if s.X < small and s.Y < small and s.Z < small then
			return true
		end
	end
	return false
end

function PerfPassElderwood.wantsBox(part: BasePart): boolean
	return part:IsA("MeshPart")
		and not part.CanCollide
		and not part.CanQuery
		and not part.CanTouch
		and (part :: MeshPart).CollisionFidelity ~= Enum.CollisionFidelity.Box
end

-- no runtime script listens to Touched on Elderwood decor; seats keep theirs, collidable parts are left alone
function PerfPassElderwood.untouchable(part: BasePart): boolean
	return part.CanTouch and not part.CanCollide and not part:IsA("Seat") and not part:IsA("VehicleSeat")
end

function PerfPassElderwood.run(opts: Options?): { [string]: number }
	local o: Options = opts or PerfPassElderwood.DEFAULT
	local out = { parts = 0, shadow = 0, box = 0, touch = 0 }
	local seen = 0
	for _, root in roots() do
		for _, d in root:GetDescendants() do
			if not d:IsA("BasePart") then
				continue
			end
			out.parts += 1
			seen += 1
			if seen % CHUNK == 0 then
				task.wait()
			end
			if inRig(d) then
				continue
			end
			if PerfPassElderwood.noShadow(d, o) then
				if d:GetAttribute("Perf_CastShadow") == nil then
					d:SetAttribute("Perf_CastShadow", true)
				end
				d.CastShadow = false
				out.shadow += 1
			end
			if o.touch and PerfPassElderwood.untouchable(d) then
				if d:GetAttribute("Perf_CanTouch") == nil then
					d:SetAttribute("Perf_CanTouch", true)
				end
				d.CanTouch = false
				out.touch += 1
			end
			if o.box and PerfPassElderwood.wantsBox(d) then
				(d :: MeshPart).CollisionFidelity = Enum.CollisionFidelity.Box
				out.box += 1
			end
		end
	end
	return out
end

-- what = "shadow", "touch", "box" or nil for all three
function PerfPassElderwood.revert(what: string?): { [string]: number }
	local out = { shadow = 0, box = 0, touch = 0 }
	local seen = 0
	for _, root in roots() do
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
			if
				(what == nil or what == "box")
				and d:IsA("MeshPart")
				and d.CollisionFidelity == Enum.CollisionFidelity.Box
				and not d.CanCollide
				and not d.CanQuery
				and not d.CanTouch
			then
				d.CollisionFidelity = Enum.CollisionFidelity.Default
				out.box += 1
			end
			-- after the box check: run() gave Box to parts whose CanTouch it had just turned off
			if (what == nil or what == "touch") and d:GetAttribute("Perf_CanTouch") ~= nil then
				d.CanTouch = d:GetAttribute("Perf_CanTouch") == true
				d:SetAttribute("Perf_CanTouch", nil)
				out.touch += 1
			end
		end
	end
	return out
end

return PerfPassElderwood
