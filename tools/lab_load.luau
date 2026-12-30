-- run in Edit in the lab: brings every script to the state on the disk without a Rojo session. Before it, in the repo:
--   python3 tools/lab_map.py
--   python3 -m http.server 8766 --bind 127.0.0.1
-- A script with a fault in its text is left as it was and named in the answer
local HttpService = game:GetService("HttpService")
local BASE = "http://localhost:8766/"
local SCRIPTS = { ModuleScript = true, LocalScript = true, Script = true }

local before = HttpService.HttpEnabled
HttpService.HttpEnabled = true

local map = HttpService:JSONDecode(HttpService:GetAsync(BASE .. "lab/out/map.json", true))
local jobs = {}
local function walk(node: any, at: Instance, top: boolean)
	for _, child in node.children or {} do
		local found: Instance? = at:FindFirstChild(child.name)
		if top then
			local ok, service = pcall(game.GetService, game, child.className)
			found = if ok then service else nil
		end
		local isScript = SCRIPTS[child.className]
		if found and isScript and found.ClassName ~= child.className then
			local fresh = Instance.new(child.className)
			fresh.Name = child.name
			for _, kid in found:GetChildren() do
				kid.Parent = fresh
			end
			found:Destroy()
			fresh.Parent = at
			found = fresh
		end
		if not found and (isScript or child.className == "Folder" or child.className == "BoolValue") then
			local fresh = Instance.new(child.className)
			fresh.Name, fresh.Parent = child.name, at
			found = fresh
		end
		if found then
			if isScript then
				for _, path in child.filePaths or {} do
					if path:match("%.luau?$") then
						local clean = path:gsub("\\", "/")
						-- the map names them as seen from lab/
						clean = if clean:sub(1, 3) == "../" then clean:sub(4) else "lab/" .. clean
						if not map.fresh or map.fresh[clean] then
							table.insert(jobs, { found, clean })
						end
					end
				end
			end
			walk(child, found, false)
		end
	end
end
walk(map, game, true)

local changed, faults, left = {}, {}, #jobs
local function work()
	while #jobs > 0 do
		local job = table.remove(jobs) :: any
		local target, path = job[1], job[2]
		local ok, text = pcall(HttpService.GetAsync, HttpService, BASE .. path:gsub(" ", "%%20"), true)
		if not ok then
			table.insert(faults, `{path}: {text}`)
			left -= 1
			continue
		end
		-- a script may hold 200000 characters: the big clip files are mostly indents
		if #text >= 190000 then
			text = text:gsub("\n\t+", "\n")
		end
		if target.Source ~= text then
			local good, why = loadstring(text)
			if good then
				local wrote, err = pcall(function()
					target.Source = text
				end)
				table.insert(if wrote then changed else faults, if wrote then target.Name else `{path}: {err}`)
			else
				table.insert(faults, `{path}: {why}`)
			end
		end
		left -= 1
	end
end
for _ = 1, 8 do
	task.spawn(work)
end
while left > 0 do
	task.wait(0.1)
end
HttpService.HttpEnabled = before
return `{#changed} changed, {#faults} faults\n{table.concat(faults, "\n")}\n{table.concat(changed, " ")}`
