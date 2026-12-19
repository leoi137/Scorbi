# 0129 · A stand that does not creep, for the late walks; and the two good new seeds in the walk-up and on three times the test robots; predictions

19 December 2026, 01:08 UTC. Instance 64350780, session 2026-12-d. Written after wave d8 (0127) was read at 00:49
and 01:05 UTC and before any run or test below; d8's results are 0128. The GPU had been idle since 23:44 UTC on the
18th: the wave ended 80 minutes before the read I had scheduled.

## Why

- **The late walks do not stand where they are told to.** "Stand" in the tolerance test is 20 s told to stand on an
  off-model robot; it fails when the body ends 10 cm or more from where it began. Passed, of 32, with readings on
  time and 0.1 s late: walk C 27 and 26; `walk_late_crawl_a2` 20 and 20; `walk_late_crawl_f` 15 and 13 and `_g` 16
  and 19 (at 1,000; at 2,000 late: 11 and 8); the control `walk_late_b2` 5 and 4. Every failure is labelled
  "wander": upright, not fallen, gone. The mean speed over the robots is zero: each creeps its own way.
- **Nothing the walk is paid at rest looks at where the body goes.** It is paid for its least loaded foot carrying
  its share and for the stance. The policy is not told its speed; it can still learn a stand that does not step.
- **Two of the four new seeds are good at 2,000** (0128): `walk_late_crawl_f` passes 613 at five steps late, all 512
  of `site_crawl2` and all 736 on the nominal flat floor; `_g` 581, 503 and 717. Neither has a walk-up, and by
  0127's rule `f` holds the slow-bus name as "walk-up not tested".

## Code

- New reward term `creep_at_rest` (`real.py`): told to stand, the running mean over about 1 s of the body's planar
  velocity, as a share of 0.01 m/s, at most 1. New task `...-Calm-Exact-Late-Crawl-Still`: `-Late-Crawl` with that
  term at -2 a second. The policy's inputs do not change.

## Tests (no training)

- Walk-ups as 0127's (1,024 off-model robots, lens 93.5 mm, pace 1.23) with `walk_late_crawl_f` and `_g` at 2,000,
  every robot five steps late, and `f` also on time; then `grab_site_blind_reach_late_d` from where each stopped.
- `walk_late_crawl_f` and `_g` at 2,000 on 96 robots a command: the tolerance test five steps late (of 2,208) and
  `site_crawl2` (of 1,536).
- Stand and stand shoved on 96 off-model robots each, five steps late (batch `real_stand_late5_s96`): walk C,
  `walk_late_b` at 1,000, `walk_late_crawl_a2`, `walk_late_crawl_f` and `_g` at 2,000.

## Runs

| Run | Task | From | Updates, seed |
|---|---|---|---|
| `walk_late_crawl_still_a3` | `...-Late-Crawl-Still` | `walk_late_crawl_a2` at its 1,000 | 1,000, seed 1 |
| `walk_late_crawl_a3` (control) | `...-Late-Crawl` | the same | 1,000, seed 1 |
| `walk_late_crawl_still_f3` | `...-Late-Crawl-Still` | `walk_late_crawl_f` at 2,000 | 1,000, seed 6 |
| `walk_late_crawl_f3` (control) | `...-Late-Crawl` | the same | 1,000, seed 6 |

Each is 3,000 updates since walk C. Tested as 0122's walks, on the 96-robot stand test, and in the walk-up at five
steps late with the grab after it.

## Predictions

"Stands" is the share of the 96 robots told to stand, five steps late, that pass (not the shoved ones).

| Prediction | How sure |
|---|---|
| On 96 robots walk C stands in 75% or more (26 of the first 32). | 65% |
| `walk_late_crawl_still_a3` stands in 80% or more. | 50% |
| `walk_late_crawl_still_f3` stands in 80% or more. | 40% |
| Each Still run stands in 15 points more than its control. | 55% |
| Each control stands within 10 points of the walk it started from. | 55% |
| Each Still run passes within 15 of its control in `site_crawl2` (of 512). | 55% |
| Each Still run passes within 20 of its control at five steps late (of 736). | 60% |
| Each Still run still passes 380 or more of 384 in the stop test. | 70% |
| `walk_late_crawl_f`'s walk-up at five steps late: 94% or more within 50 and 25 mm. | 50% |
| `walk_late_crawl_g`'s: 90% or more. | 45% |
| The kept late grab after `f`'s walk-up picks up 88% or more. | 45% |
| On 96 robots `f` passes 1,758 or more of 2,208 at five steps late and 1,440 or more of 1,536 in `site_crawl2`. | 55% |
| The control `walk_late_crawl_f3` keeps 0.7 and 0.8 mph forward on the model robot (32 of 32 each). | 50% |
| No walk falls in any flat test. | 80% |

**What would count as wrong.** If neither Still run stands in more robots than its control, a policy that is not
told its speed cannot be paid out of a creep this way, and the stand belongs in the robot's software: when the
command is zero and the robot has come to rest, hold the last joint targets and stop asking the network. If the
Still runs stand and lose the crawl, the creep and the 0.02 m/s commands are the same behaviour to this network.

**Keeper rules, before the read.**
- Walk C stays the walk. `walk_late_crawl_b` at 1,000 stays kept beside it.
- `walk_late_crawl_f` at 2,000 keeps the slow-bus name only if, on the 96 robots, it passes 1,758 or more of 2,208
  at five steps late and 1,272 or more of 1,536 in `site_crawl2`, and its walk-up at five steps late is 94% or more
  within 50 and 25 mm with the grab after it picking up 88% or more. If it does not, the name goes back to
  `walk_late_crawl_a2`, which met those four in 0128.
- A Still run takes the name from whichever holds it only if it stands in 15 points more of the 96 robots than the
  holder, and passes, on 32 robots, 586 or more at five steps late, no more than 12 fewer than the holder in
  `site_crawl2` and 672 or more on the nominal flat floor, and its walk-up is 94% or more with the grab after it
  88% or more. It would be one run, "not repeated".
- A control takes nothing.
