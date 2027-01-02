--!strict
-- every key, mouse button and pad button of the game. docs/CONTROLS.md is the same table for people, and
-- tests/controls.spec.luau compares both with what the scripts really bind.
-- An ask is a prompt in the world. On a pad it borrows the button of a quiet row while no fight runs (client/PadKeys);
-- on a keyboard nothing is borrowed, so there an ask needs a key of its own

export type Row = {
	name: string,
	keys: { string },
	pad: { string },
	-- always; fight: with CombatMode or the lab; window: while one is open; fly: while flying in Studio
	when: "always" | "fight" | "window" | "fly",
	-- only while testing: in Studio, or in the lab place
	only: ("studio" | "lab")?,
	quests: boolean?,
	ask: boolean?,
	-- its pad button does nothing while a prompt or a window has it
	quiet: boolean?,
	-- the words in the KEYS tab, left out there without them
	shown: { key: string?, pad: string? }?,
	-- shares its key with something of Roblox on purpose: why that is fine
	shares: string?,
	files: { string },
}

local COMBAT = "src/client/Combat.client.luau"
local MOVEMENT = "src/client/Movement.client.luau"
local DEVFLY = "src/client/DevFly.client.luau"

local rows: { Row } = {
	{
		name = "Attack",
		keys = { "MouseLeftButton", "J" },
		pad = { "ButtonR2" },
		when = "fight",
		quiet = true,
		shown = { key = "Click", pad = "R2" },
		files = { COMBAT },
	},
	{
		name = "Four skills",
		keys = { "Q", "E", "R", "C" },
		pad = { "ButtonX", "ButtonY", "ButtonB", "ButtonR1" },
		when = "fight",
		quiet = true,
		shown = { key = "Q E R C", pad = "X Y B R1" },
		files = { COMBAT },
	},
	{
		name = "Ultimate",
		keys = { "X" },
		pad = { "DPadUp" },
		when = "fight",
		quiet = true,
		shown = { key = "X", pad = "D-pad up" },
		files = { COMBAT },
	},
	{
		name = "Block",
		keys = { "MouseRightButton" },
		pad = { "ButtonL2" },
		when = "fight",
		quiet = true,
		shown = { key = "Right click", pad = "L2" },
		shares = "the camera is turned without holding the button (ShoulderCamera)",
		files = { COMBAT },
	},
	{
		name = "Aim",
		keys = { "LeftAlt", "MouseMiddleButton" },
		pad = {},
		when = "fight",
		quiet = true,
		shown = { key = "Alt" },
		files = { COMBAT },
	},
	{
		name = "Finish",
		keys = { "E" },
		pad = { "ButtonY" },
		when = "fight",
		quiet = true,
		shown = { key = "E", pad = "Y" },
		files = { "src/client/Finishers.luau" },
	},
	{
		-- only while a new player is taught in his homeland, held down. On a pad it takes the button of the menu then
		name = "Skip the training",
		keys = { "Zero" },
		pad = { "DPadRight" },
		when = "fight",
		ask = true,
		shares = "the number keys pick tools, and the game has none",
		files = { "src/client/Training.client.luau" },
	},
	{
		name = "Jump",
		keys = { "Space" },
		pad = { "ButtonA" },
		when = "always",
		quiet = true,
		shares = "it adds the second jump and the wall kick to the jump of Roblox",
		files = { MOVEMENT },
	},
	{
		name = "Sprint",
		keys = { "LeftShift" },
		pad = { "ButtonL3" },
		when = "always",
		shown = { key = "Shift", pad = "L3" },
		shares = "the mouse lock is off in the place (StarterPlayer.EnableMouseLockOption)",
		files = { MOVEMENT },
	},
	{
		name = "Dash",
		keys = { "F" },
		pad = {},
		when = "always",
		shown = { key = "F", pad = "L3 and L1" },
		files = { MOVEMENT },
	},
	{
		name = "Roll",
		keys = { "LeftControl", "Z" },
		pad = { "ButtonL1" },
		when = "always",
		quiet = true,
		shown = { key = "Ctrl or Z", pad = "L1" },
		files = { MOVEMENT },
	},
	{
		-- a pad has no button left: the roll held down stays in a crouch there too
		name = "Crouch, hold to crawl",
		keys = { "CapsLock" },
		pad = {},
		when = "always",
		shown = { key = "Caps Lock" },
		files = { MOVEMENT },
	},
	{
		name = "Lock the camera",
		keys = { "V" },
		pad = { "ButtonR3" },
		when = "always",
		shown = { key = "V", pad = "R3" },
		shares = "the zoom of Roblox has nowhere to go, ShoulderCamera keeps its nearest and furthest the same",
		files = { "src/client/ShoulderCamera.luau" },
	},
	{
		name = "Talk, gather, ferry",
		keys = { "T" },
		pad = { "DPadUp" },
		when = "always",
		ask = true,
		shown = { key = "T", pad = "D-pad up" },
		files = {
			"src/server/Services/NpcRigService.luau",
			"src/server/Services/GatherService.luau",
			"src/server/Map/FerryBuild.luau",
		},
	},
	{
		name = "Sit",
		keys = { "L" },
		pad = { "ButtonX" },
		when = "fight",
		ask = true,
		shown = { key = "L", pad = "X" },
		files = { "src/server/Services/SeatService.luau" },
	},
	{
		name = "Drink",
		keys = { "Five" },
		pad = { "ButtonY" },
		when = "always",
		ask = true,
		shown = { key = "5", pad = "Y" },
		shares = "the number keys pick tools, and the game has none",
		files = { "src/server/Services/DrinkService.luau" },
	},
	{
		name = "Bag",
		keys = { "B" },
		pad = { "DPadLeft" },
		when = "always",
		quiet = true,
		shown = { key = "B", pad = "D-pad left" },
		files = { "src/client/Inventory.client.luau" },
	},
	{
		name = "Tally",
		keys = { "Six" },
		pad = {},
		when = "fight",
		shown = { key = "6" },
		shares = "the number keys pick tools, and the game has none",
		files = { "src/client/Book.client.luau" },
	},
	{
		name = "Attributes",
		keys = { "U" },
		pad = {},
		when = "fight",
		shown = { key = "U" },
		files = { "src/client/Hero.client.luau" },
	},
	{
		name = "Skill tree",
		keys = { "K" },
		pad = {},
		when = "fight",
		shown = { key = "K" },
		files = { "src/client/SkillTree.client.luau" },
	},
	{
		name = "Move the skill tree",
		keys = { "W", "A", "S", "D" },
		pad = { "Thumbstick2" },
		when = "window",
		shares = "nobody walks while the skill tree hides the world",
		files = { "src/client/SkillTree.client.luau" },
	},
	{
		name = "Quests",
		keys = { "Y" },
		pad = {},
		when = "always",
		quests = true,
		shown = { key = "Y" },
		files = { "src/client/Quests.client.luau" },
	},
	{
		name = "Map",
		keys = { "M" },
		pad = {},
		when = "always",
		shown = { key = "M" },
		files = { "src/client/Menu.client.luau" },
	},
	{
		name = "Menu",
		keys = { "G" },
		pad = { "DPadRight" },
		when = "always",
		quiet = true,
		shown = { key = "G", pad = "D-pad right" },
		files = { "src/client/Menu.client.luau" },
	},
	{
		name = "Next window",
		keys = {},
		pad = { "ButtonL1", "ButtonR1" },
		when = "window",
		shown = { pad = "L1 and R1" },
		files = { "src/client/Screens.luau" },
	},
	{
		name = "Next page",
		keys = {},
		pad = { "ButtonL2", "ButtonR2" },
		when = "window",
		shown = { pad = "L2 and R2" },
		files = { "src/client/Screens.luau" },
	},
	{
		name = "Close a window",
		keys = {},
		pad = { "ButtonB" },
		when = "window",
		shown = { pad = "B" },
		files = { "src/client/Screens.luau" },
	},
	{
		name = "Change race",
		keys = { "N" },
		pad = {},
		when = "always",
		only = "studio",
		files = { "src/client/RaceSwap.client.luau" },
	},
	{
		name = "Whole skill tree",
		keys = { "P" },
		pad = {},
		when = "fight",
		only = "studio",
		files = { "src/client/RaceSwap.client.luau" },
	},
	{
		name = "Fly, places, speed",
		keys = { "LeftBracket", "One", "Two", "Three", "Four", "Equals", "Minus" },
		pad = {},
		when = "always",
		only = "studio",
		shares = "the number keys pick tools, and the game has none",
		files = { DEVFLY },
	},
	{
		name = "Up, down, faster",
		keys = { "Space", "E", "LeftControl", "Q", "LeftShift" },
		pad = {},
		when = "fly",
		only = "studio",
		shares = "a flying body does not jump",
		files = { DEVFLY },
	},
	{
		name = "Test panel",
		keys = { "RightBracket" },
		pad = {},
		when = "always",
		only = "lab",
		files = { "lab/client/LabPanel.client.luau" },
	},
	{
		name = "Sound board",
		keys = { "Semicolon" },
		pad = {},
		when = "always",
		only = "lab",
		files = { "lab/client/SoundBoard.client.luau" },
	},
	{
		name = "Kit moves, last one again",
		keys = { "Quote", "Comma" },
		pad = {},
		when = "always",
		only = "lab",
		files = { "lab/client/KitPreview.client.luau" },
	},
}

local Controls = {}
Controls.rows = rows

local PAD: { [string]: string } = {}
for _, name in { "A", "B", "X", "Y", "L1", "L2", "L3", "R1", "R2", "R3" } do
	PAD[name] = "Button" .. name
end

-- the buttons a `shown.pad` speaks of, by the names of their key codes
function Controls.padCodes(text: string): { string }
	local out = {}
	local whole = string.gsub(text, "D%-pad (%l)", function(first)
		return "DPad" .. string.upper(first)
	end)
	for word in string.gmatch(whole, "%w+") do
		local code = if string.find(word, "^DPad") then word else PAD[word]
		if code then
			table.insert(out, code)
		end
	end
	return out
end

-- the pad button of a skill, asked for by its key Q E R C X
function Controls.skillCode(slot: string): string?
	for _, row in rows do
		local shown = row.shown
		if shown and shown.pad and (row.name == "Four skills" or row.name == "Ultimate") then
			local at = table.find(string.split(shown.key or "", " "), slot)
			if at then
				return Controls.padCodes(shown.pad)[at]
			end
		end
	end
	return nil
end

-- a pad button as a word. `said` is what GetStringForKeyCode answers: ButtonCross on PlayStation, ButtonRB on Xbox
local XBOX = {
	ButtonL1 = "LB",
	ButtonL2 = "LT",
	ButtonL3 = "LS",
	ButtonR1 = "RB",
	ButtonR2 = "RT",
	ButtonR3 = "RS",
}
function Controls.padName(code: string, said: string): string
	local way = string.match(code, "^DPad(%a+)$")
	if way then
		return "D-pad " .. string.lower(way)
	end
	return string.match(said, "^Button(%w+)$") or XBOX[code] or (string.gsub(code, "^Button", ""))
end

-- what the KEYS tab shows, for the device in hand
function Controls.list(pad: boolean, combat: boolean, quests: boolean): { { name: string, key: string } }
	local out = {}
	for _, row in rows do
		local shown = row.shown
		local key = shown and (if pad then shown.pad else shown.key)
		if row.name == "Sit" and not combat then
			-- without skills on the keys a chair keeps the usual one, see SeatService
			key = if pad then "X" else "E"
		elseif row.only or (row.when == "fight" and not combat) or (row.quests and not quests) then
			key = nil
		end
		if key then
			table.insert(out, { name = row.name, key = key })
		end
	end
	return out
end

return Controls
