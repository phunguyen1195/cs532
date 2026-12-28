import matplotlib.pyplot as plt
from matplotlib import colors
import numpy as np
import random
import math
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
import time
num_processes = multiprocessing.cpu_count()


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
    init_period,
    num_periods = 10,
    input = False,
    actions = []):
        self.selection_width = harvest_param["selection_width"]
        self.dot_density = harvest_param["dot_density"]
        self.dot_value = harvest_param["dot_value"]
        self.grid_size = harvest_param["grid_size"]
        self.theta = harvest_param["theta"]
        self.degeneration_H_param1 = H_param["degeneration_H_param1"]
        self.degeneration_H_param2 = H_param["degeneration_H_param2"]
        self.k = H_param["k"]
        self.c = L_param["c"]
        self.alpha = L_param["alpha"]
        self.H = init_period["H"]
        self.L = init_period["L"]
        self.Balance = init_period["Balance"]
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

            count = np.count_nonzero(data[:,start:end])
            temp = data[:,end-1].flatten().copy()
            ind = np.random.choice(range(len(temp)), size = dot_density-count, replace=False)
            np.put(temp, ind, dot_value)
            data[:,end-1] = temp.reshape(data[:,end-1].shape)
            end = end + 1
            start = start + 1

        return data


    def harvesting (self, H, theta,selection_width, dot_density, dot_value, grid_size):
        num_row_harvest = grid_size[0]* ( 1 - (theta*(100-H)/100))
        return int(num_row_harvest)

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
            # currentbalance = min(100,harvest_dot + currentperiod.Balance)
            I, L = a

        currentbalance =self.dot_density*self.dot_value*(1-self.theta*(100-currentperiod.H)/100)

        I_invest = I*currentbalance
        L_invest = L*currentbalance

        currentbalance = currentbalance - I_invest
        currentbalance = currentbalance - L_invest

        health_degen = self.degeneration(currentperiod.H, currentperiod.period_num, self.degeneration_H_param1, self.degeneration_H_param2)
        health_regen = self.health_regeneration(health_degen, I_invest, self.k)
        life_enjoyment = self.life_enjoyment(L_invest,health_degen + health_regen, self.c, self.alpha)


        temp.update_H(health_degen + health_regen)
        temp.update_L(life_enjoyment + currentperiod.L)
        self.life_fitness = life_enjoyment + currentperiod.L
        temp.update_Balance(currentbalance)
        temp.period_num = currentperiod.period_num + 1

        self.pop.append([I,L])

        return temp


    def initialize_period (self):
        p = period()
        p.period_num = 1
        p.update_H(self.H)
        p.update_L(self.L)
        p.update_Balance(self.Balance)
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

    def init_n_run(self, num_periods):
        self.initialize_period(H, L, Balance)
        self.run_exp(num_periods)
        return self

    def get_L (self):
        temp = self.periods[-1]


        return temp.L



    def init_n_run_with_a (self):
        self.initialize_period()
        self.run_exp_with_a()
        return self

# need to record all meta data
class GA ():
    def __init__ (self, generations,
    harvest_param ,
    H_param ,
    L_param ,
    init_period,
    stop_best_solution=False):
        self.harvest_param = harvest_param
        self.H_param = H_param
        self.L_param = L_param
        self.init_period = init_period
        self.generations = generations
        self.for_plot = []
        self.choices = [0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1]
        self.fitness_cache = {}
        self.stop_best_solution = stop_best_solution
        self.counter = 0
        self.stop_counter = 0
    # Initialize Population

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
        shared_dict[tuple(np.ravel(s))] = np.mean(test_collective)


    def average_L_multi_fixed (self,s, shared_dict):
        shared_dict[tuple(np.ravel(s))] = self.fitness_func(s)

    def get_fitness_avr_multi(self, solutions):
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
        keys = [tuple(np.ravel(i)) for i in solutions]
        values = [self.fitness_cache[key] for key in keys]
        return values

    def fitness_func (self, arr):
        test = period_env(harvest_param = self.harvest_param,H_param = self.H_param,L_param = self.L_param, init_period=self.init_period,actions = list(arr))
        test.init_n_run_with_a()
        fitness = test.get_L()
        return fitness

    def average_L (self,s, number_avr = 100):
        test_collective = []
        for i in range(number_avr):
            test_collective.append(self.fitness_func(s))
        return np.mean(test_collective)

    # Reproduction

    # Crossover
    def roulette_selection(self, population):
        return random.sample(population,2)

    def weighted_roulette_selection(self, population):
        try:
            pop_fitness = self.get_fitness_avr_multi(population)
            prob_weights = [fitness - min(pop_fitness) for fitness in pop_fitness]
            choices = random.choices(population,prob_weights,k=2)
        except Exception as error:
            choices = random.sample(population,2)
            print (type(error).__name__)
        return choices

    def one_point_crossover(self, parent1,parent2):
        i = random.randrange(len(parent1))
        child1 = parent1[:i]+parent2[i:]
        child2 = parent1[i:]+parent2[:i]
        return [child1,child2]

    # Mutation

    def mutate_child_random(self, solution,prob):
        solution_temp = solution
        if random.random() <prob:
            i = np.random.randint(len(solution))
            I_index = np.random.randint(len(self.choices))
            solution_temp[i] = [self.choices[I_index],round(1-self.choices[I_index],1)]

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
        for _ in range(self.generations):
            # Reproduction: Parent Selection, Crossover, Mutation
            children = self.generate_children(current_population, num_pop, MUTATION)
            # Survival
            new_pop = current_population + children
            fitness = [self.get_fitness(s) for s in new_pop]
            next_pop = [x for _, x in sorted(zip(fitness, new_pop), reverse=True)][:elites]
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
    #     "degeneration_H_param1" : 12,
    #     "degeneration_H_param2" : 4,
    #     "k" : 0.01
    # }

    # L_param = {
    #     "c" : 900,
    #     "alpha" : 45
    # }

    # init_period = {
    #     "H": 60,
    #     "L": 0,
    #     "Balance": 0
    # }

    harvest_param = {
        "selection_width" :10,
        "dot_density" : 100,
        "dot_value" : 1,
        "grid_size" : (100,100),
        "theta" : 1
    }

    H_param = {
        "degeneration_H_param1" : 10,
        "degeneration_H_param2" : 1,
        "k" : 0.01021
    }

    L_param = {
        "c" : 464.53,
        "alpha" : 32
    }

    init_period = {
        "H": 70,
        "L": 0,
        "Balance": 0
    }

    testga = GA(100000, harvest_param=harvest_param, H_param=H_param, L_param=L_param, init_period=init_period, stop_best_solution=True)
    start_time = time.time()
    testga.run_exp(num_pop = 500, pop_a_num = 9,elites=10,MUTATION = 0.1)
    end_time = time.time()
    runtime = end_time - start_time  # Calculate runtime
    print(f"Runtime of the function is {runtime:.6f} seconds")



test_collective = []
for i in range(1):
    # [[0.8, 0.2], [0.7, 0.3], [0.7, 0.3], [0.6, 0.4], [0.5, 0.5], [0, 1], [0.4, 0.6], [0.5, 0.5], [0, 1]]
    # test = period_env(actions = [[0.8, 0.2], [0.7, 0.3], [0.7, 0.3], [0.6, 0.4], [0.5, 0.5], [0.4, 0.6], [0.1, 0.9], [0.8, 0.2], [0.7, 0.3]])
    test = period_env(harvest_param = harvest_param, H_param=H_param,L_param=L_param, init_period=init_period,actions = [[0.8, 0.2], [0.8, 0.2], [0.8, 0.2], [0.7, 0.3], [0.7, 0.3], [0.7, 0.3], [0.6, 0.4], [0.6, 0.4], [0.0, 1.0]])
    # test = period_env()
    test.init_n_run_with_a()
    test_collective.append(test.get_L())
    # test.init_n_run()
    # test_collective.append(test.periods)
print(np.mean(test_collective),np.std(test_collective))