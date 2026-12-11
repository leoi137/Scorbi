# 0088 · What a turn does that walking does not, read from the recordings; and where the carry stands

11 December 2026, 03:50 UTC. Instance 64350780. GPU hours of session 2026-12-b: 17.7 of 42. No run; readings of
recordings already made (`carry_firm_fine_site_a`, `test_last` and `test_turn05`, 64 tries each, 50 Hz).

## The question

The carry keeps 90 to 98% walking and 51 to 73% turning in place at 1 rad/s (0083). If a turn shook the claw more
than walking does, a walk taught to turn more smoothly would be the next run.

## What the recordings say (root pose only; means over the tries of a command)

| Command | Roll and pitch rate, rms | Vertical acceleration, rms | Yaw acceleration, rms | Kept |
|---|---|---|---|---|
| Forward 0.16 m/s | 1.05 rad/s | 2.9 m/s2 | 6.0 rad/s2 | all |
| Forward 0.31 m/s | 1.17 | 5.8 | 8.7 | all |
| Sideways 0.15 m/s | 0.97 | 2.7 | 7.7 | all |
| Turn left 1 rad/s | 0.58 | 2.0 | 8.4 | 4 of 7 |
| Turn right 1 rad/s | 0.75 | 2.2 | 6.0 | 6 of 8 |
| Forward and turn 0.8 rad/s | 0.90 | 3.4 | 13.3 | 4 of 8 |
| Turn left / right at 0.5 rad/s | 0.55 / 0.56 | 1.6 / 1.7 | 5.2 / 4.6 | all |

- **A turn in place shakes the body less than walking does**, in roll, pitch and height, and no more in yaw than a
  fast walk that keeps its item. The left turn has more yaw shake than the right (8.4 against 6.0 rad/s2; its yaw
  rate wanders 0.16 rad/s against 0.09), which goes with the left turn losing more.
- The body's tilt and height are the same in a turn as walking (59 to 64 mm, nose 2 to 6 degrees down), and the
  item's lowest point stays 47 mm or more over the floor: nothing drags.
- The turn itself asks little of the hold: at 1.14 rad/s the claw, 0.15 m ahead, is pulled sideways by 0.2 m/s2.

**So the guess is wrong: a turn does not lose the item by shaking it harder.** What it does that walking does not is
not in the root's pose. Not looked at here: what the front legs do next to the claw in a turning gait, and the
contact forces on the fingers. A walk retrained to turn smoothly is not started; nothing here says it would help.

## Where the carry stands

- On the website, five carries of four recipes keep 161 to 167 of 191 with `grab_site_b`, the script 161. The step,
  the squeeze, the lift, the item contacts and the seed do not move it.
- Turning at half the rate does: 167 of the 178 in the claw at the key on A and D, against 134. A setting of the
  website, put to the owner (0085).
- The pencil and the pen are held by a fixed jaw and one finger, lightly (0.05 to 0.1 N m of 1.18); squeezed hard
  they are pushed out. A stick is held by the claw's shape, not by its force. The built robot's claw is to get soft
  fingers; what a stick needs of them is a face that stays flat on it.
- The kept pair for the website: `grab_site_b` at 1,500 with `carry_arm_site_b` at 1,500.

## Next on the GPU

`sit_b`: 0076's `Scorbi-Sit` with seed 2 (cancelled in 0078 for a reason that turned out to be the website's floor).
`sit_a` is on its way to the website as one seed. 1,500 updates from `getup_self_a`; tested on both cones with the
hand-over reading of 0080.

| Prediction | How sure |
|---|---|
| `sit_b`: every sit and stand at 95% or more on both cones, and 95% or more of stand-ups within 0.1 rad of the walk's stance once stood 0.3 s. | 70% |
| `sit_b` sits in a different pose from `sit_a` (some leg joint 0.3 rad or more apart). | 60% |

## Added 11 December, 05:45 UTC: `sit_b`, and `sit_a` through the same test

`2026-12-11_03-39-28_sit_b`, 1,500 updates, 1,024 robots a test. `sit_a` again with the test that reads the fastest joint
of each phase (`sit/test_as_sit_b.json`), since its own test files were older.

| | `sit_a` | `sit_b` | `sit_b`, elliptic cone |
|---|---|---|---|
| Each sit and stand held at 2 s | 99.9 to 100% | 99.6 to 99.9% | 99.5 to 99.9% |
| First stand within 0.1 rad of the walk's stance once stood 0.3 s | 99.6% | 97.8% | 92.5% |
| Later stand-ups within 0.1 rad | 100% | 100% | 100% |
| Stand-up: fastest joint, mean over robots | 9.4 rad/s | 7.7 rad/s | 8.3 rad/s |
| Sit-down: fastest joint | 8.4 rad/s | 7.1 rad/s | 7.1 rad/s |
| Body height sat | 38.9 mm | 30.7 mm | 31.0 mm |
| Stood from its back or side at 2 s | 99.6% | 98.5% | 98.2% |

| Prediction | How sure | Result |
|---|---|---|
| Every sit and stand 95% or more on both cones, and 95% or more of stand-ups within 0.1 rad at 0.3 s. | 70% | **Half.** Held: yes. Stand-ups from a sit: 100%. The first stand, from where a robot is let go, on the elliptic cone: 92.5%. |
| `sit_b` sits in a different pose from `sit_a`. | 60% | **Right.** Three leg joints differ by 1 rad or more, and it sits 8 mm lower. |

- The recipe of 0076 gives a sit that passes with either seed. `sit_a` stays the website's (live since 05:35 UTC):
  it is the one the website tested 32 of 32, and it is a little better on the first stand.
- `sit_b` stands up and sits down about a fifth slower at its fastest joint. Both are under the servo's 9.6 rad/s as a
  mean over robots; single robots are over it (the website read about 12 rad/s on `sit_a`). The gentler stand-up for
  the built robot stays parked, and `sit_b` is where it would start from.
