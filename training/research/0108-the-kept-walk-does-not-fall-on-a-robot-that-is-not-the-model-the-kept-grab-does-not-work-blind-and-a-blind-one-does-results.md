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
