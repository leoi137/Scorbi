#!/usr/bin/env python3
"""Block 0 (research 0036, 0037): does the simulator stay stable on ground with a fine grid, and how does a walk do on it?

    cd /workspace/isaaclab && uv run python /workspace/Scorbi/training/tools/check_terrain.py \
        --kind mix --cell 0.015 --tile 2 --num_envs 1024 --driver policy --run /workspace/ckpt/remote_a --out x.json

One kind of ground (scorbi_lab/terrain.py), one grid size, one driver. The task (--task, default the
remote-control walk) has its disturbances off and every robot is told to walk forward at 0.18 m/s (0.4 mph).

  --driver zero    every action zero: the robot holds its stance
  --driver random  actions drawn from -1 to 1 on every control step
  --driver policy  a trained walk (--run, --iteration); only its policy is loaded
  --kind flat      the plane every earlier run used: the same day's speed and fall count to compare with
  --kind pit       the robot starts on the floor of a 20 mm pit: is the ground its true shape?
  --kind house     the training ground (terrain.house_terrain), robots spread over every level
  --kind task      the task's own ground, robots spread over every level, levels not moving

On house and task ground the falls and the speed are also given by piece and by level, counted on the
tile a robot is on. With a terrain, feet that press on the ground are compared with this repo's own
copy of the ground's heights (scorbi_lab/ground.py): a foot's centre is never less than its radius
above the ground straight under it, unless the copy is in the wrong place.

Writes one JSON object and prints it after the word RESULT. It reports; the pass lines are in the note.

--record_dir FOLDER also keeps the poses of a few robots per tile (--record_per_tile), up to each one's
first fall, and the ground's heights, so render.py can draw them: FOLDER/episodes.json, poses.npz
(world coordinates) and ground.npz.
"""
import argparse
import contextlib
import json
import os
import sys
import time

import warp as wp

wp.config.enable_backward = False

import numpy as np  # noqa: E402
import torch  # noqa: E402

from isaaclab.app import add_launcher_args, launch_simulation  # noqa: E402

import isaaclab_tasks  # noqa: E402,F401
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper  # noqa: E402
from isaaclab_tasks.utils import resolve_task_config, setup_preset_cli  # noqa: E402

import scorbi_lab  # noqa: E402,F401
from scorbi_lab.ground import ground  # noqa: E402
from scorbi_lab.robot import FEET, JOINTS, MODEL, STAND_HEIGHT  # noqa: E402
from scorbi_lab.terrain import KINDS, check_terrain  # noqa: E402

FORWARD = 0.18  # m/s, 0.4 mph: the terrain battery's command
WARM_UP = 50  # control steps left out of the timing and the averages
FOOT_RADIUS = MODEL["foot_radius"]

parser = argparse.ArgumentParser()
parser.add_argument("--task", default="Scorbi-Velocity-Flat-Remote")
parser.add_argument("--kind", required=True, choices=("flat", "task") + KINDS)
parser.add_argument("--cell", type=float, default=0.015)
parser.add_argument("--tile", type=float, default=2.0)
parser.add_argument("--rows", type=int, default=10)
parser.add_argument("--cols", type=int, default=10)
parser.add_argument("--collider", default="hf", choices=["hf", "mesh"], help="hf: Newton turns the ground into a height field; mesh: it stays triangles")
parser.add_argument("--contacts", default=None, choices=["mujoco", "newton"], help="whose collision detection: MuJoCo-Warp's (every run before December 2026) or Newton's pipeline; default: the task's")
parser.add_argument("--substeps", type=int, default=1)
parser.add_argument("--njmax", type=int, default=None)
parser.add_argument("--nconmax", type=int, default=None)
parser.add_argument("--driver", required=True, choices=["zero", "random", "policy"])
parser.add_argument("--run", default=None)
parser.add_argument("--iteration", default="last")
parser.add_argument("--seconds", type=float, default=20.0)
parser.add_argument("--num_envs", type=int, default=1024)
parser.add_argument("--out", required=True)
parser.add_argument("--record_dir", default=None, help="keep poses and the ground here for render.py; needs ground with pieces and levels")
parser.add_argument("--record_per_tile", type=int, default=1, help="robots kept per tile: the first ones that start on it")
add_launcher_args(parser)
parser.set_defaults(device=None, visualizer=["newton_gl"])
args, hydra_args = setup_preset_cli(parser, sys.argv[1:])
sys.argv = [sys.argv[0]] + hydra_args
assert (args.driver == "policy") == bool(args.run), "--driver policy needs --run, and only it"
TASK = args.task
STEPS = int(round(args.seconds / 0.02))

env_cfg, agent_cfg = resolve_task_config(TASK, "rsl_rl_cfg_entry_point")
env_cfg.scene.num_envs = args.num_envs
env_cfg.seed = 0
env_cfg.observations.policy.enable_corruption = False
for name, event in list(vars(env_cfg.events).items()):  # the nominal robot: no shoves, masses, gains or friction
    if getattr(event, "mode", None) in ("interval", "startup"):
        setattr(env_cfg.events, name, None)
action_cfg = env_cfg.actions.joint_pos
action_cfg.arm_poses, action_cfg.handoff_every_s, action_cfg.delay_steps, action_cfg.zero_offset = None, 0.0, 0, 0.0
env_cfg.commands.base_velocity.resampling_time_range = (1.0e6, 1.0e6)
env_cfg.commands.base_velocity.rel_standing_envs = 0.0
env_cfg.episode_length_s = 1000.0
if args.kind == "pit":  # a still test, as the oracle's: no scatter, so every robot starts at the middle of the pit's floor
    env_cfg.events.reset_base.params["pose_range"] = {}
    env_cfg.events.reset_base.params["velocity_range"] = {}
    env_cfg.events.reset_robot_joints.params["position_range"] = (0.0, 0.0)
if args.kind not in ("flat", "task"):
    env_cfg.scene.terrain.terrain_type = "generator"
    env_cfg.scene.terrain.terrain_generator = check_terrain(args.kind, args.cell, args.tile, args.rows, args.cols, heightfield=args.collider == "hf")
if args.kind != "flat":
    env_cfg.scene.terrain.max_init_terrain_level = None  # robots on every level
    if getattr(getattr(env_cfg, "curriculum", None), "terrain_levels", None) is not None:
        env_cfg.curriculum.terrain_levels = None  # and they stay there
solver = env_cfg.sim.physics.solver_cfg
if args.contacts == "newton":
    from scorbi_lab.rough import newton_contacts

    newton_contacts(env_cfg)
elif args.contacts == "mujoco":
    solver.use_mujoco_contacts = True
env_cfg.sim.physics.num_substeps = args.substeps
if args.njmax:
    solver.njmax = args.njmax
if args.nconmax:
    solver.nconmax = args.nconmax

out = {k: getattr(args, k) for k in ("task", "kind", "cell", "tile", "rows", "cols", "collider", "substeps", "driver", "seconds", "num_envs")}
out["contacts"] = "mujoco" if solver.use_mujoco_contacts else "newton"
out["njmax"], out["nconmax"] = solver.njmax, solver.nconmax

t_build = time.time()
with launch_simulation(env_cfg, args), contextlib.ExitStack() as cleanup:
    import gymnasium as gym
    from isaaclab_rl.entrypoints.backends.train_rsl_rl import check_rsl_rl_version, create_rsl_rl_runner, handle_deprecated_rsl_rl_cfg

    env = gym.make(TASK, cfg=env_cfg)
    cleanup.callback(env.close)
    env = RslRlVecEnvWrapper(env, clip_actions=agent_cfg.clip_actions)
    u = env.unwrapped
    device = u.device
    robot, sensor = u.scene["robot"], u.scene["contact_forces"]
    d = robot.data
    term = u.command_manager.get_term("base_velocity")
    N = u.num_envs
    out["build_seconds"] = round(time.time() - t_build, 1)

    policy = None
    if args.run:
        run = os.path.abspath(args.run)
        saved = [c["iteration"] for c in json.load(open(os.path.join(run, "scorbi", "checkpoints.json")))]
        iteration = saved[-1] if args.iteration == "last" else int(args.iteration)
        agent_cfg = handle_deprecated_rsl_rl_cfg(agent_cfg, check_rsl_rl_version())
        runner = create_rsl_rl_runner(env, agent_cfg)
        runner.load(os.path.join(run, "scorbi", f"ckpt_{iteration}.pt"), load_cfg={"actor": True})  # the task's critic may have other inputs
        policy = runner.get_inference_policy(device=device)
        out["run"], out["iteration"] = os.path.basename(run), iteration

    commands = torch.zeros(N, 3, device=device)
    if args.driver != "zero" and args.kind != "pit":
        commands[:, 0] = FORWARD
    generator = torch.Generator(device=device).manual_seed(0)

    def command() -> None:
        term.vel_command_b[:] = commands
        term.is_standing_env[:] = False

    # which of the robot's shapes the simulator collides with: the drawn meshes must not be among them
    from newton import GeoType, ShapeFlags

    view, model = robot._root_view, u.sim.physics_manager.get_model()
    kinds = wp.to_torch(view.get_attribute("shape_type", model)[:, 0])[0].tolist()
    flags = wp.to_torch(view.get_attribute("shape_flags", model)[:, 0])[0].tolist()
    collide = [GeoType(int(k)).name for k, f in zip(kinds, flags) if int(f) & int(ShapeFlags.COLLIDE_SHAPES)]
    out["robot_shapes"] = {"all": len(kinds), "colliding": len(collide), "colliding_kinds": {k: collide.count(k) for k in sorted(set(collide))},
                           "not_colliding_kinds": {k: n for k in sorted({GeoType(int(x)).name for x in kinds}) if (n := sum(GeoType(int(x)).name == k for x in kinds) - collide.count(k))}}

    # this repo's copy of the ground, and the feet
    t_ground = time.time()
    g = ground(u)
    if g is not None:
        out["ground_copy"] = {"seconds": round(time.time() - t_ground, 1), "points": [g.nx, g.ny], "rays_that_missed": g.missed}
    feet_bodies = [list(robot.body_names).index(f) for f in FEET]
    sensor_names = [s.split("/")[-1] for s in sensor.sensor_names]
    feet_sensors = [sensor_names.index(f) for f in FEET]

    def over_ground(points: torch.Tensor) -> torch.Tensor:
        """Height of world points (N, ..., 3) over the ground straight under them."""
        points = torch.nan_to_num(points, nan=0.0)
        floor = g.height(points[..., :2]) if g is not None else u.scene.env_origins[:, 2].reshape(-1, *([1] * (points.dim() - 2))).expand(points.shape[:-1])
        return points[..., 2] - floor

    # the tiles, for ground that has pieces and levels
    tiles = None
    if args.kind in ("house", "task") and env_cfg.scene.terrain.terrain_type == "generator":
        gen = env_cfg.scene.terrain.terrain_generator
        origins = torch.as_tensor(u.scene.terrain.terrain_origins, device=device)
        rows, cols = origins.shape[:2]
        share = np.cumsum([p.proportion for p in gen.sub_terrains.values()])
        share /= share[-1]
        names = list(gen.sub_terrains)
        piece_of_col = [names[int(np.min(np.where(c / cols + 0.001 < share)[0]))] for c in range(cols)]  # the generator's own rule
        tiles = {k: torch.zeros(rows * cols, device=device) for k in ("steps", "speed", "falls")}

        def tile_of(pos: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
            row = torch.round((pos[:, 0] - origins[0, 0, 0]) / gen.size[0]).long()
            col = torch.round((pos[:, 1] - origins[0, 0, 1]) / gen.size[1]).long()
            on = (row >= 0) & (row < rows) & (col >= 0) & (col < cols)
            return row.clamp(0, rows - 1) * cols + col.clamp(0, cols - 1), on

    falls = 0
    not_finite = torch.zeros(N, dtype=torch.bool, device=device)
    top = torch.full((N,), -1.0, device=device)  # highest the base got above its tile's origin [m]
    top_ground = torch.full((N,), -1.0, device=device)  # and above the ground straight under it [m]
    fastest_up = torch.zeros(N, device=device)
    speed_sum, height_sum, ground_height_sum, counted = torch.zeros(N, device=device), torch.zeros(N, device=device), torch.zeros(N, device=device), 0
    gaps = []
    rec = None
    with torch.inference_mode():
        obs = env.get_observations()
        command()
        obs = env.get_observations()
        if args.record_dir:
            assert tiles is not None and g is not None, "--record_dir needs ground with pieces and levels (--kind house or task)"
            start_tile, on = tile_of(torch.nan_to_num(d.root_link_pos_w.torch, nan=0.0))
            start_tile = torch.where(on, start_tile, torch.full_like(start_tile, -1)).cpu().numpy()
            chosen = [int(i) for tile in range(rows * cols) for i in np.flatnonzero(start_tile == tile)[: args.record_per_tile]]
            rec = torch.tensor(chosen, dtype=torch.long, device=device)
            joint_order = [list(robot.joint_names).index(j) for j in JOINTS]
            rec_pos, rec_quat, rec_joint = (torch.full((STEPS + 1, len(chosen), n), float("nan"), device=device) for n in (3, 4, len(JOINTS)))
            rec_alive = torch.ones(len(chosen), dtype=torch.bool, device=device)
            rec_speed = torch.zeros(len(chosen), device=device)

            def record(t: int) -> None:
                rec_pos[t, rec_alive] = d.root_link_pos_w.torch[rec][rec_alive]
                rec_quat[t, rec_alive] = d.root_link_quat_w.torch[rec][rec_alive]
                rec_joint[t, rec_alive] = d.joint_pos.torch[rec][:, joint_order][rec_alive]

            record(0)
        for t in range(1, STEPS + 1):
            if t == WARM_UP + 1:
                t0 = time.time()
            if policy is not None:
                actions = policy(obs)
            elif args.driver == "random":
                actions = 2 * torch.rand(N, env.num_actions, device=device, generator=generator) - 1
            else:
                actions = torch.zeros(N, env.num_actions, device=device)
            if tiles is not None:
                where, on = tile_of(torch.nan_to_num(d.root_link_pos_w.torch, nan=0.0))  # before the step: a fall resets the robot inside it
            command()
            obs, _, _, _ = env.step(actions)
            command()
            pos, vel = d.root_link_pos_w.torch, d.root_lin_vel_w.torch
            bad = ~torch.isfinite(pos).all(dim=1) | ~torch.isfinite(d.joint_pos.torch).all(dim=1)
            not_finite |= bad
            height = torch.nan_to_num(pos[:, 2] - u.scene.env_origins[:, 2], nan=0.0)
            height_ground = over_ground(pos)
            top = torch.maximum(top, height)
            top_ground = torch.maximum(top_ground, height_ground)
            fastest_up = torch.maximum(fastest_up, torch.nan_to_num(vel[:, 2], nan=0.0))
            fell = u.termination_manager.terminated
            falls += int(fell.sum())
            forward = torch.nan_to_num(d.root_lin_vel_b.torch[:, 0], nan=0.0)
            if tiles is not None:
                tiles["falls"].index_add_(0, where, (fell & on).float())
                tiles["steps"].index_add_(0, where, (~fell & on).float())
                tiles["speed"].index_add_(0, where, forward * (~fell & on))
            if rec is not None:  # up to the first fall: the pose after it is the reset's
                rec_alive &= ~fell[rec] & ~bad[rec]
                rec_speed += forward[rec] * rec_alive
                record(t)
            if t > WARM_UP:
                speed_sum += forward
                height_sum += height
                ground_height_sum += height_ground
                counted += 1
                if t % 5 == 0:
                    down = sensor.data.net_forces_w_history.torch[:, :, feet_sensors].norm(dim=-1).amax(dim=1) > 0.3
                    gaps.append((over_ground(d.body_link_pos_w.torch[:, feet_bodies]) - FOOT_RADIUS)[down & ~fell[:, None]])
    wall = time.time() - t0
    minutes = N * STEPS * 0.02 / 60.0
    height_mean = height_sum / counted
    gap = torch.cat(gaps) if gaps else torch.zeros(0, device=device)
    if gap.numel() > 4_000_000:
        gap = gap[torch.randperm(gap.numel(), device=device)[:4_000_000]]
    out.update(
        robot_steps_per_second=round(N * (STEPS - WARM_UP) / wall),
        not_finite_robots=int(not_finite.sum()),
        thrown_above_250mm=int((top > 0.25).sum()),
        highest_base_mm=round(float(top.max()) * 1000, 1),
        fastest_upward_m_s=round(float(fastest_up.max()), 2),
        falls=falls,
        falls_per_robot_minute=round(falls / minutes, 3),
        forward_speed_mean_m_s=round(float((speed_sum / counted).mean()), 4),
        forward_told_m_s=float(commands[0, 0]),
        forward_speed_by_robot_m_s=dict(zip(("p5", "p25", "p50", "p75", "p95"), [round(x, 3) for x in torch.quantile(speed_sum / counted, torch.tensor([0.05, 0.25, 0.5, 0.75, 0.95], device=device)).tolist()])),
        base_height_mean_mm=round(float(height_mean.mean()) * 1000, 2),
        base_height_min_max_mm=[round(float(height_mean.min()) * 1000, 2), round(float(height_mean.max()) * 1000, 2)],
        stand_height_mm=round(STAND_HEIGHT * 1000, 2),
        gpu_memory_mb=round(torch.cuda.max_memory_allocated() / 1e6) if torch.cuda.is_available() else None,
        over_ground={
            "thrown_above_250mm": int((top_ground > 0.25).sum()),
            "highest_base_mm": round(float(top_ground.max()) * 1000, 1),
            "base_height_mean_mm": round(float((ground_height_sum / counted).mean()) * 1000, 2),
            "pressing_feet_sampled": int(gap.numel()),
            "foot_underside_mm": dict(zip(("lowest", "p0.1", "p1", "p50", "p99"), [round(float(x) * 1000, 2) for x in ([gap.min()] + torch.quantile(gap, torch.tensor([0.001, 0.01, 0.5, 0.99], device=device)).tolist())]))
            if gap.numel() else None,
        },
    )
    if tiles is not None:
        grid = {k: v.reshape(rows, cols).cpu().numpy() for k, v in tiles.items()}
        per_minute = lambda f, s: round(float(f.sum() / max(s.sum() * 0.02 / 60.0, 1e-9)), 2)  # noqa: E731
        speed = lambda v, s: round(float(v.sum() / max(s.sum(), 1.0)), 3)  # noqa: E731
        pieces = list(dict.fromkeys(piece_of_col))
        col_mask = {p: np.array([q == p for q in piece_of_col]) for p in pieces}
        out["by_piece"] = {p: {"robot_minutes": round(float(grid["steps"][:, m].sum() * 0.02 / 60.0), 1), "falls_per_robot_minute": per_minute(grid["falls"][:, m], grid["steps"][:, m]),
                               "forward_m_s": speed(grid["speed"][:, m], grid["steps"][:, m])} for p, m in col_mask.items()}
        out["by_level"] = [{"level": r, "falls_per_robot_minute": per_minute(grid["falls"][r], grid["steps"][r]), "forward_m_s": speed(grid["speed"][r], grid["steps"][r])} for r in range(rows)]
        out["falls_per_robot_minute_piece_by_level"] = {p: [per_minute(grid["falls"][r, m], grid["steps"][r, m]) for r in range(rows)] for p, m in col_mask.items()}
        out["forward_m_s_piece_by_level"] = {p: [speed(grid["speed"][r, m], grid["steps"][r, m]) for r in range(rows)] for p, m in col_mask.items()}
    if rec is not None:
        os.makedirs(args.record_dir, exist_ok=True)
        pos = rec_pos.cpu().numpy()
        length = np.isfinite(pos[:, :, 0]).sum(axis=0) - 1  # the last step with a pose
        identity = d.default_root_pose.torch[0, 3:7].tolist()
        np.savez_compressed(os.path.join(args.record_dir, "poses.npz"), root_pos=pos, root_quat=rec_quat.cpu().numpy(), joint_pos=rec_joint.cpu().numpy(), length=length)
        np.savez_compressed(os.path.join(args.record_dir, "ground.npz"), heights=g.heights.cpu().numpy().astype(np.float32), x0=g.x0, y0=g.y0, cell=g.cell)
        meta = {"rate_hz": 50, "steps": STEPS, "joints": JOINTS, "quat_order": "xyzw" if abs(identity[3]) > 0.5 else "wxyz", "frame": "world",
                "channels": {"root_pos": "metres, world coordinates, as the ground's", "joint_pos": "radians, in the order of `joints`", "length": "the last step with a pose: the step before the first fall, or `steps`"},
                "ground": {"file": "ground.npz", "heights": "metres, heights[i, j] at x = x0 + i * cell, y = y0 + j * cell; scorbi_lab/ground.py's copy of the ground"},
                "task": TASK, "kind": args.kind, "contacts": out["contacts"], "run": out.get("run"), "iteration": out.get("iteration"), "forward_told_m_s": float(commands[0, 0])}
        episodes = [{"episode": k, "robot": i, "piece": piece_of_col[start_tile[i] % cols], "level": int(start_tile[i] // cols), "fell": bool(length[k] < STEPS),
                     "seconds": round(float(length[k]) * 0.02, 2), "forward_m_s": round(float(rec_speed[k]) / max(int(length[k]), 1), 3),
                     "moved_m": round(float(np.linalg.norm(pos[length[k], k, :2] - pos[0, k, :2])), 3)} for k, i in enumerate(chosen)]
        json.dump({"meta": meta, "episodes": episodes}, open(os.path.join(args.record_dir, "episodes.json"), "w"), separators=(",", ":"))
        out["recorded"] = {"folder": os.path.basename(os.path.abspath(args.record_dir)), "robots": len(chosen), "fell": int(sum(e["fell"] for e in episodes))}
    json.dump(out, open(args.out, "w"), indent=1)
    print("RESULT", json.dumps(out))
