"""Check the photo set: every image opens, and a sheet of samples with their boxes drawn. Usage: det_check.py <data dir> <out.jpg>"""
import collections, json, random, sys
from PIL import Image, ImageDraw
D, out = sys.argv[1:3]
rows = [json.loads(l) for l in open(f'{D}/manifest.jsonl')]
bad, small = [], collections.Counter()
for m in rows:
    try:
        with Image.open(f"{D}/images/{m['src']}/{m['id']}.jpg") as im:
            im.verify()
    except Exception as e:  # noqa: BLE001
        bad.append((m['src'], m['id'], repr(e)))
print('images', len(rows), 'that do not open', len(bad), bad[:5])
random.seed(1)
want = [('lvis', 'pen_like'), ('oi', 'pen_like'), ('lvis', 'battery'), ('lvis', 'sock'), ('oi', 'ball'), ('oi', 'block'), ('lvis', 'bottle_cap'), ('oi', 'shoe'),
        ('oi', 'tube'), ('lvis', 'key'), ('oi', 'coin'), ('lvis', 'shoe')]
sheet = Image.new('RGB', (4 * 480, 3 * 400), 'white')
for k, (s, c) in enumerate(want):
    m = random.choice([m for m in rows if m['src'] == s and any(b['cls'] == c for b in m['boxes'])])
    im = Image.open(f"{D}/images/{s}/{m['id']}.jpg").convert('RGB'); w, h = im.size
    d = ImageDraw.Draw(im)
    for b in m['boxes']:
        x0, y0, x1, y1 = b['box']
        d.rectangle([x0 * w, y0 * h, x1 * w, y1 * h], outline='red' if b['cls'] == c else 'yellow', width=max(2, w // 250))
    im.thumbnail((480, 370)); sheet.paste(im, (k % 4 * 480, k // 4 * 400 + 28))
    ImageDraw.Draw(sheet).text((k % 4 * 480 + 6, k // 4 * 400 + 6), f'{s} {c} {m["id"]}', fill='black')
sheet.save(out, quality=85)
