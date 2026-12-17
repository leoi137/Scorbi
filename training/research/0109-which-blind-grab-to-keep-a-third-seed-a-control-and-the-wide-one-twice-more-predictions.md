# 0109 · Which blind grab to keep: a third seed, a control, and the wide one twice more; predictions

17 December 2026, 12:55 UTC. Instance 64350780. Session 2026-12-c: 5.2 of 30 GPU hours used. Written after the
second wave (0107, added 10:20 UTC) was read and before any of these runs; its results go into 0108.

## Why

The second wave left the sit settled (two seeds agree) and the walk without a keeper (walk C stays; 0108). The grab
is open in three ways:

- **Two seeds disagree.** At 30/15/10 mm `grab_site_blind_a` picks up 91.7% and `grab_site_blind_b` 81.7%; b knocks
  the item away in 9.0% of tries, a in 2.6%.
- **The wide one takes more error and drops more.** `grab_site_blind_wide_a` picks up 80.8% at 60/30/10 mm (a: 70.4%)
  and 72.9% at 80/40/10 (a: 58.2%), and is within 1.4 points of a at 30/15/10. It drops 11 to 12% of what it picks up
  at every error; a drops 5%. It had 1,000 updates more than a, and the walk's control (0108) showed that 1,000 more
  updates change a network by themselves. No run trained a on in its own task.
- **Whether wide needs two steps** (blind, then wide) is not known.

## Runs

Code `9f90b0b` in `/workspace/Scorbi_c2`, unchanged: both tasks have trained there. 4,096 robots.

| Run | Task | From | Updates | Seed |
|---|---|---|---|---|
| `grab_site_blind_c` | `Scorbi-Grab-Site-Blind` | `grab_site_b` at 1,500, noise 0.2 | 1,500 | 3 |
| `grab_site_blind_a2` | `Scorbi-Grab-Site-Blind` | `grab_site_blind_a` at 1,500 | 1,000 | 1 |
| `grab_site_blind_wide_b` | `Scorbi-Grab-Site-Blind-Wide` | `grab_site_blind_b` at 1,500 | 1,000 | 1 |
| `grab_site_blind_wide_c` | `Scorbi-Grab-Site-Blind-Wide` | `grab_site_b` at 1,500, noise 0.2 | 1,500 | 1 |

`grab_site_blind_a2` is the control for `grab_site_blind_wide_a`. Each is tested on both ladders (0/0/0 to 80/40/10 mm)
and with sight on every step. About 4 GPU hours in two lanes.

## Predictions

| Prediction | How sure |
|---|---|
| `grab_site_blind_c` picks up 85% or more at 30/15/10 mm. | 50% |
| `grab_site_blind_a2` picks up within 3 points of a (91.7%) at 30/15/10 mm. | 60% |
| `grab_site_blind_a2` drops 8% or more at 30/15/10 mm (the wide one's dropping comes with more updates, not with the error). | 40% |
| `grab_site_blind_a2` picks up 5 points fewer than the wide one (80.8%) at 60/30/10 mm, or fewer still. | 70% |
| `grab_site_blind_wide_b` picks up 88% or more at 30/15/10 mm (wide training repairs the worse seed). | 50% |
| `grab_site_blind_wide_b` picks up 75% or more at 60/30/10 mm. | 55% |
| `grab_site_blind_wide_c` (one step) picks up within 3 points of the wide one (90.3%) at 30/15/10 mm. | 50% |

**What would count as wrong.** If c is as low as b, a was the lucky seed and a blind grab is an 80% grab, not a 90%
one. If the control drops as the wide one does, more updates are the cause and the keeper is chosen at an earlier
checkpoint. How far off the remembered place is in truth is still a guess: the simulated approach is what measures
it, and it decides between a narrow and a wide grab.
