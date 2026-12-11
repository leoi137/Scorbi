"""The carry as one network (research 0075): the walk's task with an item in the claw and the arm the policy's own.

Until now a test joined three parts: the grab's network held, the walk's network took the legs and a script moved
the arm (research 0069). The item was lost in the hand-over and in the turns. Here one policy drives all 15 joints.
It is the walk's policy made wider, so it starts as the walk with an arm that holds still:

  - a try starts where a grab's test ended with the item held (`check_grab.py --save_state`, the file named by
    SCORBI_BANK), each robot on a state of its own item;
  - the legs are the walk's action term. The arm and the claw are a second term, `arm`: its targets are where the
    arm was when the try started, the claw `SQUEEZE` further shut, plus 0.25 x action, low-passed like the grab's;
  - the policy's inputs are the walk's 51, then the arm's three last actions and the claw motor's effort: 55. New
    inputs and new actions come after the walk's, so that `train.py` can carry the walk's weights over
    (SCORBI_START_APPEND=1) with zeros for the new ones;
  - rewards: the walk's, and for the item kept in the claw and seated at the grip point. A try ends when the item
    is lost.
"""

import os

import numpy as np
import torch

from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.utils import configclass

import isaaclab_tasks.core.velocity.mdp as mdp

from .carry import CarryItemsEnvCfg
from .grab import (CLAW, FOREARM, SteadyJointPositionAction, SteadyJointPositionActionCfg, claw_effort, claw_over, grip_to_item, held_seated,
                   item_half, item_index, item_rise, item_rise_obs, item_vel, items_spawn, stiff_contacts, target_rate, twist_contacts, SITE_ITEMS, SITE_STIFF)
from .rewards import track_twist_exp
from .robot import ARM_JOINTS, MOTOR

LIFT_ARM = 0.4  # rad: the upper arm's target is this far above where it was when the try started. The walk stands 15 mm lower than the grab, and an arm left where it was hangs the item 5 to 15 mm over the floor (the website's test, 10 December)
SQUEEZE = 0.11  # rad: the claw's target is this far past where the claw was when the try started, as in the hand-over test
KEPT_NEAR = 0.04  # m from the grip point, and
KEPT_UP = 0.02  # m over where the item rests: the hand-over test's "kept"
LOST_NEAR = 0.06  # m: further from the grip point than this, or
LOST_UP = 0.012  # m: lower than this, the item is lost and the try ends


class ArmHoldAction(SteadyJointPositionAction):
    """Arm and claw targets = where they were when the try started (the upper arm `lift` higher and the elbow as much the other way, the claw `squeeze` further shut) + scale x action."""

    cfg: "ArmHoldActionCfg"

    def __init__(self, cfg, env):
        super().__init__(cfg, env)
        self._offset = self._asset.data.default_joint_pos.torch[:, self._joint_ids].clone()
        names = list(self._joint_names)
        self._claw, self._shoulder, self._elbow = names.index("claw"), names.index("arm_shoulder"), names.index("arm_elbow")

    def process_actions(self, actions: torch.Tensor):
        fresh = self._fresh.clone()
        if fresh.any():
            now = torch.nan_to_num(self._asset.data.joint_pos.torch[:, self._joint_ids], nan=0.0).clone()
            now[:, self._claw] -= self.cfg.squeeze
            now[:, self._shoulder] += self.cfg.lift
            now[:, self._elbow] -= self.cfg.lift  # the forearm keeps its angle to level: the claw rises about 30 mm and does not tilt
            self._offset = torch.where(fresh[:, None], now.clamp(self._lowest, self._highest), self._offset)
        super().process_actions(actions)


@configclass
class ArmHoldActionCfg(SteadyJointPositionActionCfg):
    class_type: type = ArmHoldAction
    squeeze: float = SQUEEZE
    lift: float = LIFT_ARM


def reset_from_bank(env, env_ids: torch.Tensor, file: str) -> None:
    """Start each robot where a grab's test ended holding that robot's own item. Runs after the other reset events."""
    robot, item = env.scene["robot"], env.scene["item"]
    if not isinstance(env_ids, torch.Tensor):
        env_ids = torch.arange(env.num_envs, device=env.device)[env_ids]
    if not hasattr(env, "_bank"):
        st = dict(np.load(file))
        assert list(st["joint_names"]) == list(robot.joint_names), "the bank is of another robot"
        T = lambda k: torch.tensor(st[k], device=env.device)  # noqa: E731
        ok = T("alive").bool() & T("held").bool()
        many = len(env.cfg.scene.item.spawn.assets_cfg)
        bank_item, env_item = item_index(len(ok), env.device, many), item_index(env.num_envs, env.device, many)
        half, bank_half = item_half(env), T("item_half").float()
        rows = torch.zeros(many, len(ok), dtype=torch.long, device=env.device)
        counts = torch.zeros(many, dtype=torch.long, device=env.device)
        for k in range(many):
            assert torch.allclose(half[env_item == k][0], bank_half[bank_item == k][0], atol=1e-4), f"item {k} of the bank is not item {k} of this task"
            ids = torch.nonzero(ok & (bank_item == k)).squeeze(1)
            counts[k] = len(ids)
            rows[k, : len(ids)] = ids
        env._bank = {"rows": rows, "counts": counts, "env_item": env_item, **{k: T(k).float() for k in ("root_pose", "root_vel", "joint_pos", "joint_vel", "item_pose", "item_vel")}}
        print(f"[bank] {os.path.basename(file)}: held states per item {counts.tolist()}", flush=True)
    b = env._bank
    k = b["env_item"][env_ids]
    has = b["counts"][k] > 0  # an item the grab never held has no state: those robots keep the walk's reset, and their try ends at once
    env_ids, k = env_ids[has], k[has]
    if len(env_ids) == 0:
        return
    pick = b["rows"][k, (torch.rand(len(env_ids), device=env.device) * b["counts"][k]).long()]
    origin = env.scene.env_origins[env_ids]
    root, thing = b["root_pose"][pick].clone(), b["item_pose"][pick].clone()
    root[:, :3] += origin
    thing[:, :3] += origin
    robot.write_root_link_pose_to_sim_index(root_pose=root, env_ids=env_ids)
    robot.write_root_com_velocity_to_sim_index(root_velocity=b["root_vel"][pick], env_ids=env_ids)
    robot.write_joint_position_to_sim_index(position=b["joint_pos"][pick], env_ids=env_ids)
    robot.write_joint_velocity_to_sim_index(velocity=b["joint_vel"][pick], env_ids=env_ids)
    item.write_root_link_pose_to_sim_index(root_pose=thing, env_ids=env_ids)
    item.write_root_com_velocity_to_sim_index(root_velocity=b["item_vel"][pick], env_ids=env_ids)


def item_kept(env, asset_cfg: SceneEntityCfg, near: float = KEPT_NEAR, up: float = KEPT_UP) -> torch.Tensor:
    """1 while the item is within `near` of the grip point and `up` or more over where it rests: the test's "kept"."""
    return ((grip_to_item(env, asset_cfg).norm(dim=1) < near) & (item_rise(env) >= up)).float()


def item_lost(env, asset_cfg: SceneEntityCfg, near: float = LOST_NEAR, up: float = LOST_UP) -> torch.Tensor:
    return (grip_to_item(env, asset_cfg).norm(dim=1) > near) | (item_rise(env) < up)


@configclass
class CarryNetEnvCfg(CarryItemsEnvCfg):
    """Task ``Scorbi-Carry-Net``: the walk's commands with one of the grab's eight boxes in the claw, and all 15 joints the policy's."""

    def __post_init__(self):
        super().__post_init__()
        stiff_contacts(self.scene.item.spawn)
        # the legs as in the walk, without the script that holds the arm or takes the legs; the arm is a term of its own
        legs = self.actions.joint_pos
        legs.arm_scripted, legs.arm_poses, legs.handoff_every_s = False, None, 0.0
        self.actions.arm = ArmHoldActionCfg(asset_name="robot", joint_names=ARM_JOINTS, preserve_order=True, scale=0.25, use_default_offset=True, smoothing=0.3, max_rate=3.0)
        for group in (self.observations.policy, self.observations.critic):
            group.actions = ObsTerm(func=mdp.last_action, params={"action_name": "joint_pos"})
            group.arm_actions = ObsTerm(func=mdp.last_action, params={"action_name": "arm"})
            group.claw_effort = ObsTerm(func=claw_effort, params={"asset_cfg": CLAW})
        critic = self.observations.critic  # what only the simulator knows about the item
        critic.grip_to_item = ObsTerm(func=grip_to_item, params={"asset_cfg": FOREARM})
        critic.item_rise = ObsTerm(func=item_rise_obs)
        critic.item_vel = ObsTerm(func=item_vel)
        self.events.from_bank = EventTerm(func=reset_from_bank, mode="reset", params={"file": os.environ.get("SCORBI_BANK", "")})
        # As much as the walk's tracking pays at its best (1.5 a second) for each: kept, and seated.
        self.rewards.item_kept = RewTerm(func=item_kept, weight=1.5, params={"asset_cfg": FOREARM})
        self.rewards.item_seated = RewTerm(func=held_seated, weight=1.5, params={"asset_cfg": FOREARM, "height": KEPT_UP})
        self.rewards.claw_over = RewTerm(func=claw_over, weight=-10.0, params={"claw_cfg": CLAW})  # as the grab's: a squeeze over the rated torque
        self.rewards.arm_rate = RewTerm(func=target_rate, weight=-30.0, params={"term": "arm"})  # as the grab's: arm targets that do not flip
        self.terminations.item_lost = DoneTerm(func=item_lost, params={"asset_cfg": FOREARM})


@configclass
class CarryNetSiteEnvCfg(CarryNetEnvCfg):
    """Task ``Scorbi-Carry-Net-Site``: Carry-Net with the items of ``Scorbi-Grab-Site`` (the website's block, pen and pencil beside the eight boxes)."""

    def __post_init__(self):
        super().__post_init__()
        self.scene.item.spawn = items_spawn(SITE_ITEMS)
        twist_contacts(self.scene.item.spawn)
        stiff_contacts(self.scene.item.spawn)


# ── the item pays only while the command is followed (research 0077) ──────
def kept_following(env, asset_cfg: SceneEntityCfg, command_name: str, lin_std: float, ang_std: float) -> torch.Tensor:
    """`item_kept` times the walk's own tracking kernel (0 to 1): a kept item pays nothing to a robot that does not do what it is told."""
    return item_kept(env, asset_cfg) * track_twist_exp(env, command_name, lin_std, ang_std)


def seated_following(env, asset_cfg: SceneEntityCfg, command_name: str, lin_std: float, ang_std: float) -> torch.Tensor:
    return held_seated(env, asset_cfg, height=KEPT_UP) * track_twist_exp(env, command_name, lin_std, ang_std)


def _gate(cfg) -> None:
    follow = {"asset_cfg": FOREARM, **{k: cfg.rewards.track_twist_exp.params[k] for k in ("command_name", "lin_std", "ang_std")}}
    cfg.rewards.item_kept = RewTerm(func=kept_following, weight=1.5, params=dict(follow))
    cfg.rewards.item_seated = RewTerm(func=seated_following, weight=1.5, params=dict(follow))


@configclass
class CarryGateEnvCfg(CarryNetEnvCfg):
    """Task ``Scorbi-Carry-Gate``: Carry-Net, and the item's two rewards are multiplied by how well the command is followed.

    `carry_net_a` kept its box in 95% of tries by standing still whatever it was told (research 0075): a kept item
    paid 3 a second standing, walking paid 1.5 more and shook the item out, which ends the try.
    """

    def __post_init__(self):
        super().__post_init__()
        _gate(self)


@configclass
class CarryGateSiteEnvCfg(CarryNetSiteEnvCfg):
    """Task ``Scorbi-Carry-Gate-Site``: the same for Carry-Net-Site."""

    def __post_init__(self):
        super().__post_init__()
        _gate(self)


# ── a light squeeze at the hand-over (research 0081) ──────────────────────
LIGHT = 0.02  # rad: about where the grab's own last claw target is, past the claw's angle

@configclass
class CarryNetSiteLightEnvCfg(CarryNetSiteEnvCfg):
    """Task ``Scorbi-Carry-Net-Site-Light``: Carry-Net-Site with the claw's target 0.02 rad past where it was at the hand-over, not 0.11.

    0.11 rad on a 9 N m/rad servo asks 1 N m of a claw that held the pen with 0.03 N m. On the website that squeeze
    pushes the pen and the pencil out of the claw: 15 of 29 and 5 of 29 kept, against 25 and 22 of 30 at 0.02 rad.
    """

    def __post_init__(self):
        super().__post_init__()
        self.actions.arm.squeeze = LIGHT


# ── at the website's time step (research 0082) ────────────────────────────
@configclass
class CarryNetSiteLightFineEnvCfg(CarryNetSiteLightEnvCfg):
    """Task ``Scorbi-Carry-Net-Site-Light-Fine``: Carry-Net-Site-Light simulated in 2 ms steps, as the website, not 5 ms. The control step stays 20 ms."""

    def __post_init__(self):
        super().__post_init__()
        self.sim.dt = 0.002
        self.decimation = 10
        self.sim.render_interval = self.decimation
        self.scene.contact_forces.update_period = self.sim.dt


@configclass
class CarryNetSiteFineEnvCfg(CarryNetSiteEnvCfg):
    """Task ``Scorbi-Carry-Net-Site-Fine``: Carry-Net-Site (the claw 0.11 rad past its angle at the hand-over) in 2 ms steps (research 0083)."""

    def __post_init__(self):
        super().__post_init__()
        self.sim.dt = 0.002
        self.decimation = 10
        self.sim.render_interval = self.decimation
        self.scene.contact_forces.update_period = self.sim.dt


# ── the lift brought in over time, and the website's item contacts (research 0084) ──
class ArmEaseAction(ArmHoldAction):
    """ArmHoldAction with the lift brought in over `lift_s` seconds, in a line. The claw's squeeze is there from the first step.

    offset = the arm's angles on the carry's first control step, the claw `squeeze` further shut; then, on control
    step k (the first is 1), the upper arm + lift x min(1, k x 0.02 / lift_s) and the elbow as much the other way.
    """

    cfg: "ArmEaseActionCfg"

    def __init__(self, cfg, env):
        super().__init__(cfg, env)
        self._base = self._offset.clone()
        self._steps = torch.zeros(self.num_envs, dtype=torch.long, device=self.device)

    def process_actions(self, actions: torch.Tensor):
        fresh = self._fresh.clone()
        if fresh.any():
            now = torch.nan_to_num(self._asset.data.joint_pos.torch[:, self._joint_ids], nan=0.0).clone()
            now[:, self._claw] -= self.cfg.squeeze
            self._base = torch.where(fresh[:, None], now, self._base)
            self._steps = torch.where(fresh, torch.zeros_like(self._steps), self._steps)
        self._steps = self._steps + 1
        share = (self._steps.float() * self._env.step_dt / self.cfg.lift_s).clamp(max=1.0)
        offset = self._base.clone()
        offset[:, self._shoulder] += self.cfg.lift * share
        offset[:, self._elbow] -= self.cfg.lift * share
        self._offset = offset.clamp(self._lowest, self._highest)
        SteadyJointPositionAction.process_actions(self, actions)


@configclass
class ArmEaseActionCfg(ArmHoldActionCfg):
    class_type: type = ArmEaseAction
    lift_s: float = 0.6
    """Seconds over which the lift comes in, from the carry's first control step."""


@configclass
class CarryNetSiteFineEaseEnvCfg(CarryNetSiteFineEnvCfg):
    """Task ``Scorbi-Carry-Net-Site-Fine-Ease``: Carry-Net-Site-Fine with the arm's 0.4 rad lift brought in over 0.6 s.

    On the website `carry_arm_site_b` drops 7 sticks of 128 standing still in the first 1.2 s, while its arm lifts; the
    website's scripted carry drops none there.
    """

    def __post_init__(self):
        super().__post_init__()
        a = self.actions.arm
        self.actions.arm = ArmEaseActionCfg(asset_name=a.asset_name, joint_names=a.joint_names, preserve_order=a.preserve_order, scale=a.scale,
                                            use_default_offset=a.use_default_offset, smoothing=a.smoothing, max_rate=a.max_rate, squeeze=a.squeeze, lift=a.lift)


@configclass
class CarryNetSiteMatchEnvCfg(CarryNetSiteFineEnvCfg):
    """Task ``Scorbi-Carry-Net-Site-Match``: Carry-Net-Site-Fine with the items' contacts at the website's 0.006 s, not 0.01 s."""

    def __post_init__(self):
        super().__post_init__()
        self.scene.item.spawn = items_spawn(SITE_ITEMS)
        twist_contacts(self.scene.item.spawn)
        stiff_contacts(self.scene.item.spawn, SITE_STIFF)


# ── a hold that is paid for (research 0089) ───────────────────────────────
def claw_firm(env, asset_cfg: SceneEntityCfg, claw_cfg: SceneEntityCfg, torque: float) -> torch.Tensor:
    """While the item is kept: the claw motor's closing torque as a share of `torque` [N m], up to 1.

    `claw_over` costs a squeeze over the rated 0.36 N m and nothing paid for a squeeze under it: the carries let go
    until the claw only touched (0.004 N m on a pencil, on the website), and a turn then works a stick out lengthwise.
    """
    closing = (-claw_effort(env, claw_cfg).reshape(-1) * MOTOR["effort"]).clamp(min=0.0, max=torque) / torque
    return item_kept(env, asset_cfg) * closing


@configclass
class CarryNetSiteMatchFirmEnvCfg(CarryNetSiteMatchEnvCfg):
    """Task ``Scorbi-Carry-Net-Site-Match-Firm``: Carry-Net-Site-Match, and 1.5 a second for holding with 0.18 N m, half the servo's rated torque."""

    hold_torque: float = 0.18

    def __post_init__(self):
        super().__post_init__()
        self.rewards.claw_firm = RewTerm(func=claw_firm, weight=1.5, params={"asset_cfg": FOREARM, "claw_cfg": CLAW, "torque": self.hold_torque})


@configclass
class CarryNetSiteMatchFirmerEnvCfg(CarryNetSiteMatchFirmEnvCfg):
    """Task ``Scorbi-Carry-Net-Site-Match-Firmer``: the same for 0.30 N m, still under the rated 0.36."""

    hold_torque: float = 0.30


# ── an item that stays where it was handed over is paid for (research 0090) ──
def item_still(env, asset_cfg: SceneEntityCfg, scale: float = 0.005) -> torch.Tensor:
    """While the item is kept: 1 where its middle is as near the grip point as at the hand-over, less by e for each `scale` m further.

    In a turn a stick creeps out lengthwise about 1 mm for each radian turned until it drops (research 0089). `item_kept`
    only sees the drop, 10 s or more later; this sees the creep from its first millimetre.
    """
    far = grip_to_item(env, asset_cfg).norm(dim=1)
    if not hasattr(env, "_item_far_at_start"):
        env._item_far_at_start = far.clone()
    first = env.episode_length_buf <= 1
    env._item_far_at_start[first] = far[first]
    return item_kept(env, asset_cfg) * torch.exp(-(far - env._item_far_at_start).clamp(min=0.0) / scale)


@configclass
class CarryNetSiteMatchStillEnvCfg(CarryNetSiteMatchEnvCfg):
    """Task ``Scorbi-Carry-Net-Site-Match-Still``: Carry-Net-Site-Match, and 1.5 a second for an item that has not crept from where it was handed over."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.item_still = RewTerm(func=item_still, weight=1.5, params={"asset_cfg": FOREARM})

