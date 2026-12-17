"""Step 1 of the detector plan: count labelled examples per item in LVIS v1 train and Open Images V6/V7 train boxes.
Usage: det_count.py <lvis_train_zip> <oi_class_csv> <oi_bbox_csv>"""
import csv, sys, zipfile, collections
import ijson

lvis_zip, oi_classes, oi_boxes = sys.argv[1:4]
LVIS = ['pen', 'pencil', 'crayon', 'battery', 'ball', 'tennis_ball', 'golf_ball', 'baseball', 'sock', 'shoe', 'slipper_(footwear)', 'sandal_(type_of_shoe)',
        'marker', 'eraser', 'lip_balm', 'lipstick', 'coin', 'penny_(coin)', 'key', 'remote_control', 'toothbrush', 'spoon', 'scissors', 'bottle_cap',
        'cube', 'toy', 'dice', 'clothespin', 'paperclip', 'highlighter', 'glue', 'cork_(bottle_plug)', 'thimble', 'pacifier', 'sharpie', 'screwdriver',
        'cigarette_lighter', 'matchbox', 'thumbtack', 'clip', 'rubber_band', 'band_aid', 'earplug', 'toy', 'puppet', 'teddy_bear', 'ping-pong_ball',
        'ballet_skirt', 'beanbag', 'bead', 'button', 'bottle', 'can', 'cup', 'cellular_telephone', 'computer_mouse', 'wallet', 'sunglasses', 'spectacles',
        'hair_curler', 'hairpin', 'barrette', 'comb', 'bobbin', 'flashlight', 'pill', 'lego', 'toothpick', 'chopstick', 'straw_(for_drinking)', 'fork', 'knife']
want = set(LVIS)
print('LVIS v1 train (category: images, instances)')
rows = []
with zipfile.ZipFile(lvis_zip) as z:
    with z.open(z.namelist()[0]) as f:
        for c in ijson.items(f, 'categories.item'):
            if c['name'] in want:
                rows.append((c['image_count'], c['instance_count'], c['name'], c['frequency']))
for r in sorted(rows, reverse=True):
    print(f'  {r[2]:28s} {r[0]:7d} {r[1]:8d}  {r[3]}')
print('  not in LVIS:', sorted(want - {r[2] for r in rows}))

OI = ['Pen', 'Pencil case', 'Pencil sharpener', 'Eraser', 'Ball', 'Tennis ball', 'Golf ball', 'Sock', 'Footwear', 'Sandal', 'Boot', 'Toy', 'Coin', 'Remote control',
      'Toothbrush', 'Spoon', 'Scissors', 'Lipstick', 'Bottle', 'Tin can', 'Mobile phone', 'Computer mouse', 'Glasses', 'Sunglasses', 'Fork', 'Knife', 'Mug',
      'Stapler', 'Screwdriver', 'Flashlight', 'Teddy bear', 'Dice', 'Light bulb', 'Drinking straw', 'Chopsticks', 'Ruler', 'Calculator', 'Adhesive tape', 'Doll']
mid = {}
for m, name in csv.reader(open(oi_classes)):
    if name in OI:
        mid[m] = name
boxes, imgs, small = collections.Counter(), collections.defaultdict(set), collections.Counter()
with open(oi_boxes) as f:
    r = csv.reader(f); h = next(r)
    iL, iI, x0, x1, y0, y1, grp = (h.index(k) for k in ('LabelName', 'ImageID', 'XMin', 'XMax', 'YMin', 'YMax', 'IsGroupOf'))
    for row in r:
        n = mid.get(row[iL])
        if n is None or row[grp] == '1':
            continue
        boxes[n] += 1; imgs[n].add(row[iI])
        if (float(row[x1]) - float(row[x0])) * (float(row[y1]) - float(row[y0])) < 0.01:
            small[n] += 1
print('Open Images train boxes, groups left out (class: images, boxes, boxes under 1% of the image)')
for n, b in boxes.most_common():
    print(f'  {n:18s} {len(imgs[n]):7d} {b:8d} {small[n]:8d}')
print('  not in Open Images boxes:', sorted(set(OI) - set(mid.values())))
