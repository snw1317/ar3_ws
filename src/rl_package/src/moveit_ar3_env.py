#!/usr/bin/env python3
import sys
import math
import time
from typing import Optional, Tuple, List

import numpy as np

# Gym API
try:
    import gym
    from gym import spaces
except Exception:
    import gymnasium as gym
    from gymnasium import spaces

import rospy
import moveit_commander

_MOVEIT_INITIALIZED = False


def _ensure_moveit():
    global _MOVEIT_INITIALIZED
    if _MOVEIT_INITIALIZED:
        return
    moveit_commander.roscpp_initialize(sys.argv)
    if not rospy.core.is_initialized():
        rospy.init_node('ar3_moveit_rl_env', anonymous=True, disable_signals=True)
    _MOVEIT_INITIALIZED = True


class AR3MoveItEnv(gym.Env):
    metadata = {"render.modes": []}

    def __init__(self,
                 goal_xyz: Optional[List[float]] = None,
                 goal_radius: float = 0.005,
                 action_step_limit: float = 0.1745329,
                 episode_len: int = 200,
                 group_name: str = "manipulator",
                 start_joints_deg: Optional[List[float]] = None):
        _ensure_moveit()

        self.robot = moveit_commander.RobotCommander()
        self.scene = moveit_commander.PlanningSceneInterface()
        self.group = moveit_commander.MoveGroupCommander(group_name)

        j_lower = []
        j_upper = []
        for jn in self.group.get_active_joints():
            b = self.group.get_joint(jn).bounds()
            if b is not None and len(b) == 2 and not any(math.isnan(v) for v in b):
                lo, hi = b
            else:
                lo, hi = -2.96706, 2.96706
            j_lower.append(lo)
            j_upper.append(hi)
        self.joint_lower = np.array(j_lower, dtype=np.float32)
        self.joint_upper = np.array(j_upper, dtype=np.float32)

        low_obs = np.concatenate([self.joint_lower, np.array([-np.inf, -np.inf, -np.inf], dtype=np.float32)])
        high_obs = np.concatenate([self.joint_upper, np.array([np.inf, np.inf, np.inf], dtype=np.float32)])
        self.observation_space = spaces.Box(low=low_obs, high=high_obs, dtype=np.float32)

        self.action_step_limit = float(action_step_limit)
        self.action_space = spaces.Box(low=-self.action_step_limit,
                                       high=self.action_step_limit,
                                       shape=(6,), dtype=np.float32)

        self.goal_radius = float(goal_radius)
        if goal_xyz is None:
            goal_xyz = [0.398, -0.408, 0.343]
        self.goal = np.array(goal_xyz, dtype=np.float32)

        if start_joints_deg is None:
            start_joints_deg = [0, 0, 1, 0, 0, 0]
        self.start_joints = np.deg2rad(np.array(start_joints_deg, dtype=np.float32))

        self.episode_len = int(episode_len)
        self._remaining = self.episode_len

        active = self.group.get_current_joint_values()
        if len(active) != 6:
            rospy.logwarn("AR3MoveItEnv expects 6 joints; found %d", len(active))

    def _get_obs(self) -> np.ndarray:
        joints = np.array(self.group.get_current_joint_values(), dtype=np.float32)
        pose = self.group.get_current_pose().pose
        ee = np.array([pose.position.x, pose.position.y, pose.position.z], dtype=np.float32)
        return np.concatenate([joints, ee]).astype(np.float32)

    def _plan_and_execute(self, target_joints: np.ndarray) -> bool:
        self.group.set_joint_value_target(target_joints.tolist())
        plan = self.group.plan()
        traj = plan
        if isinstance(plan, tuple) and len(plan) >= 2:
            traj = plan[1]
            success = bool(plan[0])
        else:
            success = True if traj else False
        if not success:
            return False
        try:
            ok = self.group.execute(traj, wait=True)
        except Exception:
            return False
        rospy.sleep(0.01)
        return bool(ok)

    def step(self, action: np.ndarray):
        action = np.asarray(action, dtype=np.float32).reshape(-1)
        curr = np.array(self.group.get_current_joint_values(), dtype=np.float32)
        target = curr + np.clip(action, -self.action_step_limit, self.action_step_limit)
        target = np.clip(target, self.joint_lower, self.joint_upper)

        executed = self._plan_and_execute(target)

        obs = self._get_obs()
        ee = obs[6:9]
        dist = float(np.linalg.norm(self.goal - ee))

        reward = -dist
        done = False
        info = {"executed": executed, "distance": dist}

        if not executed:
            reward -= 0.1

        self._remaining -= 1
        if dist < self.goal_radius:
            reward += 10.0
            done = True
            info["success"] = True
        elif self._remaining <= 0:
            done = True

        return obs, reward, done, info

    def reset(self):
        start = np.clip(self.start_joints, self.joint_lower, self.joint_upper)
        try:
            self.group.set_joint_value_target(start.tolist())
            self.group.go(wait=True)
            self.group.stop()
        except Exception:
            self._plan_and_execute(start)
        rospy.sleep(0.05)
        self._remaining = self.episode_len
        return self._get_obs()

    def render(self, mode='human'):
        return None

    def close(self):
        try:
            self.group.stop()
        except Exception:
            pass


if __name__ == "__main__":
    env = AR3MoveItEnv()
    obs = env.reset()
    print("Initial obs:", obs)
    for _ in range(5):
        a = env.action_space.sample()
        o, r, d, i = env.step(a)
        print(r, d, i)
        if d:
            break
    env.close()

