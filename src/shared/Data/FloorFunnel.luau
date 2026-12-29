--!strict
-- the steps of the Floor 1 funnel: the race, then every quest taken and finished, in the order of the chain. The numbers
-- are places in this list, so after the chain has changed only look at the dates since then
local Quest = require("../Rules/Quest")

local steps: { string } = { "choose race" }
for _, id in Quest.ORDER do
	table.insert(steps, "take " .. id)
	table.insert(steps, "finish " .. id)
end

return steps
