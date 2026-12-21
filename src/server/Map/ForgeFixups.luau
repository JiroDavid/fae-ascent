--!strict
-- Hand placements made in the saved place after the Forge build, replayed at the end of ForgeVibeBuild.build() so a
-- rebuild keeps them. Each entry finds the model with that name whose pivot lies within `reach` of `from` (or that
-- already stands at `to`) and moves it to `to`. Chimneys and towers also get their stored pivot attribute updated, so a
-- rerun of ForgeChimney.build() or ForgeTower.build() rebuilds their meshes where they now stand.
-- Run from Studio: require(game.ServerScriptService.Server.Map.ForgeFixups).run()
local ForgeFixups = {}

type Move = { name: string, from: Vector3, to: CFrame, reach: number?, why: string }

local SW = CFrame.fromMatrix(Vector3.zero, Vector3.new(-0.866185546, 0, -0.499722511), Vector3.yAxis)

ForgeFixups.MOVES = {
	{
		name = "FChimney",
		from = Vector3.new(2333.014, 257.5, -4975.024),
		to = CFrame.new(2399, 264.500031, -4939.2998) * SW,
		why = "caldera chimney, placed by hand 2026-12-21",
	},
	{
		name = "FChimney",
		from = Vector3.new(2531.904, 257.5, -5079.633),
		to = CFrame.new(2536.97949, 260.300049, -5060.2876) * SW,
		why = "caldera chimney, placed by hand 2026-12-21",
	},
	{
		name = "FTower",
		from = Vector3.new(1687.173, 11.541, -3297.256),
		to = CFrame.new(1688.06616, 11.5, -3296.80029, 0.499722451, 0, 0.866185606, 0, 1, 0, -0.866185606, 0, 0.499722451),
		why = "lower town tower off the FHouseD wall",
	},
	{
		name = "FBrazier",
		from = Vector3.new(1696.694, 11.480, -3287.145),
		to = CFrame.new(1697.99329, 11.4797096, -3286.39551, -0.499736577, 0, -0.86617744, 0, 1, 0, 0.86617744, 0, -0.499736577),
		why = "follows the tower",
	},
	{
		name = "FSLamp",
		from = Vector3.new(1693.35, 11.088, -3282.154),
		to = CFrame.new(1694.65186, 11.088295, -3281.40405, 0.499690741, 0, 0.866203904, 0, 1, 0, -0.866203904, 0, 0.499690741),
		why = "follows the tower",
	},
} :: { Move }

-- kit lamps whose pools ran together at night (checked with Play screenshots at ClockOverride 22); the client still
-- caps the range by 0.75 and the lamp brightness by 0.82
ForgeFixups.LIGHTS = {
	FAqueduct = { range = 22.5, brightness = 1.83, why = "ten lava lamps along the aqueduct washed it and the ground red" },
} :: { [string]: { range: number, brightness: number, why: string } }

local PIVOT_ATTR = { FChimney = "ChimneyPivot", FTower = "TowerPivot" }

local function nearest(root: Instance, name: string, at: Vector3, reach: number): Model?
	local best, bestD = nil, reach
	for _, d in root:GetDescendants() do
		if d.Name == name and d:IsA("Model") then
			local dist = (d:GetPivot().Position - at).Magnitude
			if dist < bestD then
				best, bestD = d, dist
			end
		end
	end
	return best
end

function ForgeFixups.run(
	opts: { root: Instance? }?
): { moved: number, already: number, lights: number, missing: { string } }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local res = { moved = 0, already = 0, lights = 0, missing = {} :: { string } }
	for _, d in (root :: Instance):GetDescendants() do
		if d:IsA("PointLight") then
			local m = d:FindFirstAncestorWhichIsA("Model")
			local rule = m and ForgeFixups.LIGHTS[m.Name]
			if rule then
				d.Range = rule.range
				d.Brightness = rule.brightness
				res.lights += 1
			end
		end
	end
	for _, mv in ForgeFixups.MOVES do
		local m = nearest(root :: Instance, mv.name, mv.to.Position, 0.05)
		if m then
			res.already += 1
		else
			m = nearest(root :: Instance, mv.name, mv.from, mv.reach or 2.5)
			if not m then
				table.insert(res.missing, mv.name .. " at " .. tostring(mv.from))
				continue
			end
			m:PivotTo(mv.to)
			res.moved += 1
		end
		local attr = PIVOT_ATTR[mv.name]
		if attr and m then
			m:SetAttribute(attr, mv.to)
		end
	end
	return res
end

return ForgeFixups
