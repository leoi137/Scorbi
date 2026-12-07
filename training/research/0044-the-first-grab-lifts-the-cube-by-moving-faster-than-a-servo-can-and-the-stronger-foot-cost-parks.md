# 0044 · The first grab lifts the cube by moving faster than a servo can; the stronger foot cost parks the fast commands

7 December 2026, 01:30 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 15.5. Results of `grab_sight_a`
(0043) and `rough_under2_a` (0041). `rough_keep_under1_a` (0042) is at update 3,700 of 6,000.

## `grab_sight_a`: 1,500 updates, 20 minutes

EXIT 0, no reward that was not a number, no overflow line. 0.81 s an update.

Its own reward, last 100 updates: reach 0.62 a second, lifted 4.89 (of 6), held 2.97 (of 4): by the task's measure the
cube is held 74% of the time. 3.8% of training episodes ended in a fall.

`training/tools/check_grab.py` is the grab's test, written after the run: 1,024 robots, one try of 10 s each, no
noise. With zero actions (256 robots) no cube leaves the floor and no robot falls.

| | `grab_sight_a` at 1,500 updates |
|---|---|
| Cube 30 mm off the floor within 40 mm of the point between the fingers, at some moment | 100% of tries |
| The same for 2 s unbroken (the task's own measure of a hold) | 82% |
| Time from the start to the first such moment | 0.24 s |
| Cube back on the floor after a hold of 0.5 s or more | 84% |
| Fell | 0.3% |
| **Held still for 2 s** (within 20 mm, cube slower than 0.1 m/s) | **0%**; longest still hold, mean 0.01 s |
| Share of control steps a joint turned faster than the servo's 9.6 rad/s: legs, arm, claw | 13%, 0.6%, 43% |
| Fastest joint, mean over robots: legs, arm, claw | 33.5, 21.6, 31.7 rad/s |
| Share of control steps with a joint more than 0.02 rad past its range; furthest | 84%; 0.35 rad |
| Distance the body travelled in the 10 s | 2.0 m |
| Claw torque while "held" | 0.83 N·m, 2.3 times the servo's rated 0.36 |
| Robots with a leg, and with the arm, at the torque limit at some moment | 100%, 100% |

**It is not a grab a robot could make.** It throws its arm down and its body at the cube and has the cube 30 mm up
after 0.24 s, with the claw snapping at up to 30 rad/s, three times the servo's speed. Then it staggers 2 m with the
cube in or near the claw, loses it and takes it again. The cube is never still in the claw for longer than a control step.

What it does show: the arm reaches a cube 0.11 to 0.18 m ahead from every place I put it (82 to 85% in every third of
the range), the claw can take a 25 mm cube off the floor, and the simulator carries a held item without an overflow.

**Three things in my task let it do this**, and the walk had already taught me the first two:

1. The simulator does not hold a joint to the servo's speed (research 0024). The walk has a price on it; the grab had none.
2. The simulator's joint limits give way under the motor's full torque: the shoulder went 0.2 rad past its range and
   the claw 0.3. The walk's action term holds targets inside the ranges; the grab's did not.
3. My measure of a hold was a place and a height. It did not ask the cube to be still.

| Prediction (0043) | How sure | Result |
|---|---|---|
| Under 1.0 s an update. | 65% | Held: 0.81 s. |
| Reach reward 0.5 a second or more. | 65% | Held: 0.62. |
| Lifted reward 0.3 a second or more. | 45% | Held: 4.89. |
| Held reward 1.0 a second or more. | 25% | Held by the letter: 2.97. By a hold that is still: nothing. I predicted a number my own measure could not be trusted on. |
| Under 5% of episodes end in a fall. | 60% | Held: 3.8% in training, 0.3% in the test. |
| No reward that is not a number, no overflow line. | 85% | Held. |

## `rough_under2_a`: the per-time foot cost at -0.2

House ground at 1,500 updates: 0.145 m/s, share 0.80, ridges 0.65, steps up 0.40, 0.50 falls per robot-minute. That is
where the plain task is at 4,000 to 5,000 updates. **But it stands still when told 0.7 or 0.8 mph forward or the fast
left curve** (`statue`, 32 of 32, with both contacts): 536 and 537 of 736. The cost is counted per time, and a faster
walk still has its feet in the air for more of the time, so it still costs more at speed. -0.2 is out. -0.1 parked
nothing at 1,500 updates; `rough_keep_under1_a` is tested on every command at every 1,000 updates to see whether it
does over 6,000.

| Prediction (0041) | How sure | Result |
|---|---|---|
| 99th percentile of foot height on flat tiles 25 mm or more. | 50% | Not reached: 19.5 mm (22.9 on ridges of levels 4 to 6). |
| Parks at least one flat-floor command. | 50% | Held: three, and 8 of 32 tries of a fourth. |
| Share on steps up 0.45 or more. | 30% | Not reached: 0.40. |

In Drive: `rough_under2_a` (`runs/walk/`, 91 files) and `grab_sight_a` (`runs/grab/`, 72 files), 0 mismatched.

## Next: two grab runs, written before either starts

Both 1,500 updates, 4,096 robots, seed 1, from nothing, tested with `check_grab.py` in their own task.

- **`grab_servo_a`** (`Scorbi-Grab-Servo`): `Scorbi-Grab` with what a servo can do. Targets are held inside the
  joints' ranges, and every joint pays for turning faster than 90% of the servo's speed (the walk's term on all 15
  joints, weight -0.1: 12 rad/s costs 1.1 a second, what reaching pays; 25 rad/s costs 27). With random actions at the
  start it costs 1.2 a second (6 updates, 512 robots), ten times each other cost. Two changes, one reason; I do not
  separate them.
- **`grab_strict_a`** (`Scorbi-Grab-Strict`): `grab_servo_a` with one change: the hold pays only while the cube is
  within 20 mm of the point between the fingers and slower than 0.1 m/s.

The pass line from here on is **held still for 2 s**.

| Prediction, from `check_grab.py` at 1,500 updates | How sure |
|---|---|
| `grab_servo_a`: the claw is over the servo's speed in under 5% of control steps (43% now). | 70% |
| `grab_servo_a`: the cube is off the floor in the claw for 2 s (the loose measure) in half the tries or more. | 50% |
| `grab_servo_a`: held still for 2 s in 20% of tries or more, though nothing pays for stillness. | 20% |
| `grab_strict_a`: held still for 2 s in 5% of tries or more. | 55% |
| `grab_strict_a`: held still for 2 s in half the tries or more. | 30% |
| `grab_strict_a`: the body travels under 0.3 m in the 10 s (2.0 m now). | 50% |
| Either run does not learn to reach at all (reach reward under 0.3 a second at the end): the speed price quiets it before it finds the cube. | 20% |

The motor whose torque falls with speed (the plan's probe, not written) is the true form of the first change: a cost
asks the policy to stay inside the servo's speed, a motor model would make it. If `grab_servo_a` still shows joints
over the servo's speed, that motor is the next thing I write, before any production run of the grab.
