"""Elderwood homeland kit: elven world-tree city pieces in the dockside sample style.
Loaded by art/elder_scene.py (preview renders, FBX export, ElderVibeData.luau).
Blender units, z up, piece origin on the ground, fronts face -Y. Roblox places them at 1.6 studs per unit.
Pieces live in art/parts/elder_tree.py, elder_build.py and elder_nature.py; each defines a *_pieces() list builder.
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "forge_kit.py")).read())

# name: (texture, studs per tile, tint, roughness); tex "@Name" is a built-in Roblox material, "" is plain colour
MATS.clear()
MATS.update({
    "Stone": ("stone", 9, (214, 204, 180), 0.9),
    "StoneDark": ("stone", 9, (150, 148, 128), 0.9),
    "Ashlar": ("stone", 9, (226, 216, 190), 0.9),
    "Cobble": ("cobble", 8, (178, 168, 142), 0.85),
    "Plank": ("plank", 7, (192, 146, 98), 0.75),
    "Timber": ("plank", 5, (116, 82, 56), 0.75),
    "Plaster": ("@Plaster", 0, (228, 216, 186), 0.9),
    "Slate": ("slate", 8, (112, 150, 128), 0.7),
    "SlateRed": ("@Fabric", 0, (150, 62, 48), 0.9),
    "Bark": ("bark", 6, (150, 118, 88), 0.95),
    "BarkPale": ("bark", 6, (212, 200, 176), 0.95),
    "BarkDark": ("bark", 8, (98, 78, 62), 0.95),
    "Rock": ("rock", 14, (128, 146, 150), 0.95),
    "RockDark": ("rock", 14, (92, 104, 108), 0.95),
    "Moss": ("rock", 9, (112, 160, 62), 1.0),
    "RockFar": ("@Fabric", 0, (58, 98, 104), 1.0),
    "Sail": ("@Fabric", 0, (228, 216, 190), 0.9),
    "Cloth": ("@Fabric", 0, (34, 122, 112), 0.9),
    "ClothRed": ("@Fabric", 0, (150, 44, 36), 0.9),
    "Rope": ("@Fabric", 0, (168, 140, 96), 0.95),
    "Iron": ("@CorrodedMetal", 0, (84, 88, 80), 0.6),
    "Steel": ("@Metal", 0, (190, 196, 204), 0.35),
    "Brass": ("@Metal", 0, (196, 156, 84), 0.4),
    "Gold": ("@Metal", 0, (230, 190, 98), 0.3),
    "Water": ("@Glass", 0, (60, 140, 130), 0.1),
    "Glow": ("", 0, (255, 196, 110), 0.5),
    "Spirit": ("", 0, (130, 255, 190), 0.5),
    "Rune": ("", 0, (120, 228, 255), 0.5),
})
NEON = {"Glow": 5, "Spirit": 6, "Rune": 6}

# leaf and flower cards; several names share one picture so Studio can tint them apart
CARDS.update({"LeavesGold": "leaves", "LeavesDeep": "leaves", "Fern": "leaves_fine", "Wisteria": "blossom"})
CARD_TINT = {
    "Leaves": (150, 205, 112), "LeavesFine": (170, 214, 120), "LeavesGold": (255, 196, 76), "LeavesDeep": (96, 150, 90),
    "Fern": (150, 230, 120), "Vine": (160, 210, 120), "Wisteria": (196, 186, 255), "Blossom": (255, 236, 210),
    "FlowerPink": (255, 255, 255), "FlowerWhite": (255, 255, 255),
}
_forge_material = material


def material(key):
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = _forge_material(key)
    if key in CARDS and key in CARD_TINT:
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        mix = nt.nodes.new("ShaderNodeVectorMath")
        mix.operation = "MULTIPLY"
        mix.inputs[1].default_value = [(c / 255) ** 2.2 for c in CARD_TINT[key]]
        nt.links.new(tex.outputs["Color"], mix.inputs[0])
        nt.links.new(mix.outputs[0], b.inputs["Base Color"])
    return m


class EPiece(FPiece):
    """FPiece plus spirit lights (green-cyan) and named markers: Seat, Npc, Counter, Door, Attach"""

    def __init__(self, name):
        super().__init__(name)
        self.spirits = []
        self.marks = MARKS.setdefault(name, [])

    def mark(self, kind, x, y, z, rz=0.0):
        self.marks.append((kind, x, y, z, rz))

    def spirit(self, pos):
        self.spirits.append(tuple(pos))


MARKS = {}
PROFILES = {}


def as_epiece(p):
    """turns a vibe/interiors Piece (e.g. from house()) into an EPiece in place"""
    p.__class__ = EPiece
    p.fires = getattr(p, "fires", [])
    p.col = COLLIDERS.setdefault(p.name, [])
    p.props = PROPS.setdefault(p.name, [])
    p.spirits = []
    p.marks = MARKS.setdefault(p.name, [])
    return p


def elantern(p, pos, s=1.0, chain=0.0, mat="Timber", glow="Glow"):
    """elven lantern: a teardrop cage with a leaf cap"""
    x, y, z = pos
    p.box(glow, (0.75 * s, 0.75 * s, 1.0 * s), (x, y, z))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p.beam(mat, (x + math.cos(a) * 0.5 * s, y + math.sin(a) * 0.5 * s, z - 0.55 * s),
               (x + math.cos(a) * 0.12 * s, y + math.sin(a) * 0.12 * s, z + 0.75 * s), 0.12 * s)
    p.tube(mat, [(x, y, z - 0.65 * s), (x, y, z - 0.5 * s)], [0.55 * s, 0.55 * s], 8)
    p.tube(mat, [(x, y, z + 0.55 * s), (x, y, z + 0.8 * s), (x, y, z + 1.05 * s)], [0.6 * s, 0.35 * s, 0.08 * s], 8)
    for i in range(int(chain / 0.42)):
        p.box("Iron", (0.24, 0.07, 0.46) if i % 2 else (0.07, 0.24, 0.46), (x, y, z + 1.1 * s + i * 0.42))
    if glow == "Spirit":
        p.spirits.append((x, y, z)) if hasattr(p, "spirits") else None
    else:
        p.lights.append((x, y, z))


def root(p, start, direction, length, radius, seed, drop=1.0, mat="Bark", sides=9, segs=7, taper=0.82):
    """a buttress root from start along direction (xy), arching down into the ground; returns the points"""
    r = random.Random(seed)
    d = Vector((direction[0], direction[1], 0)).normalized()
    side = Vector((-d.y, d.x, 0))
    pts, radii = [], []
    sx, sy, sz = start
    for i in range(segs + 1):
        t = i / segs
        wob = side * math.sin(t * 3.1 + seed) * length * 0.06
        z = sz * (1 - t) ** 1.6 - drop * t * t
        pts.append(Vector((sx, sy, 0)) + d * length * t + wob + Vector((0, 0, z)))
        radii.append(radius * (1 - t * taper) * r.uniform(0.92, 1.08))
    p.tube(mat, pts, radii, sides)
    return pts, radii


exec(open(os.path.join(HERE, "parts", "elder_tree.py")).read())
exec(open(os.path.join(HERE, "parts", "elder_build.py")).read())
exec(open(os.path.join(HERE, "parts", "elder_nature.py")).read())


def build_all():
    """ELDER_PARTS=tree,build,nature limits which part files are built (for quick previews)"""
    want = os.environ.get("ELDER_PARTS", "nature,build,tree").split(",")
    made = {}
    for key, fn in (("nature", nature_pieces), ("build", build_pieces), ("tree", tree_pieces)):
        if key in want:
            made[key] = fn()
    return made.get("tree", []) + made.get("build", []) + made.get("nature", [])
