--!strict
-- how wet the world is, and what that does to a surface. A game script cannot change a material's maps, so wet means:
-- a darker part colour, a little Reflectance, and (once uploaded) a swap to a "_wet" MaterialVariant with a low
-- roughness map that holds the puddle mask
local Wetness = {}

Wetness.SOAK_SECONDS = 25
Wetness.DRY_SECONDS = 110
Wetness.STEPS = 3
-- studs around the camera that get wet
Wetness.REACH = { High = 110, Medium = 70, Low = 0 } :: { [string]: number }

export type Surface = { dark: number, shine: number }

Wetness.SURFACES = {
	Cobblestone = { dark = 0.3, shine = 0.1 },
	Pavement = { dark = 0.3, shine = 0.1 },
	Brick = { dark = 0.22, shine = 0.05 },
	Slate = { dark = 0.25, shine = 0.1 },
	Rock = { dark = 0.28, shine = 0.08 },
	Sandstone = { dark = 0.26, shine = 0.05 },
	Limestone = { dark = 0.24, shine = 0.05 },
	Concrete = { dark = 0.26, shine = 0.06 },
	Granite = { dark = 0.24, shine = 0.1 },
	Wood = { dark = 0.28, shine = 0.04 },
	WoodPlanks = { dark = 0.28, shine = 0.05 },
	ClayRoofTiles = { dark = 0.2, shine = 0.08 },
	Ground = { dark = 0.25, shine = 0 },
	Plaster = { dark = 0.1, shine = 0 },
} :: { [string]: Surface }

function Wetness.step(wet: number, rain: number, dt: number): number
	if rain > wet then
		return math.min(rain, wet + dt / Wetness.SOAK_SECONDS)
	end
	return math.max(rain, wet - dt / Wetness.DRY_SECONDS)
end

-- wetness in STEPS stages, so parts are only rewritten a few times per shower
function Wetness.stage(wet: number): number
	return math.floor(math.clamp(wet, 0, 1) * Wetness.STEPS + 0.5) / Wetness.STEPS
end

-- the dry variant the graphics pass gives a surface that has no texture of its own, or nil to leave it
function Wetness.dress(material: string, variant: string, name: string, infected: boolean): string?
	if infected then
		return "FA_infected"
	elseif variant == "FA_plank" and string.sub(name, 1, 6) == "Timber" then
		return "FA_timber"
	elseif variant ~= "" then
		return nil
	elseif material == "Plaster" then
		return "FA_plaster"
	elseif material == "ClayRoofTiles" then
		return "FA_rooftile"
	elseif material == "Ground" then
		return "FA_ground"
	end
	return nil
end

function Wetness.wetVariant(variant: string): string?
	return if variant == "" then nil else variant .. "_wet"
end

function Wetness.colour(colour: Color3, material: string, stage: number): Color3
	local surface = Wetness.SURFACES[material]
	if not surface or stage <= 0 then
		return colour
	end
	local k = 1 - surface.dark * stage
	return Color3.new(colour.R * k, colour.G * k, colour.B * k)
end

return Wetness
