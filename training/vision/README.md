# The item detector

A small network that draws a box round each small item the camera sees, and a rule that turns a box into a direction
and a distance on the floor. It is separate from the networks that move the motors. Predictions are in research note
0105, results in 0106. Nothing here has been tried on a real camera or on the board.

| File | What it does |
| --- | --- |
| `classes.py` | The ten classes, in the order of the network's outputs |
| `count_labels.py` | Counts each item's boxes in LVIS and Open Images |
| `build_photos.py` | Picks the photos that hold the items and downloads them (18,228; one line each in `manifest.jsonl`) |
| `check_photos.py`, `sheet.py`, `sheet_found.py` | Sheets of pictures with their boxes, to check by eye |
| `get_textures.py` | Floors, walls and rugs: CC0 textures from Poly Haven, and carpets made from noise |
| `render_items.py` | Pictures from the lens's place in MuJoCo, with boxes, directions and distances |
| `make_coco.py` | The photos and renders as the COCO files YOLOX reads; holds out the val sets |
| `yolox_exp.py` | YOLOX (Megvii, Apache-2.0) set up for these runs |
| `test_detector.py` | Scores a detector on a val file |
| `house_photos.py` | Shows a detector a folder of phone photos, in the robot's picture shape and whole, and draws its boxes (0139, 0140) |
| `shrink_test.py` | The same photos shrunk in steps, scored against hand-drawn boxes: is an item missed for its size in the picture (0141, 0142) |
| `why_missed.py`, `tilt_matters.py` | What is missed and why; what a wrong tilt does to the distance |
| `to_board.py` | ONNX at 416 by 320, and the 8-bit check for the RK3566 in Rockchip's simulator |

The kept network is `det_b` (YOLOX tiny). Its weights, the ONNX and RKNN files, the scores and the lists of pictures are
in Google Drive under `Autonomous-Robotics/runs/vision/2026-12-16_detector/`. The pictures are not: the photos belong to
their authors and `build_photos.py` fetches them again; `render_items.py` draws the renders again from its seeds.

Licences: LVIS and Open Images labels are CC BY 4.0. LVIS's images are COCO's (Flickr, their own terms); Open Images'
are listed as CC BY 2.0 and Google does not vouch for each. The licence and author of each Open Images photo have not
been collected yet. Ultralytics YOLO (AGPL-3.0) and Objects365 (academic use only) were left out on purpose.
