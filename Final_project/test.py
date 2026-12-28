import gymnasium as gym
from gymnasium.spaces import MultiDiscrete, Box, OneOf, Discrete
import ray
from ray.rllib.algorithms import ppo,sac, impala, dqn
import numpy as np
from typing import Optional
from ray.tune.registry import register_env
from ray.rllib.algorithms.ppo import PPOConfig
from pprint import pprint
from ray.rllib.algorithms.callbacks import DefaultCallbacks
from ray import tune


class YourCallbacksClass(DefaultCallbacks):

    def on_episode_start(
        self,
        *,
        episode,
        env_runner,
        metrics_logger,
        env,
        env_index,
        rl_module,

        # Old API stack args; don't use or access these inside your method code.
        worker=None,
        base_env=None,
        policies=None,
        **kwargs,
    ):
        # The `SingleAgentEpisode` or `MultiAgentEpisode` that RLlib has just started.
        # See https://docs.ray.io/en/latest/rllib/single-agent-episode.html for more details:
        print(episode)

        # The `EnvRunner` class that collects the episode in question.
        # This class used to be a `RolloutWorker`. On the new stack, this class is either a
        # `SingleAgentEnvRunner` or a `MultiAgentEnvRunner` holding the gymnasium Env,
        # the RLModule, and the 2 connector pipelines, env-to-module and module-to-env.
        print(env_runner)

        # The MetricsLogger object on the EnvRunner (documentation is a WIP).
        print(metrics_logger.peek("episode_return_mean", default=0.0))

        # The gymnasium env that sample collection uses. Note that this env may be a
        # gymnasium.vector.VectorEnv.
        print(env)

        # The env index, in case of a vector env, that handles the `episode`.
        print(env_index)

        # The RL Module that this EnvRunner uses. Note that this module may be a "plain", single-agent
        # `RLModule`, or a `MultiRLModule` in the multi-agent case.
        print(rl_module)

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
        return {"action": self.action}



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

# env_config = {
#     "harvest_param" : H_param
#     "H_param" : H_param
#     "L_param" : L_param
#     "init_period" : init_period
# }
# observation, info = env.reset()
# print (observation)

# episode_over = False
# while not episode_over:
#     action = env.action_space.sample()  # agent policy that uses the observation and info
#     print (action)
#     observation, reward, terminated, truncated, info = env.step(action)
#     print (observation)

#     episode_over = terminated or truncated
# def env_creator(env_config):
#     harvest_param, H_param, L_param, init_period = env_config
#     return MyEnv(harvest_param, H_param, L_param, init_period)
# register_env("my_env", env_creator)

def env_creator(env_config):
    return MyEnv(env_config)  # return an env instance

register_env("my_env", env_creator)


# config = (
#     PPOConfig()
#     .api_stack(
#         enable_rl_module_and_learner=True,
#         enable_env_runner_and_connector_v2=True,
#     )
#     .environment("my_env", env_config =  {    
#     "harvest_param" : harvest_param,
#     "H_param" : H_param,
#     "L_param" : L_param,
#     "init_period" : init_period})
#     .training(train_batch_size_per_learner=4000)
# )

# config = (
#     PPOConfig()
#     .api_stack(
#         enable_rl_module_and_learner=True,
#         enable_env_runner_and_connector_v2=True,
#     )
#     .environment("my_env", env_config =  {    
#     "harvest_param" : harvest_param,
#     "H_param" : H_param,
#     "L_param" : L_param,
#     "init_period" : init_period})
#     .env_runners(num_env_runners=1)
#     # .callbacks(YourCallbacksClass)
# )

# # Build.
# algo = config.build()

# # Train.
# for i in range(10):
#     result = algo.train()
#     result.pop("config")
#     pprint(result)

#     if i % 5 == 0:
#         checkpoint_dir = algo.save_to_path()
#         print(f"Checkpoint saved in directory {checkpoint_dir}")


# ray.init()
# algo = ppo.PPO(env="my_env", config={
#     "env_config": {    
#     "harvest_param" : harvest_param,
#     "H_param" : H_param,
#     "L_param" : L_param,
#     "init_period" : init_period},  # config to pass to env class
# })

# while True:
#     print(algo.train())



# observation_space = MultiDiscrete(np.array([10,100,100]))
# print (observation_space.sample())

ray.init()


tune.run(
    "PPO",
    config = {
        "env": "my_env",
        "num_env_runners" : 4,
        "env_config": {
            "harvest_param" : harvest_param,
            "H_param" : H_param,
            "L_param" : L_param,
            "init_period" : init_period
        },
        # "evaluation_interval": 2,
        # "evaluation_duration_unit": "episodes",
        # "evaluation_duration": 10,
        "num_gpus": 0,
        # "gamma":0.99,
        # "lr":5e-5
    },
    stop = {"training_iteration": 250},
    name = "Training_init_H_60_v5",
    storage_path = "/Users/phunguyen/Documents/myenv",
    checkpoint_at_end=True
)