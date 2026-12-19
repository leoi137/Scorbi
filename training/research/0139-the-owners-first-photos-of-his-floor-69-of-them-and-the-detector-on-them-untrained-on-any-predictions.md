# 0139 · The owner's first photos of his floor, 69 of them, and the detector on them, untrained on any; predictions

19 December 2026, 10:04 UTC. Written after I looked at the 69 photos and before the detector saw any of them. No
training and no GPU: `det_b` (0106) runs on the orb from its ONNX file. Results go in a note of their own.

## What arrived

69 photos from the owner's phone (iPhone 17 Pro Max), taken 19 December between 01:23 and 01:38 local time, all
upright (3 wide by 4 high), all at about the field of view of a 24 mm lens. They are not in this repository: they
show the inside of a home, and they stay on the owner's Drive.

What I see in them, by eye:

- **Where.** 38 on a wood floor, 16 on a black desk, 10 on a bed cover, 4 inside a fridge, 1 on a white shelf.
- **From what height.** I asked for the lens's height, about 3.7 in, with the lens level. About 20 are low and
  near level (the skirting board and sockets are in view). Most of the rest look down on the item from well above.
- **What.** Mostly things the detector has no class for and the claw could not take: pliers, a hairbrush, bottles,
  cans, sunglasses, cutlery, a wallet, gloves, boxing gloves, a mouse, power banks, remotes, notebooks. They are what
  a floor has on it, so they test false boxes.
- **Items of the detector's ten classes**, counted before the run, single items wholly in view:

| Photo | Items |
| --- | --- |
| 1480 | 5 pens and markers |
| 1481 | 2 pens |
| 1483 | 1 lip balm (tube) |
| 1493 | 1 toothpaste (tube) |
| 1498 | 1 lotion tube |
| 1501 | 1 coin, on the desk |
| 1509 | 3 rolled socks, on the bed |
| 1510 | 5 socks, on the bed |
| 1529 | 4 AAA batteries |
| 1530 | 1 battery |
| 1532 | 4 batteries |

28 items in 11 photos: 7 pens, 3 tubes, 1 coin, 8 socks, 9 batteries. Not counted: batteries cut by the frame's
edge, coins in a bag, a travel bottle, two small lotion bottles, a toothbrush.

## Test

`vision/house_photos.py`: `det_b`'s ONNX file (416 by 320, floats, onnxruntime), boxes at confidence 0.3 and up, as
0106 and 0138 counted them. Each photo is shown to it twice:

- **The middle band**: the photo's full width and three quarters of that in height, from the middle. This is the
  shape of the robot's picture (4 by 3), 53° across where the robot's lens has 62.6°.
- **The whole photo**, fitted into the picture as YOLOX fits it. The item is then smaller.

There are no drawn boxes to score against. **An item is "found" when I see a box of any class, at 0.3 or more, most
of which is the item and which covers most of the item**, on a sheet of the pictures with their boxes. Every other
box at 0.3 or more is a false box. That is a count by eye, by the one who made the predictions.

**Control:** `det_b`'s own numbers at the same confidence (0106): on renders from the lens's place 83.6% of items
found and 0.34 false boxes a picture; on open photos 42.5% and 0.87. And each photo against itself in the two views.

## Predictions

In the middle band unless said.

| Prediction | How sure |
| --- | --- |
| It finds 14 or more of the 28 items. | 55% |
| It finds 5 or more of the 9 batteries. | 50% |
| It finds 4 or more of the 7 pens. | 60% |
| It finds 4 or more of the 8 socks. | 45% |
| It finds the coin on the desk. | 50% |
| Of the items found, 7 in 10 or more have the right class. | 60% |
| Over the 69 photos it draws more than one false box a photo on average. | 60% |
| The whole photo finds fewer of the 28 than the middle band. | 65% |

**What would count as wrong.** If it finds 24 or more of the 28 with under 0.3 false boxes a photo, my worry that
open photos and renders do not carry to a real floor was wrong for this floor.

## What I will conclude, before the read

- These photos are not the robot's camera: a phone, upright, mostly from above, sharpened by the phone. They can
  show that `det_b` is blind on this floor. They cannot show that it works on the robot.
- **Under 10 of 28 found**: the detector needs pictures of real floors from the lens's place in its training before
  anything else is built on it, and I say how many and of what.
- **19 or more of 28 found and no more than one false box a photo**: its start is usable on this floor; what it
  needs next is the board's own camera and the body's tilt (0138), not more photos of this kind.
- **Between**: I give it by class and say what is missing.
- Nothing is trained by this note. 28 items is a small count: one item is 3.6 points.
