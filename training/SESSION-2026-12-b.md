# Training session 2026-12-b: a walk for the website, a tidy sit, and a climb out of a pit

Scorbi v0.8, simulated only. One rented RTX 5060 Ti (vast.ai instance 64350780), Isaac Lab on Newton, from
10 December 2026 10:05 UTC to 12 December 04:05 UTC: 42 GPU hours. This page is the summary; every number in it
comes from a numbered note in [`research/`](research/), which is the record. Notes 0074 to 0104 are this session's.

**State of this page:** final, written 12 December 2026 at 03:40 UTC, 41.6 of 42 GPU hours. Nothing is running; the
GPU has been idle since 02:46 UTC. The second day (notes 0095 to 0104) is told here in full. The first day (0074 to
0094: the grab on the website's items, the carry as one network, sit and stand up, the first walks that rest) is
only summarised; read those notes for it.

Nothing here is a product claim. The robot has not been built. Motors give the model's 1.18 N m.

## What is live on the website (myautonomylab.com) from this session

| What | Run and checkpoint | sha256 starts | Live since | The website's own test |
|---|---|---|---|---|
| Walk ("walk C") | `2026-12-11_20-30-41_flat_rest2_site_crawl2_calm_exact_b`, 1,000 | `c75339e6cab6e138` | 11 Dec 22:44 UTC, website commit 9fe2f71 | Every walk key 32 of 32, no falls; W 95%, S 105%, A 106%, D 107%, Q 105%, E 114% of the asked; 177 of 192 stops end on four feet |
| Sit and stand up | `2026-12-11_07-40-58_sit_tidy_a2`, 1,000 | `5480b07019c62815` | the same | Sit 32 of 32 at 29 mm; get-up 32, 32, 31 of 32 from the back, left, right |

The idle stand is on (website commits 15405f9, 8375f0f); since b459ca7 (11 Dec 23:43 UTC) it waits while the claw
holds an item. Grab, carry and drop are scripted on the website; no grab or carry network is live.

## Kept, not live

| What | Run and checkpoint | sha256 starts | Why kept |
|---|---|---|---|
| Out of a pit | `2026-12-11_23-58-38_rough_pit_a`, 4,500 (and 3,500: `def7dd766eee29bc`) | `d39239b3f0c4d990` | Climbs out of three 37.5 mm steps (0104). A specialist: forward only, no flat test. |
| Walk B | `2026-12-11_18-26-35_flat_rest2_site_crawl2_calm_a2`, 1,000 | `45dbaac46e2268d1` | C's parent. Walks all 16 slow commands, over the asked speed (0099, 0101). |
| W9 | `2026-12-11_14-54-55_flat_rest2_site_a`, 1,500 | `29bb8792e79ebc1a` | The first walk that rests on four feet after every stop in the website's contacts (0097). |
| Fewest falls | `2026-12-11_22-28-36_flat_rest2_site_crawl2_calm_exact_a3`, 1,000 | `c57aaa7fdae2c2b9` | 506 falls on the house ground (C: 715, the walk before: 846); fails one flat test (0102). |
| Carry on walk C | `2026-12-11_23-38-24_carry_match_c_a`, 1,000 | `28c649e1a3babe5f` | Keeps the item 82.7% over 10 s, 60.8% over 20 s (0103). A test result, not a skill. |

## What was learned

1. **The website's test decides.** My tests passed four things the site failed: the look of the stand and the sit,
   the hand-over in a fall, the rest after a stop, and a walk that stood still at a door frame. Each time a network
   met something on the site it had never been given in training (0093, 0097, 0099, 0102).
2. **A walk rests on four feet when it is paid for the share its least loaded foot carries at rest**, in the
   website's friction cone. It repeats on a second seed (0095 to 0098).
3. **A walk stands still at commands it was never given.** One command in five as a crawl in any direction or a
   slow turn took 4 of 16 slow commands to 13 to 16 (0099).
4. **Paid for "the asked speed or more", a walk runs over it**; paid most at the asked speed, the overshoot halves
   in 1,000 updates and nothing else is lost (0101). Trained on, it gives the slowest commands back (0102); asking
   for them more often keeps them and loosens the speed (0103). That trade is open.
5. **The carry is not a matter of the walk**: 82 to 87% kept over 10 s on three walks, and turns lose the item on
   each (0096, 0098, 0103).
6. **A network that reads an input acts on it.** The sit network's stand folded the legs when the claw was held open
   by the block: it had only seen the claw shut (0102, the website orb's finding).
7. **Steps are a matter of practice.** A walk trained on nothing but steps leaves a 30 mm pit after 1,000 updates
   and a 38 mm pit after 3,500, blind, where 40 runs on the mixed house ground never left one over 26 mm (0104).
8. Closed this session: standing 20% of the time; the `uneven_feet` cost; `paired_steps` as a touch-up for longer
   steps (0100); the two near-the-asked terms at 4 a second (0102).

## Mistakes I made, and what catches them now

- **"Verified" from "0 mismatched".** A copy that broke off left a run with 30 of 90 files on Drive. `pull_run2.sh`
  now ends with `verify_run.py`, which compares against the GPU's own file list; it caught three more broken copies.
- **Queue scripts written through ssh inside single quotes** lost their own quotes; the GPU stood idle 48 minutes.
  Scripts are written in the orb and copied.
- **Two house tests at once**, and a house test beside three trainings, stop with a Warp CUDA error 700.
  `run_rough.sh` takes a lock; a house test needs 7.4 GB free.
- **Runs that finished early left the GPU idle** before four checks (16 to 29 minutes each). Each lane now queues
  its own continuation.
- **I told the owner the robot lay down because of the arm's pose and the new sit.** It was the claw's angle and
  as old as the idle stand. I had read the code and not run it.
- A command range the sampler refuses cost the pit run's first trial two minutes.

## Not known

- Whether walk C's holes close without losing the rest: a left sidestep at 0.03 m/s, a right turn of 0.10 rad/s
  from standing, and a right turn of 1.0 rad/s from its own rest stance on the rug (why the idle stand stays on).
- Whether the walk looks fluid to the owner. The website measures C's legs as calm as the old walk's at W and 25%
  harder at Shift+W; steps are still under 0.1 s in the air.
- Whether the house walk can learn the pits without losing the other ground. The pit run is one seed and one
  recorded robot a level; over all robots in the deepest pits it moves at half the speed told.
- A carry that keeps the item through turns; a grab network on the website; anything on a built robot, carpet or
  with the camera.

## What the next session starts with

1. Walk: from C, the share of the asked speed back under 0.03 m/s only, with right turns from rest in the commands;
   the website's dead-zone test and its D line with the idle stand off decide.
2. Sit and stand: trained with the claw open and an item in it, and the arm in any pose.
3. Terrain: the pit run's recipe (one piece, started high) for the other pieces the house walk loses, then the
   pieces back together; a policy that is given the ground scan.
4. Carry: trained with its walk, not on a frozen one, with turns asked for more often.

## How to pick this up

- Code: this repository; tasks in `training/scorbi_lab/` (`rough.py` holds every walk task of the session).
- Runs: Google Drive, `Autonomous-Robotics/runs/{walk,carry,sit,grab,getup}/<run folder>`, each verified against the
  GPU's file list. Rows: the Supabase orb writes them from the same folders.
- Tests: `tools/evaluate.py --stop_at 10`, `--crawl`; `tools/check_terrain.py --kind house`; `tools/check_carry.py`.
- The GPU's disk goes with the instance. Everything named on this page is on Drive.
