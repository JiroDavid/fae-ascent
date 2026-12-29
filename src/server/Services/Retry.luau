--!strict
-- something from Roblox that can fail for a moment, like an uploaded model: three tries with a pause between them
local TRIES = 3

-- nil when it failed every time, what went wrong is in the output
local function retry<T>(what: string, load: () -> T): T?
	for try = 1, TRIES do
		local ok, result = pcall(load)
		if ok then
			return result
		end
		warn(`{what} did not load, try {try} of {TRIES}: {result}`)
		if try < TRIES then
			task.wait(2 * try)
		end
	end
	return nil
end

return retry
