# Testing archived URDFPy env with SB3
from openAI_AR3_env import AR3_Env
from stable_baselines3 import DDPG, PPO
import numpy as np

env = AR3_Env()
model = PPO.load('ppo_AR3')
episodes = 5

for i in range(episodes + 1):
    state = env.reset()
    done = False
    ep_r = 0
    actions_table = np.zeros((200, 6))
    while not done:
        action, _state = model.predict(state)
        state, reward, done, info = env.step(action)
        ep_r += reward
        steps = 200 - env.episode_length
        actions_table[steps - 1] = action
        if i < 1:
            print('ACTION:', action)
    def save_actions(actions_table):
        np.savetxt('actions_table' + str(i) + '.txt', actions_table, delimiter=',')
    save_actions(actions_table)
    print('Episode:', i, 'ep_r:', ep_r, 'steps:', steps)

