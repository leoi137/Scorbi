# 0141 · Are the batteries missed because they fill too much of the picture? The same photos, shrunk; predictions

19 December 2026, 10:37 UTC. Written after 0140 and after I drew the nine batteries' boxes by eye on gridded
pictures (10:36 UTC), and before the detector saw any shrunk picture. No training, no GPU: the owner said to use the
GPU when it is idle unless that is slower, and this is about a hundred small pictures on a CPU, seconds.

## Why

- `det_b` found 1 of 9 batteries in the owner's photos and drew no box of the class `battery` (0140). On renders
  from the lens's place it found 80% of batteries within 0.5 m (0106).
- **In the photos a battery is 66 to 189 px long in the network's 416-wide picture.** A cell 44.5 mm long (AAA, which
  I believe these are; an AA is 50.5 mm) lying across the robot's view is 50 px long at 1 ft, 25 at 2 ft and 12.5
  at 4 ft, and the robot's lens sees no floor nearer than 230 mm (0106), where it is 66 px. So every battery in the
  photos is as big as, or bigger than, the biggest a render ever showed.
- A second doubt, about my own test: `house_photos.py` gave the full-size photo (3,024 or 4,284 px wide) straight to
  YOLOX's fit, which takes one pixel in seven or ten and skips the rest. The robot's picture is 640 wide.

## Test

`vision/shrink_test.py`, `det_b`'s ONNX file, confidence 0.3. The middle band of each photo is reduced with area
averaging to 640 by 480 times a scale and put in the top left of a grey 640 by 480 picture, as YOLOX itself pads a
picture; scales 1, 0.7, 0.5, 0.35, 0.25, 0.18 and 0.125. That is 9 batteries by 7 scales, 63 showings: 8 over
100 px long, 17 from 50 to 100, 19 from 25 to 50, 14 from 12 to 25, 5 under 12.

**Found**, here by rule and not by eye: a box of any class at 0.3 or more that overlaps the item's box by IoU 0.5.
The batteries' boxes are mine, drawn before the test (`items.json`, on Drive with the photos).

**Controls.**
- The 7 pens and the coin of 0140, shrunk the same way, their boxes `det_b`'s own from 0140. If shrinking into a
  grey picture blinds the detector, they show it.
- "first": the full-size band given as `house_photos.py` gave it, scored by this note's rule.

What this cannot test: a shrunk photo taken from above is still a view from above. The robot sees a battery from
3.7 in up, nearly side on.

## Predictions

| Prediction | How sure |
| --- | --- |
| At scale 1, reduced with area averaging, it finds 2 or more of the 9 batteries ("first": I expect 0 or 1). | 40% |
| At its best scale it finds 5 or more of the 9. | 45% |
| Of the 33 showings 12 to 50 px long, the robot's 1 to 4 ft, it finds half or more (17). | 40% |
| Of the 8 showings over 100 px long it finds 2 or fewer. | 70% |
| At some scale it draws a box of the class `battery` on a battery. | 60% |
| At scale 0.5 it still finds 6 or more of the 7 pens. | 70% |
| At scale 0.25 it finds 4 or more of the 7 pens. | 50% |
| At scale 0.5 it finds the coin. | 65% |

**What would count as wrong.** If it finds 2 or fewer of the 33 showings from 12 to 50 px while the pens hold, size
has nothing to do with it, and what I told the owner was the next best test taught only that.

## What I will conclude, before the read

- **The control first.** If at scale 0.5 it finds under 5 of the 7 pens, shrinking into a grey picture is itself
  what blinds it, and the test says nothing about batteries.
- **Half or more of the 33 showings from 12 to 50 px found:** the photos were too close. The detector knows a real
  battery at the size the robot sees one, and batteries alone are no reason to train it again.
- **Under a quarter (8 or fewer) found there:** it is not the size. It does not know a real battery seen from above
  on this floor, and it needs such pictures in its training.
- **Between:** size is part of it; I give it by size.
- If "first" and scale 1 differ by 2 or more batteries, 0140's counts were partly my test's fault, and I rerun
  0140's 28 items the better way in the results note.
- Nine batteries, eight of them in two photos on one floor, one count.
