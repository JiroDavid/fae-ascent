"""kit_bake with the box pack only: the concave UV packer took over three minutes on small many-island kit pieces
(machiya stone footings, 2026-12-21), the box pack alone takes about a second. Use moon_bakefast.bake like kit_bake.bake."""
import bpy
import kit_bake


class _UV:
    def __getattr__(self, name):
        op = getattr(bpy.ops.uv, name)
        if name != "pack_islands":
            return op

        def pack(**kw):
            if kw.get("shape_method") == "CONCAVE":
                return {"FINISHED"}
            return op(**kw)
        return pack


class _Ops:
    uv = _UV()

    def __getattr__(self, name):
        return getattr(bpy.ops, name)


class _Bpy:
    ops = _Ops()

    def __getattr__(self, name):
        return getattr(bpy, name)


kit_bake.bpy = _Bpy()
bake = kit_bake.bake
