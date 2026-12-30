"""tiles.py OUT COLS TILE_W TILE_H "IMAGE|label" ...  : labelled tiles, row by row (used by pair.sh and sheet.sh)."""
import sys

from PIL import Image, ImageDraw, ImageFont

out, cols, w, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
cells = sys.argv[5:]
page = Image.new("RGB", (w * cols, h * ((len(cells) + cols - 1) // cols)), (60, 60, 66))
font = ImageFont.load_default(size=20)
for i, cell in enumerate(cells):
    path, _, label = cell.partition("|")
    tile = Image.new("RGB", (w, h), (0, 0, 0))
    if path:
        im = Image.open(path).convert("RGB")
        tile.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    draw = ImageDraw.Draw(tile)
    draw.rectangle((0, 0, draw.textlength(label, font=font) + 12, 28), fill=(0, 0, 0))
    draw.text((6, 2), label, font=font, fill=(255, 210, 60) if label.endswith("+0") else (255, 255, 255))
    draw.rectangle((0, 0, w - 1, h - 1), outline=(60, 60, 66))
    page.paste(tile, (i % cols * w, i // cols * h))
page.save(out, quality=90)
print(out, "%dx%d, %d tiles" % (page.width, page.height, len(cells)))
