# 0078 · The sit on the website's contacts, and a stand that ends in the walk's stance: two runs; predictions

10 December 2026, 14:30 UTC. Instance 64350780. GPU hours of session 2026-12-b: 4.4 of 42. `carry_gate_a` and
`carry_gate_site_a` (0077) are training.

## Why: the website's own test of `sit_a` (website thread, about 14:20 UTC)

32 tries a line, the sit network also serving as the get-up. On the pyramidal cone it trained on, every line passes
(32 of 32; get-up 32, 32, 32). On the website's contacts (elliptic cone, impratio 100):

- sit and stand 31 of 32; sit, then told to walk: stood every time, and in 3 of 32 the walk stepped in place;
- **stand-ups that end more than 0.1 rad from the walk's stance: 14 and 15 of 32** (none on pyramidal). The rear right
  hip is turned 0.17 to 0.28 rad, the rear right knee 0.29 to 0.34 rad straighter. From such a stance the walk took
  over 2 s to cover 0.25 m in 12 of 22 tries, against 3 of 58 from an even one;
- get-up from the back, left, right: 32, 28, 32 of 32;
- it sits 0.12 s after being told and stands in 0.08 to 0.14 s; the fastest leg joint reaches 9 to 14 rad/s (the
  servo: 9.6; the website's scripted sit: 13.5 to 14).

It does not ship. The grabs were trained on the website's contacts; the sit, as the get-up it came from, was not.

## What is new

- `Scorbi-Sit-Site`: `Scorbi-Sit` on the elliptic cone with impratio 100. Nothing else.
- `Scorbi-Sit-Site-Stance`: and 3 a second, told to stand and standing, for the leg joint furthest from the walk's
  stance, as a bell 0.1 rad wide (`stance_close`). The get-up's `in_stance` is too wide to see 0.3 rad on two joints.
- `check_sit.py` takes `--cone` and `--impratio`, and gives for each phase the leg joint furthest from the walk's
  stance over the last second, the share of robots within 0.1 rad, and the fastest joint in the whole phase.
- `sit_b` (0077), the second seed on the pyramidal cone, is cancelled before it started: it would repeat `sit_a`.

## On lane 1, after `carry_gate_a` and its test

1. `sit_a` tested again here on both cones with the new measures (does this simulator, at 5 ms steps, show what the
   website shows at 2 ms?).
2. **H. `sit_site_a`:** `Scorbi-Sit-Site`, 1,500 updates from `getup_self_a` at 1,500, noise 0.3, seed 1. `sit_a` with the contacts changed.
3. **I. `sit_stance_a`:** `Scorbi-Sit-Site-Stance`, the same. H with the reward added.

| Prediction | How sure |
|---|---|
| `sit_a` on the elliptic cone in this simulator: under 80% of stand-ups end within 0.1 rad of the stance (it shows here too). | 50% |
| H: every sit and stand at 95% or more on the elliptic cone. | 70% |
| H: 90% or more of stand-ups end within 0.1 rad of the stance. | 45% |
| I: 95% or more end within 0.1 rad, and every sit and stand is at 95% or more. | 60% |
| H and I still have a joint over the servo's 9.6 rad/s in more than half of the stand-ups (nothing here slows them). | 75% |

**What would count as wrong.** `sit_a` stands even on the elliptic cone here: then this simulator does not show the
website's fault, H cannot be trusted to fix it, and only the website's test decides between H and I. I stops sitting:
the stance pays too much beside the sit.

## First result (15:40 UTC): `sit_a` tested here on both cones

1,024 tries, update 1,500, this simulator (5 ms steps), with the new measures.

| | Elliptic, impratio 100 | Pyramidal |
|---|---|---|
| Every sit and stand held | 99.9 to 100% | 99.9 to 100% |
| Stand-ups ending within 0.1 rad of the walk's stance | **100%** (furthest leg joint 0.044 rad on average) | 100% (0.038 rad) |
| Fastest joint in a stand-up, mean | 9.5 rad/s | 9.4 rad/s |
| Fastest joint in a sit, mean | 8.4 to 8.8 rad/s | 8.4 to 8.5 rad/s |

**Prediction 1 (it shows here too, 50%): wrong.** This simulator does not show the website's lopsided stand-up, on
either cone. So, as written above, H and I cannot be judged here; only the website's test decides. One difference to
chase: here no joint passes 9.5 rad/s, because the servo model stops at its 9.6 rad/s; the website measured 9 to 14
rad/s on the same network. If the website's servos are not held to 9.6 rad/s, its legs arrive faster than anything the
network was trained with. Asked of the website thread.

## The website's answer (about 15:55 UTC), and what it changes

- The speed guess is wrong. Neither simulator holds a joint to 9.6 rad/s (`ladder.py` says so itself). The 9.5 rad/s
  here is read every 20 ms control step; the website reads the same stand-up at 12.0 rad/s every 2 ms step and 9.2
  rad/s every 20 ms. On the website, clipping the joints, 5 ms steps and floor friction 1.0 each leave the fault.
- **The difference is when the stance is read.** `check_sit.py` reads it over the last second of a stand. The website
  reads it when the walk takes the legs, 0.3 s after the robot stands. There `sit_a` straightens slowly: 35 of 80 over
  0.1 rad at 0.3 s, 24 at 1 s, 20 at 2 s, 7 at 4 s; its median from 0.6 s on is the 0.045 rad read here.
- `sit_stance_a` (I) is skipped before it started. `stance_close` does pay from the first step of standing, but
  evenly, and nothing here measured the first half second. 0080 replaces it. `sit_site_a` (H) runs on.

