#!/usr/bin/env python3
"""Walk up to an item by what a camera would say, and measure how wrong the remembered place is when the grab starts (research 0110).

    cd /workspace/isaaclab && uv run python $T/check_approach.py --run <a walk's run> --iteration 1000 --out /workspace/logs/approach_x.json

No training. Each robot has an item on the floor 0.4 to 1.2 m ahead, up to 25 degrees to either side. The item is a
point: nothing can touch it. A detector is simulated from the lens's true pose (vision/render_items.py: 70 mm ahead of
the body's origin, 31.5 mm over it, level, 62.6 by 49 degrees):

  frames     10 a second, each 0.1 to 0.2 s late (fixed for a robot), 2 in 10 lost
  in view    only when the item's foot is inside the picture: never nearer than about 230 mm from the lens
  bearing    right to within `--bearing_deg`
  distance   from how far under the horizon the item's foot is, taking the lens to be level and 105 mm up; that angle
             is off by up to `--tilt_deg` for the whole try (a mount out of true) and `--jitter_deg` more on each frame

The robot keeps one believed place of the item in its body's frame. A frame replaces it; between frames, and for the
whole blind end of the walk, it is moved by the speeds the robot ASKED for (it has no odometry). A frame that arrives
late is moved the same way over its delay. A hand-written controller turns to the item, walks to it, and stops when
the believed place is `--stop_ahead` ahead of the body's origin: the middle of the grab's start box.

Measured 1 s after the stop: where the item is in the body's frame, and where it is believed to be. The difference
is what `Scorbi-Grab-Site-Blind` calls the sight error.
"""
import argparse
import contextlib
import json
import math
import os
import sys

import warp as wp

wp.config.enable_backward = False

import numpy as np  # noqa: E402
import torch  # noqa: E402

from isaaclab.app import add_launcher_args, launch_simulation  # noqa: E402

import isaaclab_tasks  # noqa: E402,F401
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper  # noqa: E402
from isaaclab_tasks.utils import resolve_task_config, setup_preset_cli  # noqa: E402

import scorbi_lab  # noqa: E402,F401
from scorbi_lab.robot import JOINTS, STAND_HEIGHT  # noqa: E402

LENS = (0.070, 0.0, 0.0315)  # in the base frame [m] (vision/render_items.py)
FOV_X, FOV_Y = 62.6, 49.0  # degrees
BOX = ((0.11, 0.18), (-0.04, 0.04))  # the grab's start box: ahead and to the side of the body's origin [m] (grab.GrabEventsCfg)
ITEM = 0.025  # m: the cube drawn in a recording, and the height of the middle the grab is told

parser = argparse.ArgumentParser()
parser.add_argument("--task", default="Scorbi-Velocity-Flat-Remote-SiteContacts")
parser.add_argument("--run", required=True)
parser.add_argument("--iteration", default="last")
parser.add_argument("--num_envs", type=int, default=1024)
parser.add_argument("--seconds", type=float, default=30.0)
parser.add_argument("--out", required=True)
parser.add_argument("--record_dir", default=None)
parser.add_argument("--record", type=int, default=32)
parser.add_argument("--as_trained", action="store_true", help="the robots the task trains on, as evaluate.py --as_trained")
parser.add_argument("--late", default=None, help="with --as_trained in a -Real task: the share of robots that read their joints late / by how many control steps, as 1.0/5 (research 0115)")
parser.add_argument("--stop_ahead", type=float, default=0.145)
parser.add_argument("--tilt_deg", type=float, default=1.0)
parser.add_argument("--jitter_deg", type=float, default=0.5)
parser.add_argument("--bearing_deg", type=float, default=0.5)
parser.add_argument("--lost", type=float, default=0.2, help="share of frames lost")
parser.add_argument("--top_speed", type=float, default=0.25, help="m/s the controller asks for at most")
parser.add_argument("--lens_height", type=float, default=None, help="m over the floor the robot takes its lens to be; default the model's stance (105 mm). Walk C carries the body 12 mm under it")
parser.add_argument("--walked_per_asked", type=float, default=1.0, help="how far the robot takes itself to go for each metre it asks for; walk C goes 1.23 at the speeds of the blind end")
add_launcher_args(parser)
parser.set_defaults(device=None, visualizer=["newton_gl"])
args, hydra_args = setup_preset_cli(parser, sys.argv[1:])
sys.argv = [sys.argv[0]] + hydra_args
TASK, N, DT = args.task, args.num_envs, 0.02
STEPS = int(round(args.seconds / DT))

env_cfg, agent_cfg = resolve_task_config(TASK, "rsl_rl_cfg_entry_point")
env_cfg.scene.num_envs = N
env_cfg.seed = 0
env_cfg.observations.policy.enable_corruption = args.as_trained
if args.late:
    assert args.as_trained, "--late is for the robots a -Real task trains on: with --as_trained"
    from scorbi_lab.real import set_late

    set_late(env_cfg, args.late)
env_cfg.events.reset_base.params["pose_range"] = {}
env_cfg.events.reset_robot_joints.params["position_range"] = (0.0, 0.0)
for name, event in list(vars(env_cfg.events).items()):
    if getattr(event, "mode", None) in (("interval",) if args.as_trained else ("interval", "startup")):
        setattr(env_cfg.events, name, None)
action_cfg = env_cfg.actions.joint_pos
if hasattr(action_cfg, "handoff_every_s"):
    action_cfg.arm_poses, action_cfg.handoff_every_s = None, 0.0
    if not args.as_trained:
        action_cfg.delay_steps, action_cfg.zero_offset = 0, 0.0
env_cfg.commands.base_velocity.resampling_time_range = (1.0e6, 1.0e6)
env_cfg.commands.base_velocity.rel_standing_envs = 0.0
env_cfg.terminations.base_contact = None  # a fall is counted below and does not end the try
env_cfg.terminations.bad_orientation = None
if hasattr(env_cfg.terminations, "blow_up"):
    env_cfg.terminations.blow_up = None
env_cfg.episode_length_s = 1000.0

with launch_simulation(env_cfg, args), contextlib.ExitStack() as cleanup:
    import gymnasium as gym
    from isaaclab.utils.math import quat_apply, quat_apply_inverse
    from isaaclab_rl.entrypoints.backends.train_rsl_rl import check_rsl_rl_version, create_rsl_rl_runner, handle_deprecated_rsl_rl_cfg

    env = gym.make(TASK, cfg=env_cfg)
    cleanup.callback(env.close)
    env = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    u = env.unwrapped
    device = u.device
    robot = u.scene["robot"]
    d = robot.data
    term = u.command_manager.get_term("base_velocity")
    run = os.path.abspath(args.run)
    saved = [c["iteration"] for c in json.load(open(os.path.join(run, "scorbi", "checkpoints.json")))]
    iteration = saved[-1] if args.iteration == "last" else int(args.iteration)
    agent_cfg = handle_deprecated_rsl_rl_cfg(agent_cfg, check_rsl_rl_version())
    runner = create_rsl_rl_runner(env, agent_cfg)
    runner.load(os.path.join(run, "scorbi", f"ckpt_{iteration}.pt"), load_cfg={"actor": True})
    policy = runner.get_inference_policy(device=device)

    gen = torch.Generator(device=device)
    gen.manual_seed(0)
    uni = lambda lo, hi, *shape: lo + (hi - lo) * torch.rand(*shape, device=device, generator=gen)  # noqa: E731
    z = lambda *shape: torch.zeros(*shape, device=device)  # noqa: E731
    rows = torch.arange(N, device=device)
    lens_b = torch.tensor(LENS, device=device).expand(N, 3)
    ahead_b = torch.tensor((1.0, 0.0, 0.0), device=device).expand(N, 3)
    tan_x, tan_y = math.tan(math.radians(FOV_X / 2)), math.tan(math.radians(FOV_Y / 2))
    h_lens = args.lens_height or STAND_HEIGHT + LENS[2]
    tilt = uni(-1.0, 1.0, N) * math.radians(args.tilt_deg)
    late = torch.randint(5, 11, (N,), device=device, generator=gen)  # control steps: 0.1 to 0.2 s
    phase = torch.randint(0, 5, (N,), device=device, generator=gen)
    H = 11

    def pose():
        return torch.nan_to_num(d.root_link_pos_w.torch.clone(), nan=0.0), torch.nan_to_num(d.root_link_quat_w.torch.clone(), nan=0.0)

    def heading(q):
        f = quat_apply(q, ahead_b)
        return torch.atan2(f[:, 1], f[:, 0])

    def truth():
        """The item's foot from the body's origin, ahead and to the left of the way the body faces [m]."""
        p, q = pose()
        yaw, rel = heading(q), item_w[:, :2] - p[:, :2]
        c, s = torch.cos(yaw), torch.sin(yaw)
        return torch.stack([c * rel[:, 0] + s * rel[:, 1], -s * rel[:, 0] + c * rel[:, 1]], dim=1)

    def look():
        """What a frame taken now says: the item's place as `truth`, and whether the item is in the picture."""
        p, q = pose()
        lens = p + quat_apply(q, lens_b)
        v = quat_apply_inverse(q, item_w - lens)
        seen = (v[:, 0] > 0) & (v[:, 1].abs() < v[:, 0] * tan_x) & (v[:, 2].abs() < v[:, 0] * tan_y)
        rel = item_w[:, :2] - lens[:, :2]
        side = torch.atan2(rel[:, 1], rel[:, 0]) - heading(q)
        side = torch.atan2(torch.sin(side), torch.cos(side)) + uni(-1.0, 1.0, N) * math.radians(args.bearing_deg)
        down = torch.atan2(lens[:, 2] - item_w[:, 2], rel.norm(dim=1)) + tilt + uni(-1.0, 1.0, N) * math.radians(args.jitter_deg)
        far = h_lens / torch.tan(down.clamp(min=0.03))
        return torch.stack([LENS[0] + far * torch.cos(side), far * torch.sin(side)], dim=1), seen

    def moved(place, asked):
        """`place` after one control step at the asked speeds: the body went ahead, sideways and turned, so the item went the other way."""
        x, y, a = place[:, 0] - asked[:, 0] * DT * args.walked_per_asked, place[:, 1] - asked[:, 1] * DT * args.walked_per_asked, -asked[:, 2] * DT
        return torch.stack([torch.cos(a) * x - torch.sin(a) * y, torch.sin(a) * x + torch.cos(a) * y], dim=1)

    def least(v, off, floor, close):
        """0 when `off` is within `close`; else `v`, and no slower than `floor`: the walk stands still under about 0.02 m/s."""
        v = torch.where(v.abs() < floor, torch.sign(off) * floor, v)
        return torch.where(off.abs() <= close, torch.zeros_like(v), v)

    def control(b, stopped):
        ex, ey = b[:, 0] - args.stop_ahead, b[:, 1]
        ang = torch.atan2(b[:, 1], b[:, 0].clamp(min=0.02))
        far = b[:, 0] > 0.30
        vx = torch.where(far, (0.8 * ex).clamp(0.04, args.top_speed) * torch.cos(ang).clamp(min=0.0) ** 2, least((0.8 * ex).clamp(-0.08, 0.12), ex, 0.02, 0.010))
        vy = torch.where(far, torch.zeros_like(ey), least((1.0 * ey).clamp(-0.10, 0.10), ey, 0.04, 0.010))
        near_turn = torch.where(ang.abs() < 0.05, torch.zeros_like(ang), torch.sign(ang) * ang.abs().clamp(0.15, 0.5))
        far_turn = (2.0 * ang).clamp(-1.0, 1.0)
        w = torch.where(far, torch.where(far_turn.abs() < 0.07, torch.zeros_like(ang), far_turn), near_turn)
        c = torch.stack([vx, vy, w], dim=1)
        there = (ex.abs() <= 0.010) & (ey.abs() <= 0.010)
        c[stopped | there] = 0.0
        return c, there

    names = list(robot.joint_names)
    order = [names.index(j) for j in JOINTS]
    identity = d.default_root_pose.torch[0, 3:7].tolist()
    quat_order = "xyzw" if abs(identity[3]) > 0.5 else "wxyz"
    K = min(args.record, N) if args.record_dir else 0
    R = torch.arange(K, device=device) * (N // max(K, 1))
    nan = lambda *shape: torch.full(shape, float("nan"), device=device)  # noqa: E731
    rec = {"root_pos": nan(STEPS + 1, K, 3), "root_quat": nan(STEPS + 1, K, 4), "joint_pos": nan(STEPS + 1, K, len(JOINTS)),
           "item_pos": nan(STEPS + 1, K, 3), "item_quat": nan(STEPS + 1, K, 4), "believed": nan(STEPS + 1, K, 2), "asked": nan(STEPS + 1, K, 3)}

    with torch.inference_mode():
        env.reset()
        term.is_standing_env[:] = False
        origin = u.scene.env_origins.clone()
        p0, _ = pose()
        start_far, start_side = uni(0.4, 1.2, N), uni(-1.0, 1.0, N) * math.radians(25.0)
        item_w = z(N, 3)
        item_w[:, 0] = p0[:, 0] + start_far * torch.cos(start_side)
        item_w[:, 1] = p0[:, 1] + start_far * torch.sin(start_side)
        item_w[:, 2] = origin[:, 2]
        item_mid = item_w + torch.tensor((0.0, 0.0, ITEM / 2), device=device)

        def record(t: int, belief, asked) -> None:
            if K:
                p, q = pose()
                rec["root_pos"][t] = (p - origin)[R]
                rec["root_quat"][t] = q[R]
                rec["joint_pos"][t] = torch.nan_to_num(d.joint_pos.torch, nan=0.0)[R][:, order]
                rec["item_pos"][t] = (item_mid - origin)[R]
                rec["item_quat"][t] = torch.tensor(identity, device=device)
                rec["believed"][t], rec["asked"][t] = belief[R], asked[R]

        belief, _ = look()  # it stands and looks before it sets off
        first_off = belief - truth()
        asked = z(N, 3)
        kept_asked, kept_place, kept_ok = z(H, N, 3), z(H, N, 2), torch.zeros(H, N, dtype=torch.bool, device=device)
        stopped = torch.zeros(N, dtype=torch.bool, device=device)
        stopped_at = torch.full((N,), -1, dtype=torch.long, device=device)
        measured = torch.zeros(N, dtype=torch.bool, device=device)
        fell = torch.zeros(N, dtype=torch.bool, device=device)
        last_frame_at = z(N)  # s: when the frame behind the last belief was taken
        last_frame_far = start_far.clone()  # m: how far ahead the item truly was then
        true_end, believed_end, path = z(N, 3), z(N, 3), z(N)
        joints_end, height_end = z(N, len(names)), z(N)  # the pose the walk stopped in, for check_grab.py --from_approach
        obs = env.get_observations()
        record(0, belief, asked)
        for t in range(STEPS):
            asked, there = control(belief, stopped)
            stopped_at = torch.where(there & ~stopped, torch.full_like(stopped_at, t), stopped_at)
            stopped |= there
            term.vel_command_b[:] = asked
            place, seen = look()
            now_far = truth()[:, 0]
            kept_asked[t % H], kept_place[t % H] = asked, place
            kept_ok[t % H] = seen & ((t + phase) % 5 == 0) & (torch.rand(N, device=device, generator=gen) > args.lost) & ~stopped
            before, _ = pose()
            obs, _, _, _ = env.step(policy(obs))
            term.vel_command_b[:] = asked
            after, q = pose()
            path += (after[:, :2] - before[:, :2]).norm(dim=1)
            belief = moved(belief, asked)
            taken = t + 1 - late  # the step before which the frame that arrives now was taken
            got = kept_ok[taken % H, rows] & (taken >= 0)
            fresh = kept_place[taken % H, rows]
            for k in range(H - 1, 0, -1):  # moved over its delay by what was asked since
                fresh = torch.where((late >= k)[:, None], moved(fresh, kept_asked[(t + 1 - k) % H]), fresh)
            belief = torch.where(got[:, None], fresh, belief)
            last_frame_at = torch.where(got, taken.float() * DT, last_frame_at)
            fell |= -torch.nan_to_num(d.projected_gravity_b.torch, nan=0.0)[:, 2] < 0.5
            due = (stopped & (t >= stopped_at + 50) | (t == STEPS - 1)) & ~measured
            if due.any():
                true_end[due] = quat_apply_inverse(q, item_mid - after)[due]
                believed_end[due, :2] = belief[due]
                believed_end[due, 2] = ITEM / 2 - (h_lens - LENS[2])  # from the body height the robot takes itself to have
                joints_end[due] = torch.nan_to_num(d.joint_pos.torch, nan=0.0)[due]
                height_end[due] = (after[:, 2] - origin[:, 2])[due]
                measured |= due
            record(t + 1, belief, asked)
            if bool(measured.all()):
                STEPS = t + 1
                break

    off = (believed_end - true_end) * 1000.0  # mm
    mm = lambda t: round(float(t), 1)  # noqa: E731
    share = lambda m: round(float(m.float().mean()), 4) if m.numel() else None  # noqa: E731

    def spread(m: torch.Tensor) -> dict:
        o, tr = off[m], true_end[m] * 1000.0
        if not o.numel():
            return {"robots": 0}
        q = lambda v, at: mm(torch.quantile(v, at))  # noqa: E731
        inside = (true_end[m, 0] >= BOX[0][0]) & (true_end[m, 0] <= BOX[0][1]) & (true_end[m, 1] >= BOX[1][0]) & (true_end[m, 1] <= BOX[1][1])
        return {"robots": int(m.sum()),
                "off_ahead_mm": {"mean": mm(o[:, 0].mean()), "sd": mm(o[:, 0].std()), "abs_p50": q(o[:, 0].abs(), 0.5), "abs_p90": q(o[:, 0].abs(), 0.9), "abs_p95": q(o[:, 0].abs(), 0.95), "abs_max": mm(o[:, 0].abs().max())},
                "off_side_mm": {"mean": mm(o[:, 1].mean()), "sd": mm(o[:, 1].std()), "abs_p50": q(o[:, 1].abs(), 0.5), "abs_p90": q(o[:, 1].abs(), 0.9), "abs_p95": q(o[:, 1].abs(), 0.95), "abs_max": mm(o[:, 1].abs().max())},
                "off_up_mm": {"mean": mm(o[:, 2].mean()), "abs_p95": q(o[:, 2].abs(), 0.95)},
                "within_10_10_mm": share((o[:, 0].abs() <= 10) & (o[:, 1].abs() <= 10)), "within_30_15_mm": share((o[:, 0].abs() <= 30) & (o[:, 1].abs() <= 15)),
                "within_50_25_mm": share((o[:, 0].abs() <= 50) & (o[:, 1].abs() <= 25)),
                "item_truly_ahead_mm": {"mean": mm(tr[:, 0].mean()), "sd": mm(tr[:, 0].std())}, "item_truly_to_the_side_mm": {"mean": mm(tr[:, 1].mean()), "sd": mm(tr[:, 1].std())},
                "item_truly_in_the_grabs_start_box": share(inside)}

    ok = stopped & ~fell
    seconds = stopped_at.float() * DT
    blind_s = seconds - last_frame_at
    summary = {"stopped_at_the_believed_place": share(stopped), "fell": share(fell),
               "seconds_to_stop": {"p50": mm(torch.quantile(seconds[ok], 0.5)), "p90": mm(torch.quantile(seconds[ok], 0.9))} if ok.any() else None,
               "blind_seconds_before_the_stop": {"p50": mm(torch.quantile(blind_s[ok], 0.5)), "p90": mm(torch.quantile(blind_s[ok], 0.9))} if ok.any() else None,
               "first_look_off_mm": {"ahead_abs_p90": mm(torch.quantile(first_off[:, 0].abs(), 0.9) * 1000), "side_abs_p90": mm(torch.quantile(first_off[:, 1].abs(), 0.9) * 1000)},
               "all_that_stopped": spread(ok), "started_under_0.8_m": spread(ok & (start_far < 0.8)), "started_0.8_m_or_more": spread(ok & (start_far >= 0.8)),
               "those_that_did_not_stop": spread(~stopped)}
    out = {"task": TASK, "run": os.path.basename(run), "iteration": iteration, "num_envs": N, "as_trained": args.as_trained, "late": args.late, "seconds": args.seconds,
           "detector": {"frames_a_second": 10, "late_s": [0.1, 0.2], "lost": args.lost, "tilt_deg": args.tilt_deg, "jitter_deg": args.jitter_deg, "bearing_deg": args.bearing_deg,
                        "lens_m": LENS, "fov_deg": [FOV_X, FOV_Y]},
           "controller": {"stop_ahead_m": args.stop_ahead, "top_speed_m_s": args.top_speed, "lens_height_taken_m": round(args.lens_height or STAND_HEIGHT + LENS[2], 4), "walked_per_asked_taken": args.walked_per_asked, "stops_within_mm": [10, 10]}, "off_is": "believed minus true, in the body's frame", "summary": summary}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    np.savez_compressed(os.path.abspath(args.out).replace(".json", ".npz"), true_end=true_end.cpu().numpy(), believed_end=believed_end.cpu().numpy(), stopped=stopped.cpu().numpy(),
                        fell=fell.cpu().numpy(), seconds=seconds.cpu().numpy(), start_far=start_far.cpu().numpy(), start_side=start_side.cpu().numpy(), tilt=tilt.cpu().numpy(),
                        late=late.cpu().numpy(), path=path.cpu().numpy(), blind_seconds=blind_s.cpu().numpy(),
                        joint_pos_end=joints_end.cpu().numpy(), height_end=height_end.cpu().numpy(), joint_names=np.array(names))
    if K:
        os.makedirs(args.record_dir, exist_ok=True)
        length = np.full(K, STEPS)
        np.savez_compressed(os.path.join(args.record_dir, "poses.npz"), length=length, **{k: v[: STEPS + 1].cpu().numpy() for k, v in rec.items()})
        meta = {"rate_hz": 50, "steps": STEPS, "joints": JOINTS, "quat_order": quat_order, "task": TASK, "run": out["run"], "iteration": iteration,
                "channels": {"root_pos": "metres; x and y from where the robot started, z above the floor", "item_pos": "the item's middle, as root_pos; the item is a point that nothing touches",
                             "believed": "where the robot believes the item's foot is, ahead and to the left of its body [m]", "asked": "the speeds the controller asked for: ahead m/s, left m/s, turn rad/s",
                             "length": "the last step with a pose"}}
        episodes = [{"episode": k, "robot": r, "stopped": bool(stopped[r]), "seconds_to_stop": round(float(seconds[r]), 2) if bool(stopped[r]) else None, "fell": bool(fell[r]),
                     "started_m": round(float(start_far[r]), 3), "started_deg_left": round(math.degrees(float(start_side[r])), 1),
                     "off_mm": [round(float(v), 1) for v in off[r]], "item_truly_mm": [round(float(v) * 1000, 1) for v in true_end[r]],
                     "item": {"shape": "box", "size_m": [ITEM, ITEM, ITEM], "mass_kg": 0.02, "colour_rgb": [1.0, 0.45, 0.4]}, "seconds": round(STEPS * DT, 2)} for k, r in enumerate(R.tolist())]
        json.dump({"meta": meta, "episodes": episodes}, open(os.path.join(args.record_dir, "episodes.json"), "w"), separators=(",", ":"))
        out["recorded"] = {"folder": os.path.basename(os.path.abspath(args.record_dir)), "robots": K}
    json.dump(out, open(args.out, "w"), indent=1)
    print("RESULT", json.dumps(out))
