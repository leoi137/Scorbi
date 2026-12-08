# 0073 · A second seed of the level hold, for boxes and for round items: two runs; predictions

8 December 2026, 17:18 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 55.4 of 58.

## Why

0072's three runs ended at 17:08 to 17:16 UTC (results in 0072). The reward for a level body worked on one seed each:
`grab_level_a` holds standing and level for 2 s in 99.7% of 1,024 tries (tilt 0.8 degrees, 19.7 before) and
`grab_round_level_a` in 99.1% (0.9 degrees). The second seed of the grab before it, `grab_seat_b`, holds as often as
the first (100%) but is carried in fewer tries by 12 to 14 points (39.6% against 53.3%; stiffer contact 65.1% against
77.5%). So a grab's hold repeats across two seeds and how often it is carried does not, and `grab_level_a`'s 58.9% and
78.2% are one seed. The get-up taught the same (0065). Before the session ends the level hold gets its second seed.

## No new code

The tasks, the test and the hand-over test are 0072's, from `/workspace/Scorbi_level` (training code of `d9ce265`).
Only the seed changes. Two runs, not three, so that they end near 18:50 UTC and nothing runs past 19:30.

## Two runs, side by side

- **J. `grab_level_b`:** `Scorbi-Grab-Stand-Twist-Seat-Level`, 1,500 updates from `grab_rate_low_grip_a` at 1,500,
  noise 0.2, seed 2. `grab_level_a` with the seed changed.
- **K. `grab_round_level_b`:** `Scorbi-Grab-Round-Stand-Twist-Seat-Level`, 1,500 updates from `grab_round_a` at
  1,500, noise 0.2, seed 2. `grab_round_level_a` with the seed changed.

Each is tested and handed to the walk (`q_hand4.sh`, as 0070).

| Prediction | How sure |
|---|---|
| J: held standing and level for 2 s in 90% of tries or more (`grab_level_a`: 99.7%). | 75% |
| J: the body's tilt while held is under 5 degrees, mean (0.8). | 70% |
| J, handed to the walk on the stiffer contact: kept to the end of the carry within 8 points of `grab_level_a`'s 78.2% either way (the two seeds of the seated grab are 12.4 apart). | 45% |
| K: held standing and level for 2 s in 90% or more (`grab_round_level_a`: 99.1%). | 70% |
| K, handed to the walk on the stiffer contact: kept within 8 points of `grab_round_level_a`'s 60.4% either way. | 50% |
| J and K: no robot falls in the carry. | 85% |

What each leads to:

- **J and K level:** the level reward is the recipe for a standing hold on two seeds; the kept grab of each kind is
  the seed that is carried in more tries, and the report gives the spread between seeds beside every carry number.
- **J or K not level:** the level hold is one lucky seed, as the first get-up was; the report says so and the next
  session starts with more seeds, not with a new reward.
- **Carried 8 points or more apart:** a carry number from one seed cannot rank two grabs; comparisons of grabs by the
  carry (0070, 0071) hold only where the gap is larger than the spread.

## Hours

55.4 of 58. These are the last runs of the session; nothing is started after them.
