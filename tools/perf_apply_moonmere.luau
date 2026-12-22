--!nocheck
-- Applies the Moonmere perf pass in Edit (docs/PERF.md, "Moonmere optimisation results"). Paste into execute_luau
-- (datamodel Edit). Idempotent: parts already done are skipped by the rules themselves. The pass yields every 1000
-- parts. Set LEVER to "shadow", "collision" or "all"; set REVERT = true to undo that lever instead.
local LEVER = "all"
local REVERT = false

local Pass = require(game:GetService("ServerScriptService").Server.Map.PerfPassMoonmere)

if REVERT then
	if LEVER == "collision" then
		local a = Pass.revert("box")
		local b = Pass.revert("touch")
		return string.format("reverted box=%d touch=%d", a.box, b.touch)
	end
	local r = Pass.revert(if LEVER == "shadow" then "shadow" else nil)
	return string.format("reverted shadow=%d box=%d touch=%d", r.shadow, r.box, r.touch)
end

local opts = table.clone(Pass.DEFAULT)
if LEVER == "shadow" then
	opts.box, opts.touch = false, false
elseif LEVER == "collision" then
	opts.hidden, opts.small = false, nil
end

local byFolder = {}
local before = {}
for _, name in Pass.ROOTS do
	local root = workspace:FindFirstChild(name)
	if root then
		for _, d in root:GetDescendants() do
			if d:IsA("BasePart") then
				before[d] = { d.CastShadow, d.CanTouch, d:IsA("MeshPart") and d.CollisionFidelity or nil }
			end
		end
	end
end
local res = Pass.run(opts)
for d, old in before do
	local key = d:GetFullName():match("^Workspace%.([^.]+%.[^.]+)") or "?"
	local f = byFolder[key] or { shadow = 0, touch = 0, box = 0 }
	byFolder[key] = f
	if old[1] ~= d.CastShadow then
		f.shadow += 1
	end
	if old[2] ~= d.CanTouch then
		f.touch += 1
	end
	if old[3] ~= nil and old[3] ~= d.CollisionFidelity then
		f.box += 1
	end
end
local lines = {
	string.format("parts=%d shadow=%d box=%d touch=%d", res.parts, res.shadow, res.box, res.touch),
}
for k, f in byFolder do
	if f.shadow + f.touch + f.box > 0 then
		table.insert(lines, string.format("%s shadow=%d touch=%d box=%d", k, f.shadow, f.touch, f.box))
	end
end
table.sort(lines)
return table.concat(lines, "\n")
