#!/usr/bin/env python3
import argparse
import os
import numpy as np

# Prefer stable_baselines3; falls back if unavailable at runtime
from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor

from moveit_ar3_env import AR3MoveItEnv


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--goal', nargs=3, type=float, default=[0.398, -0.408, 0.343], help='Goal XYZ in world frame')
    p.add_argument('--radius', type=float, default=0.005, help='Success radius (m)')
    p.add_argument('--steps', type=int, default=200000, help='Total training timesteps')
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--logdir', type=str, default=os.path.expanduser('~/ar3_rl_logs'))
    p.add_argument('--model', type=str, default='ppo_ar3_moveit')
    return p.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.logdir, exist_ok=True)

    env = AR3MoveItEnv(goal_xyz=args.goal, goal_radius=args.radius)
    env = Monitor(env, filename=os.path.join(args.logdir, 'monitor.csv'))

    model = PPO('MlpPolicy', env, verbose=1, seed=args.seed)
    model.learn(total_timesteps=args.steps)
    model.save(os.path.join(args.logdir, args.model))

    print('Saved model to', os.path.join(args.logdir, args.model))


if __name__ == '__main__':
    main()
