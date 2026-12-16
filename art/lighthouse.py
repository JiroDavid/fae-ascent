"""The LIGHTHOUSE of Aster, harbour set 3 (out/lighthouse.fbx, insert at the world origin): a hollow striped stone tower on the
Lighthouse pad (plot #6), a spiral stair up to the lamp gallery, a glowing lamp room and a teal cap (magic light).
blender.exe -b --factory-startup --python art/build.py -- lighthouse"""
import json
import math
import random
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())

L = json.load(open(ART + r"\plan\foundation_layout.json"))["lighthouse"]
CX, CY = L["centre"]
Z0 = L["plinth_z"]
N = 20
H = 52.0

M = Matrix.Identity(4)
A = Bldg("Lighthouse")
BUILT.append(A)
rng.seed(9601)


def radius(z):
    return 13.0 - 4.5 * min(1.0, z / H)


def arc(g, r0, r1, a0, a1, z0, z1, colour):
    extrude(g, M, [(CX + r0 * math.cos(a0), CY + r0 * math.sin(a0)), (CX + r1 * math.cos(a0), CY + r1 * math.sin(a0)),
                   (CX + r1 * math.cos(a1), CY + r1 * math.sin(a1)), (CX + r0 * math.cos(a1), CY + r0 * math.sin(a1))], "z", z0, z1, colour)


DOOR = (14, 15)  # wall segments facing -y (towards the landing path)
A.use("Stone_Walls")
course = 2.0
for k in range(int(H / course)):
    z = k * course
    stripe = int(z // 10) % 2
    r = radius(z)
    for i in range(N):
        if i in DOOR and z < 10.0:
            continue
        a0 = 2 * PI * i / N + 0.012
        a1 = 2 * PI * (i + 1) / N - 0.012
        col = (WINE if stripe else (LIME[(i + k) % len(LIME)]))
        arc(A.stonework, r - 1.6, r, a0, a1, Z0 + z, Z0 + z + course - 0.04, col)
    if k % 5 == 4:
        for i in range(N):
            arc(A.stonework, radius(z) - 0.2, radius(z) + 0.5, 2 * PI * i / N, 2 * PI * (i + 1) / N, Z0 + z + 1.6, Z0 + z + 2.0, TRIM[0])
for i in range(N):
    arc(A.stonework, 0.01, radius(0) + 1.6, 2 * PI * i / N, 2 * PI * (i + 1) / N, Z0 - 1.5, Z0 + 0.3, LIMED[i % len(LIMED)])
A.use("Stone_Base", "Body_Interior")
steps = 58
for k in range(steps):
    a = -PI / 2 + PI / 3 + k * (2 * PI / 17)
    z = Z0 + 0.3 + k * (H - 0.6) / steps
    r = radius(z - Z0) - 1.8
    f = M @ frame(CX, CY, z, a)
    A.box(A.R["Body_Interior"], f, ((r + 1.6) / 2, 0, 0.3), (r - 1.6, 2.6, 0.6), LIGHTWOOD if k % 2 else OAK2)
    A.box(A.props, f, (1.9, 0, 2.2), (0.3, 0.3, 3.4), IRON)
A.tube(A.R["Body_Interior"], M, CX, CY, Z0, Z0 + H, 1.5, 1.2, OAK, 10)
top = Z0 + H
for i in range(N):
    if i not in (18, 19, 0, 1, 2, 3, 4):
        arc(A.R["Body_Interior"], 4.0, 12.5, 2 * PI * i / N, 2 * PI * (i + 1) / N, top - 0.6, top, TIMBER)
    for j in (0,):
        a = 2 * PI * (i + 0.5) / N
        A.box(A.props, M, (CX + 12.0 * math.cos(a), CY + 12.0 * math.sin(a), top + 1.8), (0.4, 0.4, 3.6), IRON)
    arc(A.props, 11.8, 12.3, 2 * PI * i / N, 2 * PI * (i + 1) / N, top + 3.4, top + 3.8, IRON)
for i in range(8):
    a = 2 * PI * (i + 0.5) / 8
    A.box(A.R["Body_Frame"], M, (CX + 6.4 * math.cos(a), CY + 6.4 * math.sin(a), top + 5.0), (0.6, 0.6, 10.0), IRON)
A.box(A.glow, M, (CX, CY, top + 5.2), (4.6, 4.6, 5.6), GLOW)
A.tube(A.R["Body_Frame"], M, CX, CY, top, top + 2.4, 2.2, 1.8, TRIM[1], 10)
for k in range(5):
    rr = 7.8 * (1 - k / 5) + 0.4
    extrude(A.roof, M, circle(CX, CY, rr, 16), "z", top + 10.0 + k * 1.8, top + 11.8 + k * 1.8, TEAL[k % len(TEAL)])
A.tube(A.props, M, CX, CY, top + 19.0, top + 24.0, 0.35, 0.2, IRON, 8)
A.props.blob(Vector((CX, CY, top + 24.4)), 0.8, GOLD)
# door frame and a few things at the foot
for a in (2 * PI * 14 / N, 2 * PI * 16 / N):
    A.box(A.R["Body_Frame"], M, (CX + (radius(0) - 0.6) * math.cos(a), CY + (radius(0) - 0.6) * math.sin(a), Z0 + 5.0), (1.0, 1.0, 10.0), OAK)
A.box(A.R["Body_Frame"], M, (CX, CY - radius(5) + 0.9, Z0 + 10.3), (8.0, 1.2, 0.9), OAK)
for x, y in ((-7.0, -15.0), (7.5, -14.5), (9.0, -12.0)):
    barrel(CX + x, CY + y, Z0 - 1.0, 1.2, 3.0)
crate(CX - 10.0, CY - 12.0, Z0 - 1.0, 2.4, 0.2)
mana_lantern(M, CX - 5.5, CY - 14.0, Z0 + 7.0, 0.7, hang=True)
A.box(A.props, M, (CX - 5.5, CY - 14.0, Z0 + 3.0), (0.4, 0.4, 7.0), OAK)
npc(CX + 4.0, CY - 16.0, Z0)
npc(CX + 9.0, CY + 1.0, top)

defight()
facefix()
ASSETS = BUILT
publish(ASSETS, 0)
SOLIDS = None
_total, _count = 0, 0
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    assert _t < 15000, (_o.name, _t)
print(f"LIGHTHOUSE {_count} meshes, {_total} triangles")
