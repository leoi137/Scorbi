# 0048 · Started with the cube in its claw half the time, it learns to pick it up off the floor: a real pinch, not still, at twice the rated torque. The foot-cost walk climbs more and falls more

7 December 2026, 11:25 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 25.4. Results of `grab_hand_a`
(0047) and `rough_keep_under1_a2` (0046), and the three grab runs that follow. `grab_hold2_a` (0047) is at update
1,180 of 1,500; its result is the next note's.

## `grab_hand_a`: the cube leaves the floor in every try

`Scorbi-Grab-Hand`, seed 1, 3,000 updates from nothing, 1.3 to 1.5 s an update, EXIT 0, no reward that was not a
number. `check_grab.py`, 1,024 robots, 10 s, in its own task:

| | From the floor, 1,500 updates | From the floor, 3,000 | From the claw, 3,000 |
|---|---|---|---|
| Picked up | every try | every try | every try |
| In the claw 30 mm up for 2 s (the loose measure) | 98.8% | 99.2% | 99.9% |
| **Held still for 2 s (the pass line)** | 0 | 0 | 0 |
| Share of the 10 s in the claw | 92% | 93% | 98% |
| Seconds to the first hold | 0.30 | 0.24 | at the start |
| Dropped to the floor after a hold, at least once | 69% | 68% | 61% |
| In the claw at the end | 96% | 94% | 97% |
| Fell | 2.1% | 3.0% | 0.8% |
| Claw's torque while held | 0.81 N m | 0.79 N m (2.2 times rated) | 0.78 N m |
| The cube's underside over the floor while held | 55 mm | 56 mm | 55 mm |
| Steps over the servo's speed: legs, arm, claw | 0.2, 0.4, 1.0% | 0.3, 0.4, 0.7% | 0.1, 0.03, 0.3% |
| Furthest a joint went past its range | 0.13 rad | 0.12 rad | 0.12 rad |
| Body's path in 10 s | 0.49 m | 0.52 m | 0.52 m |

Sha256 starts: 1,500 `1526e8e49450e757`, 3,000 `eefd39c4862c322f`. It holds as well from every place the cube lay
(99.1 to 99.4% at 3,000 updates, by distance ahead and by side). In training at the end: lifted 5.30 a second of 6, held 3.49 of 4,
6.9% of episodes end in a fall, and the action noise rose from 0.61 to 1.02.

**It is a pinch** (the 64 recorded tries from the floor at 3,000 updates, placed with the model's kinematics). In the
first try: the arm comes down from the stance to the cube in 0.16 s (the shoulder from 1.21 to -0.11 rad) while the
body drops to 55 mm and bows 6 to 9 degrees; the claw, open to 0.58 rad on the way, shuts to -0.03 on the cube;
at 0.24 s the cube's middle is 56 mm over the floor and 3 mm from the point between the fingers; it stays within
18 mm of that point to the end. The first probe (0044) threw and caught. This one closes on the cube and carries it.

**It is not a hold a servo robot should make**, in four ways:

1. **Not still.** From 2 s on the cube moves at 0.14 m/s (median over 64 tries; under 0.1 m/s on 22% of steps) while
   the body moves at 0.04 m/s: it shakes. That alone fails the pass line.
2. **The squeeze is 0.79 N m**, 2.2 times the servo's rated 0.36. Nothing in the reward prices it.
3. **It drops and picks up again.** In 42 of 64 tries the cube is on the floor again at some time after 2 s (2.4% of
   steps). The claw opens to 0.22 rad at times, and in the first try the cube creeps 8 to 14 mm toward the fingertips.
4. **It strikes the floor.** At 0.16 s the point between the fingers is 8 mm over the floor with the forearm 81
   degrees down; the fingertips reach 11 mm past that point, so they are at the floor or a little under it, after
   an arm swing of 8 rad/s. A real claw would hit the floor at about 1 m/s. Not measured further.

| Prediction (0047) | How sure | Result |
|---|---|---|
| From the claw, 3,000 updates: held still for 2 s in half the tries or more. | 60% | Not held: 0. In the claw for 2 s in 99.9%, and never still. |
| From the floor, 3,000: picked up in 10% of tries or more. | 30% | Held: every try. |
| From the floor, 3,000: held still for 2 s in 20% of tries or more. | 20% | Not held: 0. |
| From the floor, 3,000: the claw is no longer at its open limit late in most recorded tries. | 60% | Held: from 2 s on its median is 0.00 rad (5th to 95th percentile -0.08 to 0.22). |
| It learns to hold from the claw and nothing from the floor. | 40% | Did not happen: the floor came with it, by 1,500 updates. |

I gave the pick-up from the floor 30%. Six runs without the in-hand start never closed the claw once; with it, the
pick-up from the floor is there at the first test. What the earlier runs lacked was ever having felt a held cube.

## `rough_keep_under1_a2`: 3,000 more updates of the foot-cost walk

From `rough_keep_under1_a` at 6,000. EXIT 0, tests exit 0. It ran beside two grab runs (0047), so its time says nothing.

| Updates more | Share, all tiles | Ridges | Steps up | Falls per robot-minute | Flat commands lost, Flat-Remote's contacts | With Newton's contacts |
|---|---|---|---|---|---|---|
| 0 (`rough_keep_under1_a` 6,000) | 0.89 | 0.82 | 0.50 | 0.98 | standing, slow forward | none |
| 1,000 | 0.91 | 0.88 | 0.55 | 1.05 | standing, slow forward, backward 0.7 mph (off course); forward 0.8 mph parked in 7 of 32 | forward 0.8 mph (4 and 7 of 32) |
| 2,000 | 0.91 | 0.83 | 0.58 | 1.23 | standing | standing |
| 3,000 | 0.91 | 0.87 | 0.65 | 1.14 | standing, forward 0.8 mph (off course in 32 of 32), backward (parked in 11) | standing, backward (8) |

Sha256 starts: 2,000 `9c2e01cfb1d3ce24`, 3,000 `8e5bf0c302673f01`.

- **It keeps gaining on steps up**: 0.50 to 0.65 of flat speed. At 3,000 it crosses the 6th level of steps up at
  0.122 m/s (0.052 at the start) and slows to 0.03 at the 8th.
- **It falls more**: 1.1 to 1.2 a robot-minute, mostly on steps down (6 to 7) and clutter (4).
- **It does not settle on the flat floor.** Each checkpoint loses a different command; only 2,000 loses nothing but standing.

| Prediction (0046) | How sure | Result |
|---|---|---|
| Share over all tiles 0.89 or more at 3,000. | 55% | Held: 0.91. |
| Ridges share 0.85 or more at 3,000. | 40% | Held: 0.87. |
| Steps up share 0.55 or more at 3,000. | 30% | Held: 0.65. |
| More than 0.98 falls a robot-minute at 3,000. | 60% | Held: 1.14. |
| It parks a command at one of the three checkpoints. | 50% | Held: forward 0.8 mph at 1,000, backward at 3,000. |
| At 3,000 it loses no flat command but standing under Flat-Remote's contacts. | 35% | Not held: forward 0.8 mph goes off course, backward parks. |

**Two walks to choose between; the kept one does not change** (my choice, the owner may reverse it):

| | Kept: `rough_keep_plain_a` 4,000 | The climber: `rough_keep_under1_a2` 2,000 |
|---|---|---|
| Speed over all house tiles | 0.161 m/s | 0.161 m/s |
| On ridges / on steps up | 0.136 / 0.081 m/s | 0.147 / 0.103 m/s |
| Falls per robot-minute | 0.62 | 1.23 |
| Flat commands lost | none | standing |

No more walk runs until the grab has a production run: the walk has had about 17 of the 25.4 hours.

## Next: three grab runs, written before any starts

Code commit `45e8f09`. Queue `q_grab6.sh`, behind `grab_hold2_a` (about 11:36 UTC).

**`Scorbi-Grab-Still`**: `Scorbi-Grab-Hand` with one change. The hold term pays only while the cube is within 20 mm
of the point between the fingers, and less the faster the cube moves: all of it at rest, half at 0.1 m/s, a third at
0.14 (`held_still`). All or nothing at 0.1 m/s, as `Scorbi-Grab-Strict` had it, would pay nearly nothing under the
noise a policy explores with and so would not say which way is stiller.

**`Scorbi-Grab-Gentle`**: `Scorbi-Grab-Still` with one change. `claw_over`: the claw's torque over the rated 0.36 N m,
squared, at -10. The 0.79 N m of `grab_hand_a` costs 1.9 a second, the motor's limit 6.7; the hold pays 4. In the hand
test (0046) every squeeze from 0.02 to 0.70 N m kept the cube at this friction, so a gentler one loses nothing.

- **`grab_still_a`**: `Scorbi-Grab-Still`, from `grab_hand_a` at 3,000, 1,500 updates.
- **`grab_gentle_a`**: `Scorbi-Grab-Gentle`, from `grab_hand_a` at 3,000, 1,500 updates. The control of the torque cost is `grab_still_a`.
- **`grab_gentle_scratch_a`**: `Scorbi-Grab-Gentle` from nothing, 3,000 updates: does the whole recipe train in one run,
  as a production run would?

Both runs that start from `grab_hand_a` start with action noise 0.3, not its own 1.02 (a second difference from
`grab_hand_a`, the same in both). Every run is tested from the floor, and again with the cube's friction at 0.8 (bare
PETG; training is at 1.5). `grab_hand_a` at 3,000 gets the friction 0.8 test too.

| Prediction, from `check_grab.py`, tries from the floor | How sure |
|---|---|
| `grab_hand_a` with friction 0.8: in the claw for 2 s in half the tries or more. It squeezes at 0.79 N m, and the hand test lost the cube above 0.3 at that friction. | 30% |
| `grab_still_a`: still picked up in 90% of tries or more. | 75% |
| `grab_still_a`: held still for 2 s in 20% of tries or more. | 45% |
| `grab_still_a`: held still for 2 s in half the tries or more. | 25% |
| `grab_still_a`: the claw's torque while held is still over 0.6 N m. | 75% |
| `grab_gentle_a`: the claw's torque while held is 0.40 N m or less. | 65% |
| `grab_gentle_a`: picked up in 90% of tries or more. | 65% |
| `grab_gentle_a`: held still for 2 s in 20% of tries or more. | 40% |
| Either run loses the pick-up (under half the tries). | 20% |
| `grab_gentle_scratch_a`: picked up in half the tries or more at 3,000 updates. | 55% |
| `grab_gentle_scratch_a`: held still for 2 s in 20% of tries or more. | 30% |

What each result leads to:

- A still hold under the rated torque: the production task is that one, with the cube's friction drawn from 0.8 to
  1.5, noise on where the cube is seen, and more items.
- A gentle hold that is not still: find which joints move the cube (legs or arm) in a recorded try, and price that.
- The pick-up lost: the stillness or the torque price is too dear against the lift; halve it.

Not in these runs and still owed: the strike on the floor, the drops, the falls (3%).

## `render.py`: the `claw` camera looked at the robot's back

Its azimuth was 30 degrees; a clip of `grab_hand_a` showed the back of the body and no claw. It is 150 now, in front
and a little to the side, as its comment said.

## Hours

25.4 of 42 used: about 17 on the walk, 5.5 on the grab. This queue ends at about 14:20 UTC, with 13.7 left.
