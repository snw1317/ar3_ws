# Robot Environment (URDFPy-based, archived)
from gym import Env
from gym.spaces import Box
import numpy as np
import urdfpy as upy


class AR3_Env(Env):
    goal = np.array([0.398,-0.408,0.343,-1.93,0,-2.36])
    goalRadius = .005

    def __init__(self):
        self.robot = upy.URDF.load('ar3.urdf')
        jointPose = np.deg2rad(np.array([0,0,1,0,0,0]))
        self.jointPose = jointPose
        low_actions = np.ones(6)*-0.1745329
        self.action_space = Box(low=low_actions, high=-low_actions, dtype=np.float32)
        low_obs = np.array([-2.96706, -0.698132, 0.0174533, -2.8710666, -1.81776042, -2.5848326, -1.0, -1.0, 0])
        high_obs = np.array([2.96706, 1.570796, 2.5080381, 2.8710666, 1.81776042, 2.5848326, 1.0, 1.0, 1.0])
        self.observation_space = Box(low_obs, high_obs, dtype=np.float32)
        self.episode_length = 200

    def step(self, action):
        self.jointPose = np.add(self.jointPose, action)
        fk_current = self.robot.link_fk(cfg={'joint_1': self.jointPose[0],
                                             'joint_2': self.jointPose[1],
                                             'joint_3': self.jointPose[2],
                                             'joint_4': self.jointPose[3],
                                             'joint_5': self.jointPose[4],
                                             'joint_6': self.jointPose[5]})
        T0_6 = fk_current[self.robot.links[6]]
        x, y, z = T0_6[0,3], T0_6[1,3], T0_6[2,3]
        endEffectorPose = np.array([x,y,z])
        distance2goal = np.linalg.norm(self.goal[:3] - endEffectorPose)
        reward = -distance2goal
        self.episode_length -= 1
        done = self.episode_length <= 0 or distance2goal < self.goalRadius
        if distance2goal < self.goalRadius:
            reward += 10
        state = np.concatenate((self.jointPose, endEffectorPose), axis=None)
        return state, reward, done, {}

    def render(self):
        pass

    def reset(self):
        jointPose = np.deg2rad(np.array([0,0,1,0,0,0]))
        self.jointPose = jointPose
        fk_current = self.robot.link_fk(cfg={'joint_1': self.jointPose[0],
                                             'joint_2': self.jointPose[1],
                                             'joint_3': self.jointPose[2],
                                             'joint_4': self.jointPose[3],
                                             'joint_5': self.jointPose[4],
                                             'joint_6': self.jointPose[5]})
        T0_6 = fk_current[self.robot.links[6]]
        x, y, z = T0_6[0,3], T0_6[1,3], T0_6[2,3]
        endEffectorPose = np.array([x,y,z])
        self.episode_length = 200
        state = np.concatenate((self.jointPose, endEffectorPose), axis=None)
        return state

