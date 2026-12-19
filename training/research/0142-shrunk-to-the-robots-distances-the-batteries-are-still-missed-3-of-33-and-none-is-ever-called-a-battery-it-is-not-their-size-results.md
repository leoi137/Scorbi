# 0142 · Shrunk to the robot's distances the batteries are still missed, 3 of 33, and none is ever called a battery: it is not their size; results

19 December 2026, 10:38 UTC. Predictions: 0141 (commit `6db83f5`, 10:36 UTC). `vision/shrink_test.py`, `det_b`'s ONNX
file on the orb, confidence 0.3, found by IoU 0.5 with boxes drawn before the test. No training, no GPU. The
pictures, `items.json` and `results.json` are on the owner's Drive under
`Autonomous-Robotics/runs/vision/2026-12-19_house_photos/shrink/`.

Phone photos of nine batteries, eight of them in two photos on one wood floor. Nothing here is the robot's camera.

## By scale

Found of shown. "first" is 0140's way (the full-size band straight into YOLOX's fit).

| Shown at | Batteries (9) | Pens (7) | Coin (1) |
| --- | --- | --- | --- |
| first | 1 | 7 | 1 |
| 1 | 2 | 7 | 1 |
| 0.7 | 3 | 7 | 1 |
| 0.5 | 4 | 5 | 1 |
| 0.35 | 2 | 4 | 0 |
| 0.25 | 1 | 3 | 0 |
| 0.18 | 0 | 1 | 0 |
| 0.125 | 0 | 0 | 0 |

## By how long the item is in the network's picture

| Long side | The robot's distance for a 44.5 mm cell | Batteries | Pens | Coin |
| --- | --- | --- | --- | --- |
| over 100 px | nearer than it can see | 3 of 8 | 5 of 5 | |
| 50 to 100 px | under 1 ft | 6 of 17 | 14 of 14 | 2 of 2 |
| 25 to 50 px | 1 to 2 ft | 3 of 19 | 7 of 14 | 1 of 2 |
| 12 to 25 px | 2 to 4 ft | 0 of 14 | 1 of 13 | 0 of 2 |
| under 12 px | past 4 ft | 0 of 5 | 0 of 3 | 0 of 1 |

- **At the robot's 1 to 4 ft it finds 3 of 33 battery showings.** At no size does it find half: its best is 6 of
  17 at 50 to 100 px.
- **Every battery it finds it calls `pen_like`**, at 0.31 to 0.64. No box of the class `battery` appears on a battery
  at any scale.
- **A pen of the same length is found far more often**: 14 of 14 against 6 of 17 at 50 to 100 px, 7 of 14 against 3
  of 19 at 25 to 50 px.
- **The four batteries of photo 1529 are found once in 28 showings** (one, at 0.7, as a pen at 0.305). That photo is
  by eye the lower and flatter of the two, nearer the robot's view. Of the 11 other finds 10 are the batteries of 1532,
  seen from more nearly above, and one is 1530's.
- **Under 25 px the test goes blind for everything**: 1 of 13 pens, where on renders `det_b` found 63% of pens past
  1.5 m (0106), where a 140 mm pen is 32 px long or less. So the 14 battery showings from 12 to 25 px say little. Whether that is the
  grey round a small picture or a real pen at that size, I cannot tell from this.
- **The way 0140 gave it the photo cost one battery of nine** (1 against 2 at scale 1) and no pen. 0140's counts
  stand.

## Predictions of 0141

| Prediction | How sure | Result |
| --- | --- | --- |
| At scale 1, reduced with area averaging, 2 or more of the 9 batteries ("first": 0 or 1). | 40% | **Right**: 2; "first" 1. |
| At its best scale 5 or more of the 9. | 45% | **Wrong**: 4, at 0.5. |
| Of the 33 showings 12 to 50 px long, half or more. | 40% | **Wrong**: 3. |
| Of the 8 showings over 100 px, 2 or fewer. | 70% | **Wrong**: 3. |
| At some scale a box of the class `battery` on a battery. | 60% | **Wrong**: none. |
| At scale 0.5, 6 or more of the 7 pens. | 70% | **Wrong**: 5. |
| At scale 0.25, 4 or more of the 7 pens. | 50% | **Wrong**: 3. |
| At scale 0.5 the coin. | 65% | **Right**. |

Two of eight. I expected size to matter and the shrinking to cost the pens little; neither held. **What would have
counted as wrong** nearly happened: 3 of 33 where I set the line at 2. Size is not the reason, and the test I called
the next best taught that and one more thing: the detector takes a real battery for a pen when it takes it for
anything.

## What I conclude, by 0141's rule

- The control holds at scale 0.5 (5 of 7 pens; the line was 5).
- 3 of 33 is under a quarter: **it is not the size. `det_b` does not know a real battery on this floor**, and it
  needs such pictures in its training. The control is weak below 25 px, so the part of this that rests on firm
  ground is 25 to 100 px: 9 of 36 batteries against 21 of 28 pens.
- "first" and scale 1 differ by one battery, under the two that would have had me rerun 0140.

## Not known

- **Why.** Its batteries in training were open photos (LVIS, Open Images) and MuJoCo's drawn cylinders (0105). I
  have not looked at how many photo batteries it had, at what a drawn one looks like beside these, or at its score
  on batteries in `val_photo` alone.
- Whether it would know the same battery from 3.7 in up and side on, as the robot sees it. These are from above.
- Whether a lower confidence finds them, and at what cost in false boxes.
- Other makes and sizes of battery, other floors.
- Anything on the board's camera.

## What it means for the build

- **The walk-up needs a direction and a distance, not a name** (0138): a `pen_like` box on a battery would do. But
  at 1 to 2 ft it has a box on a battery in 3 showings of 19.
- **The detector needs training on real batteries before it can be asked to fetch one**, and likely on real socks
  and tubes (0140). That needs labelled pictures of the owner's floors from the lens's place, best from the board's
  own camera, and GPU hours. Proposed, not started: it is the owner's decision.
