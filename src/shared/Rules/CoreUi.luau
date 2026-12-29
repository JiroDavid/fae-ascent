--!strict
-- Roblox's own player list and chat lie above every window of the game and catch the clicks meant for it. They go while
-- something holds the screen, and come back exactly as they were when the last one lets go
export type Keeper = { hold: (who: string) -> (), release: (who: string) -> () }

local CoreUi = {}

CoreUi.COVERING = { "PlayerList", "Chat" }
-- never shown: the game has its own health bar and its own bag and no tools, the wheel of emotes opens over the fight and
-- its dances break into the stances, and the capture button stands where the skills are (it is still in Roblox's menu)
CoreUi.NEVER = { "Health", "Backpack", "EmotesMenu", "Captures" }

function CoreUi.keeper(get: (string) -> boolean, set: (string, boolean) -> ()): Keeper
	local holders: { [string]: boolean } = {}
	local before: { [string]: boolean } = {}
	return {
		hold = function(who)
			local first = next(holders) == nil
			holders[who] = true
			if first then
				for _, name in CoreUi.COVERING do
					before[name] = get(name)
					set(name, false)
				end
			end
		end,
		release = function(who)
			if not holders[who] then
				return
			end
			holders[who] = nil
			if next(holders) == nil then
				for name, on in before do
					if on then
						set(name, true)
					end
				end
				table.clear(before)
			end
		end,
	}
end

return CoreUi
