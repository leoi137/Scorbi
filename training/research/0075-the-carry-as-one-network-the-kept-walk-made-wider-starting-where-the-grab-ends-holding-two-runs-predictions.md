# 0075 · The carry as one network: the kept walk made wider, starting where the grab ends holding; two runs; predictions

10 December 2026, 10:20 UTC. Instance 64350780. GPU hours of session 2026-12-b: 0.3 of 42. The two runs of 0074 are
at update 210 of 1,500.

## Why

The carry is three parts joined by a test (0069): the grab's network holds, the walk's network takes the legs, a
script moves the arm. Boxes were kept for 10 s in 59% of tries (78% on stiffer contacts), round items in 35% (60%).
The website needs one thing that holds, walks, turns and sidesteps on command.

## What is new: `scorbi_lab/carrynet.py`, task `Scorbi-Carry-Net`

- **One policy, 15 joints.** The legs are the walk's action term. The arm and the claw are a second term: targets =
  where they were when the try started, the claw 0.11 rad further shut (the hand-over test's squeeze), plus
  0.25 x action, low-passed (0.3) and no faster than 3 rad/s, as the grab's.
- **It starts as the kept walk** (`rough_keep_plain_a` at 4,000). The policy's inputs are the walk's 51, then the
  arm's 3 last actions and the claw's effort: 55. `train.py` (SCORBI_START_APPEND=1) carries the walk's weights
  over and gives the new inputs and the 3 new actions zeros, so at update 0 the legs walk as the kept walk and the
  arm holds still. The critic keeps the walk's first 55 inputs (SCORBI_START_CRITIC_SHARED=55): the walk's view of
  the ground reads 0 on a flat floor. Checked in a 6-update run: inputs 51 to 55, actions 12 to 15.
- **A try starts where a grab's test ended holding** (`reset_from_bank`): each robot gets a state of its own item
  from `grab_level_a.state.npz` (126 to 128 held states for each of the eight boxes).
- **Rewards:** the walk's, and 1.5 a second for the item kept (within 40 mm of the grip point, 20 mm up), 1.5 for it
  seated at the grip point, the grab's costs on a squeeze over the rated torque and on arm targets that flip.
  **A try ends when the item is lost** (60 mm from the grip point, or under 12 mm up).
- Contacts: elliptic cone, impratio 100, a twist-resisting fourth dimension and a 0.01 s time constant on the items.

No drop yet: a flag input can be appended later the same way.

## Two runs, each starting when one of 0074's ends

- **C. `carry_net_a`:** `Scorbi-Carry-Net`, 1,500 updates, seed 1, noise 0.2.
- **D.** If `grab_site_a` holds every one of its 16 items in 16 tries or more of 64: `carry_site_a`,
  `Scorbi-Carry-Net-Site` on that grab's held states, the same otherwise. If not: `carry_net_b`, C with seed 2.

| Prediction | How sure |
|---|---|
| C: over the last 100 updates, more tries end at 20 s than by a lost item (with the training's noise on). | 55% |
| C: the walk's tracking reward a second at the end is 80% or more of its value at update 10 (it does not park to keep the item). | 60% |
| C: the claw's cost stays under a tenth of the kept reward (no squeeze over the rated torque). | 60% |

**What would count as wrong.** The share of lost items does not fall in 1,500 updates: the wider walk does not
learn to carry from here. Then the kept walk stays on the legs untrained, and a small policy for the arm alone is
trained under it (the plan's fallback). The carry's own test, with the eight commands of 0067, is written while
these train.

## Added at 10:50 UTC, before either run started: what the website's test found, and one change

The website thread ran the four kept networks in the site's own simulator (v0.8, 2 ms steps, elliptic cone,
impratio 100, no weld; 32 tries a line):

- The kept walk passes every key on the oak, the rug and the threshold: 32 of 32, no fall, 88 to 106% of the speed asked.
- `grab_round_level_a` grabs the site's block in 32 of 32, the pen in 30, the pencil in 31. `grab_level_a` grabs the
  block in 32 and the pen and pencil in none (5 to 7 falls). The get-up stands in 11 of 11.
- The joined carry fails there too (block 15 of 32, pen 24 of 30, pencil 16 of 31), for two reasons it measured:
  **the walk stands 15 mm lower than the grab** (body at 60 to 63 mm against 78), so an arm left where the grab had
  it hangs the item 5 to 15 mm over the floor, and raising the upper arm 0.4 rad took the block from 7 to 17 of 20;
  and the pen and pencil slide out while walking, held 24 mm from the grip point with the claw 0.02 rad past touching.

**The change:** the arm term's targets start 0.4 rad higher at the upper arm (`LIFT_ARM`), as well as 0.11 rad
further shut at the claw. Without it most tries would end in their first second, under the 12 mm line, before the
policy could learn anything. The predictions above stand.

**Run D's rule, changed:** if `grab_site_a` does not hold every item in 16 tries or more, the held states are taken
from `grab_round_level_a` tested in `Scorbi-Grab-Site` instead, and only if that fails too is D the second seed of C.

**11:33 UTC: both runs were started again, 3 minutes in.** The lift the website thread tested was the upper arm
0.4 rad up and the elbow 0.4 rad the other way, so that the claw rises about 30 mm and keeps its angle to level.
The runs had started at 11:30 with the upper arm alone; they were stopped and their folders removed, and they start
again with both (the elbow held inside its range). The offsets are `lift` and `squeeze` of `actions.arm` in a
run's `params/env.yaml`: shoulder +lift, elbow -lift, claw -squeeze, from the angles at the hand-over.
`grab_site_a` held every one of its 16 items in 16 tries or more, so run D is `carry_site_a` on its held states.

## Results (10 December, 13:46 UTC): both runs keep the item by standing still

Runs `2026-12-10_11-31-01_carry_net_a` and `2026-12-10_11-32-10_carry_site_a`, update 1,500. The carry's test
(`check_carry.py --from_state`, which now takes a carry network: 1.5 s told to stand, 10 s of one of eight commands;
no noise; 1,024 tries on the held states the run trained on).

| | `carry_net_a` (eight boxes) | `carry_site_a` (16 items) |
|---|---|---|
| Kept for the 10 s | 95.4% | 95.0% |
| Speed done, every command | 0.00 m/s and 0.00 rad/s | the same |
| Moved from the start in 10 s | 32 mm | 26 mm |
| Pen, pencil, block kept | | 89 to 94%, 91 to 98%, 97% |
| Fell | 0 | 0 |
| Training, last update: tries ended by a lost item, by time | 60%, 39% | 54% (time not read) |

- **Predicted (55%): more tries end at 20 s than by a lost item.** Wrong.
- **Predicted (60%): the tracking reward stays at 80% of its early value (it does not park).** Wrong, and this is the
  result: the reward for following the command, a second, was 0.18 at update 50 and 0.04 to 0.10 from update 150 on.
  The 3-second look at update 180 already showed 26 mm moved.
- **Predicted (60%): the claw's cost under a tenth of the kept reward.** Right: none.

**It is learned, not a fault of the wider policy.** The same policy before any update (`--iteration 0` of a 5-update
run, 4 s of carry, site items) does what it is told: 0.153 of 0.16 m/s forward, 0.288 of 0.31, 1.01 of 1.0 rad/s.
It keeps the item in 61.5% of tries, and as few when told to stand (60.9%): at update 0 the items are lost in the
first second, at the hand-over, whatever the command (mean 0.68 s). Training fixed the hand-over (95%) and then found
that an item pays 3 a second standing still, while walking pays 1.5 more and shakes the item out, which ends the try.
My reward did that. This is not the "does not learn" that the plan's fallback was for: next is the reward (0077).

**A mistake in the queue.** The waiter for the second lane's next step (`q_next2.sh d`) found a done-marker of
`q_carry1.sh d` that should not have existed yet (cause not found; the two restarts of 11:28 and 11:31 are the
suspects) and did not wait: `carry_site_a` was first tested at update 170 (kept in `scorbi/carry/test_170.json`),
and `sit_a` (0076) trained from 11:42 beside the two carry runs, three at once, not after them. Nothing was lost but
order: `carry_site_a` was tested again at 1,500 (above). Both lanes then stood idle from 13:00 to 13:50 UTC, until
the check-in. The queues from here on run their steps in one script each, with no waiting on marker files.
