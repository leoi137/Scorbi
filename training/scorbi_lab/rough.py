"""The walk on ground that is not flat (research 0036 and 0037).

`Scorbi-Velocity-Rough` is the remote-control task (`production.RemoteEnvCfg`) with these changes
and no others. Commands, rewards and the eight disturbance groups stay.

  ground     terrain.house_terrain: ten levels of the house shapes, rough ground, slopes and steps.
  levels     a robot moves up a level when it did what it was told (ground.terrain_levels).
  contacts   Newton's collision detection for MuJoCo-Warp's: with MuJoCo-Warp's a mesh collides as its
             convex hull and a height field leaves the robot 11 mm low (research 0037).
  grip       each foot's friction from 0.1 to 1.3, for 0.5 to 1.3: a spill and a plastic bag are 0.1 to 0.3.
  critic     also sees the ground around the body, each foot's force and each foot's grip. The policy
             sees what it saw: 51 numbers, no ground.
  ends       a robot that walks off the terrain's edge is reset, counted as time up and not as a fall.

`Scorbi-Velocity-Flat-Remote-NewtonContacts` is the flat task with the contacts change alone: the
comparison that says what that one change does.
"""

from isaaclab_newton.physics import NewtonCollisionPipelineCfg, NewtonShapeCfg

from isaaclab.managers import CurriculumTermCfg as CurrTerm
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.utils import configclass

import torch

import isaaclab_tasks.core.velocity.mdp as mdp

from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.utils.noise import UniformNoiseCfg as Unoise

from .env_cfg import ObservationsCfg, TerminationsCfg
from .ladder import FEET_SENSOR, LEGS, Ladder2SpeedRewardsCfg, _feet_down
from .ground import foot_forces, foot_grip, ground, ground_scan, height_above_ground, terrain_levels
from .production import RemoteEnvCfg
from .terrain import house_terrain, pit_terrain


def newton_contacts(env_cfg) -> None:
    """Newton's collision pipeline with the contact stiffness of Isaac Lab's rough-ground preset."""
    physics = env_cfg.sim.physics
    physics.solver_cfg.use_mujoco_contacts = False
    physics.collision_cfg = NewtonCollisionPipelineCfg(max_triangle_pairs=2_500_000)
    physics.default_shape_cfg = NewtonShapeCfg(margin=0.0, ke=160000.0, kd=1100.0)


@configclass
class RoughObservationsCfg(ObservationsCfg):
    @configclass
    class CriticCfg(ObservationsCfg.CriticCfg):
        """The flat critic's 55 numbers first and in its order, so its weights can be carried over (train.py, `start_from`); then the ground."""

        base_height = ObsTerm(func=height_above_ground)
        foot_forces = ObsTerm(func=foot_forces, params={"sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_foot")})
        foot_grip = ObsTerm(func=foot_grip, params={"asset_cfg": SceneEntityCfg("robot", body_names=".*_foot")})
        ground_scan = ObsTerm(func=ground_scan)

    critic: CriticCfg = CriticCfg()


@configclass
class RoughTerminationsCfg(TerminationsCfg):
    off_the_edge = DoneTerm(func=mdp.terrain_out_of_bounds, params={"distance_buffer": 1.0}, time_out=True)


@configclass
class RoughCurriculumCfg:
    terrain_levels = CurrTerm(func=terrain_levels)


@configclass
class RoughEnvCfg(RemoteEnvCfg):
    """Task ``Scorbi-Velocity-Rough``."""

    observations: RoughObservationsCfg = RoughObservationsCfg()
    terminations: RoughTerminationsCfg = RoughTerminationsCfg()
    curriculum: RoughCurriculumCfg = RoughCurriculumCfg()

    def __post_init__(self):
        super().__post_init__()
        newton_contacts(self)
        terrain = self.scene.terrain
        terrain.terrain_type = "generator"
        terrain.terrain_generator = house_terrain()
        terrain.max_init_terrain_level = 2
        for key in ("static_friction_range", "dynamic_friction_range"):
            self.events.foot_friction.params[key] = (0.1, 1.3)


@configclass
class RemoteNewtonContactsEnvCfg(RemoteEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-NewtonContacts``: the flat remote-control task with Newton's collision detection."""

    def __post_init__(self):
        super().__post_init__()
        newton_contacts(self)


# ── probes: one change each against RoughEnvCfg (research 0038) ───────────
@configclass
class RoughNoScanEnvCfg(RoughEnvCfg):
    """Task ``Scorbi-Velocity-Rough-NoScan``: the critic without the ground around the body. It keeps the foot forces and grips."""

    def __post_init__(self):
        super().__post_init__()
        self.observations.critic.ground_scan = None


def foot_stumble(env, sensor_cfg: SceneEntityCfg, ratio: float = 2.0, least: float = 0.3) -> torch.Tensor:
    """How many feet are being pushed sideways harder than up: a foot against the side of a threshold or a block.

    A foot carrying weight is pushed straight up by the ground, on a slope too, so this is zero for a
    foot that stands or steps cleanly. Counted when the force along the floor is over `ratio` times
    the force up and the whole force is over `least` N.
    """
    force = torch.nan_to_num(env.scene.sensors[sensor_cfg.name].data.net_forces_w_history.torch[:, 0, sensor_cfg.body_ids], nan=0.0)
    side, up = force[..., :2].norm(dim=-1), force[..., 2].abs()
    return ((side > ratio * up) & (force.norm(dim=-1) > least)).float().sum(dim=1)


@configclass
class RoughStumbleRewardsCfg(Ladder2SpeedRewardsCfg):
    # 0.01 for each control step a foot is against something: a third of a step's full pay for following the command
    foot_stumble = RewTerm(func=foot_stumble, weight=-0.5, params={"sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_foot")})


@configclass
class RoughStumbleEnvCfg(RoughEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Stumble``: a cost on feet hitting things side-on."""

    rewards: RoughStumbleRewardsCfg = RoughStumbleRewardsCfg()


def foot_low(env, asset_cfg: SceneEntityCfg, lift: float = 0.025, ahead: float = 0.02, speed_ref: float = 0.2, at_rest: float = 0.0125) -> torch.Tensor:
    """A foot that moves along the ground without being lifted over it: `ladder.foot_drag` on ground that is not flat.

    For each foot: (how far it is from `lift` over the ground, as a share of `lift`)^2 x (its speed along
    the ground / 0.2 m/s). The ground is the higher of the ground under the foot and the ground `ahead`
    of it the way it is moving, so a foot nearing a threshold is asked to be over the threshold. A foot
    that stands still costs nothing. The walk of every run so far stops at ridges and steps taller
    than about 15 mm (research 0038 to 0040): nothing asked its feet to go higher than a flat floor needs.
    """
    data = env.scene[asset_cfg.name].data
    pos = torch.nan_to_num(data.body_link_pos_w.torch[:, asset_cfg.body_ids], nan=0.0)
    vel = torch.nan_to_num(data.body_link_lin_vel_w.torch[:, asset_cfg.body_ids, :2], nan=0.0)
    speed = vel.norm(dim=-1)
    g = ground(env)
    if g is None:
        floor = env.scene.env_origins[:, 2:3]
    else:
        floor = torch.maximum(g.height(pos[..., :2]), g.height(pos[..., :2] + ahead * vel / speed.clamp(min=1e-3)[..., None]))
    short = torch.clamp((at_rest + lift - (pos[..., 2] - floor)) / lift, min=0.0, max=1.5)
    return torch.sum(torch.square(short) * speed / speed_ref, dim=1)


@configclass
class RoughLiftRewardsCfg(Ladder2SpeedRewardsCfg):
    # Priced on remote_a's own walk on this ground (research 0040): at -0.3, the weight of the flat ladder's foot_drag, it cost
    # 1.6 times what following the command pays, and that term parked the robot once (research 0010). At -0.05 it costs a quarter.
    foot_low = RewTerm(func=foot_low, weight=-0.05, params={"asset_cfg": SceneEntityCfg("robot", body_names=".*_foot")})


@configclass
class RoughLiftEnvCfg(RoughEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Lift``: a cost on feet that move low over the ground."""

    rewards: RoughLiftRewardsCfg = RoughLiftRewardsCfg()


def foot_under(env, asset_cfg: SceneEntityCfg, sensor_cfg: SceneEntityCfg, command_name: str = "base_velocity", lift: float = 0.025, ahead: float = 0.02,
               radius: float = 0.0135, rise: float = 0.005) -> torch.Tensor:
    """Feet that are not over what is in front of them, counted per time and not per speed (research 0041).

    `foot_low` charged by the foot's speed, so the fastest commands paid most and the robot stopped
    obeying them. Here each foot costs (how far its underside is from `lift` over the ground, as a
    share of `lift`)^2 while it is in the air, or while the ground `ahead` of it, the way the robot is
    told to go, is more than `rise` higher than the ground under it: a foot stopped against a
    threshold keeps costing until it is lifted. "The ground" is the higher of the two. A foot that
    stands on level ground costs nothing, and so does any foot `lift` over the ground.
    """
    data = env.scene[asset_cfg.name].data
    pos = torch.nan_to_num(data.body_link_pos_w.torch[:, asset_cfg.body_ids], nan=0.0)
    vel = torch.nan_to_num(data.body_link_lin_vel_w.torch[:, asset_cfg.body_ids, :2], nan=0.0)
    forces = env.scene.sensors[sensor_cfg.name].data.net_forces_w_history.torch[:, :, sensor_cfg.body_ids]
    in_air = torch.nan_to_num(forces, nan=0.0).norm(dim=-1).amax(dim=1) < 0.3
    g = ground(env)
    if g is None:
        under = front = env.scene.env_origins[:, 2:3].expand(-1, pos.shape[1])
    else:
        told = env.command_manager.get_command(command_name)[:, :2]
        yaw = torch.nan_to_num(data.heading_w.torch, nan=0.0)
        cos, sin = torch.cos(yaw), torch.sin(yaw)
        way = torch.stack([cos * told[:, 0] - sin * told[:, 1], sin * told[:, 0] + cos * told[:, 1]], dim=-1)[:, None, :].expand(-1, pos.shape[1], -1)
        way = torch.where((told.norm(dim=-1) > 0.01)[:, None, None], way, vel)  # told only to turn or stand: the way the foot itself moves
        way = way / way.norm(dim=-1, keepdim=True).clamp(min=1e-3)
        under, front = g.height(pos[..., :2]), g.height(pos[..., :2] + ahead * way)
    short = torch.clamp((lift - (pos[..., 2] - radius - torch.maximum(under, front))) / lift, min=0.0, max=1.0)
    return torch.sum(torch.square(short) * (in_air | (front - under > rise)), dim=1)


@configclass
class RoughUnder1RewardsCfg(Ladder2SpeedRewardsCfg):
    # priced on remote_a's own walk on this ground: 15 to 20% of what following the command pays (research 0041)
    foot_under = RewTerm(func=foot_under, weight=-0.1, params={"asset_cfg": SceneEntityCfg("robot", body_names=".*_foot"), "sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_foot")})


@configclass
class RoughUnder1EnvCfg(RoughEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Under1``: a cost per time on feet that are not over what is in front of them."""

    rewards: RoughUnder1RewardsCfg = RoughUnder1RewardsCfg()


@configclass
class RoughUnder2RewardsCfg(Ladder2SpeedRewardsCfg):
    # 31 to 43% of what following the command pays
    foot_under = RewTerm(func=foot_under, weight=-0.2, params={"asset_cfg": SceneEntityCfg("robot", body_names=".*_foot"), "sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_foot")})


@configclass
class RoughUnder2EnvCfg(RoughEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Under2``: Under1 at twice the weight."""

    rewards: RoughUnder2RewardsCfg = RoughUnder2RewardsCfg()


def _one_step_old(env, key: str, now: torch.Tensor) -> torch.Tensor:
    """`now` as it was one control step ago; after a reset there is nothing older, and it is `now`."""
    store = env.__dict__.setdefault("_scorbi_old", {})
    step, kept = int(env.common_step_counter), store.get(key)
    if kept is None:
        kept = {"step": step, "before": now, "latest": now}
    elif kept["step"] != step:  # asked twice in one step, it answers the same
        kept = {"step": step, "before": kept["latest"], "latest": now}
    store[key] = kept
    length = getattr(env, "episode_length_buf", None)
    return now if length is None else torch.where((length == 0)[:, None], now, kept["before"])


def joint_pos_old(env) -> torch.Tensor:
    return _one_step_old(env, "joint_pos", mdp.joint_pos_rel(env).clone())


def joint_vel_old(env) -> torch.Tensor:
    return _one_step_old(env, "joint_vel", mdp.joint_vel_rel(env).clone())


@configclass
class OldJointsPolicyCfg(ObservationsCfg.PolicyCfg):
    """The policy's 51 numbers with the joint angles and speeds of one control step (0.02 s) ago: a servo bus answers late."""

    joint_pos = ObsTerm(func=joint_pos_old, noise=Unoise(n_min=-0.01, n_max=0.01))
    joint_vel = ObsTerm(func=joint_vel_old, noise=Unoise(n_min=-0.5, n_max=0.5))


@configclass
class RoughOldJointsObservationsCfg(RoughObservationsCfg):
    policy: OldJointsPolicyCfg = OldJointsPolicyCfg()


@configclass
class RoughOldJointsEnvCfg(RoughEnvCfg):
    """Task ``Scorbi-Velocity-Rough-OldJoints``: the policy's joint readings are one control step old."""

    observations: RoughOldJointsObservationsCfg = RoughOldJointsObservationsCfg()


@configclass
class MemoryPolicyCfg(ObservationsCfg.PolicyCfg):
    """The policy's 51 numbers of this control step and of the four before it (0.08 s back): 255 numbers.

    A robot that cannot see the ground can still feel it: a leg that lags its command, a body that
    tips. One reading shows where things are; five show how they are changing. Isaac Lab keeps each
    term's five readings together, oldest first (train.py, `newest_readings`, maps a saved walk onto them).
    """

    def __post_init__(self):
        super().__post_init__()
        self.history_length = 5
        self.flatten_history_dim = True


@configclass
class RoughMemoryObservationsCfg(RoughObservationsCfg):
    policy: MemoryPolicyCfg = MemoryPolicyCfg()


@configclass
class RoughMemoryEnvCfg(RoughEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Memory``: the policy also gets its four last readings."""

    observations: RoughMemoryObservationsCfg = RoughMemoryObservationsCfg()


@configclass
class FlatMemoryObservationsCfg(ObservationsCfg):
    policy: MemoryPolicyCfg = MemoryPolicyCfg()


@configclass
class RemoteMemoryEnvCfg(RemoteEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Memory``: the flat task with the same five readings, to test such a policy."""

    observations: FlatMemoryObservationsCfg = FlatMemoryObservationsCfg()


@configclass
class FlatOldJointsObservationsCfg(ObservationsCfg):
    policy: OldJointsPolicyCfg = OldJointsPolicyCfg()


@configclass
class RemoteOldJointsEnvCfg(RemoteEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-OldJoints``: the flat task with the same old readings, to test such a policy on a flat floor."""

    observations: FlatOldJointsObservationsCfg = FlatOldJointsObservationsCfg()


# ── four feet on the floor at rest, and feet that share a walk (research 0092) ──
def _told_to_stand(env, command_name: str) -> torch.Tensor:
    return env.command_manager.get_command(command_name).abs().sum(dim=1) < 1e-6


def feet_down_at_rest(env, sensor_cfg: SceneEntityCfg = FEET_SENSOR, command_name: str = "base_velocity") -> torch.Tensor:
    """Told to stand: the share of the four feet that press on the floor.

    The walk was paid for the speed it is told and for nothing at rest: at 4,000 updates it stood on three feet in 32
    tries of 32, and the owner saw it on the website (research 0091).
    """
    return _feet_down(env, sensor_cfg).float().mean(dim=1) * _told_to_stand(env, command_name)


def stance_at_rest(env, asset_cfg: SceneEntityCfg = LEGS, command_name: str = "base_velocity", slack: float = 0.5) -> torch.Tensor:
    """Told to stand: 1 with the 12 leg joints at the stance, less in a straight line with their mean distance [rad], 0 at `slack`."""
    data = env.scene[asset_cfg.name].data
    away = (data.joint_pos.torch[:, asset_cfg.joint_ids] - data.default_joint_pos.torch[:, asset_cfg.joint_ids]).abs().mean(dim=1)
    return (1.0 - away / slack).clamp(min=0.0) * _told_to_stand(env, command_name)


def uneven_feet(env, sensor_cfg: SceneEntityCfg = FEET_SENSOR, command_name: str = "base_velocity", seconds: float = 2.0) -> torch.Tensor:
    """Told to move: how unevenly the four feet have shared the floor over about the last `seconds`.

    Each foot's share of the time on the floor is kept as a running mean; this is the spread (standard deviation) of
    the four. At 0.18 m/s the kept walk's feet were down 40, 50, 72 and 85% of the time: it limps (research 0091).
    """
    down = _feet_down(env, sensor_cfg).float()
    if not hasattr(env, "_feet_share"):
        env._feet_share = torch.full_like(down, 0.5)
    env._feet_share[env.episode_length_buf <= 1] = 0.5
    env._feet_share += env.step_dt / seconds * (down - env._feet_share)
    return env._feet_share.std(dim=1) * ~_told_to_stand(env, command_name)


@configclass
class RoughRestEnvCfg(RoughEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Rest``: Rough, told to stand twice as often (20%), and paid there for four feet down (1 a second) and the stance (0.5)."""

    def __post_init__(self):
        super().__post_init__()
        self.commands.base_velocity.rel_standing_envs = 0.2
        self.rewards.feet_down_at_rest = RewTerm(func=feet_down_at_rest, weight=1.0)
        self.rewards.stance_at_rest = RewTerm(func=stance_at_rest, weight=0.5)


@configclass
class RoughRestEvenEnvCfg(RoughRestEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Rest-Even``: Rough-Rest, and a cost of 2 a second times the spread of the feet's shares of the floor while moving."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.uneven_feet = RewTerm(func=uneven_feet, weight=-2.0)


# ── at rest, the least loaded foot carries its share (research 0094) ──────
def feet_share_at_rest(env, sensor_cfg: SceneEntityCfg = FEET_SENSOR, command_name: str = "base_velocity") -> torch.Tensor:
    """Told to stand: the least loaded foot's force as a share of a quarter of what the four carry together, up to 1.

    `feet_down_at_rest` counted a foot that presses with 0.3 N as down: both walks trained with it still stood on
    three feet in the test, the fourth foot touching or hovering (research 0092). A foot that carries nothing pays
    nothing here.
    """
    force = env.scene.sensors[sensor_cfg.name].data.net_forces_w_history.torch[:, 0, sensor_cfg.body_ids].norm(dim=-1)
    quarter = force.sum(dim=1).clamp(min=1e-3) / 4.0
    return (force.amin(dim=1) / quarter).clamp(max=1.0) * _told_to_stand(env, command_name)


@configclass
class RoughRest2EnvCfg(RoughEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Rest2``: Rough, told to stand 20% of the time, and paid there 2 a second for a least loaded foot that carries its share and 1 for the stance."""

    standing_share: float = 0.2

    def __post_init__(self):
        super().__post_init__()
        self.commands.base_velocity.rel_standing_envs = self.standing_share
        self.rewards.feet_share_at_rest = RewTerm(func=feet_share_at_rest, weight=2.0)
        self.rewards.stance_at_rest = RewTerm(func=stance_at_rest, weight=1.0)


@configclass
class RoughRest2RareEnvCfg(RoughRest2EnvCfg):
    """Task ``Scorbi-Velocity-Rough-Rest2-Rare``: Rough-Rest2 told to stand 10% of the time, as the kept walk was."""

    standing_share: float = 0.1


@configclass
class RoughRest2RareEvenEnvCfg(RoughRest2RareEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Rest2-Rare-Even``: Rough-Rest2-Rare and 0092's cost on feet that share the floor unevenly while moving (research 0095)."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.uneven_feet = RewTerm(func=uneven_feet, weight=-2.0)


@configclass
class RoughRest2RareEven3EnvCfg(RoughRest2RareEvenEnvCfg):
    """Task ``Scorbi-Velocity-Rough-Rest2-Rare-Even3``: Rest2-Rare-Even with three times the cost on uneven feet, 6 a second (research 0096)."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.uneven_feet.weight = -6.0


# ── the website's friction cone, and commands down to a crawl (research 0097) ──
def site_cone(cfg) -> None:
    """The website's friction cone: elliptic, impratio 100. It holds a loaded foot where the pyramidal cone at impratio 1 lets it creep."""
    cfg.sim.physics.solver_cfg.cone = "elliptic"
    cfg.sim.physics.solver_cfg.impratio = 100.0


def share_of_asked_speed(env, command_name: str = "base_velocity", asset_cfg: SceneEntityCfg = SceneEntityCfg("robot")) -> torch.Tensor:
    """Told to walk: the body's speed along the asked direction as a share of the asked speed, 0 to 1.

    The tracking reward is as wide as 0.075 m/s: standing still earns 93% of it at a command of 0.02 m/s, and the walk
    that was also paid at rest stood still under 0.045 m/s on the website (research 0097). This pays the same for half
    of 0.02 m/s as for half of 0.4.
    """
    command = env.command_manager.get_command(command_name)[:, :2]
    asked = command.norm(dim=1)
    along = (env.scene[asset_cfg.name].data.root_lin_vel_b.torch[:, :2] * command).sum(dim=1) / asked.clamp(min=1e-6).square()
    return along.clamp(0.0, 1.0) * (asked > 1e-6)


@configclass
class RemoteSiteContactsEnvCfg(RemoteEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-SiteContacts``: the flat remote task with the website's friction cone, to test a walk in."""

    def __post_init__(self):
        super().__post_init__()
        site_cone(self)


@configclass
class RemoteRest2SiteEnvCfg(RemoteEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Rest2-Site``: the flat remote task in the website's friction cone, with Rest2-Rare's rewards at rest,
    commands down to 0.02 m/s, and 0.5 a second for the share of the asked speed it walks at.

    The rough task does not run in this cone: `RoughEnvCfg` with `site_cone` stops at its first step with a CUDA illegal
    memory access (research 0097). The critic is the rough task's, so a rough walk's critic carries over whole.
    """

    observations: RoughObservationsCfg = RoughObservationsCfg()

    def __post_init__(self):
        super().__post_init__()
        site_cone(self)
        self.commands.base_velocity.min_speed = 0.02
        self.rewards.feet_share_at_rest = RewTerm(func=feet_share_at_rest, weight=2.0)
        self.rewards.stance_at_rest = RewTerm(func=stance_at_rest, weight=1.0)
        self.rewards.share_of_asked_speed = RewTerm(func=share_of_asked_speed, weight=0.5)


@configclass
class RemoteRest2SiteCrawlEnvCfg(RemoteRest2SiteEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl``: Rest2-Site with the share of the asked speed paid 2 a second, not 0.5 (research 0098)."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.share_of_asked_speed.weight = 2.0


# ── a crawl in every direction, and a slow turn (research 0099) ───────────
def share_of_asked_turn(env, command_name: str = "base_velocity", asset_cfg: SceneEntityCfg = SceneEntityCfg("robot")) -> torch.Tensor:
    """Told to turn: the body's turn rate the asked way as a share of the asked rate, 0 to 1. `share_of_asked_speed` for the turn."""
    asked = env.command_manager.get_command(command_name)[:, 2]
    turned = env.scene[asset_cfg.name].data.root_ang_vel_b.torch[:, 2] * torch.sign(asked) / asked.abs().clamp(min=1e-6)
    return turned.clamp(0.0, 1.0) * (asked.abs() > 1e-6)


@configclass
class RemoteRest2SiteCrawl2EnvCfg(RemoteRest2SiteCrawlEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2``: Rest2-Site-Crawl with one command in five a crawl (0.02 to 0.07 m/s in any
    direction, or a turn of 0.1 to 0.3 rad/s), and the share of the asked turn rate paid 2 a second as the share of the asked speed is."""

    def __post_init__(self):
        super().__post_init__()
        self.commands.base_velocity.rel_crawl_envs = 0.2
        self.rewards.share_of_asked_turn = RewTerm(func=share_of_asked_turn, weight=2.0)


@configclass
class RemoteRest2SiteCrawl2CalmEnvCfg(RemoteRest2SiteCrawl2EnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm``: Rest2-Site-Crawl2 with the change of the action from one step to the
    next costing four times as much (0.2, not 0.05). On the website W9's legs stepped more often and accelerated 21 to 42% harder
    than the live walk's (research 0099)."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.action_rate.weight = -0.2


# ── steps that last (research 0100) ───────────────────────────────────────
def _paired(cfg) -> None:
    from .ladder import paired_steps

    cfg.rewards.paired_steps = RewTerm(func=paired_steps, weight=15.0, params={"sensor_cfg": SceneEntityCfg("contact_forces", body_names=".*_foot")})


@configclass
class RemoteRest2SiteCrawl2PairedEnvCfg(RemoteRest2SiteCrawl2EnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Paired``: Rest2-Site-Crawl2 with `ladder.paired_steps` paid at 15: each
    touchdown pays for a swing longer than 0.1 s (up to 0.2 s) that followed a stance at least as long, and costs for a shorter one.
    Every walk of December swings its feet for under 0.1 s on average (research 0100)."""

    def __post_init__(self):
        super().__post_init__()
        _paired(self)


@configclass
class RemoteRest2SiteCrawl2CalmPairedEnvCfg(RemoteRest2SiteCrawl2CalmEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Paired``: Rest2-Site-Crawl2-Calm with `paired_steps` at 15 (research 0100)."""

    def __post_init__(self):
        super().__post_init__()
        _paired(self)


# ── the asked speed and no more (research 0101) ───────────────────────────
def near_asked_speed(env, command_name: str = "base_velocity", asset_cfg: SceneEntityCfg = SceneEntityCfg("robot")) -> torch.Tensor:
    """Told to walk: 1 at the asked speed along the asked direction, falling in a straight line to 0 at standing still and at three times the asked speed.

    `share_of_asked_speed` pays the same at twice the asked speed as at the asked speed, and the walks trained on it
    crawl at 1.5 to 2.3 times what the website asks (research 0101). Zero only at three times, not twice: a walk at 2.3 times
    the asked has to be paid more for slowing down, or standing still is as good.
    """
    command = env.command_manager.get_command(command_name)[:, :2]
    asked = command.norm(dim=1)
    along = (env.scene[asset_cfg.name].data.root_lin_vel_b.torch[:, :2] * command).sum(dim=1) / asked.clamp(min=1e-6).square()
    return torch.where(along < 1.0, along, 1.0 - (along - 1.0) / 2.0).clamp(0.0, 1.0) * (asked > 1e-6)


def near_asked_turn(env, command_name: str = "base_velocity", asset_cfg: SceneEntityCfg = SceneEntityCfg("robot")) -> torch.Tensor:
    """Told to turn: 1 at the asked turn rate, falling to 0 at no turn and at three times the asked rate. `near_asked_speed` for the turn."""
    asked = env.command_manager.get_command(command_name)[:, 2]
    turned = env.scene[asset_cfg.name].data.root_ang_vel_b.torch[:, 2] * torch.sign(asked) / asked.abs().clamp(min=1e-6)
    return torch.where(turned < 1.0, turned, 1.0 - (turned - 1.0) / 2.0).clamp(0.0, 1.0) * (asked.abs() > 1e-6)


@configclass
class RemoteRest2SiteCrawl2CalmExactEnvCfg(RemoteRest2SiteCrawl2CalmEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact``: Rest2-Site-Crawl2-Calm with the two shares of the asked
    replaced by `near_asked_speed` and `near_asked_turn` at the same 2 a second, and the crawl's turns drawn from 0.07 rad/s, not 0.1
    (the website asks for 0.1, which was the edge of the range)."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.share_of_asked_speed = None
        self.rewards.share_of_asked_turn = None
        self.rewards.near_asked_speed = RewTerm(func=near_asked_speed, weight=2.0)
        self.rewards.near_asked_turn = RewTerm(func=near_asked_turn, weight=2.0)
        self.commands.base_velocity.crawl_turn = (0.07, 0.3)


@configclass
class RemoteRest2SiteCrawl2CalmExact4EnvCfg(RemoteRest2SiteCrawl2CalmExactEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact4``: -Calm-Exact with `near_asked_speed` and `near_asked_turn`
    paid 4 a second, not 2. At 2 the crawls came down from 1.5 to 2.6 times the asked to 1.1 to 1.6 (research 0102)."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.near_asked_speed.weight = 4.0
        self.rewards.near_asked_turn.weight = 4.0


@configclass
class RemoteRest2SiteCrawl2CalmExactLowEnvCfg(RemoteRest2SiteCrawl2CalmExactEnvCfg):
    """Task ``Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact-Low``: -Calm-Exact with 35 commands in 100 a crawl, not 20.
    Trained on with 20, the walks paid for the asked speed stop walking at 0.02 m/s again (research 0102)."""

    def __post_init__(self):
        super().__post_init__()
        self.commands.base_velocity.rel_crawl_envs = 0.35


# ── out of a pit (research 0104; request 21 of the video orbs) ────────────
def _pit(cfg) -> None:
    """Steps only, started as high as level 6, and told little but to walk forward: the house test walks forward at 0.18 m/s."""
    cfg.scene.terrain.terrain_generator = pit_terrain()
    cfg.scene.terrain.max_init_terrain_level = 6
    command = cfg.commands.base_velocity
    # the sampler wants ranges that reach below zero and a floor inside them (commands_impl.py)
    command.ranges.lin_vel_x = (-0.05, 0.25)
    command.ranges.lin_vel_y = (-0.05, 0.05)
    command.ranges.ang_vel_z = (-0.4, 0.4)
    command.min_speed = 0.045
    command.rel_standing_envs = 0.02
    command.rel_spin_envs = 0.0
    command.rel_slow_envs = 0.0


@configclass
class RoughPitEnvCfg(RoughUnder1EnvCfg):
    """Task ``Scorbi-Velocity-Rough-Pit``: Rough-Under1 on steps only (`terrain.pit_terrain`), forward commands. A specialist for one
    piece of the house ground, not a walk for the remote control: it is not asked to go backward, sideways fast, or to spin."""

    def __post_init__(self):
        super().__post_init__()
        _pit(self)


@configclass
class RoughPitUnder2EnvCfg(RoughUnder2EnvCfg):
    """Task ``Scorbi-Velocity-Rough-Pit-Under2``: Rough-Pit with the cost on feet that are not over what is in front of them doubled."""

    def __post_init__(self):
        super().__post_init__()
        _pit(self)

