--!nonstrict
--[[
	RollWatch: measures the weapon-spin bug while the game runs, however the
	attack was animated. Run it before AND after a fix and compare.

	local stop = RollWatch.start(character, weaponPart, Vector3.yAxis, Vector3.zAxis, "greatsword")
	-- do the attack, then
	stop() -- prints total roll and the worst moments

	"Roll" is turning around the blade's own length, on top of what its swing needs.
	A clean thrust is under 5 degrees in total.
]]
local RollWatch = {}

-- Pure: roll in degrees between two weapon rotations. Also returns the new blade direction.
function RollWatch.between(a, b, bladeAxis, edgeAxis)
	local d0, d1 = a:VectorToWorldSpace(bladeAxis), b:VectorToWorldSpace(bladeAxis)
	local e0, e1 = a:VectorToWorldSpace(edgeAxis), b:VectorToWorldSpace(edgeAxis)
	local axis = d0:Cross(d1)
	local s = axis.Magnitude
	if s > 1e-5 then
		e0 = CFrame.fromAxisAngle(axis / s, math.atan2(s, d0:Dot(d1))):VectorToWorldSpace(e0)
	end
	return math.deg(math.atan2(e0:Cross(e1):Dot(d1), e0:Dot(e1))), d1
end

function RollWatch.start(character, weapon, bladeAxis, edgeAxis, label)
	local root = character:WaitForChild("HumanoidRootPart")
	local last, started, total, spikes = nil, os.clock(), 0, {}
	local conn = game:GetService("RunService").PostSimulation:Connect(function()
		local now = root.CFrame:ToObjectSpace(weapon.CFrame)
		if last then
			local roll = RollWatch.between(last, now, bladeAxis, edgeAxis)
			total += math.abs(roll)
			if math.abs(roll) > 4 then
				table.insert(spikes, { t = os.clock() - started, roll = roll })
			end
		end
		last = now
	end)
	return function()
		conn:Disconnect()
		print(("[RollWatch] %s: %.0f degrees of roll in total"):format(label or "weapon", total))
		table.sort(spikes, function(x, y) return math.abs(x.roll) > math.abs(y.roll) end)
		for i = 1, math.min(8, #spikes) do
			print(("  %.2fs: %+.0f deg in one frame"):format(spikes[i].t, spikes[i].roll))
		end
		return total
	end
end

return RollWatch
