"""Headless build. blender.exe -b --factory-startup --python art/build.py [-- landmarks|halls|spire|ruins|homes|grand|wilds [--dry]]"""
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
SETS = {"landmarks": "LandData", "halls": "HallData", "spire": "SpireData", "ruins": "RuinData",
        "homes": "HomeData", "grand": "GrandData", "wilds": "WildData", "city": "CityData", "flora": "FloraData",
        "cityhalls": "CityHallData", "cityhomes": "CityHomeData", "citygreat": "CityGreatData",
        "tower": "TowerData", "guildtest": "GuildTestData", "viaduct": "ViaductData",
        "cottages": "CottageData", "walls": "WallData", "harbour": "HarbourData", "life": "LifeData", "stones": "IslandData", "cliff": "IslandData", "isle": "IslandData", "plaza": "PlazaData",
        "foundation": "FoundationData", "guildhall": "GuildHallData", "cathedral": "CathedralData", "castle": "CastleData"}
SCRIPT = next((a for a in sys.argv if a in SETS), "kit")
FILE = "city" if SCRIPT.startswith("city") else "aster" if SCRIPT in ("cottages", "walls", "harbour", "life") else SCRIPT
MODULE = SETS.get(SCRIPT, "KitData")
built = {"__name__": SCRIPT}
exec(open(ART + "\\" + FILE + ".py").read(), built)
if "--dry" in sys.argv:
    sys.exit(0)
# buildings on the foundation take the island's flat paint (paint_flat.py GAIN/WARM) under their own palette file
PAINT = open(ART + (r"\paint_found.py" if SCRIPT == "foundation" else r"\paint_flat.py" if SCRIPT in ("stones", "cliff", "isle", "guildhall", "cathedral", "castle") else r"\paint.py")).read()
exec(PAINT.replace("TerrainPalette", {"guildhall": "GuildHallPalette", "cathedral": "CathedralPalette", "castle": "CastlePalette"}[SCRIPT]) if SCRIPT in ("guildhall", "cathedral", "castle") else PAINT, {"__name__": "paint"})
exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": SCRIPT, "MODULE": MODULE, "SOLIDS": built.get("SOLIDS")})
