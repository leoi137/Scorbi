# 0106 · The item detector: the tiny one finds 84% of rendered items and holds at 8-bit, the nano does not; distance needs the tilt (results)

16 December 2026. Results of 0105. Every number is from open photos or from pictures drawn by MuJoCo. No photo from the
robot's camera exists yet, and nothing was run on the board.

## The runs

| Run | Network | Data | Time | Checkpoint (sha256, first 16) |
| --- | --- | --- | --- | --- |
| `det_a` | YOLOX nano, 0.90 M weights | photos + renders: 40,414 pictures, 97,242 boxes | 2 h 50 min | `c891f37b8c5cc412` |
| `det_b` | YOLOX tiny, 5.04 M weights | the same | 3 h 03 min | `949fa61e1e30e7aa` |
| `det_c` | YOLOX nano | photos only: 16,414 pictures, 53,726 boxes | 1 h 16 min | `b6da68637dc59e54` |

40 epochs each, batch 64, from YOLOX's COCO weights, one at a time on the RTX 5060 Ti. Scored on the last checkpoint.
Tests: `val_photo` (1,814 held-out photos, 5,845 items, read at 416 by 416) and `val_render` (2,000 renders on 25 floors
no training render has, 3,699 items, read at 416 by 320). "Found" and "false boxes" are at confidence 0.3.

**Kept: `det_b`.** The plan was to keep the smaller network if it passed. It does not survive 8-bit numbers (below).

## Against the predictions of 0105

| What | Predicted | Wrong if | Result | |
| --- | --- | --- | --- | --- |
| A on `val_photo`, mAP50 | 0.20 | under 0.10 or over 0.35 | 0.321 | inside the bounds, well over the guess |
| B on `val_photo`, mAP50 | 0.28, above A | not above A | 0.364 | held |
| C on `val_photo` within 0.03 of A | | renders cost A over 0.03 | C 0.329, A 0.321 | held |
| C on `val_render`, items found | under 30% | over 60% | 18.8% | held |
| A on `val_render`, mAP50 | 0.85 or more | under 0.70 | 0.804 | under the guess, inside the bound |
| A, pen_like found within 0.5 m | 90% or more | under 80% | 76.6% | **wrong** |
| A, pen_like found at 1.0 to 1.5 m | under 50% | over 80% | 55.8% | over the guess, inside the bound |
| A, false boxes on `val_render` | under 1 in 10 pictures | over 3 in 10 | 3.6 in 10 | **wrong** |
| Best classes on photos | ball and shoe | either in the bottom three | block 0.81, coin 0.74, ball 0.53, shoe 0.41 | guess wrong, bound held |
| Direction from A's boxes | under 1.5 degrees | over 3 | 0.12 degrees | held |
| Distance, within 0.6 m | 6% | over 15% | 4.7% (0 to 0.5 m) | held; scored in bands of 0.5 m, not the 0.6 m written |
| Distance, 0.6 to 1.2 m | 12% | over 25% | 2.3% (0.5 to 1.0 m), 1.8% (1.0 to 1.5 m) | held, and the reasoning was wrong: see below |
| A at 8-bit, mAP50 on `val_render` | within 0.03 | loses over 0.05 | 0.804 to 0.120 | **wrong** |

## The three networks

| | `det_a` nano | `det_b` tiny | `det_c` nano, photos only |
| --- | --- | --- | --- |
| `val_photo` mAP50 | 0.321 | 0.364 | 0.329 |
| `val_photo` items found | 35.6% | 42.5% | 37.3% |
| `val_photo` false boxes a picture | 0.73 | 0.87 | 0.77 |
| `val_render` mAP50 | 0.804 | 0.856 | 0.183 |
| `val_render` items found | 78.5% | 83.6% | 18.8% |
| `val_render` false boxes a picture | 0.36 | 0.34 | 0.41 |

`det_b` on `val_render`, found by class and distance:

| | 0 to 0.5 m | 0.5 to 1.0 m | 1.0 to 1.5 m | over 1.5 m |
| --- | --- | --- | --- | --- |
| ball | 94% | 92% | 83% | 93% (27) |
| block | 92% | 90% | 84% | 76% (21) |
| tube | 86% | 80% | 74% | 54% (35) |
| battery | 80% | 81% | 67% | 31% (32) |
| pen_like | 79% | 78% | 71% | 63% (30) |

- **The renders are what teaches the camera's view.** Photos alone find 19% of rendered items: balls 76%, pens 18%,
  batteries, tubes and blocks 0 to 1%. Adding 24,000 renders cost nothing on photos (0.329 to 0.321).
- **Battery, tube and key score 0 on photos in every run.** `val_photo` has almost none of them (the photo set has
  155 battery boxes, 29 lip balms, 450 keys in all). For battery and tube the only evidence is the renders, which is
  evidence about the renderer. Key is not learned at all.
- **Block and coin lead on photos** because Open Images' dice and coins are large and alone in the picture.
- **Some "false boxes" on photos are shoes.** LVIS and Open Images do not mark every shoe; in the sheet of the first
  twelve val photos, most red boxes without a green one are on real shoes. Not counted.

## Why pens are missed up close, and what the false boxes are

`training/vision/why_missed.py` on `val_render`:

| | `det_a` found | `det_b` found |
| --- | --- | --- |
| items under 100 pixels | 29% | 43% |
| 100 to 400 pixels | 67% | 77% |
| 400 to 1,600 pixels | 84% | 87% |
| over 1,600 pixels | 89% | 92% |
| within 0.5 m, whole in the picture | 88% | 89% |
| within 0.5 m, cut by the picture's edge | 78% | 83% |
| marker | 60%, 17% called another class | 63%, 15% called another class |

- Within 0.5 m, 1,006 of 2,106 items are cut by the edge: the lens is 105 mm up and near things leave the bottom of the picture.
- **The rods are taken for each other.** Of `det_a`'s 0.36 false boxes a picture, 0.15 are a right box with the wrong
  class, nearly all among battery, tube and pen_like (tube for battery 53 times, battery for tube 50, pen for battery 37).
  A marker and a glue stick as drawn here are both a fat rod with a cap. 0.05 are loose or double boxes. 0.16 are on
  nothing that is an item; what they are on was not looked at.
- The larger network does not fix either (near pens 77 to 79%, false boxes 0.36 to 0.34).

## A box to a place on the floor

Direction from the box's middle: 0.12 degrees (middle error). Distance from where the bottom edge meets the floor,
items whole in the picture, lens height and tilt known exactly: 4.6% within 0.5 m, 2.3% at 0.5 to 1.0 m, 1.7% at 1.0 to
1.5 m (`det_b`). The reading is short by 2.3% (middle, signed): the bottom edge is the item's near side, not its middle,
which is the likely reason near items read worse; not tested.

**The tilt decides the distance, as 0105 worked out, and the test above hides it by knowing the tilt.**
`training/vision/tilt_matters.py`, the same found boxes of `det_b`:

| The robot believes | 0 to 0.5 m | 0.5 to 1.0 m | 1.0 to 1.5 m |
| --- | --- | --- | --- |
| the truth | 4.6% | 2.3% | 1.7% |
| a tilt 1 degree off (nose down) | 4.6% | 12.1% | 25.8% |
| a tilt 1 degree off (nose up) | 10.3% | 13.0% | 18.5% |
| a tilt 2 degrees off | 10.2% | 30.1% | 72.9% |
| a lens height 5 mm off | 3.8% | 3.6% | 4.4% |
| a lens height 10 mm off | 7.2% | 8.4% | 9.5% |

So: direction is good at any range; distance is good only within about 0.5 m unless the tilt is known to well under a
degree. A grab that reads direction and distance should be trained with a distance error that grows with range.

## 8-bit numbers for the RK3566

`training/vision/to_board.py`: ONNX at 416 by 320 with six raw outputs, converted by rknn-toolkit2 2.5.0 for `rk3566`,
calibrated on 300 training pictures, run in the toolkit's simulator on the GPU host over `val_render`.

| | mAP50 | found | false boxes a picture |
| --- | --- | --- | --- |
| `det_a`, PyTorch | 0.804 | 78.5% | 0.36 |
| `det_a`, ONNX in onnxruntime | 0.804 | 78.5% | 0.36 |
| `det_a`, built for the board without 8-bit rounding | 0.805 | 78.5% | 0.36 |
| `det_a`, 8-bit, the toolkit's default (`normal`) | 0.120 | 8.5% | 0.25 |
| `det_a`, 8-bit, `kl_divergence` | 0.407 | 32.6% | 0.37 |
| `det_b`, PyTorch | 0.856 | 83.6% | 0.34 |
| `det_b`, 8-bit, `normal` | 0.833 | 82.7% | 0.48 |

- The export and everything after the network are right: three ways of running `det_a` without rounding agree to 0.001.
- **The nano dies of the rounding.** The toolkit warns of outlier weights when it builds it, and its layer-by-layer
  comparison on one picture shows the outputs already apart (cosine 0.65) after the first depthwise convolution, layer 26
  of 266. The nano's convolutions are depthwise; the tiny's are not, and the toolkit gives no such warning for it.
- **The tiny holds:** 0.023 lost, 0.9 points fewer found, but false boxes rise from 0.34 to 0.48 a picture.
- `det_b`'s ONNX file was not scored in onnxruntime (stopped: it held every CPU for over 8 minutes); its float reference is the PyTorch score.
- Files: `det_b.onnx` `0316e4e33bae3000`, `det_b.rk3566.rknn` `43b97d7fa0e2360a` (6.3 MB).

Not known: the speed on the board. The simulator does not give it. YOLOX's first layer slices the picture (Focus) and
its activations are SiLU; Rockchip's own YOLOX is said to swap both for layers its chip runs faster (from memory, not
checked). Tiny at 416 by 320 is about 5 GFLOPs (6.5 at 416 square in YOLOX's table, from memory), close to YOLOv5n at
640 (4.5), which Q-engineering measured at 19.5 a second on an RK3566; that is a guess at the order, not a measurement.

## What went wrong on the way

- **The first try ran out of GPU memory.** The queue started `det_a` and `det_b` beside `det_c`; one run holds 8 to 9 GB
  of 16. All three died at 04:31 to 04:33 UTC. The run script then wrote "DONE" and scored `det_c`'s epoch-3 checkpoint,
  because YOLOX catches its own errors and exits 0. Those files are in `failed_0433/` and are not results. The script now
  writes DONE only after YOLOX's "Training of experiment is done". The 90-minute check found it; the GPU was idle for an hour.
- The queue ended at 12:43 UTC and the next check was at 14:37: two more idle hours.
- The host has 11.5 CPUs, not the 96 `nproc` shows, and cannot reach api.polyhaven.com; textures and photos came from the orb.
- The lens is 105 mm over the floor in the trained stance, not the 94.5 mm first said: the CAD's 94.5 is over its own
  floor, and the model stands 10.5 mm higher. Standing level, the floor comes into view 230 mm ahead of the lens.

## What this does not say

Whether the detector works on the robot. `val_render` is drawn by the renderer the training pictures came from: plain
shapes, no print, no lens distortion. `val_photo` is from a person's height. Neither is the camera 105 mm over a real
floor. That test needs photos from the camera, or from a phone held at lens height, with the items lying about.

## Next, in order

1. Photos from lens height, and the detector scored on them as it is. Everything else waits on what that shows.
2. Battery, tube and pen_like as one class ("rod"), or kept apart: the grab needs the place and the size, not the name.
3. Keys, bottle caps, coins and socks get no renders now. Decide which the claw should pick up, and render those.
4. The grab's inputs: direction always, distance with an error that grows with range, nothing inside 230 mm.
5. On the board: frames a second, and which layers its chip runs.
