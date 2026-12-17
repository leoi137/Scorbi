"""A sheet of pictures with their boxes drawn, to check labels by eye. Usage: sheet.py <rows.jsonl> <images dir> <out.jpg> [count] [--boxed]"""
import json
import pathlib
import sys

from PIL import Image, ImageDraw

rows = [json.loads(line) for line in open(sys.argv[1])]
if "--boxed" in sys.argv:
    rows = [r for r in rows if r["boxes"]]
rows = rows[: int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else 12]
cols = 4
sheet = Image.new("RGB", (cols * 640, -(-len(rows) // cols) * 500), "white")
for k, r in enumerate(rows):
    name = r["id"].split("/")[-1]
    image = Image.open(next(pathlib.Path(sys.argv[2]).rglob(f"{name}.jpg"))).convert("RGB").resize((640, 480))
    d = ImageDraw.Draw(image)
    for b in r["boxes"]:
        x0, y0, x1, y1 = b["box"]
        d.rectangle([x0 * 640 - 2, y0 * 480 - 2, x1 * 640 + 2, y1 * 480 + 2], outline="red")
        d.text((x0 * 640, y0 * 480 - 14), f"{b.get('kind', b['cls'])} {b.get('distance_m', '')}", fill="red")
    sheet.paste(image, (k % cols * 640, k // cols * 500 + 20))
    ImageDraw.Draw(sheet).text((k % cols * 640 + 4, k // cols * 500 + 4), f"{r['id']} {r.get('floor', '')} lens {r.get('lens_height_m', '')} m, {r.get('lens_down_deg', '')} deg down", fill="black")
sheet.save(sys.argv[3], quality=88)
