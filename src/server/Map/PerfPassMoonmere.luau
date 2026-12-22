--!strict
-- Moonmere performance pass (docs/PERF.md, "Moonmere optimisation results"). Only flips flags that cannot change
-- what a player sees at High or what a player can touch, so it is safe to run after any Moonmere build. Idempotent.
-- Called at the end of MoonVibeBuild.build / retown and MoonHarbourSetting.build; runs alone too:
--   require(game.ServerScriptService.Server.Map.PerfPassMoonmere).run()
-- Old values: CastShadow and CanTouch changes leave Perf_CastShadow / Perf_CanTouch = true on the part. The Box
-- fidelity needs no record: Moonmere had no Box meshes before this pass, so revert() puts Default back on every Box
-- mesh that nothing can collide with, query or touch.
local PerfPassMoonmere = {}

PerfPassMoonmere.ROOTS = { "MoonVibe", "MoonHarbour" }

export type Options = {
	hidden: boolean?,
	small: number?,
	box: boolean?,
	touch: boolean?,
}

-- the settings that passed the before/after captures
PerfPassMoonmere.DEFAULT = {
	hidden = true,
	small = 2,
	box = true,
	touch = true,
} :: Options

local CHUNK = 1000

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

-- a part that can never put a visible shadow anywhere: fully transparent, or smaller than `small` studs every way
function PerfPassMoonmere.noShadow(part: BasePart, opts: Options): boolean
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

function PerfPassMoonmere.wantsBox(part: BasePart): boolean
	return part:IsA("MeshPart")
		and not part.CanCollide
		and not part.CanQuery
		and not part.CanTouch
		and (part :: MeshPart).CollisionFidelity ~= Enum.CollisionFidelity.Box
end

-- no runtime script listens to Touched on Moonmere decor; seats keep theirs
function PerfPassMoonmere.untouchable(part: BasePart): boolean
	return part.CanTouch and not part.CanCollide and not part:IsA("Seat") and not part:IsA("VehicleSeat")
end

function PerfPassMoonmere.run(opts: Options?): { [string]: number }
	local o: Options = opts or PerfPassMoonmere.DEFAULT
	local out = { parts = 0, shadow = 0, box = 0, touch = 0 }
	local seen = 0
	for _, name in PerfPassMoonmere.ROOTS do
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
			if inRig(d) then
				continue
			end
			if PerfPassMoonmere.noShadow(d, o) then
				if d:GetAttribute("Perf_CastShadow") == nil then
					d:SetAttribute("Perf_CastShadow", true)
				end
				d.CastShadow = false
				out.shadow += 1
			end
			if o.touch and PerfPassMoonmere.untouchable(d) then
				if d:GetAttribute("Perf_CanTouch") == nil then
					d:SetAttribute("Perf_CanTouch", true)
				end
				d.CanTouch = false
				out.touch += 1
			end
			if o.box and PerfPassMoonmere.wantsBox(d) then
				(d :: MeshPart).CollisionFidelity = Enum.CollisionFidelity.Box
				out.box += 1
			end
		end
	end
	return out
end

-- what = "shadow", "touch", "box" or nil for all three
function PerfPassMoonmere.revert(what: string?): { [string]: number }
	local out = { shadow = 0, box = 0, touch = 0 }
	local seen = 0
	for _, name in PerfPassMoonmere.ROOTS do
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
		end
	end
	return out
end

return PerfPassMoonmere
