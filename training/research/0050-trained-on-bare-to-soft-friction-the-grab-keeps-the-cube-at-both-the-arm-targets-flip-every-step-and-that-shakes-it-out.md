# 0050 · Trained on bare-to-soft friction the grab keeps the cube at both; the arm's targets flip on every control step, and that is what shakes the cube and drops it

7 December 2026, 15:25 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 29.4. Results of `grab_calm_a`
and `grab_mixed_a` (0049); `grab_quiet_a` is at update 1,000 of 1,500 and is the next note's. Two probes follow.

## Results, tries from the floor, `check_grab.py`, 1,024 robots, 10 s

| | `grab_gentle_a` (0049) | `grab_calm_a` | `grab_mixed_a` |
|---|---|---|---|
| Picked up | every try | every try | every try |
| In the claw 30 mm up for 2 s, the task's own friction | 99.3% | 99.4% | 98.6% (drawn 0.8 to 1.5) |
| **In the claw for 2 s, every cube at friction 0.8** | 14% | 15% | **95%** |
| In the claw for 2 s, every cube at friction 1.5 | 99.3% | 99.4% | 99.7% |
| **Held still for 2 s (the pass line)** | 0 | 0 | 0, at every friction |
| Share of the 10 s in the claw | 92% | 90% | 91% (86% at 0.8, 93% at 1.5) |
| Claw's torque while held (rated 0.36) | 0.17 N m | 0.12 N m | 0.12 N m (0.09 at 0.8, 0.14 at 1.5) |
| Dropped to the floor after a hold, at least once | 89% | 90% | 98% |
| Fell | 1.0% | 1.7% | 0.3% |
| Body's path in 10 s | 0.44 m | 0.26 m | 0.45 m |
| Leg joints' action noise at the end, mean of 12 | 0.80 | 0.47 | 0.58 |
| Checkpoint 1,500, sha256 starts | `c4d96e51a9a2a1dc` | `986a2babb6c5c1d5` | `3c9e488b1f864ce9` |

Both EXIT 0, 1.6 to 1.7 s an update, no reward that was not a number.

- **Friction is answered.** Trained with each cube's friction drawn from 0.8 to 1.5, the grab keeps a bare-finger cube
  for 2 s in 95% of tries (14% before), with a squeeze of 0.09 N m, a quarter of the rated torque. 0049 asked whether
  the bare finger was the simulator's limit. It is not.
- **The cost on the body's motion did not make the hold still.** The legs' noise fell (0.80 to 0.47) and the body
  wanders less (0.26 m), and the held cube is no slower: 0.116 m/s in the recorded tries (0.100 in `grab_gentle_a`).

| Prediction (0049), tries from the floor | How sure | Result |
|---|---|---|
| `grab_calm_a`: the leg joints' noise at the end is under 0.5 on average. | 55% | Held: 0.47. |
| `grab_calm_a`: held still for 2 s in 20% of tries or more. | 35% | Not held: 0. |
| `grab_calm_a`: picked up in 90% of tries or more. | 80% | Held: every try. |
| `grab_mixed_a`, every cube at friction 0.8: in the claw for 2 s in half the tries or more. | 45% | Held: 95%. |
| `grab_mixed_a`, every cube at 1.5: in the claw for 2 s in 90% of tries or more. | 80% | Held: 99.7%. |
| `grab_mixed_a`: the claw's torque while held stays 0.36 N m or less. | 70% | Held: 0.09 to 0.14. |
| `grab_quiet_a` rows, and "one of the two holds still in half the tries". | | Open: `grab_quiet_a` is running. Not `grab_calm_a`. |

## What shakes the cube: the arm's targets flip on every control step

0049 blamed the legs' noise in training. That was half of it. The 64 recorded tries (no noise) of each run, while the
cube is held, from `poses.npz` (a scratch script, `grab_look5.py`, not in the repository; a reversal is a joint whose
motion changes sign from one control step to the next, over 0.1 rad/s):

| | `grab_gentle_a` | `grab_calm_a` | `grab_mixed_a` |
|---|---|---|---|
| Shoulder and elbow: share of held steps on which each reverses | 95% | 98% | 96% |
| Shoulder and elbow: speed, median | 1.0 rad/s | 0.94 and 0.99 | 1.04 and 1.0 |
| Leg joints that reverse on over half the held steps | 3 of 12 | 1 | 7 |
| The cube's speed, median | 0.100 m/s | 0.116 | 0.095 |
| Longest time under 0.1 m/s, median over the 64 tries | 0.22 s | 0.04 s | 0.70 s |
| Drops to the floor in 10 s, a robot | 1.8 | 1.9 | 3.0 |
| A hold lasts, median | 3.2 s | 2.2 s | 1.5 s |

The shoulder goes 0.01, 0.03, 0.01, 0.03 rad, step after step: the policy's arm targets flip at 25 Hz, half the
control rate, the fastest a 50 Hz loop can tremble. An arm 0.1 m long turning at 1 rad/s moves its tip at 0.1 m/s,
which is the cube's speed and my line for "still".

**And it is what drops the cube.** Before each drop looked at (three in each run) the cube sinks in the claw over
half a second (58 to 49 mm over the floor, 52 to 43), the claw's angle does not change, then the claw opens and the
cube is on the floor; it is picked up again in a quarter of a second. The cube is shaken down the wedge of the
fingers (0046) until the policy lets go and takes it again.

Nothing prices this. The cost on the change of action is -0.01 on action units; a flip of 0.05 on two arm joints
costs 0.0001 a second. The stillness reward should, and cannot in training: with action noise of 0.1 to 0.2 on the
arm (0.1 to 0.2 rad of target, new on every step) the cube moves at about 0.2 m/s whatever the policy means, so the
flip underneath changes nothing that is paid.

## Two probes, each from `grab_mixed_a` at 1,500 updates

Code commit `bf71cfb`. Queue `q_grab8.sh`, behind `grab_quiet_a` (about 15:45 UTC). Each 1,500 updates, seed 1, action
noise starting at 0.2. A new action term, `SteadyJointPositionAction`: targets in range as before, and it keeps how
far each target moved since the last control step (zero on a try's first step).

- **`grab_smooth_a`** (`Scorbi-Grab-Smooth`): `Scorbi-Grab-Mixed` with a cost on that movement: the 15 targets' change
  in radians, squared and summed, at -30. Two arm targets flipping 0.1 rad cost 0.6 a second; the whole pick-up about
  0.3, once. It also prices the noise itself: 0.2 on the arm's two joints costs 4.8 a second, so the noise should
  fall, and with it what hides the cube's speed from the stillness reward.
- **`grab_filter_a`** (`Scorbi-Grab-Filter`): `Scorbi-Grab-Mixed` with every target low-passed between the policy and
  the servos: sent = last sent + 0.3 x (asked - last sent). A flip on every step gets through at 18%, white noise at
  42%. A real control loop can do the same in one line, so this is a change to the robot, not only to training. The
  policy was trained without it and must adapt. Checked with the hand test in this task (every cube at friction 1.5):
  256 of 256 held still for 2 s.

Each is tested from the floor with its own drawn friction, and with every cube at 0.8 and at 1.5.

| Prediction, from the test with drawn friction and its 64 recorded tries | How sure |
|---|---|
| `grab_smooth_a`: the shoulder reverses on under half the held steps (96% now). | 60% |
| `grab_smooth_a`: picked up in 90% of tries or more. | 70% |
| `grab_smooth_a`: held still for 2 s in 20% of tries or more. | 40% |
| `grab_smooth_a`: held still for 2 s in half the tries or more. | 20% |
| `grab_smooth_a`: under 1.5 drops to the floor a robot in 10 s (3.0 now). | 50% |
| `grab_filter_a`: picked up in 90% of tries or more. | 65% |
| `grab_filter_a`: the shoulder reverses on under half the held steps. | 45% |
| `grab_filter_a`: held still for 2 s in 20% of tries or more. | 30% |
| `grab_filter_a`: the first hold comes later than 0.4 s (0.25 now). | 70% |
| Either loses the hold at friction 0.8 (in the claw for 2 s in under half the tries). | 25% |

What each result leads to:

- One of them holds still: the grab's production run is `Scorbi-Grab-Mixed` with that change, 3,000 updates or more
  from the best checkpoint, then noise on where the cube is seen.
- Both stop the flipping and neither is still: what moves the cube then is in the recorded tries; look before pricing.
- Neither stops the flipping: the policy reacts to its own joint-speed readings one step late. Then a second reading
  of the joints for the policy, or the low-pass at 0.15.

## Hours

29.4 of 42 used: about 17 on the walk, 9.4 on the grab. These two end at about 17:15 UTC with 10.7 left: the grab's
production run, then get-up. Jump will not be reached.
