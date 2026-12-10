# 0080 · A stand the walk can start from 0.3 s after it is up; predictions

10 December 2026, 16:05 UTC. Instance 64350780. GPU hours of session 2026-12-b: 6.0 of 42.

## Why

0078, last part: the website gives the legs to the walk once the robot has stood for 0.3 s, and `sit_a` is then more
than 0.1 rad from the walk's stance on some leg joint in 35 of 80 tries. The test here read the stance seconds later.

## What is new

- `check_sit.py` reads, in every stand, the leg joint furthest from the walk's stance **once the robot has stood for
  0.3 s** (15 control steps in a row), and at 0.3, 0.6, 1 and 2 s after being told. It says that joint speeds are read
  every 20 ms.
- `sit.py` keeps the step at which each robot was last told something new (`told_at`).
- Task `Scorbi-Sit-Site-Soon`: `Scorbi-Sit-Site` and `stance_soon`, 3 a second while told to stand and standing: half
  a bell 0.1 rad wide on the leg joint furthest from the stance, half a line that reaches nothing at 0.6 rad, and
  **three times as much in the first second after being told**. `Scorbi-Sit-Site-Stance` (0078) was never run.

## On the sit lane, after `sit_site_a` and its test

1. `sit_a` tested with the new reading on the elliptic cone, impratio 100, and on the pyramidal cone.
2. `sit_site_a` tested with the new reading.
3. **L. `sit_soon_a`:** `Scorbi-Sit-Site-Soon`, 1,500 updates from `getup_self_a` at 1,500, noise 0.3, seed 1; its test.
   If it does not train (it could not be tried first: the GPU's memory is full with three runs), the lane runs
   0078's `sit_stance_a` in its place.

| Prediction | How sure |
|---|---|
| `sit_a`, elliptic, once stood 0.3 s: under 80% within 0.1 rad (the website: 56%). The fault shows here when read at the right time. | 55% |
| `sit_a`, pyramidal, once stood 0.3 s: 95% or more within 0.1 rad (the website: 80 of 80). | 70% |
| `sit_site_a`, once stood 0.3 s: 90% or more within 0.1 rad. | 30% |
| `sit_soon_a`, once stood 0.3 s: 95% or more within 0.1 rad, and every sit and stand at 95% or more. | 55% |
| `sit_soon_a` on the website's test: 4 or fewer of 32 stand-ups over 0.1 rad on each sit line. | 40% |

**What would count as wrong.** `sit_a` reads 95% or more at 0.3 s on the elliptic cone here: this simulator does not
show the fault at any time, `stance_soon` has nothing to teach, and the difference is in the two simulators' servos
or contacts (2 ms against 5 ms steps did not explain it on the website). Then the next run trains with the website's
own settings read from its model file, one by one. `sit_soon_a` stands up harder to be in the stance sooner and falls
or bounces: the first-second pay is too high.

## First results (16:25 UTC): the stance read where the website hands over, 1,024 tries, update 1,500

Share of stand-ups with every leg joint within 0.1 rad of the walk's stance once the robot has stood for 0.3 s:

| | Stand-up after a sit (two in a try) | First stand of the try (a quarter start on the back or side) |
|---|---|---|
| `sit_a`, elliptic cone, impratio 100 | **100% and 100%** (median 0.043 rad) | 99.5% |
| `sit_a`, pyramidal cone | 100% and 100% (median 0.042 to 0.045 rad) | 99.6% |
| `sit_site_a` (trained on elliptic), elliptic | 100% and 100% (median 0.081 rad) | 76% |

`sit_site_a` otherwise: every sit and stand held 99.5 to 100%; up from the back or side in 2 s: 98.5% (`sit_a`: 99.6%).

| Prediction | Result |
|---|---|
| `sit_a`, elliptic, once stood 0.3 s: under 80% within 0.1 rad (55%). | **Wrong: 100%.** |
| `sit_a`, pyramidal: 95% or more (70%). | Right: 100%. |
| `sit_site_a`: 90% or more (30%). | Right after a sit (100%); 76% on the first stand, which counts the get-ups. |

**This is the case written above as wrong.** Read at the right time, this simulator still does not show the website's
lopsided stand-up, so `stance_soon` has little to teach here, and `sit_soon_a` (started 16:20 UTC, before these were
read) is not expected to settle it. It was left running: the lane had nothing better ready.

**What the recording of `sit_a` shows instead** (64 robots, elliptic cone):

- All 64 sit in the same pose to 0.00 rad, body at 39.3 mm (the website: 38 to 40 mm). The pose is uneven: rear right
  knee 1.31 rad where the other knees are 2.26 to 2.70; rear left hip lift at -0.11 where the others are 1.6.
- Told to stand, the body is at 53 mm after 0.1 s, **86 mm after 0.2 s** (12 mm over the standing height), 70 mm after
  0.3 s and 73 mm after 0.5 s. The stand-up is a throw, from one uneven pose, and it has only ever been made from
  exactly that pose on exactly this floor.
- The website's fault is in the leg that travels furthest (rear right: knee 1.0 rad, hip turn 1.0 rad) and comes in two
  kinds (0.04 rad or 0.14 to 0.43 rad off). My reading, not yet tested: after the throw that foot lands a little off
  and the website's contacts hold it there. Every try here lands the same; the website's tries differ (rug, threshold,
  when the key is pressed).

**Next (0082, after the website's answer):** a stand-up that is not a throw. Candidates: a cost on leg joint speed
over the servo's 9.6 rad/s and on the body rising past its standing height; floor friction and the sit's length
varied from try to try; an even sitting pose. And the test here needs the same variety, or it will pass anything.

## The website's measurements (about 16:45 UTC): the fault is the website's floor, not `sit_a`

`sit_a` alone, 40 tries a case, elliptic cone, impratio 100, sat 3 s unless said.

- **The room's floor on the website is a MuJoCo heightfield on a 25 mm grid, and the 13.5 mm sphere feet catch on its
  triangles.** Lopsided stand-ups: plain floor plane 0 of 40; oak (heightfield) 14 of 40; rug 15 of 40 and 3 not up
  in 1 s; threshold 9 of 40; heightfield alone without the plane under it 17 of 40. By sit length on oak: 0.5 s 19,
  1 s 20, 3 s 14, 6 s 6 of 40.
- The sitting pose there is this simulator's to 0.03 rad (rear right knee 1.31, rear left hip lift -0.14), body at
  38.3 to 38.7 mm. On the plane the body peaks at 82.7 to 83.3 mm at 0.18 s (here: 86 mm at 0.2 s).
- **All four feet leave the floor in every stand-up**, on the plane too (front left for 186 ms, rear left 146, rear
  right 122, front right 25).
- In the lopsided tries the rear right knee is furthest off in 14 of 14: its target is 0.05 rad from the stance, its
  angle 0.24 rad, its motor at 1.10 N m on average and at the 1.18 limit in 9 of 14. The foot is held, the network
  asks for the right pose.

**My reading above, marked:** the foot is stuck after the throw: right. That the website's contacts hold it: wrong in
the part that matters. It is the floor's shape. The elliptic cone only decides whether a caught foot slips free, which
is why the fault first looked like a cone fault (0078).

**What follows.** The website replaces the heightfield with the plane and two sloped solids and tests `sit_a` again
on both cones. Nothing has to change in training for the website. `sit_site_a` is tested and kept as a second
candidate; `sit_soon_a` was left to finish as a third, until that test is in. 0082 (a stand-up that is not a throw)
is not started: it is no longer needed for the website. It stays on the list for the built robot, whose feet will
leave a real floor for a tenth of a second and whose servo cannot turn at the 12 rad/s read on the website.

## The website's retest on its new floor (about 17:00 UTC): `sit_a` passes

The room's floor there is now a plane with two sloped solids (rug, threshold). 32 tries a line, elliptic cone, impratio 100.

- **`sit_a`:** sit 32 of 32; sit, then told to walk, 32 of 32; 1 and 0 stand-ups end over 0.1 rad from the walk's
  stance (before: 14 and 15). Pyramidal: 32, 32, none off. 0 of 40 lopsided on oak, rug and threshold after 0.5 s of
  sitting. It sits 0.12 s after the key, stands 0.08 s after; fastest leg joint 12.5 rad/s; body peaks at 83.2 mm.
- **`getup_self_a`:** 32 of 32 from the back, the left and the right (the earlier 29 was the website's scorer).
- **The kept walk:** all 13 keys 32 of 32, no falls, 88 to 108% of the speed asked.
- **`grab_site_b`, no glue, the website's scripted carry:** grabs 31 of 32 block, 32 pen, 32 pencil, no falls in the
  grab (the 3 falls of 0074 were the old floor). Carried 24 of 31, 29 of 32, 25 of 32, lost mostly in the turns.
  That is the line a carry network has to beat.

`sit_a` goes to the website as the sit (release 3, the owner's to approve). `sit_site_a` and `sit_soon_a` are not
needed for it. Still true of `sit_a`: one seed, an uneven sitting pose, and a stand-up with all four feet in the air.

**The website's physics, as it gave them, to match in training:** MuJoCo, 2 ms steps, implicitfast, control every 10
steps; elliptic cone, impratio 100. Floor: plane, condim 3, friction 1 / 0.02 / 0.001. Rug 7 mm high, top 2.44 x 1.52 m,
sides sloping over 22 mm; threshold 8 mm high, top 0.88 x 0.046 m, base 0.92 x 0.094 m; both the floor's friction.
Feet: spheres of 13.5 mm radius, friction 1.1 with priority (1.1 on every foot contact); other robot shapes 0.9;
fingers 30 x 9 x 21 mm boxes. Joints: damping 0.05, armature 0.002, frictionloss 0.02. Items: boxes, condim 4,
torsional friction 0.02, solref 0.006 1; block 22.5 mm, 8 g, friction 1.2; pen 140 x 9.5 x 9.5 mm, 6 g, 1.0; pencil
120 x 8 x 8 mm, 5 g, 1.0; a finger on an item gets the larger friction of the two. Walls and furniture: boxes, 0.8.

## L `sit_soon_a`, tested 17:41 UTC (1,024 tries, elliptic cone, impratio 100, update 1,500)

Every sit and stand held 99.8 to 100%; up from the back or side in 2 s 99.3%. It sits lower (body at 31 mm; `sit_a`
39 mm) and stands up slower: fastest joint 8.7 rad/s on average, none over the servo's 9.6 as read every 20 ms
(`sit_a`: 9.5). But once stood 0.3 s after a sit, the leg joint furthest from the walk's stance is 0.106 and 0.107 rad
in the median, and **no stand-up is within 0.1 rad** (`sit_a`: 100%, median 0.043).

| Prediction | Result |
|---|---|
| `sit_soon_a`, once stood 0.3 s: 95% or more within 0.1 rad (55%). | **Wrong: 0%.** All of them just outside the line. |
| On the website's test: 4 or fewer of 32 over 0.1 rad (40%). | Not sent to the website: `sit_a` passes there and is better here. |

The reward meant to bring the stance sooner left it a little further off than no such reward. One seed, and not
looked into: the website needs nothing more of the sit. What is worth keeping from it for the built robot is that a
slower stand-up came out of the same task.

