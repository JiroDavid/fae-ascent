-- pure rules of src/server/Map/AsterPerfPass.luau (Studio-only module; the rules take plain tables)
local function vec(x, y, z)
	return { X = x, Y = y, Z = z }
end

local function load()
	-- the module only touches Roblox globals inside its functions, so a stub workspace is enough to require it
	return require("../src/server/Map/AsterPerfPass")
end

local function part(over)
	local d = {
		className = "MeshPart",
		transparency = 0,
		size = vec(1, 1, 1),
		castShadow = true,
		canCollide = false,
		canQuery = false,
		canTouch = false,
	}
	for k, v in over or {} do
		d[k] = v
	end
	return d
end

return {
	["small visible parts stop casting, large ones keep it"] = function()
		local P = load()
		assert(P.wantsNoShadow(part({ size = vec(1.9, 0.5, 1.2) })), "1.9 stud cup should stop casting")
		assert(not P.wantsNoShadow(part({ size = vec(2.1, 0.5, 0.5) })), "a 2.1 stud long part keeps its shadow")
		assert(not P.wantsNoShadow(part({ size = vec(40, 30, 20) })), "a wall keeps its shadow")
		assert(not P.wantsNoShadow(part({ size = vec(1, 1, 1) }), 0.5), "custom limit respected")
	end,
	["invisible parts stop casting whatever their size"] = function()
		local P = load()
		assert(P.wantsNoShadow(part({ transparency = 1, size = vec(50, 50, 50) })))
	end,
	["parts already without shadow are left alone"] = function()
		local P = load()
		assert(not P.wantsNoShadow(part({ castShadow = false })))
	end,
	["box collision only when nothing can collide, query or touch"] = function()
		local P = load()
		assert(P.wantsBox(part()))
		assert(not P.wantsBox(part({ canCollide = true })), "collidable keeps its hitbox")
		assert(not P.wantsBox(part({ canQuery = true })), "queryable keeps its shape")
		assert(not P.wantsBox(part({ canTouch = true })), "touchable keeps its shape")
		assert(not P.wantsBox(part({ className = "Part" })), "only MeshParts")
	end,
}
