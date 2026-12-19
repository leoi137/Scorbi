# 0140 · On the owner's photos the detector finds every pen, the coin and the tubes, one battery of nine, and calls most things a shoe; results

19 December 2026, 10:06 UTC. Predictions: 0139 (commit `23e3744`, 10:04 UTC). `det_b`'s ONNX file from Drive
(size and SHA-256 match the record of 16 December), run on the orb with onnxruntime by `vision/house_photos.py`, boxes
at confidence 0.3 and up. No training, no GPU. The 69 photos and every drawn picture are on the owner's Drive under
`Autonomous-Robotics/runs/vision/2026-12-19_house_photos/` (208 files) and not in this repository.

These are a phone's photos, upright, mostly from above. Nothing here is the robot's camera, and the robot has not
been built. "Found" is my count by eye on sheets of the drawn pictures, by 0139's rule.

## The 28 counted items

| Class | Items | Found, middle band | Found, whole photo | Called |
| --- | --- | --- | --- | --- |
| pen_like | 7 | 7 | 7 | pen_like, 0.42 to 0.87 |
| coin | 1 | 1 | 1 | coin, 0.92 and 0.88 |
| tube (lip balm, toothpaste, lotion) | 3 | 3 | 2 | shoe, every one |
| sock | 8 | 3 | 2 | shoe, every one |
| battery | 9 | 1 | 2 | pen_like |
| **All** | **28** | **15 (54%)** | **14 (50%)** | right class: 8 of 15 |

- **Pens and the coin are found every time and named right**, on the wood floor and on the black desk.
- **Batteries are not seen.** One of nine in the middle band, two in the whole photo, both as `pen_like` at 0.33 to
  0.45. No box of the class `battery` is drawn on any battery in either view. Eight are small cells (AAA, I believe) on the wood
  floor, seen from above and close, I guess about a foot; one is further off. On renders from the lens's place `det_b` found 80% of
  batteries within 0.5 m (0106).
- **Rolled socks are not seen** (0 of 4, on the bed cover); loose socks are boxed (3 of 4) and called `shoe`.
- **`shoe` is its name for a thing it does not know.** 30 of the 55 boxes in the middle band say `shoe`; none is on
  a shoe. The three tubes and the three socks it finds are all `shoe`.

## The other boxes

| | Middle band | Whole photo | `det_b` on renders (0106) | `det_b` on open photos (0106) |
| --- | --- | --- | --- | --- |
| Boxes at 0.3 and up, 69 photos | 55 | 37 | | |
| On a counted item | 15 | 14 | | |
| Other boxes | 40 | 23 | | |
| Other boxes a photo | 0.58 | 0.33 | 0.34 | 0.87 |
| Items found | 54% | 50% | 83.6% | 42.5% |

By eye, about 35 of the 40 other boxes in the middle band are drawn closely round a real thing lying there that has
no class: pliers, a hairbrush, two wall chargers (`block`, 0.55 and 0.92), a wallet, gloves, boxing gloves, a
computer mouse, a remote, sunglasses, a spoon. About 5 are on the background: a cable, a far box, a fridge shelf. So
"false box" overstates the fault: mostly it is a right box with a wrong name on a thing the claw cannot take.

## Predictions of 0139

| Prediction | How sure | Result |
| --- | --- | --- |
| It finds 14 or more of the 28 items. | 55% | **Right**: 15. |
| It finds 5 or more of the 9 batteries. | 50% | **Wrong**: 1. |
| It finds 4 or more of the 7 pens. | 60% | **Right**: 7. |
| It finds 4 or more of the 8 socks. | 45% | **Wrong**: 3. |
| It finds the coin on the desk. | 50% | **Right**. |
| Of the items found, 7 in 10 or more have the right class. | 60% | **Wrong**: 8 of 15. |
| More than one false box a photo on average. | 60% | **Wrong**: 0.58. |
| The whole photo finds fewer of the 28 than the middle band. | 65% | **Right**, by one item: 14 against 15. |

Four of eight. **What would have counted as wrong** did not happen (24 of 28 were not found). I was wrong about
batteries by the most: I took the renders' 80% as a guide to a real AAA cell.

## What I conclude, by 0139's rule

15 of 28 is "between" (10 to 18), so by class:

- **Usable on this floor as it is:** pens and a coin.
- **Found but not named:** tubes, loose socks. A robot told to walk up to "a thing" would walk up to them; one told
  to fetch "the sock" would not know it.
- **Missing:** batteries, rolled socks. Batteries matter most: they are among the round items the blind grab was
  trained to pick up (0120).
- **The class name cannot be trusted** beyond pen and coin. Anything that chooses what to fetch by `det_b`'s name
  for it will be wrong about half the time.

## Not known

- **Why batteries are missed.** In these photos a battery is far bigger in the picture than in any render (the
  phone was close; the robot's lens sees nothing nearer than 230 mm, 0106), it is seen from above, and
  it is a real AAA with print on it. I have not separated these. A test at smaller sizes of the same photos would
  separate the first.
- What it does from the lens's own height and tilt on this floor: about 20 of the 69 are low, and few of those hold
  a counted item.
- Keys, bottle caps, balls and blocks: none was photographed alone.
- 28 items; one item is 3.6 points. One count by eye, by me.
- Anything about the board's camera.

## What would help most

- **Photos of what the claw can take** (batteries, pens, coins, keys, bottle caps, a small ball, a toy block,
  loose and rolled socks), one to four feet away, phone on its side, lens about 3.7 in up and level, on each floor
  of the house. Things the claw cannot take are useful only as clutter beside those.
- **Better: the same from the board's own camera** once it is wired, since that is the picture the robot gets.
