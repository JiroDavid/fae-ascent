--!strict
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
-- combat is built in the lab for now (lab/README.md)
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
require(script.Parent:WaitForChild("MobView")).start()
