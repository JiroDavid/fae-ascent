"""Headless build. blender.exe -b --factory-startup --python art/build.py [-- landmarks|halls|spire|ruins|homes|grand|wilds [--dry]]"""
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
SETS = {"landmarks": "LandData", "halls": "HallData", "spire": "SpireData", "ruins": "RuinData",
        "homes": "HomeData", "grand": "GrandData", "wilds": "WildData", "city": "CityData", "flora": "FloraData",
        "cityhalls": "CityHallData", "cityhomes": "CityHomeData", "citygreat": "CityGreatData",
        "tower": "TowerData", "guildtest": "GuildTestData", "viaduct": "ViaductData",
        "cottages": "CottageData", "walls": "WallData", "harbour": "HarbourData", "life": "LifeData", "stones": "IslandData", "cliff": "IslandData", "isle": "IslandData", "plaza": "PlazaData",
        "foundation": "FoundationData", "guildhall": "GuildHallData", "cathedral": "CathedralData", "castle": "CastleData", "civic": "CivicData"}
if "craft" in sys.argv:  # craft set (craft.py): flat paint under CraftPalette, then export
    built = {"__name__": "craft"}
    exec(open(ART + r"\craft.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "CraftPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "craft", "MODULE": "CraftData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "dground" in sys.argv or "dgreen" in sys.argv:  # density pass job 6 ground cover and lower flights (dground.py) / planting and street furniture (dgreen.py)
    NAME = "dground" if "dground" in sys.argv else "dgreen"
    built = {"__name__": NAME}
    exec(open(ART + "\\" + NAME + ".py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", {"dground": "DGroundPalette", "dgreen": "DGreenPalette"}[NAME]), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": NAME, "MODULE": {"dground": "DGroundData", "dgreen": "DGreenData"}[NAME], "SOLIDS": None})
    sys.exit(0)
if "rows1" in sys.argv:  # density pass job 1 row houses (rows1.py): flat paint under Rows1Palette, then export
    built = {"__name__": "rows1"}
    exec(open(ART + r"\rows1.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "Rows1Palette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "rows1", "MODULE": "Rows1Data", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "rows3" in sys.argv:  # density pass job 3 row houses, Tanners Lane west (rows3.py): flat paint under Rows3Palette, then export
    built = {"__name__": "rows3"}
    exec(open(ART + r"\rows3.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "Rows3Palette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "rows3", "MODULE": "Rows3Data", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "rows4" in sys.argv:  # density pass job 4 row houses G, I, J south of the plaza (rows4.py): flat paint under Rows4Palette, then export
    built = {"__name__": "rows4"}
    exec(open(ART + r"\rows4.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "Rows4Palette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "rows4", "MODULE": "Rows4Data", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "rows5" in sys.argv:  # density pass job 5 row houses K, L, M east of the plaza and the guild (rows5.py): flat paint under Rows5Palette, then export
    built = {"__name__": "rows5"}
    exec(open(ART + r"\rows5.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "Rows5Palette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "rows5", "MODULE": "Rows5Data", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "dtowers" in sys.argv:  # density pass slim towers T1-T8 (dtowers.py): flat paint under DTowersPalette, then export
    built = {"__name__": "dtowers"}
    exec(open(ART + r"\dtowers.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "DTowersPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "dtowers", "MODULE": "DTowersData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "rows2" in sys.argv:  # density pass rows C, D, E (rows2.py): flat paint under Rows2Palette, then export
    built = {"__name__": "rows2"}
    exec(open(ART + r"\rows2.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "Rows2Palette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "rows2", "MODULE": "Rows2Data", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "banners" in sys.argv:  # street banner poles (banners.py): flat paint under BannersPalette, then export
    built = {"__name__": "banners"}
    exec(open(ART + r"\banners.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "BannersPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "banners", "MODULE": "BannersData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "harbourset" in sys.argv:  # harbour buildings set 1 (harbourset.py): flat paint under HarbourSetPalette, then export
    built = {"__name__": "harbourset"}
    exec(open(ART + r"\harbourset.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "HarbourSetPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "harbourset", "MODULE": "HarbourSetData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "harbourdocks" in sys.argv:  # docks and boats, harbour set 2 (harbourdocks.py): flat paint under HarbourDocksPalette, then export
    built = {"__name__": "harbourdocks"}
    exec(open(ART + r"\harbourdocks.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "HarbourDocksPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "harbourdocks", "MODULE": "HarbourDocksData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "lighthouse" in sys.argv:  # lighthouse, harbour set 3 (lighthouse.py): flat paint under LighthousePalette, then export
    built = {"__name__": "lighthouse"}
    exec(open(ART + r"\lighthouse.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "LighthousePalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "lighthouse", "MODULE": "LighthouseData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "highset" in sys.argv:  # gatehouse, barracks and star tower (highset.py): flat paint under HighSetPalette, then export
    built = {"__name__": "highset"}
    exec(open(ART + r"\highset.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "HighSetPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "highset", "MODULE": "HighSetData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "grounddress" in sys.argv:  # ground layer test patch (grounddress.py): flat paint under GroundPalette, then export
    built = {"__name__": "grounddress"}
    exec(open(ART + r"\grounddress.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "GroundPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "grounddress", "MODULE": "GroundData", "SOLIDS": None})
    sys.exit(0)
if "themecity" in sys.argv:  # sword x magic city-wide pass (theme.py in city mode)
    sys.argv.append("city")
    built = {"__name__": "themecity"}
    exec(open(ART + r"\theme.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "ThemeCityPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "themecity", "MODULE": "ThemeCityData", "SOLIDS": None})
    sys.exit(0)
if "theme" in sys.argv:  # sword x magic test street (theme.py)
    built = {"__name__": "theme"}
    exec(open(ART + r"\theme.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "ThemePalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "theme", "MODULE": "ThemeData", "SOLIDS": None})
    sys.exit(0)
if "market" in sys.argv:  # Market Square stalls, mana well and loose props (aster_market.py)
    built = {"__name__": "market"}
    exec(open(ART + r"\aster_market.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "MarketPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "market", "MODULE": "MarketData", "SOLIDS": None})
    sys.exit(0)
if "squares" in sys.argv:  # civic square fountain, lamp, planter, bench and bollard (aster_squares.py)
    built = {"__name__": "squares"}
    exec(open(ART + r"\aster_squares.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "SquaresPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "squares", "MODULE": "SquaresData", "SOLIDS": None})
    sys.exit(0)
if "monument" in sys.argv:  # Aster main monument, gate plinths and castle lawn circle (aster_monument.py)
    built = {"__name__": "monument"}
    exec(open(ART + r"\aster_monument.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "MonumentPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "monument", "MODULE": "MonumentData", "SOLIDS": None})
    sys.exit(0)
if "greenfill" in sys.argv:  # trees and benches in the empty lawns (greenfill.py)
    built = {"__name__": "greenfill"}
    exec(open(ART + r"\greenfill.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "GreenFillPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "greenfill", "MODULE": "GreenFillData", "SOLIDS": None})
    sys.exit(0)
if "magicacad" in sys.argv:  # east side Magic Academy (magicacad.py): flat paint under MagicAcadPalette, then export
    built = {"__name__": "magicacad"}
    exec(open(ART + r"\magicacad.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "MagicAcadPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "magicacad", "MODULE": "MagicAcadData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "swordacad" in sys.argv:  # east side Sword Academy (swordacad.py): flat paint under SwordAcadPalette, then export
    built = {"__name__": "swordacad"}
    exec(open(ART + r"\swordacad.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "SwordAcadPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "swordacad", "MODULE": "SwordAcadData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
EASTFILL = next((a for a in sys.argv if a in ("eastfill1", "eastfill2", "eastfill3", "eastfill4", "eastfill5")), None)
if EASTFILL:  # east side filler houses, five sets west to east (eastfill.py): flat paint under EastFill<n>Palette, then export
    built = {"__name__": EASTFILL}
    exec(open(ART + r"\eastfill.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "EastFill" + EASTFILL[-1] + "Palette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": EASTFILL, "MODULE": "EastFill" + EASTFILL[-1] + "Data", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "housesb" in sys.argv:  # tier 3 houses set B (housesb.py): flat paint under HousesBPalette, then export
    built = {"__name__": "housesb"}
    exec(open(ART + r"\housesb.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "HousesBPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "housesb", "MODULE": "HousesBData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "housesa" in sys.argv:  # tier 3 houses set A (housesa.py): flat paint under HousesAPalette, then export
    built = {"__name__": "housesa"}
    exec(open(ART + r"\housesa.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "HousesAPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "housesa", "MODULE": "HousesAData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "smallshops" in sys.argv:  # tier 2 small buildings (smallshops.py): flat paint under SmallShopsPalette, then export
    built = {"__name__": "smallshops"}
    exec(open(ART + r"\smallshops.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "SmallShopsPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "smallshops", "MODULE": "SmallShopsData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
if "social" in sys.argv:  # social set (social.py): flat paint under SocialPalette, then export
    built = {"__name__": "social"}
    exec(open(ART + r"\social.py").read(), built)
    if "--dry" not in sys.argv:
        exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "SocialPalette"), {"__name__": "paint"})
        exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "social", "MODULE": "SocialData", "SOLIDS": built.get("SOLIDS")})
    sys.exit(0)
SCRIPT = next((a for a in sys.argv if a in SETS), "kit")
FILE = "city" if SCRIPT.startswith("city") else "aster" if SCRIPT in ("cottages", "walls", "harbour", "life") else SCRIPT
MODULE = SETS.get(SCRIPT, "KitData")
built = {"__name__": SCRIPT}
exec(open(ART + "\\" + FILE + ".py").read(), built)
if "--dry" in sys.argv:
    sys.exit(0)
# buildings on the foundation take the island's flat paint (paint_flat.py GAIN/WARM) under their own palette file
PAINT = open(ART + (r"\paint_found.py" if SCRIPT == "foundation" else r"\paint_flat.py" if SCRIPT in ("stones", "cliff", "isle", "guildhall", "cathedral", "castle", "civic", "plaza") else r"\paint.py")).read()
exec(PAINT.replace("TerrainPalette", {"guildhall": "GuildHallPalette", "cathedral": "CathedralPalette", "castle": "CastlePalette", "civic": "CivicPalette", "plaza": "PlazaPalette"}[SCRIPT]) if SCRIPT in ("guildhall", "cathedral", "castle", "civic", "plaza") else PAINT, {"__name__": "paint"})
exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": SCRIPT, "MODULE": MODULE, "SOLIDS": built.get("SOLIDS")})
