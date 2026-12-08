# 0049 · The squeeze is under the rated torque now; the hold is still not still (the legs shake it), and with bare-finger friction the cube is dropped

7 December 2026, 13:28 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 27.5. Results of `grab_hold2_a`
(0047), `grab_still_a`, `grab_gentle_a` and the friction 0.8 tests (0048); `grab_gentle_scratch_a` stopped; three probes.

## Results, tries from the floor, `check_grab.py`, 1,024 robots, 10 s

| | `grab_hand_a` 3,000 (0048) | `grab_still_a` | `grab_gentle_a` | `grab_hold2_a` |
|---|---|---|---|---|
| Picked up | every try | every try | every try | 0 |
| In the claw 30 mm up for 2 s | 99.2% | 99.4% | 99.3% | 0 |
| **Held still for 2 s (the pass line)** | 0 | 0 | 0 | 0 |
| Share of the 10 s in the claw | 93% | 95% | 92% | 0 |
| Share of the 10 s in the claw and still | 0.1% | 0.5% | 0.6% | 0 |
| Claw's torque while held (rated 0.36) | 0.79 N m | 0.26 N m | 0.17 N m | |
| Dropped to the floor after a hold, at least once | 68% | 63% | 89% | |
| Fell | 3.0% | 0.8% | 1.0% | 0.1% |
| Body's path in 10 s | 0.52 m | 0.34 m | 0.44 m | 0.18 m |
| **With the cube's friction at 0.8: in the claw for 2 s** | 18% | 18% | 14% | |
| With friction 0.8: picked up / fell | 99.8% / 21% | 99.9% / 7% | every try / 4% | |
| Checkpoint, sha256 starts | `eefd39c4862c322f` | `cc3cc4a4a92038f8` | `c4d96e51a9a2a1dc` | `d10ce8e825d19cc6` |

All EXIT 0, 1,500 updates, 1.6 s an update (`grab_hold2_a` 2.1), no reward that was not a number.

- **The squeeze came down**, to 0.26 N m with the stillness reward alone and 0.17 with the torque cost: 47% of the
  rated torque. The pick-up is kept. Why stillness alone took it from 0.79 to 0.26 I do not know.
- **The hold is not still.** In the 64 recorded tries the held cube moves at 0.098 m/s (median; `grab_hand_a` 0.134)
  and is under 0.1 m/s on 54% of held steps (22%), never for 2 s on end.
- **With bare-finger friction the cube is picked up and not kept**: in the claw for 2 s in 14 to 18% of tries, in all three.
- **`grab_hold2_a`, without the in-hand start, never closes.** It brings the open claw (0.69 to 0.82 rad) down around
  the cube, 0 to 4 mm from the point between the fingers, and stays there. Its squeeze reward of 0.32 a second is a
  claw trembling at 1.1 rad/s just inside the band I excluded (within 0.1 rad of the open limit), not a pinch: the
  second time this term has been earned without one. It does no harm where the cube is held (0.5 to 0.7 there).

| Prediction (0047) | How sure | Result |
|---|---|---|
| `grab_hold2_a`: the claw is no longer at its open limit late in most recorded tries. | 55% | Held by the letter: it is 0.1 to 0.2 rad under the limit, open around the cube. |
| `grab_hold2_a`: picked up in half the tries or more. | 15% | Did not happen: 0. |
| `grab_hold2_a`: squeeze reward 0.3 a second or more. | 25% | Held by the number (0.32), and it is not a pinch. |

| Prediction (0048), tries from the floor | How sure | Result |
|---|---|---|
| `grab_hand_a` with friction 0.8: in the claw for 2 s in half the tries or more. | 30% | Not held: 18%. |
| `grab_still_a`: still picked up in 90% of tries or more. | 75% | Held: every try. |
| `grab_still_a`: held still for 2 s in 20% of tries or more. | 45% | Not held: 0. |
| `grab_still_a`: held still for 2 s in half the tries or more. | 25% | Not held: 0. |
| `grab_still_a`: the claw's torque while held is still over 0.6 N m. | 75% | Not held: 0.26. |
| `grab_gentle_a`: the claw's torque while held is 0.40 N m or less. | 65% | Held: 0.17. |
| `grab_gentle_a`: picked up in 90% of tries or more. | 65% | Held: every try. |
| `grab_gentle_a`: held still for 2 s in 20% of tries or more. | 40% | Not held: 0. |
| Either run loses the pick-up. | 20% | Did not happen. |
| `grab_gentle_scratch_a`: picked up in half the tries or more at 3,000 updates. | 55% | Not tested: stopped at update 988 (below). |
| `grab_gentle_scratch_a`: held still for 2 s in 20% of tries or more. | 30% | Not tested. |

Four times now I have predicted a still hold at 20 to 60% and got none. The stillness reward did what a reward can do
with the test's policy (the cube is slower); it could not do it in training, for the reason below.

## Why it is not still: the legs explore at full noise, and nothing prices it

The action noise of each joint, from the saved checkpoints (the mean is what the logs print):

| | 12 leg joints | Shoulder | Elbow | Claw |
|---|---|---|---|---|
| `grab_hand_a` 3,000 | 0.57 to 1.49 (ten of them over 1.0) | 0.25 | 0.09 | 0.05 |
| `grab_still_a` 1,500 (started at 0.3) | 0.41 to 1.12 | 0.19 | 0.10 | 0.02 |
| `grab_gentle_a` 1,500 (started at 0.3) | 0.35 to 0.96 | 0.21 | 0.09 | 0.02 |
| The kept walk, for comparison | 0.08 to 0.59 | | | |

The arm and claw learned to be exact. The legs did not: in the grab nothing depends on them once the cube is up, so
the bonus for noise (0.005, the walk's setting) raises theirs, from 0.3 back to about 0.9 in 1,500 updates. A leg
noise of 1.0 is 0.25 rad on every leg target at every step. In training the body shakes the cube whatever the policy
means to do: the stillness term paid 0.5 a second of 4. So training never sees a still cube and cannot learn to keep one.

In the test (no noise) what is left: the shoulder and elbow turn at 1.0 rad/s (median over held steps) and one or two
leg joints at 0.7 to 1.1, the body turns at 0.4 rad/s. A point 0.1 m out on an arm turning at 1 rad/s moves at 0.1 m/s.

## `grab_gentle_scratch_a`: stopped at update 988 of 3,000

`Scorbi-Grab-Gentle` from nothing. At update 988 its lifted reward was 0.51 a second and had crept from 0.43 since
update 663; `grab_hand_a` (no stillness, no torque price) was at 4.8 by update 900. The torque cost charges a claw
pressed against anything from the first update (1.4 a second with random actions), before a hold exists to be worth
it. I stopped it at 13:26 for the 50 minutes: the staged way (the in-hand task first, then the prices) works, and
three probes needed the time. The test of its last kept checkpoint (975) at the head of the next queue ran and could
not write its result (the run's `scorbi/grab` folder is made after training, which never ended); it runs again after
the queue. Not copied to Drive unless that test shows a pick-up.

## Three probes, each from `grab_gentle_a` at 1,500 updates

Code commit `885f306`. Queue `q_grab7.sh`, started 13:26 UTC. Each 1,500 updates, seed 1, action noise starting at
0.2 on every joint (`grab_gentle_a` started at 0.3; the same in all three). One change each from `Scorbi-Grab-Gentle`:

- **`grab_calm_a`** (`Scorbi-Grab-Calm`): a cost on the body's motion while the cube is held: its speed squared plus
  its turning as the speed of a point 0.15 m out, at -50. A body at 0.3 m/s costs 4.5 a second, what the hold pays;
  the 0.07 m/s of `grab_gentle_a` in the test costs 0.2. This prices the legs' noise where it does harm.
- **`grab_mixed_a`** (`Scorbi-Grab-Mixed`): each robot's cube has its own friction, drawn once from 0.8 to 1.5.
  Checked with the hand test in this task: every cube at 0.8 gives 56% held still for 2 s (55% in 0046), at 1.5 all,
  drawn 84%: the draw reaches the simulator.
- **`grab_quiet_a`** (`Scorbi-Grab-Gentle`, `SCORBI_ENTROPY=0.0005`): the bonus for noise at a tenth. `train.py`
  takes it from the environment and writes it in the manifest.

There is no fourth run of the unchanged task with noise starting at 0.2. Each run is tested from the floor in its own
task and again with every cube at friction 0.8; `grab_mixed_a` also at 1.5.

| Prediction, from `check_grab.py`, tries from the floor | How sure |
|---|---|
| `grab_calm_a`: the leg joints' noise at the end is under 0.5 on average (0.8 in `grab_gentle_a`). | 55% |
| `grab_calm_a`: held still for 2 s in 20% of tries or more. | 35% |
| `grab_calm_a`: picked up in 90% of tries or more. | 80% |
| `grab_quiet_a`: the leg joints' noise at the end is under 0.3 on average. | 65% |
| `grab_quiet_a`: held still for 2 s in 20% of tries or more. | 30% |
| One of these two holds still for 2 s in half the tries or more. | 20% |
| `grab_mixed_a`, every cube at friction 0.8: in the claw for 2 s in half the tries or more (14% now). | 45% |
| `grab_mixed_a`, every cube at 1.5: in the claw for 2 s in 90% of tries or more. | 80% |
| `grab_mixed_a`: the claw's torque while held stays 0.36 N m or less. | 70% |

What each result leads to:

- Calm or quiet holds still: the production task is Gentle with that change and the drawn friction, then noise on
  where the cube is seen, then more items.
- Neither holds still though the legs' noise is down: what is left is the arm's 1 rad/s in the test. Then a price on
  joint speed while the cube is held, or a larger cost on the change of action (-0.01 now).
- Friction 0.8 still drops the cube after training on it: the bare finger is the limit in this simulator (the hand
  test loses the cube above 0.3 N m at 0.8), and I say so to the owner in those words. The soft tip is the plan anyway.

## Hours

27.5 of 42 used: about 17 on the walk, 7.5 on the grab. This queue ends at about 15:35 UTC, with 12.4 left. Then the
grab's production run and get-up. Jump is the first to go, and I do not expect to reach it.
