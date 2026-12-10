#!/usr/bin/env python3
"""Train a Scorbi task with Isaac Lab's own RSL-RL entry point, recorded to the content spec.

    cd /workspace/isaaclab && SCORBI_RUN_META='{"skill": "WALK", "kind": "probe"}' \
        uv run python /workspace/Scorbi/training/tools/train.py --task Scorbi-Velocity-Flat --seed 1 \
        --max_iterations 500 --run_name baseline_s1

The training loop is Isaac Lab's, unchanged. This file adds, in the run's `scorbi/` folder:

  manifest.json      robots, seed, the policy's observation list, the full reward config and the
                     reward code as text, the versions, the GPU, and SCORBI_RUN_META
  iterations.jsonl   one row per iteration: every reward term, every termination cause, and the
                     cumulative counters (steps, episodes, simulated time, wall-clock time, falls)
  ckpt_<n>.pt        the policy after n updates, on the dense-early schedule. ckpt_0.pt is the
                     untrained policy ("try 1"); rsl_rl's own model_0.pt is after one update.

Iteration n here means "after n updates", so iteration 0 is untrained.
"""
import hashlib
import inspect
import json
import os
import subprocess
import sys
import time

import warp as wp

wp.config.enable_backward = False

import torch  # noqa: E402
from rsl_rl.runners import OnPolicyRunner  # noqa: E402

import scorbi_lab  # noqa: E402,F401  registers the tasks


def is_checkpoint(n: int) -> bool:
    """Dense early, where the learning and the fails are (Account 1 strategy, part 8.4)."""
    if n <= 20:
        return n in (0, 1, 2, 3, 5, 8, 12, 16, 20)
    if n <= 200:
        return n % 10 == 0
    if n <= 1000:
        return n % 25 == 0
    return n % 100 == 0


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def plain(value):
    """Config values as JSON: tensors, tuples and config objects become numbers, lists and text."""
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, torch.Tensor):
        return value.tolist()
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if hasattr(value, "to_dict"):
        return plain(value.to_dict())
    return str(value)


def git(*args: str) -> str:
    here = os.path.dirname(os.path.abspath(__file__))
    return subprocess.run(["git", "-C", here, *args], capture_output=True, text=True).stdout.strip()


def newest_readings(u) -> tuple[list[int], list[bool]]:
    """For a policy that gets several readings of each term: which input of a one-reading policy each input is, and whether it is the newest."""
    manager = u.observation_manager
    source, newest, at = [], [], 0
    for cfg, dim in zip(manager._group_obs_term_cfgs["policy"], manager.group_obs_term_dim["policy"]):
        readings = max(int(cfg.history_length or 0), 1)
        size = int(torch.tensor(dim).prod()) // readings
        for k in range(readings):  # oldest first (isaaclab.utils.buffers.CircularBuffer)
            source += range(at, at + size)
            newest += [k == readings - 1] * size
        at += size
    return source, newest


def start_from(runner: OnPolicyRunner, path: str) -> dict:
    """Start from another run's networks (SCORBI_START_FROM=<ckpt>.pt). The iteration count and the optimiser start new.

    The policy must fit exactly, or get several readings of the terms the saved one got once: then the
    saved weights go to the newest reading and the older ones get zeros, and each reading keeps the
    saved normaliser's mean and spread for its term. It starts as the saved policy.
    A critic with more inputs than the saved one, the shared ones first,
    gets the saved weights for those and zeros for the new ones: it starts as the saved critic. The
    new inputs keep a mean of 0 and a spread of 1, and the saved normaliser's count is so large that
    they stay there, so new critic inputs must be scaled by hand (scorbi_lab/ground.py).
    """
    saved = torch.load(path, map_location=runner.device, weights_only=False)
    actor, actor_state, remembered = runner.alg._raw_actor, dict(saved["actor_state_dict"]), None
    had, has = actor_state["mlp.0.weight"].shape[1], actor.state_dict()["mlp.0.weight"].shape[1]
    if os.environ.get("SCORBI_START_APPEND"):  # a wider policy: its new inputs and its new actions come after the saved ones (carrynet.py)
        now = actor.state_dict()
        arm_units = int(os.environ.get("SCORBI_ARM_UNITS", 0))  # research 0079: hidden units of the arm's own, beside the saved walk's
        last = max(int(k.split(".")[1]) for k in now if k.startswith("mlp.") and k.endswith(".weight"))
        for key, old in list(actor_state.items()):
            new = now[key]
            if new.shape == old.shape:
                continue
            assert new.dim() == old.dim() and all(a >= b for a, b in zip(new.shape, old.shape)), f"{key}: saved {tuple(old.shape)} does not fit inside {tuple(new.shape)}"
            fill = torch.ones_like(new) if key.endswith(("_var", "_std")) else torch.full_like(new, float(old.mean())) if key.endswith("std_param") else torch.zeros_like(new)
            fill[tuple(slice(0, n) for n in old.shape)] = old
            if arm_units and key.startswith("mlp.") and int(key.split(".")[1]) != last:
                fill[old.shape[0]:] = new[old.shape[0]:]  # the arm's hidden units start with fresh weights; the saved units read nothing from them
            actor_state[key] = fill
        remembered = {"appended": True, "inputs": [had, has], "actions": [saved["actor_state_dict"]["distribution.std_param"].shape[-1], now["distribution.std_param"].shape[-1]]}
    elif has != had:
        source, newest = newest_readings(runner.env.unwrapped)
        assert len(source) == has and max(source) + 1 == had, f"the policy has {has} inputs, the saved one {had}, and they are not readings of the same terms"
        live = torch.tensor(newest, device=runner.device)
        first = actor_state["mlp.0.weight"]
        for key in ("obs_normalizer._mean", "obs_normalizer._var", "obs_normalizer._std"):
            actor_state[key] = actor_state[key][..., source]
        actor_state["mlp.0.weight"] = first[:, source] * live
        x = torch.randn(64, has, device=runner.device)  # the first layer must give what the saved one gives on the newest readings
        new = ((x - actor_state["obs_normalizer._mean"]) / actor_state["obs_normalizer._std"]) @ actor_state["mlp.0.weight"].T
        old = ((x[:, live] - saved["actor_state_dict"]["obs_normalizer._mean"]) / saved["actor_state_dict"]["obs_normalizer._std"]) @ first.T
        assert torch.allclose(new, old, atol=1e-4), "the saved policy was not carried over as it was"
        remembered = {"inputs": [had, has], "newest_reading_at": [i for i, n in enumerate(newest) if n][:3] + ["..."]}
    noise = os.environ.get("SCORBI_START_NOISE")  # a saved walk explores little: start with this spread on every action instead of its own
    saved_noise = float(actor_state["distribution.std_param"].mean())
    if noise:
        actor_state["distribution.std_param"] = torch.full_like(actor_state["distribution.std_param"], float(noise))
    actor.load_state_dict(actor_state, strict=True)
    if remembered and os.environ.get("SCORBI_ARM_UNITS"):
        # The saved policy stays as it is (research 0079): its rows of every layer get no gradient, so the legs do what the saved walk does.
        # Only the rows after them learn: the arm's hidden units and the arm's three actions.
        for name, p in actor.named_parameters():
            old = saved["actor_state_dict"].get(name)
            if old is not None and name.startswith(("mlp.", "distribution.std_param")):
                mask = torch.ones_like(p)
                mask[: old.shape[0]] = 0.0
                p.register_hook(lambda g, m=mask: g * m)
        legs_noise = float(os.environ.get("SCORBI_LEGS_NOISE", 0.05))
        with torch.no_grad():
            actor.distribution.std_param[..., : remembered["actions"][0]] = legs_noise
        if getattr(actor, "obs_normalizer", None) is not None:
            actor.obs_normalizer.update = lambda *a, **k: None  # the walk's inputs keep the walk's scaling
        remembered["saved_rows_frozen"] = {"arm_units": int(os.environ["SCORBI_ARM_UNITS"]), "legs_noise": legs_noise, "normaliser_frozen": True}
    critic = runner.alg._raw_critic
    state, widened = critic.state_dict(), {}
    shared = int(os.environ.get("SCORBI_START_CRITIC_SHARED", 0))  # with SCORBI_START_APPEND: how many of the saved critic's first inputs are this critic's first
    for key, old in saved["critic_state_dict"].items():
        new = state[key]
        if new.shape == old.shape:
            state[key] = old
        elif new.shape[:-1] == old.shape[:-1] and new.shape[-1] > old.shape[-1]:
            fill = torch.ones_like(new) if key.endswith(("_var", "_std")) else torch.zeros_like(new)
            fill[..., : old.shape[-1]] = old
            state[key] = fill
            widened[key] = [old.shape[-1], new.shape[-1]]
        elif shared and new.shape[:-1] == old.shape[:-1]:
            # The saved critic also had inputs this one has not (the walk's view of the ground, which reads 0 on a flat floor):
            # its first `shared` inputs are this critic's first, and they keep their weights and normaliser.
            fill = torch.ones_like(new) if key.endswith(("_var", "_std")) else torch.zeros_like(new)
            fill[..., :shared] = old[..., :shared]
            state[key] = fill
            widened[key] = {"saved": old.shape[-1], "kept_first": shared, "now": new.shape[-1]}
        else:
            raise ValueError(f"{key}: saved {tuple(old.shape)} does not fit {tuple(new.shape)}")
    critic.load_state_dict(state, strict=True)
    return {"file": os.path.abspath(path), "sha256": sha256(path), "saved_iteration": saved.get("iter"), "critic_inputs_widened": widened, "policy_inputs_widened": remembered,
            "action_noise": {"saved": saved_noise, "set_to": float(noise) if noise else None}}


def term_joints(term, names: list[str]) -> list[str]:
    """The joints one action term drives, in the order of its actions."""
    ids = term._joint_ids
    return [names[int(i)] for i in (range(len(names))[ids] if isinstance(ids, slice) else ids)]


def write_manifest(runner: OnPolicyRunner, out: str, started_from: dict | None = None) -> None:
    import importlib.metadata as md

    u = runner.env.unwrapped
    rewards, code = {}, {}
    for name in u.reward_manager.active_terms:
        cfg = u.reward_manager.get_term_cfg(name)
        func = cfg.func
        rewards[name] = {"weight": cfg.weight, "func": f"{func.__module__}.{func.__qualname__}", "params": plain(cfg.params)}
        try:
            code[name] = inspect.getsource(func)
        except (OSError, TypeError):
            code[name] = None
    terminations = {
        name: {"time_out": u.termination_manager.get_term_cfg(name).time_out, "params": plain(u.termination_manager.get_term_cfg(name).params)}
        for name in u.termination_manager.active_terms
    }
    robot = u.scene["robot"]
    action = u.action_manager.get_term("joint_pos")
    names = list(robot.joint_names)
    command = u.cfg.commands.base_velocity
    manifest = {
        "task": u.spec.id if getattr(u, "spec", None) else None,
        "meta": json.loads(os.environ.get("SCORBI_RUN_META", "{}")),
        "argv": sys.argv[1:],
        "seed": runner.cfg.get("seed", u.cfg.seed),
        "num_envs": u.num_envs,
        "num_steps_per_env": runner.cfg["num_steps_per_env"],
        "physics_dt": u.physics_dt,
        "control_dt": u.step_dt,
        "episode_length_s": u.cfg.episode_length_s,
        "physics": plain(u.cfg.sim.physics),
        "terrain": plain(u.cfg.scene.terrain),
        "started_from": started_from,
        "policy_observations": list(u.observation_manager.active_terms["policy"]),
        "policy_observation_dims": [list(d) for d in u.observation_manager.group_obs_term_dim["policy"]],
        "critic_observations": list(u.observation_manager.active_terms["critic"]),
        "observation_joints": names,
        "action_joints": [j for t in u.action_manager._terms.values() for j in term_joints(t, names)],  # every action term, in the order of the policy outputs (a carry network: the legs, then the arm)
        "action_terms": {k: term_joints(t, names) for k, t in u.action_manager._terms.items()},
        "action_scale": plain(u.cfg.actions.joint_pos.scale),
        "default_joint_pos": dict(zip(names, robot.data.default_joint_pos.torch[0].tolist())),
        "command_ranges": plain(command.ranges),
        "rel_standing_envs": command.rel_standing_envs,
        "reward_config": rewards,
        "reward_code": code,
        "terminations": terminations,
        "events": plain(u.cfg.events),
        "agent": plain(runner.cfg),
        "versions": {p: md.version(p) for p in ("isaaclab", "isaaclab_newton", "newton", "mujoco-warp", "rsl-rl-lib", "torch")},
        "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "scorbi_commit": git("rev-parse", "HEAD"),
        "scorbi_dirty": bool(git("status", "--porcelain", "--", "..")),
        "robot_model": scorbi_lab.robot.MODEL["source"],
        "robot_mass_kg": scorbi_lab.robot.MODEL["mass"],
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "iteration_meaning": "iteration n = the policy after n updates; ckpt_0.pt is untrained",
    }
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)


_learn = OnPolicyRunner.learn


def learn(self: OnPolicyRunner, num_learning_iterations: int, init_at_random_ep_len: bool = False) -> None:
    import scorbi_lab.robot  # noqa: F401
    from scorbi_lab import ladder

    out = os.path.join(self.logger.log_dir, "scorbi")
    os.makedirs(out, exist_ok=True)
    entropy = os.environ.get("SCORBI_ENTROPY")  # the weight of the bonus for action noise, in place of the settings' 0.005
    if entropy:
        assert hasattr(self.alg, "entropy_coef")
        self.alg.entropy_coef = float(entropy)
        self.cfg["algorithm"]["entropy_coef"] = float(entropy)
    start = os.environ.get("SCORBI_START_FROM")
    write_manifest(self, out, start_from(self, start) if start and self.current_learning_iteration == 0 else None)
    u = self.env.unwrapped
    n_envs, dt = u.num_envs, u.step_dt
    device = u.device
    totals = {"env_steps": 0, "episodes": 0, "falls": 0, "non_finite_rewards": 0}
    it_sums: dict[str, float] = {}
    it_steps = 0
    ep_return = torch.zeros(n_envs, device=device)
    ep_steps = torch.zeros(n_envs, device=device)
    done_return, done_steps, done_count = 0.0, 0.0, 0
    started = time.time()
    checkpoints: list[dict] = []
    rows = open(os.path.join(out, "iterations.jsonl"), "a")

    def save(n: int) -> None:
        path = os.path.join(out, f"ckpt_{n}.pt")
        self.save(path)
        checkpoints.append({"iteration": n, "file": os.path.basename(path), "sha256": sha256(path), "bytes": os.path.getsize(path)})
        with open(os.path.join(out, "checkpoints.json"), "w") as f:
            json.dump(checkpoints, f, indent=1)

    def row(n: int, extra: dict) -> None:
        log = {k: v / max(it_steps, 1) for k, v in it_sums.items()}
        rows.write(json.dumps({
            "iteration": n,
            "mean_reward": done_return / done_count if done_count else None,
            "mean_episode_seconds": done_steps * dt / done_count if done_count else None,
            "episodes_finished": done_count,
            "reward_terms": {k.split("/", 1)[1]: v for k, v in log.items() if k.startswith("Episode_Reward/")},
            "termination_rates": {k.split("/", 1)[1]: v for k, v in log.items() if k.startswith("Episode_Termination/")},
            "metrics": {k.split("/", 1)[1]: v for k, v in log.items() if k.startswith("Metrics/")},
            "curriculum": {k.split("/", 1)[1]: v for k, v in log.items() if k.startswith("Curriculum/")},
            "measured_terms": {k.split("/", 1)[1]: v for k, v in log.items() if k.startswith("Measured/")},
            "env_steps_total": totals["env_steps"],
            "episodes_total": totals["episodes"],
            "sim_seconds_total": totals["env_steps"] * dt,
            "wall_seconds_total": time.time() - started,
            "falls_total": totals["falls"],
            "non_finite_rewards_total": totals["non_finite_rewards"],
            "extras": extra,
        }) + "\n")
        rows.flush()

    env_step = self.env.step

    def step(actions):
        nonlocal it_steps, done_return, done_steps, done_count
        obs, rewards, dones, extras = env_step(actions)
        bad = ~torch.isfinite(rewards)
        if bad.any():  # a robot the simulator lost; it is reset by the blow_up termination. Counted, never hidden.
            totals["non_finite_rewards"] += int(bad.sum())
            rewards = torch.nan_to_num(rewards, nan=0.0, posinf=0.0, neginf=0.0)
        done = dones.bool()
        ep_return.add_(rewards)
        ep_steps.add_(1)
        finished = int(done.sum())
        if finished:
            falls = done & ~extras["time_outs"].bool() if "time_outs" in extras else done
            totals["episodes"] += finished
            totals["falls"] += int(falls.sum())
            done_return += float(ep_return[done].sum())
            done_steps += float(ep_steps[done].sum())
            done_count += finished
            ep_return[done] = 0
            ep_steps[done] = 0
        totals["env_steps"] += n_envs
        it_steps += 1
        for k, v in extras.get("log", {}).items():
            it_sums[k] = it_sums.get(k, 0.0) + float(v)
        for k, v in ladder.measure(u).items():  # every ladder term, rewarded or not: its mean over the robots
            it_sums["Measured/" + k] = it_sums.get("Measured/" + k, 0.0) + float(torch.nan_to_num(v).mean())
        return obs, rewards, dones, extras

    logger_log = self.logger.log

    def log(**kw):
        nonlocal it_steps, done_return, done_steps, done_count
        logger_log(**kw)
        n = kw["it"] + 1
        std = kw.get("action_std")
        row(n, {
            "learning_rate": kw.get("learning_rate"),
            "action_std": float(std.mean()) if std is not None else None,
            "losses": {k: float(v) for k, v in (kw.get("loss_dict") or {}).items()},
            "collect_seconds": kw.get("collect_time"),
            "learn_seconds": kw.get("learn_time"),
        })
        it_sums.clear()
        it_steps, done_return, done_steps, done_count = 0, 0.0, 0.0, 0
        if is_checkpoint(n) or n == self._scorbi_last:
            save(n)

    self.env.step = step
    self.logger.log = log
    self._scorbi_last = self.current_learning_iteration + num_learning_iterations
    self.logger.init_logging_writer()
    if self.current_learning_iteration == 0:
        row(0, {})  # before any step: the counters are all zero
        save(0)
    try:
        _learn(self, num_learning_iterations, init_at_random_ep_len)
    finally:
        rows.close()
        self.env.step = env_step
        with open(os.path.join(out, "finished.json"), "w") as f:
            json.dump({"finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "wall_seconds": time.time() - started,
                       "last_iteration": checkpoints[-1]["iteration"] if checkpoints else None, **totals}, f, indent=1)


OnPolicyRunner.learn = learn

if __name__ == "__main__":
    from isaaclab_rl.entrypoints import run_train_cli

    raise SystemExit(run_train_cli(["--rl_library", "rsl_rl", *sys.argv[1:]]))
