import matplotlib.pyplot as plt
from matplotlib import colors
import numpy as np
import random
import math
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
import time
num_processes = multiprocessing.cpu_count()

# harvest_param = {
#     "selection_width" :10, 
#     "dot_density" : 100, 
#     "dot_value" : 1, 
#     "grid_size" : (100,100),
#     "theta" : 1
# }

# H_param = {
#     "degeneration_H_param" : 10,
#     "k" : 0.01021
# }

# L_param = {
#     "c" : 464.53, 
#     "alpha" : 32
# }

# class period ():
#     def __init__ (self):
#         self.period_num = 0
#         self.H = 60
#         self.L = 0
#         self.Balance = 0
#         self.status = "Alive"

#     def update_H (self, H):
#         self.H = max(0,min(100, H))
#         if H <= 0:
#             self.status = "Dead"
            
#     # def update_H (self, H):
#     #     if self.status == "Alive":
#     #         self.H = min(100, H)
#     #         if H <= 0:
#     #             self.status = "Dead"
#     #     else:
#     #         self.H = 0

#     def update_L (self, L):
#         self.L = L

#     def update_Balance (self, Balance):
#         self.Balance = max(0,min(100, Balance))

#     def summary (self):
#         print ("self.period_num:", self.period_num)
#         print ("self.H:", self.H)
#         print ("self.L:", self.L )
#         print ("self.Balance:", self.Balance)
#         print ("self.status:", self.status)

# class period_env ():
#     def __init__ (self, 
#     harvest_param = {"selection_width" : 10, "dot_density" : 100, "dot_value" : 1, "grid_size" : (100,100), "theta" : 1},
#     H_param = {"degeneration_H_param" : 10, "k" : 0.01021}, 
#     L_param = {"c" : 464.53, "alpha" : 32},
#     num_periods = 10,
#     input = False,
#     actions = []):
#         self.selection_width = harvest_param["selection_width"]
#         self.dot_density = harvest_param["dot_density"]
#         self.dot_value = harvest_param["dot_value"]
#         self.grid_size = harvest_param["grid_size"]
#         self.theta = harvest_param["theta"]
#         self.degeneration_H_param = H_param["degeneration_H_param"]
#         self.k = H_param["k"]
#         self.c = L_param["c"]
#         self.alpha = L_param["alpha"]
#         self.input = input
#         self.life_fitness = 0
#         self.periods = []
#         self.action_space = actions
#         self.pop = []

#     def grid_generation (self, selection_width = 10, dot_density = 100, dot_value = 1, grid_size = (100,100)):
#         data = np.zeros(grid_size)
#         a = data[:,0:selection_width].flatten()
#         # print (data[:,0:selection_width].shape)
#         ind = np.random.choice(range(len(a)), size = dot_density, replace=False)
#         np.put(a, ind, dot_value)
#         data[:,0:selection_width] = a.reshape(data[:,0:selection_width].shape)
#         end = selection_width +1
#         start = 1
#         while end <= grid_size[1]:
    
#             # print (start, end)
#             count = np.count_nonzero(data[:,start:end])
#             # print ("count",count)
#             # print (data[:,end-1])
#             temp = data[:,end-1].flatten().copy()
#             ind = np.random.choice(range(len(temp)), size = dot_density-count, replace=False)
#             np.put(temp, ind, dot_value)
#             data[:,end-1] = temp.reshape(data[:,end-1].shape)
#             # print ("after",data[:,end-1])
#             # print ("here",np.count_nonzero(data[:,start:end]))
#             end = end + 1
#             start = start + 1
    
#         return data
    
#     def harvestrows (self, H, rows, theta):
#         num_blocked_rows = rows - rows* ( 1 - (theta*(100-H)/100))
#         down = num_blocked_rows//2
#         up = num_blocked_rows-down
#         return int(up), int(down)
    
#     def harvesting (self, choice, H, theta = 1,selection_width = 10, dot_density = 100, dot_value = 1, grid_size = (100,100)):
#         # choose = np.random.randint(grid_size[1]-selection_width)
#         # print ()
#         grid = self.grid_generation(selection_width, dot_density, dot_value, grid_size)
    
#         grid_non_blocked = grid[:,choice:choice+selection_width]
#         up, down = self.harvestrows (H, grid_size[0], theta)
#         blocked_rows = grid_non_blocked[up:grid_size[0]-down]
        
#         return np.count_nonzero(blocked_rows)

#     def degeneration (self, H, period_num, degeneration_H_param = 10 ):
#         currentH = H - degeneration_H_param - 4*period_num
#         return currentH

#     def health_regeneration (self, H, I, k = 0.01021):
#         # print (k)
#         H_regen = 100 * (np.exp(k*I)/(np.exp(k*I) + (100 - H)/H)) - H
#         return H_regen

#     def life_enjoyment (self, L, currentH, c = 464.53, alpha = 32):
#         if currentH <= 0:
#             life_en = 0
#         else:
#             life_en = c*(currentH/100)*(L/(L+alpha))
#         return life_en

#     # def generate_decision(self, currentperiod):
#     #     currentbalance = min(100,self.harvesting(x, currentperiod.H, self.theta,self.selection_width, self.dot_density, self.dot_value, self.grid_size) * self.dot_value + currentperiod.Balance)
#     #     I = np.random.randint(currentbalance)
#     #     currentbalance = currentbalance - I
#     #     L = np.random.randint(currentbalance)
#     #     currentbalance = currentbalance - L
#     #     return np.array([I,L,currentbalance])


#     def step (self, currentperiod, a = []):
#         temp = period()


#         if not a:
#             if self.input == True:
#                 print ("please choose where to harvest")
#                 x = int(input())
#             else:
#                 x = np.random.randint(self.grid_size[1]-self.selection_width)
#             harvest_dot = self.harvesting(x, currentperiod.H, self.theta,self.selection_width, self.dot_density, self.dot_value, self.grid_size) * self.dot_value
#             currentbalance = min(100,harvest_dot + currentperiod.Balance)
#             if self.input == True:
#                 print ("please choose amount Health investment")
#                 I = int(input())
#             else:
#                 I = np.random.uniform(0,1)
#             currentbalance = currentbalance - I*currentbalance
#             if self.input == True:
#                 print ("please choose amount Life investment")
#                 L = int(input())
#             else:
#                 L = np.random.uniform(0,1-I)
#             currentbalance = currentbalance - L*currentbalance
#         else:
#             # x = np.random.randint(self.grid_size[1]-self.selection_width)
#             # harvest_dot = self.harvesting(x, currentperiod.H, self.theta,self.selection_width, self.dot_density, self.dot_value, self.grid_size) * self.dot_value
#             harvest_dot = self.dot_density*self.dot_value*(1-self.theta*(100-currentperiod.H)/100)
#             # print (self.theta)
#             currentbalance = min(100,harvest_dot + currentperiod.Balance)
#             # currentbalance = min(100,harvest_dot)
#             I, L = a

#         I_invest = I*currentbalance
#         L_invest = L*currentbalance
#         # print (I, I_invest,L, L_invest)
#         # print (self.life_fitness)
#         # currentbalance = min(100,self.harvesting(x, currentperiod.H, self.theta,self.selection_width, self.dot_density, self.dot_value, self.grid_size) * self.dot_value + currentperiod.Balance)
#         currentbalance = currentbalance - I_invest
#         currentbalance = currentbalance - L_invest
#         # print (I_invest,L_invest, currentbalance)
#         health_degen = self.degeneration(currentperiod.H, currentperiod.period_num, self.degeneration_H_param)
#         health_regen = self.health_regeneration(health_degen, I_invest, self.k)
#         life_enjoyment = self.life_enjoyment(L_invest,health_degen + health_regen, self.c, self.alpha)
        

#         temp.update_H(health_degen + health_regen)
#         temp.update_L(life_enjoyment + currentperiod.L)
#         self.life_fitness = life_enjoyment + currentperiod.L
#         temp.update_Balance(currentbalance)
#         temp.period_num = currentperiod.period_num + 1

#         self.pop.append([I,L])
        
#         return temp
        
    
#     def initialize_period (self, H = 60, L = 0, Balance = 0):
#         p = period()
#         p.period_num = 1
#         p.update_H(H)
#         p.update_L(L)
#         p.update_Balance(Balance)
#         # self.currentperiod = p
#         self.periods.append (p)

#     def run_exp (self, num_periods = 10):
#         n = 1
#         while n < num_periods:
#             currentperiod = self.periods[-1]
#             self.periods.append(self.step(currentperiod))
#             n = n+1

#     def run_exp_with_a (self):
#         for a in self.action_space:
#             currentperiod = self.periods[-1]
#             if currentperiod.H <= 0:
#                 break
#             self.periods.append(self.step(currentperiod, a))

#     def init_n_run(self, H = 60, L = 0, Balance = 0, num_periods = 10):
#         self.initialize_period(H, L, Balance)
#         self.run_exp(num_periods)
#         return self

#     def get_L (self):
#         # print (len(self.periods))
#         temp = self.periods[-1]

        
#         return temp.L



#     def init_n_run_with_a (self, H = 60, L = 0, Balance = 0):
#         self.initialize_period(H, L, Balance)
#         self.run_exp_with_a()
#         return self


# harvest_param = {
#     "selection_width" :10, 
#     "dot_density" : 80, 
#     "dot_value" : 2, 
#     "grid_size" : (100,100),
#     "theta" : 0.75
# }

# H_param = {
#     "degeneration_H_param" : 12,
#     "k" : 0.01
# }

# L_param = {
#     "c" : 900, 
#     "alpha" : 45
# }

class period ():
    def __init__ (self):
        self.period_num = 0
        self.H = 60
        self.L = 0
        self.Balance = 0
        self.status = "Alive"

    def update_H (self, H):
        self.H = max(0,min(100, H))
        if H <= 0:
            self.status = "Dead"
            
    # def update_H (self, H):
    #     if self.status == "Alive":
    #         self.H = min(100, H)
    #         if H <= 0:
    #             self.status = "Dead"
    #     else:
    #         self.H = 0

    def update_L (self, L):
        self.L = L

    def update_Balance (self, Balance):
        self.Balance = max(0,min(100, Balance))

    def summary (self):
        print ("self.period_num:", self.period_num)
        print ("self.H:", self.H)
        print ("self.L:", self.L )
        print ("self.Balance:", self.Balance)
        print ("self.status:", self.status)

class period_env ():
    def __init__ (self, 
    harvest_param,
    H_param , 
    L_param ,
    num_periods = 10,
    input = False,
    actions = []):
        self.selection_width = harvest_param["selection_width"]
        self.dot_density = harvest_param["dot_density"]
        self.dot_value = harvest_param["dot_value"]
        self.grid_size = harvest_param["grid_size"]
        self.theta = harvest_param["theta"]
        self.degeneration_H_param = H_param["degeneration_H_param"]
        self.k = H_param["k"]
        self.c = L_param["c"]
        self.alpha = L_param["alpha"]
        self.input = input
        self.life_fitness = 0
        self.periods = []
        self.action_space = actions
        self.pop = []

    def grid_generation (self, selection_width = 10, dot_density = 100, dot_value = 1, grid_size = (100,100)):
        data = np.zeros(grid_size)
        a = data[:,0:selection_width].flatten()
        # print (data[:,0:selection_width].shape)
        ind = np.random.choice(range(len(a)), size = dot_density, replace=False)
        np.put(a, ind, dot_value)
        data[:,0:selection_width] = a.reshape(data[:,0:selection_width].shape)
        end = selection_width +1
        start = 1
        while end <= grid_size[1]:
    
            # print (start, end)
            count = np.count_nonzero(data[:,start:end])
            # print ("count",count)
            # print (data[:,end-1])
            temp = data[:,end-1].flatten().copy()
            ind = np.random.choice(range(len(temp)), size = dot_density-count, replace=False)
            np.put(temp, ind, dot_value)
            data[:,end-1] = temp.reshape(data[:,end-1].shape)
            # print ("after",data[:,end-1])
            # print ("here",np.count_nonzero(data[:,start:end]))
            end = end + 1
            start = start + 1
    
        return data
    
    # def harvestrows (self, H, rows, theta):
    #     num_blocked_rows = rows - rows* ( 1 - (theta*(100-H)/100))
    #     down = num_blocked_rows//2
    #     up = num_blocked_rows-down
    #     return int(up), int(down)
    
    # def harvesting (self, choice, H, theta = 1,selection_width = 10, dot_density = 100, dot_value = 1, grid_size = (100,100)):
    #     # choose = np.random.randint(grid_size[1]-selection_width)
    #     grid = self.grid_generation(selection_width, dot_density, dot_value, grid_size)
    
    #     grid_non_blocked = grid[:,choice:choice+selection_width]
    #     up, down = self.harvestrows (H, grid_size[0], theta)
    #     blocked_rows = grid_non_blocked[up:grid_size[0]-down]
        
    #     return np.count_nonzero(blocked_rows)

    # def harvesting (self, H, theta = 1,selection_width = 10, dot_density = 100, dot_value = 1, grid_size = (100,100)):
    #     print (H, theta, selection_width, dot_density, dot_value, grid_size)
    #     data = np.zeros((grid_size[0],selection_width))
    #     a = data.flatten()
    #     ind = np.random.choice(range(len(a)), size = dot_density, replace=False)
    #     np.put(a, ind, dot_value)
    #     data = a.reshape(data.shape)
    #     num_row_harvest = grid_size[0]* ( 1 - (theta*(100-H)/100))
        
        
    #     return np.count_nonzero(data[0:int(num_row_harvest)])

    def harvesting (self, H, theta,selection_width, dot_density, dot_value, grid_size):
        num_row_harvest = grid_size[0]* ( 1 - (theta*(100-H)/100))
        return int(num_row_harvest)

    def degeneration (self, H, period_num, degeneration_H_param = 10 ):
        # print (H, period_num, degeneration_H_param)
        currentH = H - degeneration_H_param - period_num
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

    # def generate_decision(self, currentperiod):
    #     currentbalance = min(100,self.harvesting(x, currentperiod.H, self.theta,self.selection_width, self.dot_density, self.dot_value, self.grid_size) * self.dot_value + currentperiod.Balance)
    #     I = np.random.randint(currentbalance)
    #     currentbalance = currentbalance - I
    #     L = np.random.randint(currentbalance)
    #     currentbalance = currentbalance - L
    #     return np.array([I,L,currentbalance])


    def step (self, currentperiod, a = []):
        temp = period()


        if not a:
            if self.input == True:
                print ("please choose where to harvest")
                x = int(input())
            else:
                x = np.random.randint(self.grid_size[1]-self.selection_width)
            harvest_dot = self.harvesting(x, currentperiod.H, self.theta,self.selection_width, self.dot_density, self.dot_value, self.grid_size) * self.dot_value
            currentbalance = min(100,harvest_dot + currentperiod.Balance)
            
            if self.input == True:
                print ("please choose amount Health investment")
                I = int(input())
            else:
                I = np.random.uniform(0,1)
            currentbalance = currentbalance - I*currentbalance
            if self.input == True:
                print ("please choose amount Life investment")
                L = int(input())
            else:
                L = np.random.uniform(0,1-I)
            currentbalance = currentbalance - L*currentbalance
        else:
            # x = np.random.randint(self.grid_size[1]-self.selection_width)
            # harvest_dot = self.harvesting( currentperiod.H, self.theta,self.selection_width, self.dot_density, self.dot_value, self.grid_size) * self.dot_value
            
            # print (harvest_dot)
            # print ("currentbalance", harvest_dot)
            # currentbalance = min(100,harvest_dot + currentperiod.Balance)
            # currentbalance = min(100,harvest_dot)
            I, L = a
        # I, L = a
        # currentbalance = 160*(1-0.75*(100-currentperiod.H)/100)
        currentbalance =self.dot_density*self.dot_value*(1-self.theta*(100-currentperiod.H)/100)
        # print (currentbalance)
        I_invest = I*currentbalance
        L_invest = L*currentbalance

        # print (self.life_fitness)
        # currentbalance = min(100,self.harvesting(x, currentperiod.H, self.theta,self.selection_width, self.dot_density, self.dot_value, self.grid_size) * self.dot_value + currentperiod.Balance)
        currentbalance = currentbalance - I_invest
        currentbalance = currentbalance - L_invest
        # print (I_invest,L_invest, currentbalance)
        health_degen = self.degeneration(currentperiod.H, currentperiod.period_num, self.degeneration_H_param)
        health_regen = self.health_regeneration(health_degen, I_invest, self.k)
        life_enjoyment = self.life_enjoyment(L_invest,health_degen + health_regen, self.c, self.alpha)
        

        temp.update_H(health_degen + health_regen)
        temp.update_L(life_enjoyment + currentperiod.L)
        self.life_fitness = life_enjoyment + currentperiod.L
        temp.update_Balance(currentbalance)
        temp.period_num = currentperiod.period_num + 1

        self.pop.append([I,L])
        
        return temp
        
    
    def initialize_period (self, H, L, Balance):
        p = period()
        p.period_num = 1
        p.update_H(H)
        p.update_L(L)
        p.update_Balance(Balance)
        # self.currentperiod = p
        self.periods.append (p)

    def run_exp (self, num_periods):
        n = 1
        while n < num_periods:
            currentperiod = self.periods[-1]
            self.periods.append(self.step(currentperiod))
            n = n+1

    def run_exp_with_a (self):
        for a in self.action_space:
            currentperiod = self.periods[-1]
            if currentperiod.H <= 0:
                break
            self.periods.append(self.step(currentperiod, a))

    def init_n_run(self, H, L , Balance , num_periods):
        self.initialize_period(H, L, Balance)
        self.run_exp(num_periods)
        return self

    def get_L (self):
        temp = self.periods[-1]

        
        return temp.L



    def init_n_run_with_a (self, H, L, Balance):
        self.initialize_period(H, L, Balance)
        self.run_exp_with_a()
        return self
        
# test = period_env()
# test.initialize_period()
# test = period_env()
# test.initialize_period()

# need to record all meta data
class GA ():
    def __init__ (self, generations, 
    harvest_param ,
    H_param , 
    L_param ,
    stop_best_solution=False):
        self.harvest_param = harvest_param
        self.H_param = H_param
        self.L_param = L_param
        self.generations = generations
        self.for_plot = []
        self.choices = [0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1]
        self.fitness_cache = {}
        self.stop_best_solution = stop_best_solution
        self.counter = 0
        self.stop_counter = 0
    # Initialize Population
    # def generate_individual (self, num_a=9):
    #     temp = []
    #     for i in range(num_a):
    #         I_index = np.random.uniform(0,1)
    #         # L_index = np.random.randint(len(self.choices) - I_index)
    #         temp.append([I_index,1-I_index])
    #     return temp

    def generate_individual (self, num_a):
        temp = []
        for i in range(num_a):
            I_index = np.random.randint(len(self.choices))
            # L_index = np.random.randint(len(self.choices) - I_index)
            temp.append([self.choices[I_index],round(1-self.choices[I_index],1)])
        return temp
    
    def initialize_pop (self, pop_num, pop_a_num):
        temp_pop = [self.generate_individual(num_a=pop_a_num) for _ in range(pop_num)]
        return temp_pop

    

    def get_fitness(self, solution):
        key = tuple(np.ravel(solution))
        if key not in self.fitness_cache:
            self.fitness_cache[key] = self.fitness_func(solution)
        return self.fitness_cache[key]

    def get_fitness_avr(self, solution):
        key = tuple(np.ravel(solution))
        if key not in self.fitness_cache:
            self.fitness_cache[key] = self.average_L(solution)
        return self.fitness_cache[key]

    def average_L_multi (self,s, shared_dict, number_avr = 100):
        test_collective = []
        for i in range(number_avr):
            test_collective.append(self.fitness_func(s))
        # with ProcessPoolExecutor(max_workers=num_processes) as executor:
        #     for r in executor.map(self.fitness_func, [s for _ in range(number_avr)]):
        #         test_collective.append(r)
            # print('here')
        shared_dict[tuple(np.ravel(s))] = np.mean(test_collective)
        

    def average_L_multi_fixed (self,s, shared_dict):
        # with ProcessPoolExecutor(max_workers=num_processes) as executor:
        #     for r in executor.map(self.fitness_func, [s for _ in range(number_avr)]):
        #         test_collective.append(r)
            # print('here')
        shared_dict[tuple(np.ravel(s))] = self.fitness_func(s)

    # def get_fitness_avr_multi(self, solutions):
    #     # keys = [tuple(np.ravel(i)) for i in solutions]
    #     key_not_available = [key for key in solutions if tuple(np.ravel(key)) not in self.fitness_cache]
    #     # print (key_not_available)
    #     with multiprocessing.Manager() as manager:
    #         shared_dict = manager.dict()  # Shared dictionary

    #         # Set up the pool of processes
    #         num_processes = multiprocessing.cpu_count()
    #         with multiprocessing.Pool(processes=num_processes) as pool:
    #             # Use starmap to pass multiple arguments (x and shared_dict) to the worker
    #             pool.starmap(self.average_L_multi, [(i, shared_dict) for i in key_not_available])

    #         temp_dict = dict(shared_dict)

    #     self.fitness_cache.update(temp_dict)
    #     # print (len(self.fitness_cache))
    #     keys = [tuple(np.ravel(i)) for i in solutions]
    #     values = [self.fitness_cache[key] for key in keys]
    #     return values

    def get_fitness_avr_multi(self, solutions):
        # keys = [tuple(np.ravel(i)) for i in solutions]
        key_not_available = [key for key in solutions if tuple(np.ravel(key)) not in self.fitness_cache]
        # print (key_not_available)
        with multiprocessing.Manager() as manager:
            shared_dict = manager.dict()  # Shared dictionary

            # Set up the pool of processes
            num_processes = multiprocessing.cpu_count()
            with multiprocessing.Pool(processes=num_processes) as pool:
                # Use starmap to pass multiple arguments (x and shared_dict) to the worker
                pool.starmap(self.average_L_multi_fixed, [(i, shared_dict) for i in key_not_available])

            temp_dict = dict(shared_dict)

        self.fitness_cache.update(temp_dict)
        # print (len(self.fitness_cache))
        keys = [tuple(np.ravel(i)) for i in solutions]
        values = [self.fitness_cache[key] for key in keys]
        return values

    def fitness_func (self, arr):
        test = period_env(harvest_param = self.harvest_param,H_param = self.H_param,L_param = self.L_param,actions = list(arr))
        # print (list(arr))
        test.init_n_run_with_a(H=70, L=0, Balance=0)
        fitness = test.get_L()
        return fitness

    def average_L (self,s, number_avr = 100):
        test_collective = []
        for i in range(number_avr):
            test_collective.append(self.fitness_func(s))
        # with ProcessPoolExecutor(max_workers=num_processes) as executor:
        #     for r in executor.map(self.fitness_func, [s for _ in range(number_avr)]):
        #         test_collective.append(r)
            # print('here')
        return np.mean(test_collective)

    # def get_fitness_multiprocess (self, polulation):
    #     for i in polulation:



    # Reproduction
    
    # Crossover
    def roulette_selection(self, population):
        return random.sample(population,2)

    def weighted_roulette_selection(self, population):
        try:
            # pop_fitness = [self.get_fitness_avr(s) for s in population]
            # pop_fitness = [self.get_fitness(s) for s in population]
            pop_fitness = self.get_fitness_avr_multi(population)
            # pop_fitness = [knapsack_fitness(solution, items, MAX_WEIGHT) for solution in population]
            prob_weights = [fitness - min(pop_fitness) for fitness in pop_fitness]
            choices = random.choices(population,prob_weights,k=2)
        except Exception as error:
            choices = random.sample(population,2)
            print (type(error).__name__)
            # print (choices)
            # # print (pop_fitness)
            # print (prob_weights)
        return choices
        
    def one_point_crossover(self, parent1,parent2):
        i = random.randrange(len(parent1))
        child1 = parent1[:i]+parent2[i:]
        child2 = parent1[i:]+parent2[:i]
        return [child1,child2]

    # Mutation
    # def mutate_child_random(self, solution,prob):
    #     solution_temp = solution
    #     if random.random() <prob:
    #         i = np.random.randint(len(solution))
    #         I_index = np.random.randint(len(self.choices))
    #         L_index = np.random.randint(len(self.choices) - I_index)
    #         solution_temp[i] = [self.choices[I_index],self.choices[L_index]]
            
    #     return solution_temp

    def mutate_child_random(self, solution,prob):
        solution_temp = solution
        if random.random() <prob:
            i = np.random.randint(len(solution))
            I_index = np.random.randint(len(self.choices))
            # L_index = np.random.randint(len(self.choices) - I_index)

            solution_temp[i] = [self.choices[I_index],round(1-self.choices[I_index],1)]

            # I_index = np.random.uniform(0,1)
            # # L_index = np.random.randint(len(self.choices) - I_index)
            # solution_temp[i] = [I_index,1-I_index]
            
        return solution_temp

    def generate_children(self, population,num_children,mutate_prob):
        children = []
        for _ in range(num_children//2):
            parent1,parent2 = self.roulette_selection(population)
            children += self.one_point_crossover(parent1,parent2)
    
        return [self.mutate_child_random(child,mutate_prob) for child in children]


    def tournament_selection(self, new_population,population_size,pop_fitness):
        trimmed_population = []
        for _ in range(population_size):
            (strat1,fit1),(strat2,fit2) = random.sample(list(zip(new_population,pop_fitness)),2)
            trimmed_population.append(strat1) if fit1>fit2 else trimmed_population.append(strat2)
        return trimmed_population

    def stop_best (self, fitness, num_stop):
        if self.stop_counter == 0:
            self.previous_fitness = fitness
        if self.previous_fitness == fitness:
            self.stop_counter += 1
        else:
            self.stop_counter = 0
        if self.stop_counter == num_stop:
            return True
        
        return False

    def run_exp (self, num_pop, pop_a_num, MUTATION, elites = 10):
        current_population = self.initialize_pop(pop_num=num_pop, pop_a_num=pop_a_num)
        # print (current_population)
        # input()
        # print (np.array(current_population).shape)
        # input()
        # print (current_population)
        for _ in range(self.generations):
            # Reproduction: Parent Selection, Crossover, Mutation
            children = self.generate_children(current_population, num_pop, MUTATION)
            # Survival
            new_pop = current_population + children

            # with ProcessPoolExecutor(max_workers=num_processes) as executor:
            #     futures = [executor.submit(self.get_fitness_avr, i) for i in new_pop]
            #     fitness = [future.result() for future in futures]

            # with multiprocessing.Pool(processes=num_processes) as pool:
            #     fitness = pool.map(self.get_fitness_avr, new_pop)
            #     pool.close()  # No more tasks will be added to the pool
            #     pool.join()

            # fitness = []
            # with ProcessPoolExecutor(max_workers=num_processes) as executor:
            #     for r in executor.map(self.get_fitness_avr, new_pop):
            #         fitness.append(r)
            # fitness = self.get_fitness_avr_multi(new_pop)
            fitness = [self.get_fitness(s) for s in new_pop]
            # print (fitness)
            next_pop = [x for _, x in sorted(zip(fitness, new_pop), reverse=True)][:elites]
            # print (next_pop)
            current_population = next_pop + self.tournament_selection(new_pop, num_pop-elites, fitness)
            
            self.for_plot.append([fitness[np.argmax(fitness)],new_pop[np.argmax(fitness)]])
            if self.stop_best_solution == True:
                self.counter += 1
                stop_boolean = self.stop_best(fitness[np.argmax(fitness)],100)
                if stop_boolean:
                    print ("break at", self.counter)
                    print ("best fitness is", fitness[np.argmax(fitness)])
                    print ("best pattern is", new_pop[np.argmax(fitness)])
                    break
                print ("current best fitness of gen",self.counter,  "is", fitness[np.argmax(fitness)])
                print ("current best pattern of gen",self.counter,  "is", new_pop[np.argmax(fitness)])
        np.save("best_fitness_gens.npy", np.array([i for i,j in self.for_plot]))
        np.save("best_pattern.npy", new_pop[np.argmax(fitness)])
    # def initialize_pop (self, pop_num):


if __name__ == "__main__":
    # harvest_param = {
    #     "selection_width" :5, 
    #     "dot_density" : 80, 
    #     "dot_value" : 2, 
    #     "grid_size" : (100,100),
    #     "theta" : 0.75
    # }

    # H_param = {
    #     "degeneration_H_param" : 12,
    #     "k" : 0.01
    # }

    # L_param = {
    #     "c" : 900, 
    #     "alpha" : 45
    # }

    harvest_param = {
        "selection_width" :10, 
        "dot_density" : 100, 
        "dot_value" : 1, 
        "grid_size" : (100,100),
        "theta" : 1
    }

    H_param = {
        "degeneration_H_param" : 10,
        "k" : 0.01021
    }

    L_param = {
        "c" : 464.53, 
        "alpha" : 32
    }
    testga = GA(10000, harvest_param=harvest_param, H_param=H_param, L_param=L_param, stop_best_solution=True)
    start_time = time.time()
    testga.run_exp(num_pop = 1000, pop_a_num = 9,elites=10,MUTATION = 0.1)
    end_time = time.time()
    runtime = end_time - start_time  # Calculate runtime
    print(f"Runtime of the function is {runtime:.6f} seconds")

    test_collective = []
    for i in range(1):
        # [[0.8, 0.2], [0.7, 0.3], [0.7, 0.3], [0.6, 0.4], [0.5, 0.5], [0, 1], [0.4, 0.6], [0.5, 0.5], [0, 1]]
        # test = period_env(actions = [[0.8, 0.2], [0.7, 0.3], [0.7, 0.3], [0.6, 0.4], [0.5, 0.5], [0.4, 0.6], [0.1, 0.9], [0.8, 0.2], [0.7, 0.3]])
        test = period_env(harvest_param=harvest_param, H_param=H_param, L_param=L_param, actions = [[0.8, 0.2], [0.8, 0.2], [0.8, 0.2], [0.8, 0.2], [0.5, 0.5], [0.5, 0.5], [0.5, 0.5], [0.9, 0.1]])
        # test = period_env()
        test.init_n_run_with_a(H=70, L=0, Balance = 0)
        test_collective.append(test.get_L())
        # test.init_n_run()
        # test_collective.append(test.periods)
    print(np.mean(test_collective),np.std(test_collective))