"""A sheet of val pictures with the items' true boxes (green) and what a detector found (red, class and confidence), to look at by eye.
Takes the first pictures of the file that have an item or a found box: not picked by hand.
Usage: sheet_found.py <data dir> <val json> <boxes.json> <out.jpg> [count] [--conf 0.3]
"""
import collections
import json
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from classes import CLASSES  # noqa: E402

data, out = pathlib.Path(sys.argv[1]), sys.argv[4]
truth, boxes = json.loads((data / "annotations" / sys.argv[2]).read_text()), json.loads(open(sys.argv[3]).read())
count = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5].isdigit() else 12
conf = float(sys.argv[sys.argv.index("--conf") + 1]) if "--conf" in sys.argv else 0.3
true, found = collections.defaultdict(list), collections.defaultdict(list)
for a in truth["annotations"]:
    true[a["image_id"]].append(a)
for b in boxes:
    if b["score"] >= conf:
        found[b["image_id"]].append(b)
images = [im for im in truth["images"] if true[im["id"]] or found[im["id"]]][:count]
cols, W, H = 4, 520, 400
sheet = Image.new("RGB", (cols * W, -(-len(images) // cols) * H), "white")
for k, im in enumerate(images):
    picture = Image.open(data / im["file_name"]).convert("RGB")
    s = min(W / picture.width, H / picture.height)
    picture = picture.resize((int(picture.width * s), int(picture.height * s)))
    d = ImageDraw.Draw(picture)
    for a in true[im["id"]]:
        x, y, w, h = (v * s for v in a["bbox"])
        d.rectangle([x - 3, y - 3, x + w + 3, y + h + 3], outline=(0, 220, 0), width=2)
    for b in found[im["id"]]:
        x, y, w, h = (v * s for v in b["bbox"])
        d.rectangle([x, y, x + w, y + h], outline=(255, 0, 0), width=2)
        d.text((x + 2, max(0, y - 12)), f"{CLASSES[b['category_id'] - 1]} {b['score']:.2f}", fill=(255, 0, 0))
    sheet.paste(picture, (k % cols * W, k // cols * H))
sheet.save(out, quality=88)
