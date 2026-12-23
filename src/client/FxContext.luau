--!strict
-- what an effect in KitFx/<race>.luau is told about the move it belongs to
local Moves = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Data.Moves)

export type Context = {
	-- the caster's root when this event happened: -Z is ahead, the floor is 3 studs down
	cf: CFrame,
	-- the point on the ground under the caster
	floor: Vector3,
	char: Model,
	root: BasePart,
	id: string,
	move: Moves.Move,
	-- which hit this is and how many there are; 0 for an event that is not on a hit
	index: number,
	count: number,
	-- extra reach from the skill tree, 0.2 is 20% bigger; multiply sizes that show the hit area by 1 + reach
	reach: number,
	colour: Color3,
	-- true for the player at this screen; keep effects lighter for others
	mine: boolean,
	-- how fast time runs, below 1 only in the lab's slow motion
	speed: number,
	-- the hand that holds the weapon (weapon points to -Z) and the far end of the blade; "left" or "right" asks for that
	-- hand, for a weapon in both or an empty palm (its tip is where a weapon would end)
	hand: (side: string?) -> CFrame,
	tip: (side: string?) -> Vector3,
	-- runs when the move ends or is cut short: destroy what must not outlive it
	cleanup: (() -> ()) -> (),
}

return {}
