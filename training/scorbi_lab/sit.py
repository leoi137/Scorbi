"""Sit and stand up as one network (research 0076): the kept get-up, told which of the two to do.

The get-up's task (`Scorbi-GetUp-Lie-Rated-Self`) with one more input, `posture`: 0 is stand, 1 is sit. It is the
last input, so `train.py` (SCORBI_START_APPEND=1) carries the get-up's weights over with a zero for it, and the policy
starts as the get-up: it stands whatever it is told.

  - told to stand, it is paid as the get-up is: upright, the body at its standing height, the joints in the stance;
  - told to sit, it is paid for the body low (the belly on the floor) and upright, and for lying there at rest:
    little torque and no motion. No pose of the legs is asked for;
  - what it is told flips every 2.5 to 5 s, so one try has it sit down and stand up;
  - 6 tries of 10 start standing in the stance; the others are let go turned any way, as the get-up's, so that it
    still gets up from its back.
"""

import torch

from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

from .getup import LIE, UP, GetUpLieRatedSelfEnvCfg, base_height, in_stance, risen, upness
from .grab import ALL_JOINTS, BELLY, all_torque
from .robot import STAND_HEIGHT

SAT = BELLY + 0.008  # m: the body's origin under this, and upright, is sitting. The belly is on the floor at about 45 mm.
EASE = 0.2  # N^2 m^2: the torques' squares summed at which `at_rest` pays 37%. Standing takes about that; lying on the belly, none.


def sit(env) -> torch.Tensor:
    """What each robot is told: 0 stand, 1 sit."""
    if not hasattr(env, "_sit"):
        env._sit = torch.zeros(env.num_envs, device=env.device)
    return env._sit


def posture(env) -> torch.Tensor:
    return sit(env).unsqueeze(1)


def reset_posture(env, env_ids: torch.Tensor, share: float = 0.5) -> None:
    told = sit(env)
    told[env_ids] = (torch.rand(len(told[env_ids]), device=env.device) < share).float()


def flip_posture(env, env_ids: torch.Tensor) -> None:
    told = sit(env)
    told[env_ids] = 1.0 - told[env_ids]


def reset_standing(env, env_ids: torch.Tensor, share: float) -> None:
    """In `share` of the tries, start standing in the stance where the world starts. Runs after the get-up's reset events."""
    robot = env.scene["robot"]
    if not isinstance(env_ids, torch.Tensor):
        env_ids = torch.arange(env.num_envs, device=env.device)[env_ids]
    ids = env_ids[torch.rand(len(env_ids), device=env.device) < share]
    if len(ids) == 0:
        return
    pose = robot.data.default_root_pose.torch[ids].clone()
    pose[:, :3] += env.scene.env_origins[ids]
    robot.write_root_pose_to_sim_index(root_pose=pose, env_ids=ids)
    robot.write_root_velocity_to_sim_index(root_velocity=torch.zeros(len(ids), 6, device=env.device), env_ids=ids)
    joints = robot.data.default_joint_pos.torch[ids].clone()
    robot.write_joint_position_to_sim_index(position=joints, env_ids=ids)
    robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(joints), env_ids=ids)


def is_sat(env, under: float = SAT) -> torch.Tensor:
    g = torch.nan_to_num(env.scene["robot"].data.projected_gravity_b.torch, nan=0.0)
    return (-g[:, 2] > UP) & (base_height(env) < under)


def sat(env, belly: float = BELLY) -> torch.Tensor:
    """Told to sit: how far the body has come down from its standing height to the belly's, up to 1, while upright."""
    low = ((STAND_HEIGHT - base_height(env)) / (STAND_HEIGHT - belly)).clamp(0.0, 1.0)
    return low * upness(env).square() * sit(env)


def at_rest(env, ease: float = EASE) -> torch.Tensor:
    """Told to sit and sitting: 1 with no torque in any motor, falling off with the torques' squares summed."""
    return torch.exp(-all_torque(env) / ease) * is_sat(env) * sit(env)


def moving_while_sat(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    v = torch.nan_to_num(env.scene[asset_cfg.name].data.joint_vel.torch[:, asset_cfg.joint_ids], nan=0.0)
    return v.square().sum(dim=1) * is_sat(env) * sit(env)


def risen_if_told(env) -> torch.Tensor:
    return risen(env) * (1.0 - sit(env))


def in_stance_if_told(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    return in_stance(env, asset_cfg) * (1.0 - sit(env))


@configclass
class SitEnvCfg(GetUpLieRatedSelfEnvCfg):
    """Task ``Scorbi-Sit``: the get-up's task, told to stand or to sit, and what it is told flips every 2.5 to 5 s."""

    def __post_init__(self):
        super().__post_init__()
        self.episode_length_s = LIE + 9.0
        for group in (self.observations.policy, self.observations.critic):
            group.posture = ObsTerm(func=posture)
        self.events.reset_standing = EventTerm(func=reset_standing, mode="reset", params={"share": 0.6})
        self.events.reset_posture = EventTerm(func=reset_posture, mode="reset")
        self.events.flip_posture = EventTerm(func=flip_posture, mode="interval", interval_range_s=(2.5, 5.0))
        r = self.rewards  # per second, told to stand: the get-up's 2 + 3 + 3. Told to sit: 2 upright, 3 low, 3 at rest.
        r.risen = RewTerm(func=risen_if_told, weight=3.0)
        r.in_stance = RewTerm(func=in_stance_if_told, weight=3.0, params={"asset_cfg": ALL_JOINTS})
        r.sat = RewTerm(func=sat, weight=3.0)
        r.at_rest = RewTerm(func=at_rest, weight=3.0)
        r.moving_while_sat = RewTerm(func=moving_while_sat, weight=-0.002, params={"asset_cfg": ALL_JOINTS})
