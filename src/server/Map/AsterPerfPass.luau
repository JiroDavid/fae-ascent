--!strict
-- Studio-only post-build pass for Aster (docs/PERF.md, "Aster optimisation results"). Run it after any Aster
-- rebuild (AsterRebuild.run calls it last); it is idempotent and reversible.
--   shadow    CastShadow off on parts whose shadow cannot show: invisible ones and visible ones under SHADOW_MAX
--             studs in every dimension. Large exteriors, characters and NPC rigs are never touched.
--   fidelity  CollisionFidelity Box on MeshParts nothing can collide with, query or touch (CanCollide, CanQuery and
--             CanTouch all false): their Default/Precise decomposition only cost memory. A part that later becomes
--             collidable, queryable or touchable gets its own fidelity back (heal) on the next apply. AsterPaving
--             and AsterIsle are skipped: AsterPaving.collision and AsterIsleCollision.revert switch collision on
--             there. Anything else that makes a boxed part collide must call AsterPerfPass.unbox(part) first.
--   dedupe    MeshId of a duplicate upload swapped (ApplyMesh) to one canonical upload of the SAME geometry
--             (positions, UVs and normals checked face by face with EditableMesh), from AsterMeshDedupData, so
--             the copies can be instanced into one draw call.
-- Every write stores the old value as attribute Perf_<Property> first and skips parts that already carry it.
-- require(AsterPerfPass).apply({ shadow = true, fidelity = true, dedupe = true }) / .revert({ ... })
local AsterPerfPass = {}

AsterPerfPass.SHADOW_MAX = 2
-- ground layers that builders query and switch collision on; nothing in them qualifies today
local SKIP_ROOTS = { AsterPaving = true, AsterIsle = true }
local CHUNK = 1000

export type Opts = { shadow: boolean?, fidelity: boolean?, dedupe: boolean? }
type Desc = {
	className: string,
	transparency: number,
	size: Vector3,
	castShadow: boolean,
	canCollide: boolean,
	canQuery: boolean,
	canTouch: boolean,
}

function AsterPerfPass.roots(): { Instance }
	local out = {}
	for _, c in workspace:GetChildren() do
		if string.sub(c.Name, 1, 5) == "Aster" and not SKIP_ROOTS[c.Name] then
			table.insert(out, c)
		end
	end
	return out
end

-- pure rules, tested in tests/asterperf.spec.luau
function AsterPerfPass.wantsNoShadow(d: Desc, maxStuds: number?): boolean
	if not d.castShadow then
		return false
	end
	if d.transparency >= 1 then
		return true
	end
	local m = maxStuds or AsterPerfPass.SHADOW_MAX
	return d.size.X < m and d.size.Y < m and d.size.Z < m
end

function AsterPerfPass.wantsBox(d: Desc): boolean
	return d.className == "MeshPart" and not d.canCollide and not d.canQuery and not d.canTouch
end

local function describe(p: BasePart): Desc
	return {
		className = p.ClassName,
		transparency = p.Transparency,
		size = p.Size,
		castShadow = p.CastShadow,
		canCollide = p.CanCollide,
		canQuery = p.CanQuery,
		canTouch = p.CanTouch,
	}
end

local function inRig(p: Instance): boolean
	local m = p:FindFirstAncestorOfClass("Model")
	while m do
		if m:FindFirstChildOfClass("Humanoid") then
			return true
		end
		m = m:FindFirstAncestorOfClass("Model")
	end
	return false
end

-- give a part its own collision back before it collides, is queried or touched
function AsterPerfPass.unbox(p: BasePart)
	local old = p:GetAttribute("Perf_CollisionFidelity")
	if typeof(old) == "string" and p:IsA("MeshPart") then
		p.CollisionFidelity = (Enum.CollisionFidelity :: any)[old]
		p:SetAttribute("Perf_CollisionFidelity", nil)
	end
end

local function eachPart(fn: (BasePart) -> ())
	local n = 0
	for _, root in AsterPerfPass.roots() do
		for _, d in root:GetDescendants() do
			if d:IsA("BasePart") then
				fn(d)
				n += 1
				if n % CHUNK == 0 then
					task.wait()
				end
			end
		end
	end
end

local function dedupMap(): { [string]: string }
	local ok, data = pcall(function()
		return require(script.Parent:FindFirstChild("AsterMeshDedupData") :: ModuleScript) :: any
	end)
	return if ok and type(data) == "table" then data.remap else {}
end

-- MeshId cannot be written from Studio scripts; ApplyMesh can, but it also copies TextureID, CollisionFidelity and
-- RenderFidelity from the source, so the part's own values are put back (same geometry, so same collision)
local sources: { [string]: MeshPart } = {}
local function sourceFor(id: string): MeshPart?
	local s = sources[id]
	if s and s.MeshId == id then
		return s
	end
	local ok, made = pcall(function()
		return game:GetService("AssetService"):CreateMeshPartAsync(Content.fromUri(id))
	end)
	if ok and made then
		sources[id] = made
		return made
	end
	return nil
end

local function swapMesh(p: MeshPart, id: string): boolean
	local src = sourceFor(id)
	if not src then
		return false
	end
	local tex, fid, rfid, ds, size = p.TextureID, p.CollisionFidelity, p.RenderFidelity, p.DoubleSided, p.Size
	local ok = pcall(function()
		p:ApplyMesh(src)
	end)
	if not ok then
		return false
	end
	p.TextureID = tex
	p.RenderFidelity = rfid
	if p.CollisionFidelity ~= fid then
		p.CollisionFidelity = fid
	end
	p.Size = size
	return p.MeshId == id and p.DoubleSided == ds
end

function AsterPerfPass.apply(opts: Opts?): { [string]: number }
	local o: Opts = opts or { shadow = true, fidelity = true, dedupe = true }
	local out = { shadow = 0, fidelity = 0, healed = 0, dedupe = 0, dedupeFailed = 0 }
	local remap = if o.dedupe then dedupMap() else {}
	eachPart(function(p)
		local d = describe(p)
		if
			o.shadow
			and p:GetAttribute("Perf_CastShadow") == nil
			and AsterPerfPass.wantsNoShadow(d)
			and not inRig(p)
		then
			p:SetAttribute("Perf_CastShadow", true)
			p.CastShadow = false
			out.shadow += 1
		end
		-- dedupe before fidelity: ApplyMesh can bring a decomposition back that the fidelity step then boxes again
		if o.dedupe and p:IsA("MeshPart") and p:GetAttribute("Perf_MeshId") == nil then
			local to = remap[p.MeshId]
			if to then
				local old = p.MeshId
				if swapMesh(p, to) then
					p:SetAttribute("Perf_MeshId", old)
					out.dedupe += 1
				else
					out.dedupeFailed += 1
				end
			end
		end
		if o.fidelity and p:IsA("MeshPart") then
			local had = p:GetAttribute("Perf_CollisionFidelity")
			if had ~= nil and not AsterPerfPass.wantsBox(d) then
				AsterPerfPass.unbox(p)
				out.healed += 1
			elseif had == nil and AsterPerfPass.wantsBox(d) and p.CollisionFidelity ~= Enum.CollisionFidelity.Box then
				p:SetAttribute("Perf_CollisionFidelity", p.CollisionFidelity.Name)
				p.CollisionFidelity = Enum.CollisionFidelity.Box
				out.fidelity += 1
			elseif had ~= nil and p.CollisionFidelity ~= Enum.CollisionFidelity.Box then
				-- a mesh swap or rebuild put the decomposition back
				p.CollisionFidelity = Enum.CollisionFidelity.Box
				out.fidelity += 1
			end
		end
	end)
	return out
end

function AsterPerfPass.revert(opts: Opts?): { [string]: number }
	local o: Opts = opts or { shadow = true, fidelity = true, dedupe = true }
	local out = { shadow = 0, fidelity = 0, dedupe = 0 }
	eachPart(function(p)
		if o.shadow and p:GetAttribute("Perf_CastShadow") ~= nil then
			p.CastShadow = p:GetAttribute("Perf_CastShadow") == true
			p:SetAttribute("Perf_CastShadow", nil)
			out.shadow += 1
		end
		if o.fidelity and p:GetAttribute("Perf_CollisionFidelity") ~= nil then
			AsterPerfPass.unbox(p)
			out.fidelity += 1
		end
		if o.dedupe and p:IsA("MeshPart") then
			local old = p:GetAttribute("Perf_MeshId")
			if typeof(old) == "string" and swapMesh(p, old) then
				p:SetAttribute("Perf_MeshId", nil)
				out.dedupe += 1
			end
		end
	end)
	return out
end

return AsterPerfPass
