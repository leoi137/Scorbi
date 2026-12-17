# 0108 · The kept walk does not fall on a robot that is not the model; the kept grab does not work blind, and a blind one does; results

17 December 2026, 10:35 UTC. Instance 64350780. Session 2026-12-c: 2.9 of 30 GPU hours used. Predictions: 0107.

## The first six runs (07:44 to 09:56 UTC, 2.2 GPU hours)

Code `e20d998` in `/workspace/Scorbi_c1`. One seed each.

### Walk

The tolerance test is every command of the flat test, 32 robots each, in `-Calm-Exact-Real` with `--as_trained`:
1.21 to 1.61 kg, servo gain 5.4 to 11.25 (model 9.0), damping 0.128 to 0.272, torque limit 0.71 to 1.42 N·m (model
1.18), gyro and tilt off for the try, joint readings late in half the tries, delay and zero offsets (read back by
`check_disturbances.py`). The other columns are the nominal robot.

| Walk | Tolerance test, of 736 | Falls there | Nominal flat, of 736 | `site_stop`, of 384 | `site_crawl2`, of 512 | House falls |
|---|---|---|---|---|---|---|
| walk C (kept) | 669 | 0 | 736 | 384 | 493 | 715 |
| `walk_motors_a` | 703 | 0 | 736 | 384 | 468 | 663 |
| `walk_heavy_a` | 674 | 0 | 736 | 384 | 475 | 643 |
| `walk_sensing_a` | 674 | 0 | 736 | 384 | 494 | 791 |
| `walk_real_a` | 703 | 0 | 676 | 384 | 475 | 936 |

- **Walk C does not fall** on any of 736 robots that are heavier, weaker, slower and read wrongly. It loses 67
  tries, all as "off course" (57) or "wander" (10): it falls short of the fast commands (0.8 mph 22 of 32, fast
  diagonal 20, fast curve 21, 0.7 mph 26) and stands less well (27 of 32, shoved 27).
- The servos are what it is short of. `walk_motors_a` wins back 34 of the 67 and keeps the nominal flat test whole.
  `walk_heavy_a` and `walk_sensing_a` win back 5 each.
- `walk_real_a` wins back the same 34, and pays for it on the nominal robot: forward at 0.8 mph passes 2 of 32, and
  shoved 2 of 32. Trained on robots that cannot reach 0.8 mph, it no longer asks the model for it. Its house falls
  are the most of the five.
- `walk_sensing_a` stands worse in the tolerance test than walk C does (17 of 32, shoved 18; walk C 27 and 27). A
  gyro that is off by a fixed amount cannot be told from a slow turn in one reading.
- Three of the four lost 18 to 25 of the slow commands. Whether that is the price of the change or of 1,000 more
  updates is not known: no run trained walk C on in its own task. That control is `walk_c_on_a` (0107, added).

### Sit

`check_sit.py`, 1,024 robots, told stand, sit, stand, sit, stand. Share standing or sitting as told 2 s after being
told, and for the whole last second of the phase.

| Network | Claw | Stand 1 | Sit 1 | Stand 2 | Sit 2 | Stand 3 |
|---|---|---|---|---|---|---|
| kept (`sit_tidy_a2`) | free | 99.9 / 99.9 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |
| kept | stopped at -0.05 rad (the block) | 0.8 / 0.1 | 99.1 / 99.1 | 93.5 / 0.0 | 99.1 / 99.1 | 94.6 / 0.1 |
| kept | stopped at 0.10 rad | 0.1 / 0.0 | 97.3 / 97.6 | 0.0 / 0.0 | 98.3 / 98.3 | 0.0 / 0.0 |
| `sit_close_held_a` | free | 99.8 / 99.9 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |
| `sit_close_held_a` | stopped at -0.05 rad | 99.8 / 100 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |
| `sit_close_held_a` | stopped at 0.10 rad | 99.7 / 99.9 | 100 / 100 | 100 / 100 | 100 / 100 | 100 / 100 |

The test reproduces the website's fault: with the claw held where the block holds it, the kept sit gets up and is
down again within the phase. 1,000 updates with the claw stopped in 7 tries of 10 end it, and nothing is lost with
the claw free. Not simulated: an item, and the torque of squeezing it.

### Grab

`check_grab.py`, 1,024 robots, 10 s, the sixteen items of the website's task. "Blind" is the remembered place of
the try's first step, frozen in the body's frame, off by up to the three numbers (ahead / side / up, mm).

| Network | Sight | Picked up | Held to the end | Knocked away | Never off the floor | Fell |
|---|---|---|---|---|---|---|
| kept (`grab_site_b`) | sees it every step | 100 | 99.5 | 0.0 | 0.0 | 0.0 |
| kept | blind, 0/0/0 | 21.9 | 19.9 | 31.4 | 61.2 | 6.0 |
| kept | blind, 10/10/10 | 20.6 | 19.1 | 31.0 | 65.2 | 5.2 |
| kept | blind, 20/15/10 | 19.0 | 17.6 | 32.8 | 68.2 | 6.0 |
| kept | blind, 30/15/10 | 16.3 | 15.4 | 33.8 | 71.7 | 6.2 |
| kept | blind, 40/15/10 | 13.1 | 12.3 | 34.4 | 75.7 | 7.2 |
| `grab_site_blind_a` | blind, 0/0/0 | 92.4 | 87.8 | 1.9 | 1.6 | 1.6 |
| `grab_site_blind_a` | blind, 10/10/10 | 92.7 | 88.1 | 2.2 | 2.1 | 1.6 |
| `grab_site_blind_a` | blind, 20/15/10 | 91.2 | 87.3 | 2.5 | 3.2 | 1.1 |
| `grab_site_blind_a` | blind, 30/15/10 | 91.7 | 87.8 | 2.6 | 3.9 | 1.3 |
| `grab_site_blind_a` | blind, 40/15/10 | 86.6 | 81.5 | 3.0 | 6.1 | 1.1 |
| `grab_site_blind_a` | sees it every step | 83.9 | 79.2 | 0.1 | 9.8 | 7.0 |

- **The kept grab does not work without sight of the item, even told exactly where it was**: 22%. It steers the
  claw by the item's place on every step while its body moves 0.2 m during the pick-up; with the place frozen it
  knocks the item away in 3 tries of 10 and never lifts it in 6. The size of the error hardly matters next to that.
- **A grab trained blind picks up 92% at 30 mm of error ahead** and holds 88% to the end; flat from 0 to 30 mm, 87% at
  40. It drops 5% (the kept one, seeing, 2%). Its training reward stopped rising at about 1,000 updates.
- It is a blind grab only: given sight on every step it does worse (84%) than blind.
- So a remembered place is enough for nine grabs in ten, and the camera does not have to see the grab. Seeing it is
  still worth 8 points of pick-up and 12 of holding to the end.

## The predictions of 0107, scored

| Prediction | How sure | Result |
|---|---|---|
| Walk C falls in 3% or more of the tolerance test's tries. | 60% | **Wrong.** 0 of 736. |
| `walk_real_a` falls in half as many, or fewer (if walk C falls at all). | 65% | Not tested: nothing fell. By passes it wins back 34 of the 67 lost. |
| `walk_real_a` within 2 of walk C on `site_stop` and `site_crawl2`. | 50% | **Wrong.** 384 of 384, and 475 against 493. |
| `-Motors` takes the most falls off the tolerance test. | 50% | Right in passes (34 won back; 5 and 5), not tested in falls. |
| Kept sit, claw at -0.05 rad: standing 2 s after told in under half. | 80% | **Right** for the first stand (0.8%). The later two stand at 2 s (94%) and are down by the end (0%). |
| `sit_close_held_a`, the same test: 95% or more. | 70% | **Right.** 99.8 to 100%. |
| `sit_close_held_a`, claw free: within 2 points of the kept sit. | 70% | **Right.** |
| Kept grab, blind with the place right: holds to the end in 95% or more. | 60% | **Wrong**, by far: 19.9%. |
| Kept grab, blind at 30/15/10 mm: picks up under 60%. | 65% | **Right.** 16.3%. |
| `grab_site_blind_a` at 30/15/10 mm: picks up 70% or more. | 70% | **Right.** 91.7%. |
| `grab_site_blind_a` at 30/15/10 mm: picks up 85% or more. | 45% | **Right.** |

Six right, three wrong, two not testable as written. The two that were most wrong were both about what a kept
network already tolerates: the walk more than predicted, the grab far less.

## What is not known

- The ranges are guesses. No servo has been measured on a bench, and the build has not been weighed.
- 30 mm ahead and 15 mm to the side is an estimate of what the last sighting and the blind steps leave. The approach
  (walk C steered by a simulated detector to a stop over the item) is not simulated.
- Which robots are told the grip point in place of the remembered place is decided by the true distance to the
  item, as in every grab since 0059. The real robot would have to decide it from the claw's own readings.
- One seed of everything. Second seeds, the walk's control and the remembered place further off are running (0107,
  added 10:20 UTC).

## The second wave (10:20 to 12:19 UTC, 2.0 GPU hours), added 17 December 12:55 UTC

Code `9f90b0b` in `/workspace/Scorbi_c2`. Predictions: 0107, "Added 17 December 10:20 UTC". 5.1 of 30 GPU hours used.

### Walk: the control changes the reading of the first wave

| Walk | Tolerance test, of 736 | Nominal flat, of 736 | `site_stop`, of 384 | `site_crawl2`, of 512 | House falls |
|---|---|---|---|---|---|
| walk C (kept) | 669 | 736 | 384 | 493 | 715 |
| `walk_c_on_a` (walk C's own task, 1,000 more) | 663 | 736 | 384 | 446 | 735 |
| `walk_motors_a` (seed 1) | 703 | 736 | 384 | 468 | 663 |
| `walk_motors_b` (seed 2) | 676 | 736 | 384 | 479 | 717 |

- **1,000 more updates of walk C's own task lose 47 slow commands** and gain nothing in the tolerance test. The
  slow commands lost by three runs of the first wave (18 to 25) are less than that: they are what training on costs,
  not what the changes cost. Walk C at 1,000 was picked for its crawl; a run that goes on leaves it.
- **Weak servos in training are worth 7 to 34 tries of 736**, by seed, against walk C; 13 and 40 against the
  control. The second seed stands worse in the tolerance test (23 of 32) than walk C does (27).
- **No walk of this session is kept. Walk C stays.** It does not fall on any robot in the ranges, and nothing here
  is better than it by more than a seed is from the next. What it is short of on such a robot is 0.7 to 0.8 mph, and
  whether the real servos are that weak is what a bench test says. No more walk runs until then.

### Sit: two seeds agree

`sit_close_held_b` (seed 2): claw free 99.7 / 100 for the first stand, 100 after; claw stopped at -0.05 rad 99.9 /
100, 100 after; at 0.10 rad 99.9 / 100, 100 after. **Kept: `sit_close_held_a` at 1,000.**

### Grab: one seed is ten points worse, and the wide one takes more error but drops more

Picked up / held to the end / dropped / knocked away, in %, by how far off the remembered place may be (ahead, mm;
to the side it is half of it from 50 on, 15 mm before, 10 at 10; up 10 mm).

| Network | 0 | 10 | 20 | 30 | 40 | 50 | 60 | 80 | Sees it |
|---|---|---|---|---|---|---|---|---|---|
| `grab_site_blind_a` | 92/88/6/2 | 93/88/6/2 | 91/87/6/3 | 92/88/5/3 | 87/82/5/3 | 79/74/5/5 | 70/67/5/8 | 58/54/6/12 | 84/79/6/0 |
| `grab_site_blind_b` | 93/89/5/5 | 90/87/4/6 | 87/82/5/7 | 82/77/5/9 | 79/75/5/11 | 67/63/4/18 | 57/54/5/23 | 42/40/4/28 | 80/76/5/0 |
| `grab_site_blind_wide_a` | 93/87/12/4 | 92/87/12/4 | 90/82/12/5 | 90/85/11/5 | 90/84/11/4 | 87/80/12/6 | 81/75/12/9 | 73/68/12/14 | 81/76/10/5 |

- The two seeds are alike with the place right (92 and 93%) and 10 points apart at 30 mm: b knocks the item away
  three times as often. A blind grab is "82 to 92% at 30 mm" until a third seed says which is usual.
- Trained with the place up to 50 mm off, the grab holds 90% out to 40 mm and 81% at 60 mm, where a has 70%. It
  drops 11 to 12% of tries at every error, a 5%. It had 1,000 more updates than a, and the walk's control says that
  alone can be the cause. 0109 has the control.
- Past about 40 mm of error ahead no blind grab here reaches 90%.

### The predictions of 0107's added section, scored

| Prediction | How sure | Result |
|---|---|---|
| `walk_c_on_a` passes 483 or more slow commands. | 60% | **Wrong.** 446. |
| `walk_c_on_a` passes 659 to 679 of the tolerance test. | 70% | **Right.** 663. |
| `walk_motors_b` passes 695 or more of the tolerance test. | 65% | **Wrong.** 676. |
| `walk_motors_b` passes under 485 slow commands. | 55% | **Right.** 479. |
| `grab_site_blind_b` picks up 88% or more at 30/15/10 mm. | 65% | **Wrong.** 81.7%. |
| `grab_site_blind_a` at 60/30/10 mm picks up 70% or more. | 50% | **Right**, barely: 70.4%. |
| `grab_site_blind_a` at 80/40/10 mm picks up under 60%. | 65% | **Right.** 58.2%. |
| The wide one at 60/30/10 mm picks up 5 points more than a. | 55% | **Right.** 80.8 against 70.4. |
| The wide one at 30/15/10 mm is within 3 points of a. | 60% | **Right.** 90.3 against 91.7. |
| `sit_close_held_b`, claw at -0.05 rad: 99% or more at 2 s, every phase. | 80% | **Right.** |

Seven right, three wrong. All three wrong ones took one seed's result for the method's. The first wave's sentence
"The servos are what it is short of" stands for seed 1 only.

## The third wave (12:49 to 15:10 UTC, 2.4 GPU hours), added 17 December 15:35 UTC

Code `9f90b0b`. Predictions: 0109. 6.6 of 30 GPU hours used. Picked up / held to the end / dropped / knocked away,
in %, by how far off the remembered place may be ahead [mm], as the table above.

| Network | 0 | 10 | 20 | 30 | 40 | 50 | 60 | 80 | Sees it |
|---|---|---|---|---|---|---|---|---|---|
| `grab_site_blind_c` (seed 3) | 91/85/7/7 | 90/84/7/8 | 85/80/8/11 | 86/81/7/10 | 87/80/8/11 | 75/69/8/19 | 67/60/8/22 | 52/48/6/28 | 82/75/8/1 |
| `grab_site_blind_a2` (a, 1,000 more in its own task) | 95/89/21/2 | 92/87/19/3 | 92/86/20/3 | 91/84/20/4 | 87/82/17/7 | 79/73/16/11 | 74/68/16/13 | 61/57/12/20 | 81/73/18/0 |
| `grab_site_blind_wide_b` (b, then 1,000 wide) | 96/93/6/1 | 93/90/7/1 | 92/88/7/1 | 91/88/6/1 | 93/89/8/1 | 89/86/7/1 | 86/82/7/2 | 80/76/7/2 | 85/82/5/2 |
| `grab_site_blind_wide_c` (wide in one step) | 82/79/6/15 | 80/76/7/17 | 79/75/7/16 | 80/77/6/15 | 78/74/5/16 | 75/71/5/16 | 68/66/4/17 | 63/60/6/14 | 75/72/4/4 |

- **Three seeds of the blind grab pick up 92, 82 and 86% at 30 mm.** A blind grab in one step is an 82 to 92% grab.
- **The dropping comes with training on, not with the wider error.** a's control picks up as a does and drops in 20%
  of tries (a: 5%); the wide run from a drops in 11%. Both went 1,000 updates past a.
- **`grab_site_blind_wide_b` is the best grab of the session at every error**: 91% at 30 mm, 86% at 60, 80% at 80,
  knocks the item away in 1 to 2% and drops in 6 to 8%. It came from the worse of the first two seeds. It is one run.
- Wide in one step from the kept grab is worse than either two-step run: 80% at 30 mm, 15% knocked away at every error.
- **Candidate keeper: `grab_site_blind_wide_b` at 1,000.** Whether the second step repeats is `grab_site_blind_wide_d`
  (0111).

| Prediction of 0109 | How sure | Result |
|---|---|---|
| `grab_site_blind_c` picks up 85% or more at 30 mm. | 50% | **Right.** 86%. |
| `grab_site_blind_a2` within 3 points of a at 30 mm. | 60% | **Right.** 91 against 92. |
| `grab_site_blind_a2` drops 8% or more at 30 mm. | 40% | **Right.** 20%. |
| `grab_site_blind_a2` 5 points under the wide one at 60 mm. | 70% | **Right.** 74 against 81. |
| `grab_site_blind_wide_b` picks up 88% or more at 30 mm. | 50% | **Right.** 91%. |
| `grab_site_blind_wide_b` picks up 75% or more at 60 mm. | 55% | **Right.** 86%. |
| `grab_site_blind_wide_c` within 3 points of the wide one at 30 mm. | 50% | **Wrong.** 80 against 90. |

## The fourth wave and the walk and the grab end to end (15:20 to 17:28 UTC, 2.1 GPU hours), added 17 December 18:05 UTC

Code `874dd84` (runs) and `878f049` (end to end). Predictions: 0111. 8.7 of 30 GPU hours used.

### The grabs

Picked up / held to the end / dropped / knocked away, in %. "Approach" is the remembered place off by up to 50 mm
ahead, 40 to the side, 20 up.

| Network | 0 | 30 | 40 | 50 | 60 | 80 | Approach | Sees it |
|---|---|---|---|---|---|---|---|---|
| `grab_site_blind_a` | 92/88/5/2 | 92/88/5/3 | 87/81/5/3 | 79/74/5/5 | 70/67/5/8 | 58/54/6/12 | 64/60/5/9 | 84/79/6/0 |
| `grab_site_blind_wide_a` | 93/87/12/4 | 90/85/11/5 | 90/84/11/4 | 87/80/12/6 | 81/75/12/9 | 73/68/12/14 | 75/71/9/11 | 81/76/10/4 |
| `grab_site_blind_wide_b` | 96/93/6/1 | 91/88/6/1 | 93/89/8/1 | 89/86/7/1 | 86/82/7/2 | 80/76/7/2 | 81/78/6/4 | 85/82/5/2 |
| `grab_site_blind_wide_d` (c, then 1,000 wide) | 91/84/6/1 | 87/80/5/1 | 88/81/6/1 | 88/82/5/1 | 83/75/7/2 | 77/71/8/2 | 82/76/6/3 | 82/76/5/7 |
| `grab_site_blind_wide_b2` (`wide_b`, 1,000 more wide) | 97/94/6/1 | 96/91/6/1 | 97/92/7/1 | 96/92/5/1 | 96/91/7/0 | 93/89/7/2 | 93/90/7/1 | 94/89/7/1 |
| `grab_site_blind_approach_a` (`wide_b`, 1,000 approach) | 96/93/11/1 | 97/94/11/1 | 96/93/11/1 | 96/94/10/1 | 96/93/11/1 | 95/92/12/1 | 95/92/10/2 | 70/66/7/0 |
| `grab_site_blind_approach_b` (`wide_a`, 1,000 approach) | 91/87/9/8 | 91/88/7/8 | 91/87/9/8 | 88/85/8/11 | 87/83/8/12 | 81/77/9/18 | 88/83/9/12 | 83/78/7/0 |

- **The second step repeats.** From the third seed it gives 87% at 30 mm and 77% at 80, and knocks the item away in
  1 to 2%, as from the second.
- **1,000 more updates of the wide task are worth more than the change of task.** The control picks up 96% at 30 mm
  and 93% at 80, drops in 6 to 7%, and is the first blind grab that is as good with sight on every step (94%). The
  approach task from the same parent is 2 points better in its own test (95 against 93), drops in 10 to 12%, and
  falls to 70% with sight.
- From a's lineage the same step gives 88% and 12% knocked away. Lineages differ by more than tasks do.

### End to end

1,024 robots each: the grab starts where an approach stopped (0110's two with the robot's two numbers fitted; run
again to save the stops). Picked up / held to the end / fell, in %.

| Network | Model robot's approach, the walk's pose | The same, the grab's own pose | Off-model robots' approach, the walk's pose | The same, the grab's own pose |
|---|---|---|---|---|
| `grab_site_blind_a` | 73/69/1 | | | |
| `grab_site_blind_wide_a` | 75/70/2 | 75/70/3 | 47/42/2 | |
| `grab_site_blind_wide_b` | 89/87/5 | 82/80/8 | 67/62/4 | 68/65/6 |
| `grab_site_blind_wide_d` | 82/75/1 | | 57/51/1 | |
| `grab_site_blind_wide_b2` | 93/90/6 | | 81/78/5 | |
| `grab_site_blind_approach_a` | 98/96/2 | | 77/75/2 | |
| `grab_site_blind_approach_b` | 89/84/2 | | 74/71/2 | |

- **Walk up by the camera, then grab blind: 93 to 98% on the model robot.** This is the first number for the whole
  of it. Not in it: a real item during the walk (it is a point until the grab starts), a real detector, the arm
  during the walk.
- **The hand-off is not a fault.** From the pose and height the walk stops in (body at 63 mm, not 73.5) the grab
  does as well as from its own, or better (89 against 82; 67 against 68).
- **After the off-model robots' approach it is 77 to 81% for the best two, and 47 to 67% for the others.** Those
  robots stop with the item 129 to 204 mm ahead (98 of 100) and up to 53 mm to the side; every grab trained with it
  110 to 180 mm ahead and within 40. 31% are outside that box. Of 64 recorded tries `approach_a` picks up 93% of the
  43 inside and 43% of the 21 outside; `wide_b2` 81% and 76%. 0112 trains for it, with controls.
- **Candidate keeper: `grab_site_blind_wide_b2` at 1,000**, in place of `wide_b`: best with sight and without, fewest
  drops, 93% and 81% end to end. One run of its lineage.

### The predictions of 0111, scored

| Prediction | How sure | Result |
|---|---|---|
| `wide_d` picks up 88% or more at 30 mm. | 60% | **Wrong**, by a point: 87%. |
| `wide_d` picks up 80% or more at 60 mm. | 55% | **Right.** 83%. |
| `wide_d` drops under 9% at 30 mm. | 55% | **Right.** 5%. |
| `wide_b2` within 3 points of `wide_b` at 30 mm. | 60% | **Wrong**: 5 points better, 96%. |
| `wide_b2` drops 10% or more at 30 mm. | 40% | **Wrong.** 6%. |
| `wide_b` picks up 80% or more in the approach test. | 50% | **Right.** 81%. |
| `approach_a` 4 points over `wide_b` in the approach test. | 50% | **Right**, 95 against 81; 12 of the 14 points are the control's too. |
| `approach_a` within 3 points of `wide_b` at 30 mm. | 60% | **Wrong**: 6 points better, 97%. |
| `approach_b` within 5 points of `approach_a` in the approach test. | 50% | **Wrong.** 88 against 95. |
| End to end, `wide_b`, model robot's approach, the walk's pose: 80% or more. | 40% | **Right.** 89%. |
| The same with the grab's own pose: 88% or more. | 60% | **Wrong.** 82%. |
| End to end, `wide_b`, off-model robots' approach: 8 points fewer or more. | 55% | **Right.** 67 against 89. |

Six right, six wrong. Three of the wrong ones expected training on to cost something, as it did for a; for b's
lineage it was the largest gain of the session.

## The fifth wave (17:50 to 19:49 UTC, 2.0 GPU hours), added 17 December 20:30 UTC

Code `efe9f76` in `/workspace/Scorbi_c5`. Predictions: 0112. The GPU has been busy 10.7 hours of the 12.6 since the
session began.

Picked up / held to the end / dropped / knocked away, in %. "Reach" is the new task's test: the item 110 to 210 mm
ahead and up to 55 mm to either side, the remembered place off by up to 50 / 40 / 20 mm. End to end is picked up /
held to the end / fell, the model robot grabbing from the walk's pose.

| Network | 30 | 80 | Approach | Reach | Sees it | End to end, model robot's approach | End to end, off-model robots' approach |
|---|---|---|---|---|---|---|---|
| `grab_site_blind_wide_d` | 87/80/5/1 | 77/71/8/2 | 82/76/6/3 | 66/59/7/6 | 82/76/5/7 | 82/75/1 | 57/51/1 |
| `grab_site_blind_wide_b2` | 96/91/6/1 | 93/89/7/2 | 93/90/7/1 | 91/87/7/2 | 94/89/7/1 | 93/90/6 | 81/78/5 |
| `grab_site_blind_approach_a` | 97/94/11/1 | 95/92/12/1 | 95/92/10/2 | 92/89/11/4 | 70/66/7/0 | 98/96/2 | 77/75/2 |
| `grab_site_blind_reach_a` (`wide_b2`, 1,000 reach) | 97/89/14/1 | 97/88/13/1 | 97/87/14/1 | 96/88/16/1 | 26/23/2/0 | 96/88/2 | 86/78/2 |
| `grab_site_blind_wide_b3` (`wide_b2`, 1,000 more wide: the control) | 99/88/6/0 | 93/81/6/0 | 93/83/5/0 | 94/81/7/0 | 36/33/1/0 | 96/81/2 | 87/74/2 |
| `grab_site_blind_reach_d` (`wide_d`, 1,000 reach) | 94/88/5/3 | 93/88/7/4 | 95/88/6/2 | 94/89/5/4 | 53/51/2/35 | 95/92/2 | 93/88/1 |
| `grab_site_blind_wide_d2` (`wide_d`, 1,000 more wide: the control) | 97/92/5/1 | 86/81/5/5 | 90/84/6/4 | 87/82/7/6 | 73/69/6/8 | 90/86/3 | 82/76/1 |

- **`grab_site_blind_reach_d` does as well after the off-model robots' approach as after the model robot's: 93% and
  95% picked up, 88% and 92% held to the end.** The best before it was 81%. Its parent had 57%. Its control has 82%:
  of the 36 points, 25 come with 1,000 more updates and 11 with the wider box.
- **In b's lineage the wider box adds nothing end to end**: 86% against its control's 87%. `wide_b2` already picked
  up 91% in the reach test, so where the item lies was not what it lacked. Both pick up more than `wide_b2` and hold
  no more to the end (78 and 74% against 78%): `reach_a` drops in 13 to 16% of tries, and `wide_b3` holds 88% of the
  99% it picks up at 30 mm.
- **Trained on, the grabs are blind grabs only.** With sight on every step `reach_a` picks up 26%, `wide_b3` 36%,
  `reach_d` 53% (it knocks the item away in 35%). `wide_b2` has 94%. A grab for a camera that sees the item and a
  grab for one that does not are now two networks.
- 0112's "what would count as wrong" is half met: `reach_a` passes the reach test (96%) and has 86% end to end. For
  that lineage a bank of the approach's own stops is the next thing; for d's it is not needed.
- **Candidate keeper: `grab_site_blind_reach_d` at 1,000**, with `grab_site_blind_wide_b2` at 1,000 where the item is
  seen. Both are one run. Every one of these numbers is the model robot grabbing: 0113.

| Prediction of 0112 | How sure | Result |
|---|---|---|
| `wide_b2` picks up under 85% in the reach test. | 55% | **Wrong.** 91%. |
| `reach_a` picks up 90% or more in the reach test. | 55% | **Right.** 96%. |
| `reach_a`, end to end after the off-model robots' approach: 88% or more. | 45% | **Wrong.** 86%. |
| `reach_a` at 30 mm within 3 points of `wide_b2`. | 60% | **Right.** 97 against 96. |
| `wide_b3`, end to end after the off-model robots' approach: within 4 points of `wide_b2`. | 55% | **Wrong**: 6 points better, 87%. |
| `wide_b3` drops in 10% of tries or more at 30 mm. | 30% | **Wrong.** 6%. |
| `reach_d`, end to end after the off-model robots' approach: 75% or more. | 50% | **Right.** 93%. |
| `wide_d2` picks up 92% or more at 30 mm. | 50% | **Right.** 97%. |

Four right, four wrong.

## The sixth wave: the grab on a robot that is not the model (20:19 to 22:20 UTC), added 17 December 22:51 UTC

Code `6a7b46e` in `/workspace/Scorbi_c6`. Predictions: 0113. The instance has been on 15.1 hours of the session's 30.

Picked up / held to the end / dropped / knocked away, in %. "Tolerance" is the reach test with an off-model robot
grabbing (1.20 to 1.60 kg, servo gain 0.6 to 1.25, damping 0.75 to 1.6, torque limit 0.6 to 1.2, wrong and late
readings). End to end is picked up / held to the end / fell; "both" has the off-model robots' stops and an off-model
robot grabbing.

| Network | 30 | Reach | Tolerance | End to end: model approach | Off-model approach | Both off-model |
|---|---|---|---|---|---|---|
| `grab_site_blind_wide_b2` | 96/91/6/1 | 91/87/7/2 | 87/75/23/3 | 93/90/6 | 81/78/5 | 70/61/12 |
| `grab_site_blind_reach_a` | 97/89/14/1 | 96/88/16/1 | 92/80/31/2 | 96/88/2 | 86/78/2 | 79/67/5 |
| `grab_site_blind_reach_d` | 94/88/5/3 | 94/89/5/4 | 91/73/28/5 | 95/92/2 | 93/88/1 | 88/71/3 |
| `grab_site_blind_reach_d2` (the control) | 96/90/10/1 | 94/90/10/2 | 92/78/30/3 | 94/90/2 | 91/86/1 | 80/70/4 |
| `grab_site_blind_reach_e` (`reach_d`'s step, seed 2) | 94/85/8/1 | 91/81/11/2 | 87/67/29/2 | 86/80/12 | 90/81/8 | 83/65/14 |
| `grab_site_blind_reach_real_d` (`reach_d`, 1,000 off-model) | 94/90/14/5 | 93/91/11/4 | 93/89/16/4 | 92/89/2 | 96/93/2 | 89/86/6 |
| `grab_site_blind_reach_real_a` (`reach_a`, 1,000 off-model) | 99/89/16/0 | 95/84/16/2 | 97/89/13/1 | 96/83/3 | 86/78/2 | 87/81/3 |

- **An off-model robot picks the item up nearly as often as the model robot, and then drops it.** Every grab trained
  on the model robot picks up 87 to 92% in the tolerance test and holds 67 to 80% to the end; it drops in 23 to 31%
  of tries, the model robot in 5 to 16%. This had not been measured for any grab of the project.
- **1,000 updates on off-model robots end most of it, in both lineages**: held to the end goes from 73 to 89% (d) and
  from 80 to 89% (a), with nothing lost on the model robot (reach test 93/91 against 94/89). The control gains 5
  points, so 11 of d's 16 are the training on such robots.
- **The whole of it with both halves off-model: `reach_real_d` picks up 89% and holds 86% to the end.** Walk up by a
  simulated camera on a robot that is not the model, stop, grab blind on a robot that is not the model. Before this
  wave the best was 88% and 71%.
- `reach_d`'s step repeats from a second seed in pick-up (90% end to end against 93%) and less well in holding (81
  against 88%); `reach_e` falls in 8 to 14% of tries.
- **Candidate keeper: `grab_site_blind_reach_real_d` at 1,000** for a camera that does not see the grab. One run;
  0114 repeats it twice.

| Prediction of 0113 | How sure | Result |
|---|---|---|
| `reach_d` picks up under 85% in the tolerance reach test. | 60% | **Wrong.** 91%. It is the holding that goes: 73% against 89%. |
| `reach_d`, end to end with both halves off-model: under 80%. | 55% | **Wrong.** 88% picked up (71% held to the end). |
| `reach_real_d` picks up 5 points more than `reach_d` in the tolerance reach test. | 55% | **Wrong** in pick-up (93 against 91); 16 points more held to the end. |
| `reach_real_d` within 3 points of `reach_d` in the reach test on the model robot. | 55% | **Right.** 93 against 94. |
| `reach_real_d`, end to end with both halves off-model: 85% or more. | 40% | **Right.** 89%. |
| `reach_e`, end to end after the off-model approach: 88% or more. | 50% | **Right.** 90%. |
| `reach_d2`, the same test: within 4 points of `reach_d`. | 55% | **Right.** 91 against 93. |
| `reach_d2` drops in 10% of tries or more at 30 mm. | 30% | **Right**, barely: 10.4%. |

Five right, three wrong. The three wrong ones were all written about picking up, and the loss is in holding.
