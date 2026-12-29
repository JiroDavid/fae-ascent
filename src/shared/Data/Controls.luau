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
		name = "Block or aim",
		keys = { "MouseRightButton", "LeftAlt", "MouseMiddleButton" },
		pad = { "ButtonL2" },
		when = "fight",
		quiet = true,
		shown = { key = "Right click", pad = "L2" },
		shares = "the camera is turned without holding the button (ShoulderCamera)",
		files = { COMBAT },
	},
	{
		name = "Finish",
		keys = { "H" },
		pad = { "DPadDown" },
		when = "fight",
		quiet = true,
		shown = { key = "H", pad = "D-pad down" },
		files = { "src/client/Finishers.luau" },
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
}

local Controls = {}
Controls.rows = rows

-- what the KEYS tab shows, for the device in hand
-- what is written on the key of a skill: Q E R C X, or the button of the pad
function Controls.skillKey(slot: string, pad: boolean): string
	for _, row in rows do
		local shown = row.shown
		if shown and (row.name == "Four skills" or row.name == "Ultimate") then
			local keys = string.split(shown.key or "", " ")
			local at = table.find(keys, slot)
			if at then
				local buttons = if #keys == 1 then { shown.pad or "" } else string.split(shown.pad or "", " ")
				return if pad then buttons[at] else slot
			end
		end
	end
	return slot
end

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
