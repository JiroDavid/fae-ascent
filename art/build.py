"""Headless build. blender.exe -b --factory-startup --python art/build.py [-- landmarks|halls|spire|ruins]"""
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
SETS = {"landmarks": "LandData", "halls": "HallData", "spire": "SpireData", "ruins": "RuinData"}
SCRIPT = next((a for a in sys.argv if a in SETS), "kit")
MODULE = SETS.get(SCRIPT, "KitData")
exec(open(ART + "\\" + SCRIPT + ".py").read(), {"__name__": SCRIPT})
exec(open(ART + r"\paint.py").read(), {"__name__": "paint"})
exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": SCRIPT, "MODULE": MODULE})
