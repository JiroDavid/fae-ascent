--!strict
-- who has nothing but small talk for this player right now: no job, no counter and no workbench. Quests.client keeps
-- it, NpcTalk.client opens the talk box for them instead of an empty sheet
local Callers = {
	quiet = {} :: { [string]: boolean },
	-- something people say about this player, nil before he has done anything
	rumour = nil :: (() -> string?)?,
}

return Callers
