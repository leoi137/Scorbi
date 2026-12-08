# 0045 · The servo-limited grabs tip the cube and never pinch it; the foot cost over 6,000 more updates gains on ridges and parks commands on the way

7 December 2026, 05:25 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 19.4. Results of `grab_servo_a`
and `grab_strict_a` (0044) and of `rough_keep_under1_a` (0042). Its control, `rough_keep_plain_a`, is at update 4,800
of 6,000; the comparison of the two arms is the next note's.

## `grab_servo_a` and `grab_strict_a`: no cube leaves the floor

Both EXIT 0, 1,500 updates, 0.8 s an update, no reward that was not a number. `check_grab.py`, 1,024 robots, 10 s:

| | `grab_sight_a` (0044) | `grab_servo_a` | `grab_strict_a` |
|---|---|---|---|
| Picked up (30 mm up, in the claw, at any time) | every try | 0 | 0 |
| Held still for 2 s (the pass line) | 0 | 0 | 0 |
| Claw over the servo's speed, share of steps | 43% | 0.01% | 0 |
| Arm over the servo's speed, share of steps | | 0.06% | 0 |
| Furthest a joint went past its range | 0.35 rad | 0.05 rad | 0.04 rad |
| Body's path in 10 s | 2.0 m | 0.19 m | 0.91 m |
| Fell | 0.3% | 0 | 0 |
| Checkpoint 1,500, sha256 starts | | `1beb81aad0b60ad2` | `1803d49315e08458` |

The servo's limits work: the joints stay inside their ranges and under the servo's speed. With them, the cube is
never picked up. So the first probe's "lift" was only the throw.

**What the two policies do instead** (64 recorded tries each, `scorbi/grab/test_last/poses.npz`): they tip the cube
onto an edge and keep it there. A 25 mm cube on an edge has its middle 5.2 mm higher than at rest, with its
nearest axis 45 degrees from the vertical. In no recorded try is the cube's middle ever more than 9.0 mm up, and at
its most tipped its nearest axis is 40 to 53 degrees from the vertical (the first 8 tries of each run).

- `grab_strict_a` holds the claw fully shut (-0.44 rad, its limit) and walks, pushing the tipped cube along the
  floor: 0.6 m in the 10 s of the first try. The cube's middle is 4.4 to 5.1 mm up from 0.5 s to the end.
- `grab_servo_a` holds the claw wide open (0.92 rad, its limit) and stays by the cube. The cube's middle is 4 to 5 mm
  up for the first 2 s, then about 3 mm.

Neither closes the claw on the cube.

**Why: my reward pays for it.** `lifted` is the cube's rise as a share of 30 mm, times 6, while the cube is within
40 mm of the point between the fingers. A cube on its edge earns 6 x 5.2 / 30 = 1.04 a second, as much as the whole
reach term, and tipping needs no pinch. The logs' "lifted 0.86" and "0.93" are that number. At 03:17 I read them as a
share of tries with the cube up; they are a rise of 4.5 mm.

**The claw can hold this cube, by its shapes** (scorpion.xml, not yet tried in the simulator): the fixed finger's
face is 11.5 mm to one side of the forearm's middle line, the moving finger's face is 11.5 mm to the other side at a
claw angle of 0. The 25 mm cube fits at about +0.06 rad, and the claw opens to 48 mm at the finger's middle. Fully
shut, the two faces are still 3 mm apart at the tips, so nothing but an item stops the claw.

| Prediction (0044), from `check_grab.py` at 1,500 updates | How sure | Result |
|---|---|---|
| `grab_servo_a`: the claw is over the servo's speed in under 5% of steps. | 70% | Held: 0.01%. |
| `grab_servo_a`: the cube is off the floor in the claw for 2 s in half the tries or more. | 50% | Not held: none. |
| `grab_servo_a`: held still for 2 s in 20% of tries or more. | 20% | Not held: none. |
| `grab_strict_a`: held still for 2 s in 5% of tries or more. | 55% | Not held: none. |
| `grab_strict_a`: held still for 2 s in half the tries or more. | 30% | Not held: none. |
| `grab_strict_a`: the body travels under 0.3 m in the 10 s. | 50% | Not held: 0.91 m. |
| Either run does not learn to reach at all (reach under 0.3 a second). | 20% | Did not happen: 0.74 and 0.58. |

Four of my five predictions of a hold were wrong the same way: I took it that a policy kept from throwing would
pinch. Nothing in the reward says to close the claw, and a cheaper way to earn `lifted` was there.

## `rough_keep_under1_a`: 6,000 more updates with the foot cost at -0.1

From `rough_long_a` at 5,000 updates. EXIT 0, both tests exit 0, 2 h 46 min. Shares are of the same test's flat-tile speed.

| Updates more | Share, all tiles | Ridges | Steps up | Falls per robot-minute | Flat commands lost, Flat-Remote's contacts | With Newton's contacts |
|---|---|---|---|---|---|---|
| 0 (`rough_long_a` 5,000) | 0.82 | 0.70 | 0.41 | 0.54 | standing | |
| 1,000 | 0.83 | 0.67 | 0.43 | 0.69 | standing, slow forward (off course), backward 0.7 mph (parked in 19 of 32) | slow forward, backward (17) |
| 2,000 | 0.85 | 0.73 | 0.41 | 0.63 | backward (17) | backward (13) |
| 3,000 | 0.87 | 0.78 | 0.46 | 0.71 | standing, backward (16) | the same commands |
| 4,000 | 0.85 | 0.71 | 0.45 | 0.85 | standing, forward 0.8 mph (parked in 26), backward (13) | the same commands |
| 5,000 | 0.89 | 0.78 | 0.51 | 0.79 | standing, forward 0.8 mph (20), backward (3) | forward 0.8 mph (22), backward (3) |
| 6,000 | 0.89 | 0.82 | 0.50 | 0.98 | standing, slow forward (off course in 32 of 32) | none (735 of 736) |

Checkpoint 6,000: sha256 starts `3501b84973b57773`.

- **It gains on things to cross.** Ridges 0.70 to 0.82, steps up 0.41 to 0.50. At 6,000 it crosses the 7th ridge
  level at 0.143 m/s (0.067 at 1,000) and the 4th level of steps up at 0.097 m/s (0.056).
- **It falls more.** 0.54 to 0.98 a robot-minute, most on steps down (4.0), clutter (3.5) and rough ground (1.4).
- **The foot cost at -0.1 parks commands after all, for a time.** Backward at 0.7 mph stands still in 13 to 19 of 32
  tries from 1,000 to 4,000 updates, forward at 0.8 mph in 20 to 26 of 32 at 4,000 and 5,000. Both are back at 6,000.
  At 1,500 updates from the flat walk it parked nothing (0042); that was too short a look.
- **The last checkpoint passes one flat test and not the other.** With Newton's contacts, which it trained on, it
  loses nothing. With Flat-Remote's own contacts it walks off course in every slow-forward try. A walk that holds
  under only one contact model is a warning for the real floor, whichever the real floor is nearer to.

| Prediction (0042), at the best checkpoint that has lost no command but standing | How sure | Result |
|---|---|---|
| Share over all levels 0.85 or more. | 45% | Held at 6,000 (0.89), if the test with Newton's contacts is the judge. By Flat-Remote's contacts no checkpoint qualifies. |
| Share on ridges 0.75 or more. | 50% | Held on the same terms: 0.82. |
| Share on steps up 0.50 or more. | 30% | Held on the same terms, at the line: 0.50. |
| Ahead of `rough_keep_plain_a` on the ridges share by 0.03 or more. | 55% | Open until the control ends. |
| Both fall more than 0.54 per robot-minute at 6,000 updates. | 65% | Held for this arm: 0.98. |
| Neither parks a command at any tested checkpoint. | 55% | Not held: this arm parked two. |

**The kept walk stays `rough_long_a` checkpoint 5,000** until the control is read. I do not choose on one arm.

## Next: three grab probes, written before any starts

All 1,500 updates, 4,096 robots, from nothing, code commit `43fa6d9`, queued behind `rough_keep_plain_a` (about 06:20 UTC).

- **`grab_clear_a`** (`Scorbi-Grab-Clear`): `grab_servo_a` with one change. The lift counts from 10 mm up (0 there,
  1 at 30 mm). A 25 mm cube tipped onto an edge is 5.2 mm up, onto a corner 9.2 mm; neither earns anything.
- **`grab_pinch_a`** (`Scorbi-Grab-Pinch`): `grab_clear_a` with one change. A new term, `squeeze`, pays up to 1 a
  second for the claw's motor pushing shut while the claw is stopped (under 1 rad/s) and the cube's middle is within
  20 mm of the point between the fingers. It is full at 30% of the motor's torque: 11 N at the finger's middle, over
  50 times the cube's weight. A servo held at its full torque overheats, so nothing pays for more.
- **`grab_pinch_b`**: `grab_pinch_a` with seed 2. Finding the pinch is a matter of exploration, and I do not know how
  much the seed decides.

Not checked: that `squeeze` is ever above 0 in the simulator. The smoke run (6 updates, random actions) showed 0,
as it should. Its sign rests on the motor's rule (target below the angle gives a negative torque; shut is the
negative way).

| Prediction, from `check_grab.py` at 1,500 updates | How sure |
|---|---|
| `grab_clear_a`: the cube is picked up in under 10% of tries. With no reward on the way from reaching to lifting, it only reaches. | 60% |
| `grab_clear_a`: held still for 2 s in 5% of tries or more. | 15% |
| `grab_pinch_a`: the `squeeze` reward is 0.3 a second or more over the last 100 updates. | 65% |
| `grab_pinch_a`: picked up in half the tries or more. | 45% |
| `grab_pinch_a`: held still for 2 s in 20% of tries or more. | 30% |
| `grab_pinch_a` squeezes (0.3 or more) and still never lifts: it pinches the cube on the floor and stops. | 30% |
| The two seeds of the pinch differ in "picked up" by more than 0.3. | 40% |

What each result would lead to:

- A pinch and a lift: the item set, then real sight, on that reward.
- A squeeze and no lift: a scripted try in the simulator (close the claw on the cube, raise the arm) to see whether a
  pinched cube stays in the claw at all, before any more reward work.
- No squeeze: tries that start with the open claw around the cube, so the first thing learned is to close it.

## Hours

19.4 of 42 used, about 14 of them on the walk. The grab has had 1.1. Left after this queue (about 07:30): 20.5.
My split, to be put to the owner at the 24-hour report: the grab to a hold that passes, then its production run; one
more long walk run from the chosen checkpoint; get-up; jump last, and the first to go if the grab needs the hours.
