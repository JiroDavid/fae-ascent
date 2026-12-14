local fs = require("@lune/fs")
local process = require("@lune/process")

local passed, failed = 0, 0
local files = fs.readDir("tests")
table.sort(files)
for _, file in files do
	local name = string.match(file, "^(.*%.spec)%.luau$")
	if not name then
		continue
	end
	local ok, spec = pcall(require, "./" .. name)
	if not ok then
		failed += 1
		print(`FAIL {file}: {spec}`)
		continue
	end
	for test, run in spec do
		local success, problem = pcall(run)
		if success then
			passed += 1
		else
			failed += 1
			print(`FAIL {name} "{test}": {problem}`)
		end
	end
end
print(`{passed} passed, {failed} failed`)
process.exit(if failed > 0 then 1 else 0)
