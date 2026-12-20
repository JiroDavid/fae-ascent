--!strict
-- Studio-only: the one safe order for rebuilding Aster's ground layers. Each step leaves the next one's input intact:
--   1 garden   AsterGarden.build() repaints terrain (it lowers the street corridors again itself) and replants
--   2 paving   AsterPaving.build() lays the stone, lowers terrain under it, dresses the floor meshes, merges, collision
--   3 monument AsterMonument.build() rebuilds the set pieces and re-applies their surfaces pass (steel blade)
--   4 squares  AsterSquares.build() stands the stalls and benches on the paving
-- AsterSeam is superseded by AsterPaving and refuses to run while workspace.AsterPaving exists.
-- require(AsterRebuild).run({ garden = true, paving = true, monument = true, squares = true })
local AsterRebuild = {}

type Steps = { garden: boolean?, paving: boolean?, monument: boolean?, squares: boolean? }

function AsterRebuild.run(steps: Steps): { [string]: any }
	local Map = script.Parent
	local out: { [string]: any } = {}
	if steps.garden then
		out.garden = (require(Map.AsterGarden) :: any).build()
	end
	local Paving = require(Map.AsterPaving) :: any
	if steps.paving then
		out.paving = Paving.build()
	elseif steps.garden and workspace:FindFirstChild("AsterPaving") then
		out.dressed = Paving.dressMeshes()
	end
	if steps.monument then
		out.monument = (require(Map.AsterMonument) :: any).build()
	end
	if steps.squares then
		out.squares = (require(Map.AsterSquares) :: any).build()
	end
	return out
end

return AsterRebuild
