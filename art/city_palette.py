"""One shared colour set for the whole City of Aster, so every building looks made from the same stone, tile and timber.
Plain hex strings only: each building file turns them into tints with tints(*CITY_X) or hexc(...).
Colours follow Jiro's reference (NEW/city_colour_ref.png): cream limestone, salmon terracotta houses, teal copper spires, grey-green big roofs."""

CITY_STONE = ("DCD2BF", "D3C8B2", "E1D8C7", "CFC4AE", "D8CDB8")
CITY_STONE_DARK = ("C3B7A1", "B9AD97", "CABEA8")
CITY_TRIM = ("ECE4D4", "E4DBCA")
CITY_PLASTER = ("EFE3C8", "EAD9B8")
CITY_PAVE = ("DCD5C5", "D5CEBE", "E1DBCC", "D0C8B7", "D8D0BF")

CITY_TERRA = ("D2704F", "C9644A", "DB7F5E", "BF5C41", "D88666")
CITY_ORANGE = ("DE8A45", "D47A38", "E79A58", "C86F33", "DB8F52")   # sword academy, barracks and swordsmen housing roofs
CITY_TEAL = ("34979F", "3FA3AB", "2C8A92", "4DAFB5", "389BA3")
CITY_TEAL_DARK = ("2A7D85", "33898F", "24707A")
CITY_GREEN_ROOF = ("5E7F72", "67897B", "567569", "708F82", "5C7C70")
CITY_TIMBER = ("7A5A3C", "6E5034", "866444")
CITY_TIMBER_DARK = ("5E4531", "523A28")

CITY_NAVY = "2C4A86"
CITY_GOLD = "B98A3E"
CITY_WINE = "8C2F3A"
CITY_IRON = "3A3634"
CITY_LAWN = ("9DB27B", "95AC74", "A3B783", "8FA66E")

RULES = """
- Walls: CITY_STONE only (CITY_STONE_DARK for plinths and quoins, CITY_TRIM for window frames and cornices). No other wall colours.
- House, shop and tavern roofs: CITY_TERRA. Towers, spires, domes, turrets and gate roofs: CITY_TEAL (CITY_TEAL_DARK for ribs).
  Large halls, cathedral and castle main roofs: CITY_GREEN_ROOF with CITY_TEAL spires. No slate blue.
- Roof colour tells what a building is: teal/blue-green = magic, money, religion (CITY_TEAL, extravagant for the magic academy and its dormitories); terracotta red = neutral places, vendors, NPC housing; orange (CITY_ORANGE) = sword academy, barracks and swordsmen housing; brown timber roofs (CITY_TIMBER) = unclaimed houses with no banner.
- Timber frames, doors, beams and furniture: CITY_TIMBER and CITY_TIMBER_DARK. Castle banners and accents: gold and white (royal). Blue banners will mean magic and red banners swords, both to be redesigned later.
- Small tint variation within a family is fine and wanted, but never leave the family.
"""
