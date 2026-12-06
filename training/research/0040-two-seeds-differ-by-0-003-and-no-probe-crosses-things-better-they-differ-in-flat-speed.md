# 0040 · Two seeds differ by 0.003 m/s, and no probe crosses things better: they differ in how fast they walk on flat

6 December 2026, 17:22 UTC. Instance 64350780. GPU hours since 10:00 UTC: 7.4. Results of `rough_oldjoints_a` (0038),
`rough_start_b` (0038) and `rough_memory_a` (0039). `rough_stumble_b` is training.

All three: EXIT 0, no reward that was not a number, no robot lost in a test. All in Drive (`runs/walk/`), 0 mismatched.

## Every terrain run so far, at 1,500 updates, house ground, told 0.18 m/s

"Share" is the speed divided by the same run's speed on the plain flat tiles of the same test: how much of its own walk
it keeps. I should have used it from the start: the runs differ by up to 13% in how fast they walk on flat tiles.

| Run | One change | All levels | Flat tiles | Share, all | Share, ridges | Share, steps up | Falls per robot-minute | Flat floor, of 736 |
|---|---|---|---|---|---|---|---|---|
| `remote_a`, not trained here | | 0.110 | 0.174 | 0.63 | 0.42 | 0.24 | 0.20 | 736 |
| `rough_start_a` | | 0.132 | 0.173 | 0.76 | 0.57 | 0.34 | 0.36 | 647 |
| `rough_start_b` | seed 2 | 0.129 | 0.178 | 0.73 | 0.54 | 0.32 | 0.28 | 585 |
| `rough_noscan_a` | critic without ground scan | 0.128 | 0.173 | 0.74 | 0.53 | 0.32 | 0.31 | 736 |
| `rough_stumble_a` | cost on bumped feet | 0.148 | 0.195 | 0.76 | 0.61 | 0.35 | 0.35 | 736 |
| `rough_oldjoints_a` | joint readings 0.02 s old | 0.142 | 0.187 | 0.76 | 0.56 | 0.35 | 0.35 | 640 |
| `rough_memory_a` | five readings | 0.129 | 0.172 | 0.75 | 0.56 | 0.37 | 0.33 | 672 |

- **Two seeds of the same task differ by 0.003 m/s** on the house ground, 0.03 in share, 0.08 in falls and 62 flat tests.
- **Training on the house ground lifts the share from 0.63 to about 0.75, and no probe moves it.** Every run is between
  0.73 and 0.76. The 0.148 of the stumble cost and the 0.142 of the old readings are walks that go faster than told on
  flat tiles (0.195 and 0.187 for 0.18), not walks that cross more. The one hint is the stumble cost on ridges: 0.61
  for 0.54 and 0.57. `rough_stumble_b` will say whether that is the seed.
- **Every run stops at the same place:** steps up of about 17 mm and more (level 3 up: 0.02 to 0.05 m/s in all seven),
  ridges of about 16 mm and more. The feet are balls of 13.5 mm radius and the walk is a low shuffle.
- **Old joint readings cost nothing** that shows: a servo bus that answers one control step late is fine for this walk.
- **Five readings do not show** in 1,500 updates, as predicted. It was at 0.140 at 500 updates and 0.129 at 1,500.

## The flat floor after training on the house ground

Standing aside (0039: the line is at the walk's own height), what each run lost, with MuJoCo-Warp's contacts:

- `rough_start_a`: slow forward, 7 of 32 (0.042 m/s for 0.06).
- `rough_start_b`: slow forward 9 of 32; **0.8 mph forward 0 of 64: it walks 0.231 m/s for 0.36.**
- `rough_oldjoints_a`: the fast left curve, 0 of 32.
- `rough_memory_a`: sideways left 0 of 32 (0.056 for 0.095); the fast left curve 0 of 32.
- `rough_noscan_a`, `rough_stumble_a`: nothing.

Which command a run loses changes with the seed. A 1,500-update run on this ground can wear away a command that
`remote_a` had. The production run is tested on all 23 commands at every 1,000 updates for this reason, and a
checkpoint that has lost one is not the one kept.

## The predictions

| Prediction | How sure | Result |
|---|---|---|
| `rough_oldjoints_a` reaches 0.120 m/s or more on the house ground (0038). | 65% | Held: 0.142. |
| `rough_start_b` within 0.010 m/s of 0.132 (0038). | 70% | Held: 0.129. |
| `rough_start_b`: 600 to 700 flat tests, and fails standing (0038). | 60% | Wrong: 585. It fails standing (60.0 mm) and also lost 0.8 mph forward. |
| `rough_start_b`: falls among small things between 1.13 and 2.25 (0038). | 55% | Held: 1.37. |
| `rough_memory_a` within 0.010 m/s of 0.132 (0039). | 60% | Held: 0.129. |
| `rough_memory_a` under 0.05 m/s on steps up at levels 6 to 9 (0039). | 75% | Held: 0.038, 0.027, 0.028, 0.027. |
| `rough_memory_a` passes 700 or more flat tests (0039). | 70% | Wrong: 672. |

## What I conclude for the next runs

Six runs, five kinds of change, one result: what holds the walk back is not what the critic sees, what the policy
remembers or how late its readings are. It does not lift its feet over things, and it does not find out how. Two
causes I can test, one change each against `rough_start_a` and `rough_start_b`:

1. **Nothing pays for a higher foot.** `rough_lift_a` (`Scorbi-Velocity-Rough-Lift`): a cost on a foot that moves
   along the ground lower than 25 mm over it, where "the ground" is the higher of the ground under the foot and the
   ground 20 mm ahead of it. Weight -0.05. At the flat ladder's -0.3 it cost `remote_a`'s walk 1.6 times what
   following the command pays (6 updates, 512 robots), and that term parked the robot once (0010); at -0.05 it costs
   about a quarter, so standing still loses more than it saves.
2. **It explores too little to find a higher step.** `remote_a`'s action noise had shrunk to 0.175 (0.06 to 0.43 by
   joint); a run from nothing starts at 1.0. `rough_noise_a`: the unchanged task, started from `remote_a` with the
   noise on every action set to 0.5 (`SCORBI_START_NOISE`).

| Prediction for 1,500 updates | How sure |
|---|---|
| `rough_lift_a` does not park: 0.15 m/s or more on the flat tiles of the house ground. | 75% |
| `rough_lift_a`: share on ridges 0.65 or more (the two plain seeds: 0.57 and 0.54). | 40% |
| `rough_lift_a`: share on steps up 0.45 or more (0.34 and 0.32). | 30% |
| `rough_noise_a` is slower on the house ground at 500 updates than `rough_start_a` was (0.135): it has to settle first. | 60% |
| `rough_noise_a`: share over all levels at 1,500 updates within 0.03 of 0.75. | 55% |
| `rough_noise_a` passes fewer than 700 flat tests. | 65% |

## Added at 19:18 UTC, before the run below started: a long run of the unchanged task

The three probes of this note and of 0039 finished at 19:10 UTC and none moved the share (results in 0041). The GPU
has stood idle since then, so the next run starts before 0041 is written.

**`rough_long_a`**: `Scorbi-Velocity-Rough`, from `remote_a` at 5,800 updates, seed 1, **6,000 updates** (about 2.5
hours). It is `rough_start_a` four times as long, and the first candidate for the walk that is kept. It answers one
question the 1,500-update probes cannot: does the share keep still, as `rough_start_a`'s did from 500 to 1,500
updates (0.135, 0.133, 0.132 m/s), or does it rise slowly? Tested on the house ground and on all 23 flat-floor
commands, with both kinds of contacts, at every 1,000 updates. I stop it early if the tests at 2,000 and 3,000
updates show the share where it was.

| Prediction | How sure |
|---|---|
| Share over all levels at 6,000 updates within 0.03 of `rough_start_a`'s 0.76. | 65% |
| Steps up of 17 mm and more (level 3 and up) still under 0.05 m/s at 6,000 updates. | 70% |
| At least one of the six tested checkpoints fails a flat-floor command other than standing, with MuJoCo-Warp's contacts. | 70% |
| Falls on the house ground at 6,000 updates under `rough_start_a`'s 0.36 per robot-minute. | 55% |
