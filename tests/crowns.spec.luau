local Crowns = require("../src/shared/Rules/Crowns")

-- an oak of the meadow and a fir of the cloister: half sizes of a leaf layer
local OAK, FIR = { 17, 8.5, 15.5 }, { 28.5, 42.5, 29 }

local function goal(kind: string, at: { number }, half: { number }, eye: boolean): number
	local more = if eye then Crowns.EYE else Crowns.SIGHT
	local depth = Crowns.depth(at[1], at[2], at[3], half[1] + more, half[2] + more, half[3] + more)
	return Crowns.goal(kind, depth, eye)
end

return {
	["leaves and branches of trees, hedges and bushes are found by name"] = function()
		for _, pair in
			{
				{ "AParkOak", "LeavesDeep" },
				{ "AParkOak", "LeafMass" },
				{ "EFir", "LeavesFine" },
				{ "EFir", "FarLeaf" },
				{ "Hedge", "HedgeLeaves_Leaves" },
				{ "MPine", "Pine" },
				{ "EFern", "Fern" },
				{ "FSEmberTree", "Ember" },
			}
		do
			assert(Crowns.kind(pair[1], pair[2]) == "leaf", pair[2])
		end
		assert(Crowns.kind("ETreeA", "Vine") == "vine")
		assert(Crowns.kind("EFir", "BarkDark") == "wood" and Crowns.kind("AParkOak", "BarkOak") == "wood")
	end,
	["walls, rocks and what grows on them stay"] = function()
		for _, pair in
			{
				{ "RockC", "LeavesFine" },
				{ "EMossRockC", "Fern" },
				{ "VinesA", "Vine" },
				{ "Cladding", "Vine" },
				{ "EGiant", "LeavesDeep" },
				{ "FloraBlossomB", "Petal" },
				{ "EFir", "Collider" },
				{ "Hedge", "HedgeCollider" },
				{ "AsterFoundation", "Wall" },
			}
		do
			assert(Crowns.kind(pair[1], pair[2]) == nil, `{pair[1]}/{pair[2]}`)
		end
		-- a trunk that collides pushes the camera, small things and huge ones do not count
		assert(not Crowns.counts(20, 44, 20, true))
		assert(not Crowns.counts(4, 5, 4, false) and not Crowns.counts(12, 1, 12, false))
		assert(not Crowns.counts(152, 132, 152, false) and Crowns.counts(105, 57, 100, false))
	end,
	["an eye in a crown sees no leaf of it, and one outside leaves it whole"] = function()
		for _, half in { OAK, FIR } do
			assert(goal("leaf", { 0, 0, 0 }, half, true) == 1)
			assert(goal("leaf", { half[1] * 0.8, 0, 0 }, half, true) == 1)
			assert(goal("leaf", { half[1] + 12, 0, 0 }, half, true) == 0)
			assert(goal("leaf", { 0, -half[2] - 9, 0 }, half, true) == 0)
		end
	end,
	["nothing jumps while the camera moves through a crown"] = function()
		for _, kind in { "leaf", "wood" } do
			local last = goal(kind, { -40, 2, 3 }, OAK, true)
			assert(last == 0)
			local top = 0
			for i = 1, 400 do
				local now = goal(kind, { -40 + i * 0.2, 2, 3 }, OAK, true)
				assert(math.abs(now - last) < 0.12, `{kind} {i}: {last} to {now}`)
				last, top = now, math.max(top, now)
			end
			assert(last == 0 and (if kind == "leaf" then top == 1 else top > 0.7 and top < 0.8))
		end
	end,
	["the way to the player counts, the bush he stands in does not"] = function()
		assert(#Crowns.shares(2) == 0)
		for _, far in { 4, 11, 18, 60 } do
			local shares = Crowns.shares(far)
			assert(#shares >= 1 and #shares <= 8)
			assert(math.abs(shares[#shares] * far - (far - 2.5)) < 1e-6)
			for i = 2, #shares do
				assert(shares[i] > shares[i - 1])
			end
		end
	end,
	["quick away, soft back, and never past its goal"] = function()
		local function time(from: number, to: number): number
			local now, t = from, 0
			while now ~= to do
				local nextOne = Crowns.step(now, to, 1 / 60)
				assert(nextOne >= 0 and nextOne <= 1 and math.abs(nextOne - now) < 0.1)
				now = nextOne
				t += 1 / 60
				assert(t < 2)
			end
			return t
		end
		assert(time(0, 1) < 0.22 and time(1, 0) > 0.5)
		assert(Crowns.shown(0) == 0 and Crowns.shown(1) == 1 and Crowns.shown(0.05) < 0.01)
	end,
}
