# 0105 · An item detector for the camera: open photos plus renders from the camera's own place (predictions)

16 December 2026. Written before any detector is trained. Nothing here is from a real camera: no photo from the robot's
camera exists yet.

## What this is

The grab networks read where the item is. On the robot that has to come from the camera (Radxa Camera 8M 219: no depth,
62 by 49 degrees). This is the first detector for it: a small network that draws a box round each item, and a rule
that turns a box into a direction and a distance on the floor. It is a separate network from the ones that move the motors.

- **Network:** YOLOX (Megvii, Apache-2.0), nano and tiny, started from their COCO weights, 10 classes.
- **Classes:** pen_like (pen, pencil, marker, crayon), battery, ball, block, tube (glue stick, lip balm), sock, shoe,
  bottle_cap, coin, key.
- **Photos:** 18,228 images of LVIS v1 train and Open Images train that hold these (`training/vision/build_photos.py`).
  Boxes: shoe 27,500, ball 9,400, sock 8,300, bottle_cap 5,300, pen_like 3,800, coin 3,400, block 1,000, key 450,
  battery 155, tube 29.
- **Renders:** 24,000 images from MuJoCo with the camera where the CAD puts it (lens 94.5 mm over the floor standing,
  69 mm ahead of the body's middle, level), on CC0 floors from Poly Haven, with the robot's own arm in view, random
  lights, blur and noise (`training/vision/render_items.py`). Only pen_like, battery, ball, block and tube are rendered.
- **Input:** trained at 416 by 416 and smaller; the camera's 4:3 picture is read at 416 by 320.

## What is known to be wrong with the data before starting

- The photos are from a person's height. Shoes are on feet, balls are in games, coins are close up.
- LVIS and Open Images do not mark every item in every image: a photo taken for its pen can show a shoe with no box.
  The detector is told that shoe is background. Not corrected in this run.
- The rendered items are plain shapes with colours: a battery is a two-colour cylinder. A detector can learn the
  renderer's look and not the item.
- Three classes rest almost wholly on renders: battery, tube, block.

## The runs

| Run | Network | Data |
| --- | --- | --- |
| A | nano | photos + renders |
| B | tiny | photos + renders |
| C | nano | photos only (the comparison for the renders) |

One variable between A and C: the renders. One between A and B: the size.

Tests, all at 416 by 320 for renders and 416 by 416 for photos, on images no run trained on:
- `val_photo`: one photo in ten, held out.
- `val_render`: renders on floors that no training render uses.

## Predictions

| What | Prediction | Wrong if |
| --- | --- | --- |
| A on `val_photo`, mAP50 over the classes it has photos for | 0.20 | under 0.10 or over 0.35 |
| B on `val_photo`, mAP50 | 0.28, and above A | B is not above A |
| C on `val_photo`, mAP50 | within 0.03 of A | the renders cost A more than 0.03 |
| C on `val_render`, share of rendered items found (recall at confidence 0.3) | under 0.30 | over 0.60: then the renders teach little the photos do not |
| A on `val_render`, mAP50 | 0.85 or more | under 0.70 |
| A on `val_render`, pen_like found within 0.5 m | 90% or more | under 80% |
| A on `val_render`, pen_like found between 1.0 and 1.5 m | under 50% | over 80%: then the range is longer than the pixel count says |
| A on `val_render`, false boxes at confidence 0.3 | under 1 in 10 images | over 3 in 10 |
| Best classes on photos | ball and shoe | either is in the bottom three |
| Direction from A's boxes on `val_render`, middle error | under 1.5 degrees | over 3 degrees |
| Distance from the box's bottom edge, the camera's height and tilt known exactly, items within 0.6 m, middle error | 6% | over 15% |
| The same between 0.6 and 1.2 m | 12% | over 25% |
| A converted to 8-bit numbers for the RK3566, mAP50 on `val_render` | within 0.03 of the float network | loses more than 0.05 |

Why the distance gets worse with range: the lens is 94.5 mm up. At 1 m the floor is 5.4 degrees below level, and one
pixel is 0.15 degrees, so one pixel of error in the box is 3% of the distance. A tilt known 1 degree wrong is 18% at 1 m.

## What this run cannot say

Whether any of this holds on the real camera. `val_render` is made by the same renderer as the training renders; a high
score there says the detector learned the renders. The test that counts is photos from the camera at the robot's height,
and it has not been taken. Speed on the board is not measured here either.
