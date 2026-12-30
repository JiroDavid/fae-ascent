-- paste into the Studio command bar (or run with execute_luau) in Edit mode, in a place that has src/shared as
-- ReplicatedStorage.Shared. Loads every id of Data/BossSounds and prints one line each: length, level of the loudest
-- 50 ms, peak, and how late the sound really starts. Nothing is left in the place
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
-- a clone, so an edited file is read again in the same session
local copy = Shared.Data.BossSounds:Clone()
local BossSounds = require(copy)

local RATE, AT_ONCE, WAIT = 2000, 8, 20
-- seconds of silence before a warning is noticeably late
local LATE = 0.12

local ids = {}
for id in BossSounds.ASSETS do
	table.insert(ids, id)
end
table.sort(ids)
local warns = {}
for kind, spec in BossSounds.CREATURES do
	for attack, warn in spec.warns do
		for _, layer in warn.layers do
			for _, id in layer.ids do
				warns[id] = `{kind} {attack}`
			end
		end
	end
end

local function db(value: number): number
	return if value > 0 then 20 * math.log10(value) else -120
end

local function measure(id: number): string
	local player = Instance.new("AudioPlayer")
	player.Asset = `rbxassetid://{id}`
	player.Parent = workspace
	local began = os.clock()
	while not player.IsReady and os.clock() - began < WAIT do
		task.wait(0.2)
	end
	local name = BossSounds.ASSETS[id].name
	if not player.IsReady then
		player:Destroy()
		return `NOT LOADABLE {id} {name}`
	end
	local length = player.TimeLength
	local span = math.min(length, 8)
	local wave = player:GetWaveformAsync(NumberRange.new(0, span), math.max(math.ceil(span * RATE), 100))
	player:Destroy()
	if #wave == 0 then
		return `NO WAVEFORM {id} {name} length {string.format("%.2f", length)}`
	end
	local peak = 0
	for _, v in wave do
		peak = math.max(peak, math.abs(v))
	end
	local window = math.max(math.floor(#wave * 0.05 / span), 1)
	local loudest = 0
	for first = 1, #wave - window + 1, window do
		local sum = 0
		for i = first, first + window - 1 do
			sum += wave[i] * wave[i]
		end
		loudest = math.max(loudest, math.sqrt(sum / window))
	end
	local onset = 0
	for i, v in wave do
		if math.abs(v) >= peak * 0.1 then
			onset = (i - 1) / #wave * span
			break
		end
	end
	local note = if warns[id] and onset > LATE then ` LATE WARNING ({warns[id]})` else ""
	return string.format(
		"%d length %.2f rms %.1f peak %.1f onset %.2f %s%s",
		id,
		length,
		db(loudest),
		db(peak),
		onset,
		name,
		note
	)
end

local lines, running, at = {}, 0, 0
while at < #ids or running > 0 do
	while running < AT_ONCE and at < #ids do
		at += 1
		local index = at
		running += 1
		task.spawn(function()
			local ok, line = pcall(measure, ids[index])
			lines[index] = if ok then line else `FAILED {ids[index]} {line}`
			running -= 1
		end)
	end
	task.wait(0.1)
end
copy:Destroy()
local bad = 0
for _, line in lines do
	print(line)
	if not string.match(line, "^%d") then
		bad += 1
	end
end
print(`{#ids} ids checked, {bad} not usable`)
