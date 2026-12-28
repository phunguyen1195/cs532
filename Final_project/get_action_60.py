import gymnasium as gym
from gymnasium.spaces import MultiDiscrete, Box, OneOf, Discrete
import ray
from ray.rllib.algorithms import ppo, sac
import numpy as np
from typing import Optional
from ray.tune.registry import register_env
from ray.rllib.algorithms.ppo import PPOConfig
from pprint import pprint
from ray.rllib.algorithms.callbacks import DefaultCallbacks
from ray import tune
from ray.rllib.policy.policy import Policy
from ray.rllib.algorithms.algorithm import Algorithm
from ray.rllib.core.rl_module import RLModule
import pathlib
import torch
np.set_printoptions(legacy='1.25')
# my_restored_policy = Policy.from_checkpoint("/Users/phunguyen/Documents/myenv/PPO_2024-12-08_11-33-10/PPO_my_env_4240f_00000_0_2024-12-08_11-33-10/checkpoint_000000")

# # Use the restored policy for serving actions.
# print (my_restored_policy)
# obs = np.array([1, 70, 0])  # individual CartPole observation
# action = my_restored_policy.compute_single_action(obs)

# print(f"Computed action {action} from given CartPole observation.")


class MyEnv(gym.Env):
    def __init__(self, env_config):
        harvest_param = env_config["harvest_param"]
        H_param = env_config["H_param"] 
        L_param = env_config["L_param"]
        init_period = env_config["init_period"]

        self.selection_width = harvest_param["selection_width"]
        self.dot_density = harvest_param["dot_density"]
        self.dot_value = harvest_param["dot_value"]
        self.grid_size = harvest_param["grid_size"]
        self.theta = harvest_param["theta"]
        self.end_ep = harvest_param["end_ep"]
        self.degeneration_H_param1 = H_param["degeneration_H_param1"]
        self.degeneration_H_param2 = H_param["degeneration_H_param2"]
        self.k = H_param["k"]
        self.c = L_param["c"]
        self.alpha = L_param["alpha"]
        self.H = init_period["H"]
        self.L = init_period["L"]
        self.Balance = init_period["Balance"]

        self.current_period = []

        high = np.array([10, 100, 100])
        low = np.array([1, 0, 0])
        self.observation_space = Box(low = low, high = high, dtype=np.float64)
        self.action = []

        # self.observation_space = MultiDiscrete(np.array([10,100,100]))

        # high_action = np.array(10, dtype=np.int32)
        # low_action = np.array(0, dtype=np.int32)
        # self.action_space = Box(low = low_action, high = high_action, dtype=np.int32)

        self.action_space = Discrete(10)


    def reset(self, seed: Optional[int] = None, options: Optional[dict] = None):
        super().reset(seed=seed)

        self.current_period = np.array([1, self.H, self.Balance], dtype=np.float64)

        observation = self._get_obs()
        info = self._get_info()

        return self._get_obs(), info


    def degeneration (self, H, period_num, degeneration_H_param1, degeneration_H_param2):
        currentH = H - degeneration_H_param1 - degeneration_H_param2*period_num
        return currentH

    def health_regeneration (self, H, I, k):
        # print (H, I, k)
        H_regen = 100 * (np.exp(k*I)/(np.exp(k*I) + (100 - H)/H)) - H
        return H_regen

    def life_enjoyment (self, L, currentH, c , alpha):
        # print (L, currentH, c, alpha)
        if currentH <= 0:
            life_en = 0
        else:
            life_en = c*(currentH/100)*(L/(L+alpha))
        return life_en

    def step(self, action):
        currentperiod = self.current_period
        currentbalance =self.dot_density*self.dot_value*(1-self.theta*(100-currentperiod[1])/100) + currentperiod[2]

        H_I = round(0.1 * action,1)
        # print (H_I)
        L_I = round(1 - H_I,1)
        self.action = [H_I,L_I]
        # print (L_I)
        I_invest = H_I*currentbalance
        L_invest = L_I*currentbalance

        currentbalance = currentbalance - I_invest
        currentbalance = currentbalance - L_invest

        health_degen = self.degeneration(currentperiod[1], currentperiod[0], self.degeneration_H_param1, self.degeneration_H_param2)
        health_regen = self.health_regeneration(health_degen, I_invest, self.k)
        life_enjoyment_reward = self.life_enjoyment(L_invest,health_degen + health_regen, self.c, self.alpha)

        nextperiod = np.array([int(currentperiod[0]+1), health_degen + health_regen, int(currentbalance)])

        self.current_period = nextperiod

        observation = self._get_obs()
        info = self._get_info()
        
        terminated = False
        if self.current_period[1] <= 0 or self.end_ep == currentperiod[0]:
            terminated = True
            life_enjoyment_reward = 0

        return observation, life_enjoyment_reward, terminated, False, info
    
    def _get_obs(self):
        obs = np.array([self.current_period[0], self.current_period[1], self.current_period[2]], dtype=np.float64)
        return obs

    def _get_info(self):
        return {"action": self.action, "state": self.current_period}

def env_creator(env_config):
    return MyEnv(env_config)  # return an env instance

register_env("my_env", env_creator)


# harvest_param = {
#     "selection_width" :10,
#     "dot_density" : 100,
#     "dot_value" : 1,
#     "grid_size" : (100,100),
#     "theta" : 1,
#     "end_ep": 10
# }

# H_param = {
#     "degeneration_H_param1" : 10,
#     "degeneration_H_param2" : 1,
#     "k" : 0.01021
# }

# L_param = {
#     "c" : 464.53,
#     "alpha" : 32
# }

# init_period = {
#     "H": 70,
#     "L": 0,
#     "Balance": 0
# }

harvest_param = {
    "selection_width" :5,
    "dot_density" : 80,
    "dot_value" : 2,
    "grid_size" : (100,100),
    "theta" : 0.75,
    "end_ep": 8
}

H_param = {
    "degeneration_H_param1" : 12,
    "degeneration_H_param2" : 4,
    "k" : 0.01
}

L_param = {
    "c" : 900,
    "alpha" : 45
}

init_period = {
    "H": 60,
    "L": 0,
    "Balance": 0
}

env_config =  {    
    "harvest_param" : harvest_param,
    "H_param" : H_param,
    "L_param" : L_param,
    "init_period" : init_period}

env = MyEnv(env_config)
# obs = np.array([1,70,0])
# my_new_ppo = Algorithm.from_checkpoint("/Users/phunguyen/Documents/myenv/PPO_2024-12-08_11-33-10/PPO_my_env_4240f_00000_0_2024-12-08_11-33-10/checkpoint_000000")
# rl_module = RLModule.from_checkpoint(
#     pathlib.Path("/Users/phunguyen/Documents/myenv/PPO_2024-12-08_11-33-10/PPO_my_env_4240f_00000_0_2024-12-08_11-33-10/checkpoint_000000") / "learner_group" / "learner" / "rl_module"
# )["default_policy"]

# /Users/phunguyen/Documents/myenv/PPO_2024-12-08_12-55-26/PPO_my_env_c0331_00000_0_2024-12-08_12-55-26/checkpoint_000000
# rl_module = RLModule.from_checkpoint(
#     pathlib.Path("/Users/phunguyen/Documents/myenv/PPO_2024-12-08_12-55-26/PPO_my_env_c0331_00000_0_2024-12-08_12-55-26/checkpoint_000000") / "learner_group" / "learner" / "rl_module"
# )["default_policy"]

# H 60
# rl_module = RLModule.from_checkpoint(
#     pathlib.Path("/Users/phunguyen/Documents/myenv/Training_init_H_60_4/PPO_my_env_6a139_00000_0_2024-12-08_14-04-37/checkpoint_000000") / "learner_group" / "learner" / "rl_module"
# )["default_policy"]

# 70
rl_module = RLModule.from_checkpoint(
    pathlib.Path("/Users/phunguyen/Documents/myenv/Training_init_H_60_v5/PPO_my_env_77aef_00000_0_2024-12-08_16-42-28/checkpoint_000000") / "learner_group" / "learner" / "rl_module"
)["default_policy"]

episode_return = 0
terminated = truncated = False

obs, info = env.reset()
invest_pattern = []
periods = []
while not terminated and not truncated:
    # Compute the next action from a batch (B=1) of observations.
    torch_obs_batch = torch.from_numpy(np.array([obs])).type(torch.float) 
    action_logits = rl_module.forward_inference({"obs": torch_obs_batch})[
        "action_dist_inputs"
    ]
    # The default RLModule used here produces action logits (from which
    # we'll have to sample an action or use the max-likelihood one).
    action = torch.argmax(action_logits[0]).numpy()
    obs, reward, terminated, truncated, info = env.step(action)
    invest_pattern.append(info["action"])
    periods.append(info["state"])
    episode_return += reward

print("investment pattern :", invest_pattern)
print(f"Reached episode return of {episode_return}.")

# print("state :", periods)