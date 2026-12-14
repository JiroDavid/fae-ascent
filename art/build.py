"""Headless build. blender.exe -b --factory-startup --python art/build.py [-- landmarks]"""
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
SCRIPT, MODULE = ("landmarks", "LandData") if "landmarks" in sys.argv else ("kit", "KitData")
exec(open(ART + "\\" + SCRIPT + ".py").read(), {"__name__": SCRIPT})
exec(open(ART + r"\paint.py").read(), {"__name__": "paint"})
exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": SCRIPT, "MODULE": MODULE})
