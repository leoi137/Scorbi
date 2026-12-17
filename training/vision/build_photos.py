"""Step 2 of the detector plan: build the photo set. Picks the images of LVIS v1 train and Open Images train that hold our items, writes
manifest.jsonl (one image a line: source, id, url, boxes as class + x0 y0 x1 y1 in shares of the image), then downloads the images.
Rerun to resume: images already on disk are skipped.
Usage: det_build.py <data dir> [--no-download]"""
import collections, csv, json, os, random, sys, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import ijson

D = sys.argv[1]
LVIS = {'pen': 'pen_like', 'pencil': 'pen_like', 'marker': 'pen_like', 'crayon': 'pen_like', 'battery': 'battery',
        'ball': 'ball', 'tennis_ball': 'ball', 'baseball': 'ball', 'ping-pong_ball': 'ball', 'cube': 'block', 'eraser': 'block',
        'lip_balm': 'tube', 'sock': 'sock', 'shoe': 'shoe', 'slipper_(footwear)': 'shoe', 'sandal_(type_of_shoe)': 'shoe',
        'bottle_cap': 'bottle_cap', 'coin': 'coin', 'penny_(coin)': 'coin', 'key': 'key'}
OI = {'Pen': 'pen_like', 'Ball': 'ball', 'Tennis ball': 'ball', 'Golf ball': 'ball', 'Dice': 'block', 'Eraser': 'block',  # not Lipstick: its boxes are mostly painted lips, not tubes
     
      'Sock': 'sock', 'Footwear': 'shoe', 'Sandal': 'shoe', 'Boot': 'shoe', 'Coin': 'coin'}
OI_CAP = 2000          # most images taken for one Open Images class
OI_SHOE_MIN = 0.02     # an Open Images shoe image needs one shoe box this large (share of the image): most are worn, far away, on a street
random.seed(0)

def lvis():
    z = zipfile.ZipFile(f'{D}/lvis/lvis_v1_train.json.zip'); name = z.namelist()[0]
    cat = {c['id']: c['name'] for c in ijson.items(z.open(name), 'categories.item')}
    ours = {i: LVIS[n] for i, n in cat.items() if n in LVIS}
    boxes = collections.defaultdict(list)
    for a in ijson.items(z.open(name), 'annotations.item', use_float=True):
        if a['category_id'] in ours:
            boxes[a['image_id']].append((ours[a['category_id']], a['bbox']))
    for im in ijson.items(z.open(name), 'images.item'):
        if im['id'] not in boxes:
            continue
        w, h = im['width'], im['height']
        yield dict(src='lvis', id=str(im['id']), url=im['coco_url'], w=w, h=h,
                   boxes=[dict(cls=c, box=[round(v, 5) for v in (x / w, y / h, (x + bw) / w, (y + bh) / h)]) for c, (x, y, bw, bh) in boxes[im['id']]],
                   not_all_marked=sorted({ours[i] for i in im.get('not_exhaustive_category_ids', []) if i in ours}))

def openimages():
    mid = {m: OI[n] for m, n in csv.reader(open(f'{D}/oi/class-descriptions-boxable.csv')) if n in OI}
    name = {m: n for m, n in csv.reader(open(f'{D}/oi/class-descriptions-boxable.csv'))}
    boxes, by_class = collections.defaultdict(list), collections.defaultdict(set)
    with open(f'{D}/oi/oidv6-train-annotations-bbox.csv') as f:
        r = csv.reader(f); h = next(r)
        iL, iI, x0, x1, y0, y1, grp = (h.index(k) for k in ('LabelName', 'ImageID', 'XMin', 'XMax', 'YMin', 'YMax', 'IsGroupOf'))
        for row in r:
            if row[iL] not in mid:
                continue
            b = [float(row[x0]), float(row[y0]), float(row[x1]), float(row[y1])]
            boxes[row[iI]].append(dict(cls=mid[row[iL]], box=[round(v, 5) for v in b], group=row[grp] == '1'))
            n = name[row[iL]]
            if n in ('Footwear', 'Boot', 'Sandal') and ((b[2] - b[0]) * (b[3] - b[1]) < OI_SHOE_MIN or row[grp] == '1'):
                continue
            by_class[n].add(row[iI])
    keep = set()
    for n, ids in sorted(by_class.items()):
        ids = sorted(ids); random.shuffle(ids); keep.update(ids[:OI_CAP])
    for i in sorted(keep):
        yield dict(src='oi', id=i, url=f'https://s3.amazonaws.com/open-images-dataset/train/{i}.jpg', boxes=boxes[i])

def fetch(m):
    p = f"{D}/images/{m['src']}/{m['id']}.jpg"
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return 'have'
    for _ in range(3):
        try:
            with urllib.request.urlopen(m['url'], timeout=30) as r:
                data = r.read()
            with open(p + '.part', 'wb') as f:
                f.write(data)
            os.replace(p + '.part', p)
            return 'got'
        except Exception as e:  # noqa: BLE001
            err = repr(e)
    return 'FAILED ' + err

man = f'{D}/manifest.jsonl'
if not os.path.exists(man):
    rows = list(lvis()) + list(openimages())
    with open(man + '.part', 'w') as f:
        for m in rows:
            f.write(json.dumps(m) + '\n')
    os.replace(man + '.part', man)
rows = [json.loads(l) for l in open(man)]
count, imgs = collections.Counter(), collections.Counter()
for m in rows:
    for c in {b['cls'] for b in m['boxes']}:
        imgs[m['src'], c] += 1
    for b in m['boxes']:
        count[m['src'], b['cls']] += 1
print('images:', collections.Counter(m['src'] for m in rows))
for c in sorted({k[1] for k in count}):
    print(f"  {c:11s} lvis {imgs['lvis', c]:6d} images {count['lvis', c]:6d} boxes | open images {imgs['oi', c]:6d} images {count['oi', c]:6d} boxes")
sys.stdout.flush()
if '--no-download' not in sys.argv:
    for s in ('lvis', 'oi'):
        os.makedirs(f'{D}/images/{s}', exist_ok=True)
    res = collections.Counter()
    with ThreadPoolExecutor(24) as ex:
        for n, r in enumerate(ex.map(fetch, rows), 1):
            res[r.split()[0]] += 1
            if r.startswith('FAILED'):
                print(r, flush=True)
            if n % 1000 == 0:
                print(n, dict(res), flush=True)
    print('DOWNLOAD', 'COMPLETE' if not res['FAILED'] else 'INCOMPLETE', dict(res), flush=True)
