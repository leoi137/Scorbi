# 0097 · The website measured W4: it stalls at a crawl and rests on four feet only in training's cone; a test that sees both; one run; predictions

11 December 2026, 14:25 UTC. Instance 64350780. GPU hours of session 2026-12-b: 28.3 of 42.

## What the website measured (about 14:05 UTC; W4 = `rough_rest2_rare_a` at 1,500; nothing shipped)

- **It fails the website's full test.** S 31 of 32 and Shift+W 30 of 32: where the bumper at the door frame cut the
  command to 0.05 to 0.058 m/s, W4 stood on four feet for 20 s. Told 0.027 m/s forward it does not step (the live
  walk goes 0.017); at 0.045, 2 tries of 8 stall; from 0.063 it matches. Sidestep: nothing at 0.018 and 0.030 m/s.
  The website's touch joystick asks a phone visitor's light push for 0.02 to 0.04 m/s.
- **Its four-footed rest is mostly training's friction cone.** Stopped after a key, stand at rest off: four feet at
  3 s in 74 of 192 stops in the website's cone (elliptic, impratio 100; the live walk 5), 120 by 8 s; in training's
  cone (pyramidal, impratio 1) 186 of 192. The rear right foot stays 8 to 24 mm up, the live walk's own stop. Its
  guess: W4 settles by letting loaded feet creep, which the elliptic cone does not let them do, and the built robot
  may be nearer the website than training in this.
- With the stand at rest on, as live: 178 of 192 against the live walk's 175. Its read: not worth swapping.

**0094 and 0095 were wrong to call W4 a walk that rests on four feet.** It rests on four feet when it is told to
stand from the stance, in the cone it trained in. Both of my tests did exactly that and nothing else: the stand
command starts in the stance, and the flat test runs in the pyramidal cone. The third time today a test of mine had
no line for the thing that mattered (0091 the look of a stand and a sit; 0093 two networks handing over in a fall).

## A test that sees both, and what it says of the two walks (in my simulator, 14:10 to 14:20 UTC)

New: task `Scorbi-Velocity-Flat-Remote-SiteContacts` (the flat test's world in the website's cone) and
`evaluate.py --stop_at 10` (every command walked for 10 s, then told to stand for 10 s). `q_site28.sh look` and
`stop`, read by `read_site.py` and `read_stop.py`. 32 tries a command.

| In the website's cone | Live walk (`rough_keep_plain_a` 4,000) | W4 |
|---|---|---|
| Told to stand from the stance: four feet down | 0 of 32 | 32 of 32 |
| Stopped after 12 commands: four feet down 3 s after, of 384 | **0** | **112** |
| the same over the last 5 of the 10 s | 0 | 236 |
| Told 0.02 m/s forward | stands (0.001 m/s) | stands |
| Told 0.03 m/s | 0.021 m/s, 12 of 32 pass | **stands, 0 of 32** |
| Told 0.045 m/s | 32 of 32 | 30 of 32 |
| Told 0.06 m/s | 32 | 32 |
| Forward 0.7 mph | 0.28 m/s, passes | 0.26, drifts off course, 0 of 32 |
| Forward 0.8 mph | 0.28, off course, 0 of 32 | 0.28, off course, 0 of 32 |

- **My simulator now sees what the website saw**: 112 of 384 (29%) against its 74 of 192 (39%) at 3 s, 61% against
  62% later; the crawl stalls at the same speeds. By the command walked before the stop, W4 rests on four feet after
  a slow forward walk or a right turn (24 to 28 of 32) and never after a backward walk or a left turn.
- **Under 0.03 m/s the live walk stalls too.** Training never told a walk less than 0.06 m/s (`min_speed`), and the
  tracking reward is 0.075 m/s wide: standing still earns 93% of it at 0.02 m/s. W4's reward at rest widened the gap.
- In this cone both walks drift off course at 0.8 mph, and W4 at 0.7 mph; the website's own Shift+W runs at 83 and
  90% of the asked speed.

## What is new for training

- `share_of_asked_speed`: told to walk, 0.5 a second times the body's speed along the asked direction as a share of
  the asked speed, 0 to 1. The same pay for half of 0.02 m/s as for half of 0.4.
- Task `Scorbi-Velocity-Flat-Remote-Rest2-Site`: the **flat** remote task in the website's cone, Rest2-Rare's rewards
  at rest, commands down to 0.02 m/s, and `share_of_asked_speed`. The critic is the rough task's.
- **The rough task does not run in this cone**: `Scorbi-Velocity-Rough` with the elliptic cone and impratio 100
  stopped before its first update with "Warp CUDA error 700: an illegal memory access" and hung holding 4.5 GB; I
  killed it (the two runs beside it went on). Not looked into. So this run leaves the house ground for 1,500 updates.

## Run

**W9. `flat_rest2_site_a`**: from W4 at 1,500, that task, 1,500 updates, seed 1. Flat test at 500, 1,000 and 1,500;
house ground, and the look and the stop in the website's cone, at 1,500. 5 updates trained with 512 robots.

| Prediction | How sure |
|---|---|
| W9 stopped in the website's cone: four feet down 3 s after in 300 of 384 or more (W4: 112). | 50% |
| W9 told 0.03 m/s walks (24 of 32 or more pass; the live walk 12, W4 0). | 55% |
| W9 told 0.02 m/s walks (16 of 32 or more). | 35% |
| W9 at 1,500 passes the whole flat test in training's cone. | 45% |
| W9 on the house ground falls more than W4's 846 of 4,096, by 100 or more. | 60% |

**What would count as wrong.** Rest in the cone and no walk left on the house ground: then the two are to be trained
in turns, or the rough task is to be made to run in this cone, which is the real repair. Still three feet after a
stop: then it is not the cone but the stop itself (a foot caught in the air when the command ends), and the reward is
to be paid in the seconds after a command ends, which this task does only for the tenth told to stand.

## Result, 11 December 15:40 UTC: W9 rests on four feet after every stop, in the website's cone

`2026-12-11_14-54-55_flat_rest2_site_a`. It trained in 35 minutes alone on the GPU.

| | Live walk | W4 | W9 at 1,500 |
|---|---|---|---|
| **Stopped after 12 commands in the website's cone: four feet down 3 s after, of 384** | 0 | 112 | **384** |
| over the last 5 of the 10 s | 0 | 236 | 384 |
| Told to stand from the stance, in either cone, shoved or not | 0 of 32 | 32 | 32 |
| Flat test in training's cone, of 736 (W9 at 500 / 1,000 / 1,500) | 736 | 736 | 736 / 736 / 736 |
| The same commands in the website's cone, of 288 | 253 | 224 | **288** |
| Forward 0.8 mph (0.36 m/s): got, training's cone / the website's | 0.33 / 0.28 off course | 0.32 / 0.28 off course | **0.36 / 0.35** |
| Backward 0.7 mph: got | 0.27 | 0.23 | 0.29 |
| Told 0.02 m/s in the website's cone | stands | stands | stands, 0 of 32 |
| Told 0.03 m/s | 12 of 32 walk | 0 | 17 of 32 |
| Told 0.045 m/s | 32, at 0.043 | 30 | 32, at 0.056 |
| House ground: falls of 4,096 in 20 s, mean speed told 0.18 | 846, 0.161 | 846, 0.149 | **750**, 0.145 |
| Feet's shares apart at 0.06 / 0.12 m/s | 0.45 / 0.21 | 0.41 / 0.28 | 0.24 / 0.18 |
| Body at rest | 62.2 mm | 63.8 mm | 63.1 mm |

| Prediction | How sure | Result |
|---|---|---|
| Stopped in the website's cone: four feet in 300 of 384 or more. | 50% | **Right.** 384 of 384, after every command. |
| Told 0.03 m/s: 24 of 32 or more walk. | 55% | **Wrong.** 17. |
| Told 0.02 m/s: 16 of 32 or more. | 35% | **Wrong.** None. |
| The whole flat test at 1,500. | 45% | **Right**, at all three points and in both cones. |
| House ground: 100 falls or more over W4's 846. | 60% | **Wrong.** 750: fewer than W4 and than the live walk, after 1,500 updates off it. |

- **In my tests W9 is better than the live walk on every line but the body's speed on the house ground** (10% slower)
  **and no worse at a crawl.** It rests on four feet after every stop in the cone the website runs, walks its fast
  commands straight there (the live walk drifts off course at 0.8 mph in that cone), and its feet share a slow walk
  more evenly than any walk today, without being asked: training in the cone that holds a foot did what three runs
  of `uneven_feet` did not.
- **The crawl is half mended**: 0.045 m/s walks (where the website's bumper stalled W4), 0.03 m/s walks in half the
  tries, 0.02 m/s in none. The sidestep at a crawl is not in my sweep; the website's test has it.
- It still rests 10 mm under the stance.
- One seed. My tests have been wrong about a walk three times today; the website's test decides. Sent for measurement.
