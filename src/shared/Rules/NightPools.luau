--!strict
-- which of the dark's unlit sources (a window, a mushroom) get one of the few pooled lights: the nearest ones, never
-- two close enough for their pools to run together, and none where a lamp already stands
local NightPools = {}

export type Source = { at: Vector3 }

-- sources within reach of here, nearest first; lit: where lights already are. Returns indices into sources
function NightPools.pick(
	sources: { Source },
	lit: { Vector3 },
	here: Vector3,
	most: number,
	reach: number,
	space: number
): { number }
	local near = {}
	for i, source in sources do
		local far = (source.at - here).Magnitude
		if far <= reach then
			table.insert(near, { i = i, far = far })
		end
	end
	table.sort(near, function(a, b)
		return a.far < b.far
	end)
	local chosen, taken = {}, {}
	for _, entry in near do
		if #chosen >= most then
			break
		end
		local at = sources[entry.i].at
		local free = true
		for _, other in taken do
			if (at - other).Magnitude < space then
				free = false
				break
			end
		end
		if free then
			for _, other in lit do
				if (at - other).Magnitude < space then
					free = false
					break
				end
			end
		end
		if free then
			table.insert(chosen, entry.i)
			table.insert(taken, at)
		end
	end
	return chosen
end

return NightPools
