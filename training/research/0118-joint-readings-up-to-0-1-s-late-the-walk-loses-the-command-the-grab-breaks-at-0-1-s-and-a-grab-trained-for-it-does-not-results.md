# 0118 · Joint readings up to 0.1 s late: the walk loses the command, the grab breaks at 0.1 s, and a grab trained for it does not; results

18 December 2026, 12:39 UTC. Instance 64350780, session 2026-12-d. Predictions: 0115. Code `e35b932` in
`/workspace/Scorbi_d1`. The wave ran from 10:48 to 12:38 UTC. One seed each unless said.

Every test is on off-model robots (the `-Real` tasks: 1.20 to 1.60 kg, servo gain 0.6 to 1.25, damping 0.75 to 1.6,
torque limit 0.6 to 1.2, gyro and tilt off for the try), and **every robot reads its joints late by the number of
control steps given** (0.02 s each). Only the joint angles and speeds are late. How late the built robot reads is
not known; 0.1 s is my inference from one bring-up log (0115).

## The check first

The tolerance reach test of 0113 with the new code (half the robots one step late): 93 / 88 / 16 / 4. 0113 had
93 / 89 / 16 / 4. The history of 8 steps gives what the one step gave.

## The grab

Picked up / held to the end / dropped / knocked away (fell), in %, 1,024 robots, the remembered place off by up to
50 / 40 / 20 mm.

| Network | On time | 1 step | 2 steps | 3 steps | 5 steps (0.1 s) |
|---|---|---|---|---|---|
| `grab_site_blind_reach_real_d` (kept until now) | 92/90/13/5 (3) | 93/88/19/4 (5) | 92/86/22/1 (8) | 89/83/24/2 (10) | 75/64/22/1 (27) |
| `grab_site_blind_reach_real_e` | 93/89/8/2 (4) | | 93/88/15/3 (5) | | 76/65/21/7 (16) |
| `grab_site_blind_reach_real_d3` (the control: 1,000 more in `-Real`) | 94/92/11/3 (2) | | 93/86/20/2 (7) | | 76/64/24/3 (25) |
| `grab_site_blind_reach_late_d` (1,000 in `-Late`, seed 1) | 93/89/16/4 (2) | | 94/90/21/4 (1) | | 95/90/24/2 (3) |
| `grab_site_blind_reach_late_d_b` (seed 2) | 92/88/17/4 (2) | | 95/91/17/2 (2) | | 92/87/22/2 (4) |

| Network | Tolerance reach test as in 0113 | Reach test, model robot | End to end, both halves off-model |
|---|---|---|---|
| `reach_real_d` (0113) | 93/89/16/4 | 93/91/11/4 | 89/86 |
| `reach_real_d3` (the control) | 94/91/15/3 | 94/92/11/3 | 90/88 |
| `reach_late_d` | 94/90/19/4 | 93/89/20/3 | 89/86 |
| `reach_late_d_b` | 93/89/18/4 | 93/89/19/4 | 87/84 |

- **The kept grab loses 2 points of holding for each step up to three (90, 88, 86, 83%) and breaks at five: 64%
  held, and it falls in 27% of tries** (3% on time). At five steps 10% never lift the item (1%), the first hold comes
  at 2.0 s (1.2 s), and it takes hold 2.7 times a try (1.4).
- **So 0.02 to 0.06 s of lateness costs the kept grab little.** What I took from 0114 and told the owner on
  18 December ("how late the bus reads decides whether the grab holds or drops") was `reach_d`'s number (53% of late
  tries drop, 5% of on-time ones): a grab that had never met an off-model robot. For the kept one 0114 had 22 and 13%,
  and this ladder agrees. It decides only from about 0.1 s.
- **1,000 updates with readings 0 to 5 steps late end it, in both seeds: 90 and 87% held at five steps**, with 3 and
  4% falls. The control, trained on without them, has 64%: training on does not teach it.
- **It costs 3 to 4 points with every robot on time** (89 and 88% held; the control 92%) and nothing in the test of
  0113 (90 and 89 against 91). With every robot on time it drops and takes hold again more often: a drop in 16
  and 17% of tries against the control's 11%; at five steps all three have 22 to 24%.
- Another parent's grab (`reach_real_e`) has the same ladder as the kept one: 89, 88, 65%.

**Kept from here: `grab_site_blind_reach_late_d` at 1,000**, by the rule written before the read (session notes,
10:51 UTC: both seeds 10 points more at five steps, within 4 points of the control on time and end to end). Seed 1
is taken because it is the better end to end (89 / 86 against 87 / 84); the seeds are within what one differs from
the next. If the built robot's bus turns out to answer within a step, `reach_real_d` and this one are equals.

## The sit

Standing 2 s after told to stand at the first stand / for the whole last second of that stand; every later stand
and every sit was 99.9% or more.

| Network | On time | 1 step | 2 steps | 3 steps | 5 steps |
|---|---|---|---|---|---|
| `sit_close_held_a` (kept) | 99.6 / 100 | 99.2 / 99.9 | 99.1 / 99.4 | 98.3 / 99.7 | 81.1 / 98.9 |
| `sit_close_held_real_a` (0114: it, 1,000 on off-model robots) | | | 99.7 / 100 | | 99.3 / 99.9 |

- The kept sit stands as well to three steps late. At five it still stands (98.9% by the end of the phase) and one
  first stand in five takes longer than 2 s.
- `sit_close_held_real_a`, which met readings 0 or 1 step late in training and never more, is untouched at five.
  For a slow bus it is the sit to take. One run. The kept sit stays `sit_close_held_a`.

## The walk

Walk C at 1,000, the tolerance test: 23 commands by 32 robots.

| | On time | 1 step | 2 steps | 3 steps | 5 steps |
|---|---|---|---|---|---|
| Passed, of 736 | 693 | 642 | 539 | 384 | 264 |
| Falls | 0 | 0 | 0 | 0 | 0 |
| Off course | 31 | 81 | 185 | 337 | 456 |

- **Walk C does not fall however late it reads.** No try of 3,680 fell.
- **It stops doing what it is told.** One step costs 51 tries, two 154, five 429. The fast commands go first (the
  fast diagonal passes 26 of 32 on time, 10 at one step, 4 at two, 0 at three); at five steps backward at 0.7 mph
  and sideways at 0.5 mph pass none.
- With every robot on time it passes 693; 0108's 669 was with half of them one step late. The half that was late
  was costing it about 50 tries then, and I had put all of the 67 down to the servos.
- Whether the crawl commands of the walk-up survive is not in this test: 0117.

## The predictions of 0115, scored

| Prediction | How sure | Result |
|---|---|---|
| The reproduction gives 93 / 89 / 16 / 4 to within one point each. | 85% | **Right.** 93 / 88 / 16 / 4. |
| `reach_real_d` holds 92% or more with every robot on time. | 60% | **Wrong.** 90%. |
| It holds under 80% with every robot one step late. | 60% | **Wrong.** 88%. |
| Under 50% at three steps late. | 60% | **Wrong.** 83%. |
| Under 30% at five steps late. | 65% | **Wrong.** 64%. |
| The kept sit: 95% or more of first stands at two steps late. | 55% | **Right.** 99.1%. |
| The kept sit: under 90% at five steps late. | 55% | **Right.** 81.1% at 2 s (98.9% by the end). |
| Walk C falls in none of 736 at two steps late. | 60% | **Right.** |
| Walk C falls in 20 or more at five steps late. | 60% | **Wrong.** None. |
| Walk C passes under 400 at five steps late. | 55% | **Right.** 264. |
| `reach_late_d` holds 75% or more at five steps late. | 45% | **Right.** 90% (seed 2: 87%). |
| `reach_late_d` within 4 points of its control with every robot on time. | 50% | **Right.** 89 against 92. |
| The control within 5 points of `reach_real_d` at five steps late. | 70% | **Right.** 64 and 64. |

Eight right, five wrong. Four of the five were one mistake: I read 0114's 53% for `reach_d` as the kept grab's and
expected a cliff at one step. "What would count as wrong" is not met as written (the kept grab holds 64%, not 80%,
at five steps), and its first half is still the finding: one step of lateness is not what drops the item.

## What the build needs from this

- **The time to read all 15 servos' positions on the board.** Under 0.06 s nothing here needs changing. At about
  0.1 s: the late grab and `sit_close_held_real_a`, and the walk is the part that suffers (0117).
- Reading all servos in one request, if the servos' firmware has it, is worth more than any of these runs.

## Not known

- Lateness between the policy and the servos (the commands going out), which a slow bus would also have. The walk
  has 0 to 2 steps of it in training; the grab and the sit none.
- A lateness that changes from step to step. Here it is one number for a whole try.
- Everything in 0108's "not known" still stands: no servo measured, no robot built.
