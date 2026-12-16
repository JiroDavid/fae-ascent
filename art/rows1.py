"""Density pass job 1, row houses of the City of Aster in TRUE WORLD COORDINATES: one FBX (out/rows1.fbx), insert at the world origin.
Weavers Row (A, north side of Weavers Lane, doors south), Spindle Row (B, south side, doors north), Castle Mews Row (N, Castle Hill).
  #41 Weaver's House      R41_Weaver_*      stone, a wide low loom window, hipped roof with a round corner turret, attic dormer   FULL
  #42 Dyer's House        R42_Dyer_*        stone and half timber, crow-stepped side gables, dyed cloth drying on poles under the eaves
  #43 Cooper's House      R43_Cooper_*      jettied half timber, side gable with two dormers, hoop sign, a side cart door         FULL
  #44 Chandler's House    R44_Chandler_*    cross gable over a timber oriel bay, a candle shop window with a fold-down counter
  #45 Potter's House      R45_Potter_*      all stone, a stone outside stair to the upper door, pots on every sill, a round kiln flue
  #46 Cobbler's House     R46_Cobbler_*     jettied gable to the lane, a low bow window, boot sign
  #47 Rope-maker's House  R47_Ropemaker_*   half-hipped roof, a timber balcony, rope coils on wall pegs, a covered side passage
  #48 Scribe's House      R48_Scribe_*      tall narrow steep gable to the lane, a study oriel, a low side wing under a lean-to
  #49 Fletcher's House    R49_Fletcher_*    hipped roof with a timber corner turret, a loft hatch gablet with a hoist beam      FULL
  #50 Tinker's House      R50_Tinker_*      steep crow-stepped gable to the lane, pots and pans on the jetty beam
  #97 Printer's House     R97_Printer_*     fine ashlar, hipped roof, a full-height round corner tower, broadsheets by the door  FULL
  #98 Dye-vat House       R98_Dyevat_*      stone, crow-stepped gables, an open-arched lean-to over the coloured vats
  #99 Smokehouse Cottage  R99_Smokehouse_*  low stone cottage under a steep roof, two shed dormers, a smoke louvre on the ridge
Colours only from city_palette.py. Each house is built in its plot's local frame (origin at the plot centre on the plot floor,
the ground floor top at local z 0, front door towards local -Y) and placed by density_plots.json.
Mesh groups (each rolls over to a new mesh before the triangle limit):
  <B>_Stone_*  <B>_Body_*        collide     walls, footings, floors, steps, stairs, decks, frames, party-wall halves (_Stone_Party)
  <B>_Roof*  <B>_Props*  <B>_Glow*   no collide
  <B>_Seat_<n>  <B>_Bed_<n>  <B>_Counter_<n>  <B>_NPC_<n> (0.5 stud standing spots, no collide)"""
import math
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\craft_lib.py").read(), globals())
exec(open(ART + r"\craft_props.py").read(), globals())
exec(open(ART + r"\craft_build.py").read(), globals())
exec(open(ART + r"\housesb_lib.py").read(), globals())
exec(open(ART + r"\rows1_lib.py").read(), globals())
exec(open(ART + r"\rows1_a.py").read(), globals())
exec(open(ART + r"\rows1_b.py").read(), globals())

HOUSES = (("weaver", weaver), ("dyer", dyer), ("cooper", cooper), ("chandler", chandler), ("potter", potter), ("cobbler", cobbler),
          ("ropemaker", ropemaker), ("scribe", scribe), ("fletcher", fletcher), ("tinker", tinker),
          ("printer", printer), ("dyevat", dyevat), ("smokehouse", smokehouse))
ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), [k for k, _ in HOUSES])
FITS = []
for key, fn in HOUSES:
    if key not in ONLY:
        continue
    fn()
    if "nodefight" not in sys.argv:
        defight()
        facefix()
    FITS.append(report_fit())

publish(BUILT, 0)
SOLIDS = None
_total, _count, _per = 0, 0, {}
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    _k = "_".join(_o.name.split("_")[:2])
    _per[_k] = _per.get(_k, 0) + _t
    assert _t < 15000, (_o.name, _t)
print(f"ROWS1 {_count} meshes, {_total} triangles, fits {sum(FITS)}/{len(FITS)}, per house {_per}")
