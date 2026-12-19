# Training session 2026-12-d: a walk and a grab for a board that reads its servos late

Scorbi v0.8, simulated only. One rented RTX 5060 Ti (vast.ai instance 64350780), Isaac Lab on Newton. The session
began on 18 December 2026 at 10:45 UTC with note 0115: the owner builds the robot (v0.92) from 19 December and asked
that the idle GPU be used for everything that needs nothing from him. This page is the summary; every number in it
comes from a numbered note in [`research/`](research/), which is the record. Notes 0115 to 0136 are this session's.

**State of this page:** written 19 December 2026 at 05:20 UTC. The last wave with training ended at 04:54 UTC and
the last tests at 05:17 UTC. Nothing is queued and the GPU is idle. The instance was on the clock for about 18.6
hours of this session at $0.097 an hour, about $1.80; the account had $7.82 at 05:19 UTC. No more training is planned until the board's time to
read 15 servos is measured: what is left to train depends on that number.

Nothing here is a product claim. The robot has not been built. No servo has been measured, the build has not been
weighed and the board's bus has not been timed: every "off-model robot" is a guess at ranges (they are listed in
[`SESSION-2026-12-c.md`](SESSION-2026-12-c.md)), and "readings late by N steps" means every robot in the test reads
all its joints N control steps (0.02 s each) late.

## The one question the build answers

**How long the board takes to read the positions of all 15 servos.** Session c found that robots whose joint
readings come late drop the item. This session measured how late is too late, and trained a walk and a grab for
each answer. Read the measured time against this table.

| Bus time | Walk | Grab | Picks up / holds, after the walk-up | Why |
|---|---|---|---|---|
| Up to 0.06 s | walk C (the website's) | `grab_site_blind_reach_late_d` | 89 to 92% / 86 to 88% | Named by rule (0136). Walk C still fetches; it can no longer be steered well from 0.04 s (539 of 736 commands; `a2` 677). |
| About 0.1 s | `walk_late_crawl_a2` | `grab_site_blind_reach_late8_d_b` | 93.1% / 89.4% | Named by rule (0136). Walk C reaches the item in 48% of walk-ups here. |
| About 0.15 s | `walk_late_crawl_a2` | `grab_site_blind_reach_late8_d_b` | 87.5% / 82.2% | Named by rule (0136). The kept late grab after the same walk-up: 83.0 / 73.3%. |
| Not known yet | `walk_late_crawl_a2` | either, chosen once the bus is timed | see the table below | My recommendation for the walk, not a rule's (0132): it reaches the item in 94 to 99% of walk-ups at every lateness and can be steered up to 0.1 s. With the kept late grab it is within two points of the best pair up to 0.06 s and 3.8 and 4.5 behind at 0.1 and 0.14 s; with the Late8 grab it is 3.5 behind on time and within two points everywhere else. |

A Late8 grab on a fast bus is a mistake: on time it picks up 2 to 4 points less than the kept late grab (seed 2) or
6 to 16 less (seed 1). The grab is chosen after the bus is measured.

## What is kept

Checkpoints are on the GPU under `/workspace/isaaclab/logs/rsl_rl/scorbi_flat/<run>/scorbi/` and on Drive under
`Autonomous-Robotics/runs/<walk|grab>/<run>/`. Nothing of this session is on the website.

| Skill | Run, checkpoint | Status |
|---|---|---|
| Walk | walk C, unchanged: `2026-12-11_20-30-41_flat_rest2_site_crawl2_calm_exact_b` at 1,000 | The walk. Fetches up to 0.06 s of lateness. |
| Walk, kept beside it | `2026-12-18_17-14-18_walk_late_crawl_b` at 1,000 | The walk that met 0117's rule (0126). |
| Walk, slow bus (the name) | `2026-12-18_22-17-10_walk_late_crawl_f` at 2,000 | The name went to `a2` and from it to `f` by 0127's rule (0128), and `f` kept it once its walk-up was tested (0130). Level with `a2` from 0.1 s; on time 81.5% of walk-ups and 80.8% picked up, ten points behind `a2`. |
| Walk, recommended while the bus time is unknown | `2026-12-18_19-17-38_walk_late_crawl_a2` at its 1,000 (2,000 updates since walk C) | Not named by a rule. Reaches the item in 94 to 99% of walk-ups at every lateness tested. |
| Blind grab | `2026-12-18_10-49-10_grab_site_blind_reach_late_d` at 1,000 | Session c's `reach_real_d` at 1,000, trained 1,000 more with readings 0 to 5 steps late (0118). |
| Blind grab, bus near 0.15 s | `2026-12-19_04-13-33_grab_site_blind_reach_late8_d_b` at 1,000 | Trained with readings 0 to 8 steps late. Two seeds hold 87% of the boxes at seven steps late, where the kept late grab holds 78% (0134). The name is seed 2's by 0133's rule. |
| Sit and stand | session c's, unchanged: `2026-12-17_09-00-05_sit_close_held_a` at 1,000 | Not trained in this session. |

Not kept: one grab for boxes and round items by turns (0123); `walk_late8_crawl_a3` (0134: 70.3% of walk-ups on
time); the two `-Late-Crawl-Still` walks, which crouch (0130).

## The table for the build

1,024 off-model robots walk up to an item by the simulated detector (lens taken as 93.5 mm, pace 1.23), then grab
blind from where each stopped, with the same lateness throughout. "Reaches" is the share of walk-ups that stop with
the item within 50 mm ahead and 25 mm to the side (2 in and 1 in). Then picked up / held to the end / fell, in %,
with the kept late grab and with the named Late8 grab (0136).

| Readings late by | walk C reaches | kept grab | Late8 grab | `a2` reaches | kept grab | Late8 grab | `f` reaches | kept grab | Late8 grab |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 82.8% | 89.2 / 85.9 / 2.9 | 87.1 / 83.8 / 4.6 | 94.0% | 90.9 / 87.3 / 3.1 | 87.4 / 84.2 / 4.7 | 81.5% | 80.8 / 78.3 / 8.3 | 76.6 / 73.8 / 8.6 |
| 0.04 s | 81.3% | 92.0 / 87.3 / 3.5 | 91.8 / 86.9 / 2.1 | 97.8% | 91.7 / 88.2 / 5.4 | 92.8 / 87.7 / 3.7 | 95.1% | 89.8 / 85.8 / 5.6 | 89.8 / 86.0 / 5.8 |
| 0.06 s | 77.5% | 92.0 / 88.0 / 3.0 | 90.9 / 85.4 / 2.3 | 98.5% | 92.2 / 88.3 / 4.2 | 93.0 / 87.5 / 2.7 | 95.5% | 89.8 / 85.5 / 6.8 | 89.8 / 84.0 / 5.9 |
| 0.1 s | 48.4% | 83.8 / 77.9 / 7.1 | 75.3 / 70.3 / 9.3 | 98.9% | 89.3 / 83.4 / 5.6 | 93.1 / 89.4 / 4.2 | 97.7% | 89.5 / 83.2 / 6.6 | 89.5 / 85.0 / 7.3 |
| 0.14 s | 50.7% | 74.9 / 65.8 / 14.4 | 71.4 / 66.3 / 18.6 | 96.2% | 83.0 / 73.3 / 8.6 | 87.5 / 82.2 / 9.0 | 97.8% | 84.1 / 75.5 / 9.7 | 87.0 / 81.5 / 9.9 |

What a remote steers by, the tolerance test (23 commands by 32 off-model robots, of 736; 0132):

| Readings late by | walk C | `a2` | `f` at 2,000 |
|---|---|---|---|
| 0 | 693 | 682 | 656 |
| 0.04 s | 539 | 677 | 660 |
| 0.06 s | 384 | 666 | 656 |
| 0.1 s | 264 | 581 | 613 |
| 0.14 s | 473 | 456 | 451 |

Every robot stops in every walk-up and none falls during one. The falls in the table are during the grab.

## What was learned

1. **Lateness up to 0.06 s costs the kept grab little; at 0.1 s it breaks** (0118). Session c's grab loses two points
   of holding a step up to three (90, 88, 86, 83%) and holds 64% at five. 1,000 updates with readings 0 to 5 steps
   late end that in both seeds (90 and 87% held at five) and cost 3 to 4 points on time.
2. **Walk C does not fall however late it reads; it stops doing what it is told** (0118). No try of 3,680 fell.
   One step of lateness costs it 51 tries, two 154, five 429. On off-model robots its crawl is what goes first (0121).
3. **A walk trained with late readings follows its commands at 0.1 s and gives up a fifth of the crawl** (0121).
   Making half its commands a crawl wins the slow ones back, in one seed of three at 1,000 updates (0124) and in
   three of seven at 2,000 (0128). The rule asked four, so the recipe is not found: a good late walk is a seed that
   was checked, not a method. A third thousand updates costs the good ones (0130).
4. **With readings 0.1 s late walk C leaves the item where the robot believes it in 48% of walk-ups** (83% on
   time); the good late walks reach 94 to 99% and one seed of three reached 44% (0124, 0126, 0128). The grab loses
   less than the walk-up does.
5. **The walk-up needs less of a walk than a remote does** (0132). Walk C fetches as well at 0.04 and 0.06 s as on
   time while passing 539 and 384 of 736 steering commands.
6. **At 0.14 s the walk-up holds and the grab gives way** (0132), and a grab trained to 0.16 s takes the fetch from
   83 to 88% picked up and from 73 to 81 or 82% held (0134, 0136). It repeats on a second seed.
7. **What is trained for a slow bus costs on a fast one**: the late walks on time (`f`: 81.5% of walk-ups), the
   Late8 grab on time, the Late8 walk on time (70.3%). Both wrong predictions of 0133 overrated a slow-bus network
   on a fast bus.
8. **A blind grab that has only met boxes picks up 79% of round items** (batteries, a crayon, balls), and 1,000
   updates on them take it to 86 to 89% picked up and 78 to 80% held, for 6 to 8 points of the boxes (0120). One
   grab for both by turns was not kept (0123).
9. **Taking the pace as 1.0 in place of walk C's 1.23 is worse after every walk** (0126): 4 to 10 points fewer
   picked up. Each walk's own pace and lens height have not been measured.
10. **A cost on creeping makes the walk crouch** (0130). See the correction below.
11. **Two seeds of one recipe differ by more than most changes.** The two Late8 grabs differ by 2 to 12 points on
    time after a walk-up (0136); the seven late-crawl walks split three good and four not (0128). A result of one
    seed is a result of that network.

## Exports

ONNX, each with `policy.json`, `vectors.json` and `source.json`, each checked on the orb against the actions its
network gave (`check_onnx.py`): the walks agree to 7e-6 or better, the two Late8 grabs to 7e-5 and 9e-5 on actions
up to 121 and 168; the rest matched when exported (0132).

| On Drive, under `Autonomous-Robotics/runs/dev/` | Networks |
|---|---|
| `2026-12-18_session_d_d7/export` | `walk_c`, `walk_late_b`, `walk_real_a`, `sit_close_held_a`, `sit_close_held_real_a`, `grab_blind_reach_late_d`, `grab_blind_reach_real_d`, `grab_round_blind_reach_real_d` |
| `2026-12-19_session_d_d10/export` | `walk_late_crawl_a2`, `walk_late_crawl_b`, `walk_late_crawl_f` |
| `2026-12-19_session_d_d12/export` | `grab_blind_reach_late8_d_b` (the named one), `grab_blind_reach_late8_d` |

One thing the robot's code must handle: in `policy.json` the walks give `action_offset` and `action_scale` as one
number, the grabs and sits as a table by joint.

## What the build needs

- **The board's time to read all 15 servos' positions.** It picks the row of the first table. Under 0.06 s nothing
  trained in this session is needed for a fetch.
- **Photos of real floors from the lens's height**, for the detector (0106). Not started without them.
- Still open from session c: the lens's height over the floor while the robot walks and its pace at a crawl, on
  each robot; a servo on a bench; the robot's weight.

## Mistakes I made, and what catches them now

- **I said the late walks creep when told to stand (0128, 0129). They do not** (0130). Their failed stands fail on
  the test's height line (0.85 × 71.7 = 60.9 mm, `evaluate.py`), and the late walks carry the body about a
  millimetre lower. I trained two runs against a fault that was not there, and they crouch. Before saying why a test
  failed, look at which part of its rule failed. `creep_at_rest` and the `-Late-Crawl-Still` task are discarded and
  their docstring says so.
- **I told the owner on 18 December that how late the bus reads decides whether the grab holds or drops.** That was
  `reach_d`'s number, a grab that had never met an off-model robot (0118). For the kept grab it decides only from
  about 0.1 s.
- **The first Late8 name rested on one seed's 0.4 of a point.** 0133's rule moved the name to seed 2 on the held
  count at seven steps alone; the seeds differ there by four robots. What separates them is on time and in the
  tolerance test, which the rule did not ask about (0134, 0136). A rule that moves a name should ask about what the
  name is for.
- **Two streams to Drive timed out** (`walk_late_crawl_still_f3`, `grab_site_blind_reach_late8_d`). `pull_d11.sh`
  now tries each run up to three times and a run counts only when its Drive record has every file on the GPU.
- The GPU sat idle while each wave was read and the next written: 7 minutes after wave d10 and 15 after d11. I did
  not total the earlier gaps.

## Not known

- The board's time to read its servos, and everything else about the real robot, its servos and its camera.
- Why walk C passes more commands at seven steps late than at three or five (473; 384; 264).
- Why the Late8 walk stops 14 mm short on time, and why the named Late8 grab falls in 18.6% of tries after walk C's
  walk-up at 0.14 s.
- Whether a third seed of the Late8 grab would look like seed 2 or seed 1 on time.
- The grab falls more after a late walk-up or a late walk (7 to 11% against 3%; 0124). Not looked into.
- Each late walk's own pace and lens height. Every walk-up took walk C's (1.23 and 93.5 mm).
- The stand test reports pass or fail, not the height and the distance moved apart.
- The detector against anything real. The carry with a late bus.

## Every run of the session

29 runs, 1,000 updates each unless said. All are on the GPU, and each has every one of its files in its Drive
record under `Autonomous-Robotics/runs/<walk|grab>/<run>/`.

| Runs | Predictions, results | What they were |
|---|---|---|
| `grab_site_blind_reach_late_d`, `_late_d_b`, `grab_site_blind_reach_real_d3` | 0115, 0118 | The grab with readings 0 to 5 steps late, two seeds, and the control. `late_d` is kept. |
| `grab_round_blind_reach_real_d`, `_d_b` | 0116, 0120 | Round items, two seeds. |
| `walk_late_a`, `walk_late_b` | 0117, 0121 | The walk with late readings, two seeds. |
| `grab_site_blind_reach_late_d2`, `grab_round_blind_reach_late_d`, `grab_site_blind_reach_late_dr` | 0119, 0123 | One grab by turns: the control, round items with late readings, the turn back to boxes. Not kept. |
| `walk_late_crawl_a`, `_b`, `_c`; `grab_site_blind_reach_late_d3` | 0122, 0124 | The late walk with half its commands a crawl, three seeds; the trained-on grab again. |
| `walk_late_crawl_a2`, `_b2`, `_c2`; `walk_late_b2` | 0125, 0126 | The three to 2,000, and the control. `a2` is the recommended walk. |
| `walk_late_crawl_d`, `_e`, `_f`, `_g` | 0127, 0128 | Four more seeds to 2,000. `f` carries the slow-bus name. |
| `walk_late_crawl_still_a3`, `_still_f3`, `walk_late_crawl_a3`, `_f3` | 0129, 0130 | A cost on creeping, and the controls. Discarded: they crouch. |
| `grab_site_blind_reach_late8_d`, `walk_late8_crawl_a3` | 0131, 0132 | A grab and a walk with readings 0 to 8 steps late. |
| `grab_site_blind_reach_late8_d_b` | 0133, 0134 | The Late8 grab's second seed. Named. |
| (tests only) | 0135, 0136 | The named Late8 grab after every walk-up; both seeds exported. |

Test output of each wave is on Drive under `runs/dev/`, in folders named `<date>_session_d_dN` (d1, d2 and d4 to
d12).

## How to pick this up

Branch `session-2026-12-d` of leoi137/Scorbi. Tasks: the `-Late`, `-Late-Crawl` and `-Late8-Crawl` walks and
`Scorbi-Grab-Site-Blind-Reach-Late`, `-Late8` and `Scorbi-Grab-Round-Blind-Reach-Real`. Tests: `evaluate.py
--as_trained` (one checkpoint a call), `check_approach.py --late 1.0/N`, `check_grab.py --late 1.0/N` and
`--from_approach`. The queue and read scripts of each wave are `q_d1.sh` to `q_d12.sh` and `read_d*.py` in the
training orb's backup folder. When the bus time is known: take the row of the first table, and if it falls between
rows or past 0.15 s, train the grab and the walk with readings up to one step past it, with a control and a second
seed.
