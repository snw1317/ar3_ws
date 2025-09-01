# Training archived URDFPy env with SB3
from openAI_AR3_env import AR3_Env
from stable_baselines3 import DDPG, PPO

env = AR3_Env()
model = PPO("MlpPolicy", env, gamma=0.7, verbose=1)
model.learn(total_timesteps=1000000, log_interval=50)
model.save("ppo_AR3")

del model
print('Testing saved model')
model = PPO.load('ppo_AR3')

episodes = 10
for i in range(episodes + 1):
    state = env.reset()
    done = False
    ep_r = 0
    while not done:
        action, _state = model.predict(state)
        state, reward, done, info = env.step(action)
        ep_r += reward
    print('Episode:', i, 'ep_r:', ep_r)

