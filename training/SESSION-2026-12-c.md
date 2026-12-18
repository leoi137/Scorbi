# Training session 2026-12-c: a sit, a blind grab and a walk-up for the robot that is being built

Scorbi v0.8, simulated only. One rented RTX 5060 Ti (vast.ai instance 64350780), Isaac Lab on Newton, from
17 December 2026 07:44 UTC. This page is the summary; every number in it comes from a numbered note in
[`research/`](research/), which is the record. Notes 0107 to 0114 are this session's; 0108 holds the results of every
wave, 0110 the walk-up.

**State of this page:** finished 18 December 2026 at 01:00 UTC. The last wave ended at 00:05 UTC with the instance on
for 16.3 hours of the 30 allowed; nothing was queued after it and the GPU has been idle since. The run index, the
notes index, learnings 8 to 13 and the recordings were added on 18 December at 08:20 UTC from the same notes; no
number is new.

Nothing here is a product claim. The robot has not been built. No servo has been measured and the build has not
been weighed: every "off-model robot" is a guess at ranges (1.20 to 1.60 kg; servo gain 0.6 to 1.25, damping 0.75 to
1.6 and torque limit 0.6 to 1.2 of the model's; a gyro off by up to 0.1 rad/s and a tilt off by up to 1.7 degrees for
a whole try; joint readings 0.02 s late in half the tries).

## What is kept

Checkpoints are on the GPU under `/workspace/isaaclab/logs/rsl_rl/scorbi_flat/<run>/scorbi/` and, verified, on
Drive under `Autonomous-Robotics/runs/<walk|sit|grab>/<run>/`. Nothing of this session is on the website.

| Skill | Run, checkpoint | Why |
|---|---|---|
| Walk | walk C, unchanged: `2026-12-11_20-30-41_flat_rest2_site_crawl2_calm_exact_b` at 1,000 | It does not fall on any of 736 off-model robots. No run of this session beat it by more than one seed differs from the next. |
| Sit and stand | `2026-12-17_09-00-05_sit_close_held_a` at 1,000 | Stands 99.8 to 100% of the time with the claw held open by an item; the live sit is down again within the phase. Two seeds agree. On off-model robots it stands 99.2% at the first stand and 100% after. |
| Grab, the camera does not see it | `2026-12-17_20-21-54_grab_site_blind_reach_real_d` at 1,000 | Walk up by a simulated camera, then grab blind: picks up 92% after the model robot's walk-up, 96% after the off-model robots', 89% with an off-model robot grabbing too. Two repeats (another seed, another parent) have 87 and 88% there; `2026-12-17_23-23-52_grab_site_blind_reach_real_e` at 1,000 is as good and drops least. |
| Grab, the camera sees it | `2026-12-17_16-22-37_grab_site_blind_wide_b2` at 1,000 | The one grab that works both ways: 94% with sight on every step, 96% blind with the place up to 30 mm off. On an off-model robot it holds 75% to the end. |

The blind grab's lineage: `grab_site_b` (the website's) at 1,500, then 1,500 updates told only where the item was
when the try began (seed 3), then 1,000 each with the place up to 50 mm off, with the item where the walk-up leaves
it, and on off-model robots.

## What was learned

1. **The camera cannot see the grab** (0106, 0107). The lens is level and sees no floor nearer than 230 mm; the claw
   takes an item 70 to 220 mm ahead of the body's origin. The website's grab, told the item's place on every step,
   picks up 22% when that place stops updating, even when it is exactly right.
2. **A grab trained blind works, and it is a different network.** One step of blind training gives 82 to 92% by seed.
   Each further step (wider error, the item further off, off-model robots) helped, and after them the blind grab no
   longer works with sight (26 to 53%).
3. **Training on is itself a change.** Every run needs a control that trains on in the parent's task. 1,000 more
   updates lost walk C 47 of its slow commands, made one grab drop four times as often, and made another the best of
   its wave. Three predictions that took one seed's result for the method's were wrong.
4. **The walk-up** (0110; `tools/check_approach.py`, no training). Taking the model's numbers the robot stops 64 mm
   short and the item is in the claw's reach in 1 try of 100. Walk C carries the body at 62 mm, not the stance's
   73.5, so the lens is 93 mm up, not 105; and at a crawl it goes 1.23 m for each metre it asks for. With those two
   numbers the model robot is within 30 mm every time. A perfect detector hardly helps: what is left is the blind
   last 2 to 3 s on a robot that is not the model (95% within 37 mm ahead, 35 mm to the side).
5. **The hand-off is not a fault.** The grab starts as well from the pose the walk stops in as from its own.
6. **Off-model robots pick the item up and then drop it** (0113). Grabs trained on the model robot hold 67 to 80%
   to the end on such robots; 1,000 updates on them bring three runs to 89 to 90%. **The drops go with joint
   readings that arrive 0.02 s late (53% of those tries drop, 5% of the on-time ones) and not with the claw's
   strength, the legs' or the body's mass** (0114, scored in 0108).
7. **The walk is already tolerant; what it loses is speed.** On off-model robots it passes 669 of 736 tries without
   a fall, short at 0.7 to 0.8 mph and at standing still.

8. **The live sit's fault is the claw** (0108, first wave). With the claw stopped where an item holds it, the sit on
   the website stands up and is down again within the phase (standing for the last second in 0 to 0.1% of tries).
   It was trained with the claw free. 1,000 updates with the claw stopped in 7 tries of 10 end it and lose nothing
   with the claw free. Not simulated: the item itself and the torque of squeezing it.
9. **One seed of a blind grab is 10 points from the next.** Three seeds of the same step pick up 92, 82 and 86% with
   the remembered place 30 mm off. The one grab that works with sight and without (`wide_b2`) came from the worst
   of those seeds.
10. **Lineages differ by more than tasks do.** The same next step (the approach task) gave 95% from one parent and
    88% from another in its own test. A second step in a wider task repeats across parents; widening in one step
    from the website's grab does not work (80%, the item knocked away in 15%).
11. **Weak servos in training are worth 7 to 34 tries of 736 to the walk, by seed**, and a walk trained on robots
    that cannot reach 0.8 mph stops asking the model robot for it (2 of 32 at 0.8 mph). A gyro that is off by a
    fixed amount costs the stand: one reading cannot tell it from a slow turn.
12. **A blind grab and a seeing grab part ways as training goes on.** After one blind step the grab still picks up 84%
    with sight; after two or three more it picks up 26 to 53%. `wide_b2` is the one run that does both (94% seen, 96% blind).
13. **My predictions.** Of the 62 scored in 0108, 41 were right and 21 wrong (two more could not be tested as
    written). The wrong ones cluster: I took one seed's result for the method's (three times), expected training on
    to cost when it was the largest gain (three times), wrote about picking up when the loss was in holding (three
    times), and named the claw as the cause of the drops when it was the late readings. The last wave's seven right ones were
    each given 50 to 60%.

## What the build needs

- **Two numbers measured on each robot**: the lens's height over the floor while it walks, and metres walked per
  metre asked at a crawl. A ruler and a tape.
- **A servo on a bench**: torque and speed under load. It decides whether the walk needs retraining at all, and
  replaces the guessed ranges.
- **How late the servo bus reads positions**, measured on the board. It is what the hold depends on; a stronger
  claw servo would not help it.
- **The robot's weight**, and photos of real floors from the lens's height for the detector (0106).
- The camera can stay level. Tilted down to see the grab it would be worth a few points of pick-up at most.

## Mistakes I made, and what catches them now

- The first three walk-up runs had no predictions written first (said in 0110). The rule stands: the note before
  the run.
- "GPU hours used" in my reports until 20:20 UTC counted busy hours only. The instance is billed by the clock.
- The GPU sat idle 10 to 30 minutes after five of the six waves, about 2.3 hours in all: a check every 2.5 hours for
  waves of 2.0 to 2.4. A queue should carry its own next wave where the choice does not depend on the results.
- Two copies to Drive reported "0 mismatched" and were incomplete. `verify_run.py` caught both; only its COMPLETE
  counts.

## Not known

- Everything about the real servos, the real camera on real floors, and the detector's speed on the board.
- The item is a point during the walk-up: a foot can pass through it. The arm is held still during the walk.
- Which robot is told the grip point in place of the remembered place is decided by the true distance to the item.
- A delay between policy and servos, foot grip and zero offsets are not in the grab's off-model robots.
- The carry (walking with the item) was not touched: it has met neither the blind grab's hold nor an off-model robot.

## The last wave

22:50 to 00:05 UTC (0114; results in 0108's last section). Seven of its eight predictions were right.

- **The off-model grab repeats.** Three runs hold 89, 89 and 90% to the end on off-model robots, and the whole
  chain with both halves off-model picks up 87 to 89% and holds 82 to 86%. The keeper stays `reach_real_d`.
- **Which robots drop: the ones whose joint readings come late.** Not the weak claw, the weak legs or the heavy
  body. The one prediction that was wrong said the claw.
- **The kept sit needs nothing**: 99.2% and up on off-model robots without ever having met one.

## Every run of the session

30 runs, 1,000 updates each unless said, one seed each unless said. Every one is on the GPU and, verified
COMPLETE, on Drive under `Autonomous-Robotics/runs/<walk|sit|grab>/<run>/`. "Blind" numbers are picked up with the
remembered place up to 30 mm off; "both off-model" is the whole chain, picked up / held to the end.

| Run | From | What it tried | What it showed |
|---|---|---|---|
| `2026-12-17_07-46-06_walk_heavy_a` | walk C | A heavier body in training | 674 of 736 on off-model robots (walk C: 669). Not kept. |
| `2026-12-17_07-46-33_walk_motors_a` | walk C | Weaker, slower servos in training | 703. Seed 1 of two. Not kept. |
| `2026-12-17_08-20-47_walk_real_a` | walk C | All the off-model ranges at once | 703, and 676 of 736 on the model robot: it gives up 0.8 mph. Not kept. |
| `2026-12-17_08-23-17_walk_sensing_a` | walk C | Wrong gyro and tilt, late joint readings | 674; stands worse than walk C. Not kept. |
| `2026-12-17_10-23-17_walk_c_on_a` | walk C | The control: walk C's own task, 1,000 more | 663, and 47 slow commands lost. Training on is a change. |
| `2026-12-17_11-29-14_walk_motors_b` | walk C | `walk_motors_a` again, seed 2 | 676. The gain is 7 to 34 tries by seed. |
| `2026-12-17_09-00-05_sit_close_held_a` | `sit_tidy_a2` (live) | The claw stopped by an item in 7 tries of 10 | Stands 99.8 to 100%. **Kept.** |
| `2026-12-17_11-07-41_sit_close_held_b` | `sit_tidy_a2` | The same, seed 2 | 99.7 to 100%: the seeds agree. |
| `2026-12-17_22-54-39_sit_close_held_real_a` | `sit_close_held_a` | Off-model robots in training | 99.8% and up; the kept sit already has 99.2%. Not needed. |
| `2026-12-17_09-00-22_grab_site_blind_a` | `grab_site_b` (live), 1,500 updates | Told only where the item was at the start | 92% blind (the live grab: 22%). Seed 1. |
| `2026-12-17_10-20-49_grab_site_blind_b` | `grab_site_b`, 1,500 | The same, seed 2 | 82%. |
| `2026-12-17_12-49-44_grab_site_blind_c` | `grab_site_b`, 1,500 | The same, seed 3 | 86%. |
| `2026-12-17_14-11-53_grab_site_blind_a2` | `blind_a` | The control: 1,000 more of its own task | 91%, and drops in 20% of tries (a: 5%). |
| `2026-12-17_11-29-56_grab_site_blind_wide_a` | `blind_a` | The place up to 50 mm off | 90%, 81% at 60 mm; drops 11 to 12%. |
| `2026-12-17_12-49-44_grab_site_blind_wide_b` | `blind_b` | The same, from seed 2 | 91%, 80% at 80 mm. Best of its wave. |
| `2026-12-17_13-50-49_grab_site_blind_wide_c` | `grab_site_b`, 1,500 | Wide in one step | 80%, knocked away in 15%. Worse than two steps. |
| `2026-12-17_15-22-28_grab_site_blind_wide_d` | `blind_c` | Wide, from seed 3 | 87%: the second step repeats. |
| `2026-12-17_16-22-37_grab_site_blind_wide_b2` | `wide_b` | The control: 1,000 more wide | 96% blind, 94% seen. **Kept for a camera that sees the item.** |
| `2026-12-17_15-21-52_grab_site_blind_approach_a` | `wide_b` | The error the walk-up leaves (50 / 40 / 20 mm) | 97% blind, 70% seen; 98% after the model robot's walk-up, 77% after off-model ones. |
| `2026-12-17_16-23-23_grab_site_blind_approach_b` | `wide_a` | The same, other lineage | 91%, knocked away in 8%. |
| `2026-12-17_17-51-17_grab_site_blind_reach_a` | `wide_b2` | The item 110 to 210 mm ahead, 55 mm to the side | 96% in the reach test; 86% after off-model walk-ups. |
| `2026-12-17_17-52-27_grab_site_blind_wide_b3` | `wide_b2` | The control | 87% after off-model walk-ups: no worse than `reach_a`. |
| `2026-12-17_18-49-17_grab_site_blind_reach_d` | `wide_d` | The reach task, d's lineage | 93% after off-model walk-ups (parent: 57%). On off-model robots it holds 73%. |
| `2026-12-17_18-50-36_grab_site_blind_wide_d2` | `wide_d` | Its control | 82%. |
| `2026-12-17_21-20-39_grab_site_blind_reach_d2` | `reach_d` | The control of the off-model step | Holds 78% on off-model robots. |
| `2026-12-17_20-24-08_grab_site_blind_reach_e` | `wide_d` | `reach_d`'s step, seed 2 | 90% after off-model walk-ups; falls in 8 to 14%. |
| `2026-12-17_20-21-54_grab_site_blind_reach_real_d` | `reach_d` | Off-model robots in training | Holds 89% on off-model robots; both off-model 89 / 86. **Kept: the blind grab.** |
| `2026-12-17_21-22-42_grab_site_blind_reach_real_a` | `reach_a` | The same, other lineage | Holds 89%; both off-model 87 / 81. |
| `2026-12-17_22-50-54_grab_site_blind_reach_real_d_b` | `reach_d` | `reach_real_d` again, seed 2 | Holds 89%; both off-model 87 / 82. |
| `2026-12-17_23-23-52_grab_site_blind_reach_real_e` | `reach_e` | The same from the other parent | Holds 90%; both off-model 88 / 85; drops least. As good as the kept one. |

Tests with no run of their own are on Drive under `Autonomous-Robotics/runs/dev/`: `2026-12-17_session_c_c1` (the
live grab blind, the live sit with the claw stopped), `..._c3` (the walk-up), `..._c4` (the walk-up's stops and the
grab from them), `..._c7` (which robots drop, the kept sit on off-model robots).

## The notes

| Note | What it is |
|---|---|
| 0107 | Predictions: a walk, a sit and a grab for the robot that is being built; the second wave added to it. |
| 0108 | Results of every wave, in dated sections, with each note's predictions scored. |
| 0109 | Predictions: a third seed of the blind grab, a control, the wide one twice more. |
| 0110 | Results: walking up to an item by a simulated detector; 64 mm short until the robot knows its height and pace. |
| 0111 | Predictions: the blind grab with the error the walk-up leaves, and the walk and the grab end to end. |
| 0112 | Predictions: the blind grab where the walk really leaves the item. |
| 0113 | Predictions: the grab on a robot that is not the model, and whether the best run repeats. |
| 0114 | Predictions: the off-model grab twice more, which robots drop, the sit on off-model robots. |

The detector the walk-up simulates is 0105 and 0106 (16 December, before this session).

## Recordings and clips

Every clip is drawn from recorded tries (`episodes.json` and `poses.npz`, 50 poses a second), with
`tools/render.py --look isaaclab`. The recordings are what to keep: any clip can be made again from them, from any
camera. Six clips were rendered for the owner and are on Drive under
`Autonomous-Robotics/runs/dev/2026-12-17_session_c_clips/`.

| Clip | What it shows | Recorded tries it is drawn from |
|---|---|---|
| `2026-12-17_blind_grab_old_vs_new.mp4` | The live grab and `grab_site_blind_a`, both blind, on a 1 in cube, a pen and a toy block | `runs/dev/2026-12-17_session_c_c1/grab_kept/blind_003`, `runs/grab/2026-12-17_09-00-22_grab_site_blind_a/scorbi/grab/blind_003`, tries 9, 47, 34 |
| `2026-12-17_sit_claw_open_old_vs_new.mp4` | Stand, sit, stand with the claw held open: the live sit goes down again, `sit_close_held_a` stands | `.../session_c_c1/sit_kept/claw_block`, `runs/sit/2026-12-17_09-00-05_sit_close_held_a/scorbi/sit/claw_block`, try 0 |
| `2026-12-18_walk_up_before_vs_after.mp4` | Walk C walks up to a 1 in cube by a simulated camera: with the model's numbers it stops 1.9 in short, with its measured height and pace 0.4 in off | `.../session_c_c3/approach_nominal`, `approach_fitted`, try 9 |
| `2026-12-18_off_model_hold_before_vs_after.mp4` | The same off-model robot and item, blind: `reach_d` drops it, `reach_real_d` holds it | `runs/grab/<reach_d>/scorbi/grab/real_reach`, `runs/grab/<reach_real_d>/scorbi/grab/real_reach`, tries 5 and 13 |
| `2026-12-18_walk_up_then_blind_grab.mp4` | An off-model robot's walk-up, then the kept blind grab from a walk-up stop. Two recorded tries one after the other, not one try | `.../session_c_c3/approach_fitted_real` try 1; `.../session_c_c4/e2e_grab_site_blind_reach_real_d_fitted_real_walk` try 8 |
| `2026-12-18_sit_off_model.mp4` | The kept sit on two off-model robots, one starting on its feet and one let go on its side | `.../session_c_c7/sit_kept/real_claw_free`, tries 0 and 3 |

Good for a video about learning, not yet rendered: the item knocked away by the live grab when blind
(`session_c_c1/grab_kept/blind_003`: about a third of tries), and the other drops of `reach_d` on off-model robots
(`real_reach`, the rows with `dropped`). There is no recording of the walk's tolerance
test or of a whole walk-up and grab in one try: those are numbers only.

## How to pick this up

Branch `session-2026-12-c` of leoi137/Scorbi. Tasks: `scorbi_lab/real.py` (off-model robots for walk, grab and
sit), `grab.py` from `Scorbi-Grab-Site-Blind` on, `sit.py` `Scorbi-Sit-Tidy-Close-Held`. Tests: `evaluate.py
--as_trained`, `check_grab.py --contacts sight=a/s/u`, `--from_approach`, `--by_robot`, `check_sit.py --claw_stop`,
`check_approach.py`. The queue scripts of each wave are `q_c1.sh` to `q_c7.sh` in the training orb's backup folder.
