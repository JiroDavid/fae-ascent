--!nocheck
-- Elderwood window paper merge (docs/PERF.md, "Elderwood paper merge results"). Paste through execute_luau
-- (datamodel Edit) after Rojo has synced src/server/Map/PerfPassElderPaper.luau and ElderPaperData.luau.
--   MODE = "apply"   merge every group ElderPaperData knows (idempotent; panes go to ServerStorage.PerfBackup_ElderPaper)
--   MODE = "revert"  put every pane back and remove the merged parts (idempotent)
--   MODE = "upload"  upload a mesh for each group ElderPaperData lacks (up to LIMIT per call, progress kept in
--                    ServerStorage.PerfElderPaperUploads), then MODE = "data" prints the lines for ElderPaperData.luau
local MODE = "apply"
local LIMIT = 120

local AssetService = game:GetService("AssetService")
local HttpService = game:GetService("HttpService")
local ServerStorage = game:GetService("ServerStorage")
-- require fresh copies: Studio caches a required ModuleScript, so a Rojo edit to ElderPaperData would not be seen
local map = game.ServerScriptService.Server.Map
local fresh = Instance.new("Folder")
fresh.Name = "PerfElderPaperModules"
map.PerfPassElderPaper:Clone().Parent = fresh
map.ElderPaperData:Clone().Parent = fresh
fresh.Parent = ServerStorage
local P = require(fresh.PerfPassElderPaper)
local Data = require(fresh.ElderPaperData)
fresh:Destroy()

local function store(): StringValue
	local s = ServerStorage:FindFirstChild("PerfElderPaperUploads")
	if not s then
		s = Instance.new("StringValue")
		s.Name = "PerfElderPaperUploads"
		s.Value = "{}"
		s.Parent = ServerStorage
	end
	return s
end

if MODE == "apply" then
	local r = P.run()
	return string.format(
		"groups=%d merged=%d panes=%d missing=%d pruned=%d",
		r.groups,
		r.merged,
		r.panes,
		r.missing,
		r.pruned
	)
elseif MODE == "revert" then
	local r = P.revert()
	return string.format("reverted groups=%d panes=%d", r.groups, r.panes)
elseif MODE == "upload" then
	local s = store()
	local done = HttpService:JSONDecode(s.Value)
	local cache, n, fails = {}, 0, {}
	for _, item in P.collect() do
		local g = item.group
		if Data[g.sig] or done[g.sig] then
			continue
		end
		if n >= LIMIT then
			break
		end
		local em, c = P.geometry(g.panes, cache)
		local content
		for _ = 1, 6 do
			local ok, res = pcall(function()
				return AssetService:CreatePlatformContentAsync(em, Enum.AssetType.Mesh, { Name = "ElderPaper" })
			end)
			if ok then
				content = res
				break
			end
			if type(res) == "table" and res.Code == "RateLimited" then
				task.wait((res.RetryAfter or 20) + 1)
			else
				table.insert(
					fails,
					g.sig
						.. " "
						.. (
							type(res) == "table" and tostring(res.Code) .. " " .. tostring(res.Message) or tostring(res)
						)
				)
				break
			end
		end
		em:Destroy()
		if content then
			local id = tonumber(string.match(content.Uri, "^rbxassetid://(%d+)"))
			done[g.sig] = { id, math.round(c.X * 1e4) / 1e4, math.round(c.Y * 1e4) / 1e4, math.round(c.Z * 1e4) / 1e4 }
			s.Value = HttpService:JSONEncode(done)
			n += 1
		end
	end
	for _, em in cache do
		em:Destroy()
	end
	local total = 0
	for _ in done do
		total += 1
	end
	return string.format("uploaded %d this call, %d stored, fails %d\n%s", n, total, #fails, table.concat(fails, "\n"))
elseif MODE == "data" then
	local done = HttpService:JSONDecode(store().Value)
	local keys = {}
	for k in done do
		table.insert(keys, k)
	end
	table.sort(keys)
	local lines = {}
	for _, k in keys do
		local e = done[k]
		table.insert(
			lines,
			string.format('\t["%s"] = { %d, %s, %s, %s },', k, e[1], tostring(e[2]), tostring(e[3]), tostring(e[4]))
		)
	end
	return table.concat(lines, "\n")
end
