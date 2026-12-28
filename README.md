# CS 532: Simulation and Optimization in Python

My coursework from CS 532 (fall 2024). It covers Monte Carlo simulation, sampling, auctions, linear programming, genetic algorithms and reinforcement learning, mostly in Jupyter notebooks.

## Projects

### Health investment: genetic algorithm

A player starts each period by earning money, then loses some health. The money is split between regaining health, which raises future income, and life enjoyment, which is the score. The goal is the split per period that gives the highest total enjoyment.

I wrote the simulator and the genetic algorithm in NumPy, without an optimization library. It uses one-point crossover, random mutation, elitism, tournament selection and cached fitness scores, and stops when the best score has not changed for 100 generations.

| Script | Starting health | Decisions | Best life enjoyment | Best share spent on health, by period |
| --- | --- | --- | --- | --- |
| `project2_final_70.py` | 70 | 9 | 970.90 | 80%, 80%, 80%, 80%, 70%, 70%, 60%, 40%, 0% |
| `project2_final_60.py` | 60 | 7 | 1162.60 | 90%, 80%, 80%, 70%, 70%, 40%, 100% |

The rest of each period's money goes to life enjoyment. The two scripts use different game settings, so their scores are not comparable. Shares are searched in steps of 10%.

`Project2.ipynb` has the full rules and the first simulator. `Project2-Con.ipynb` has the first version of the algorithm and its plots.

### Health investment: reinforcement learning (final project)

The same problem, solved with a PPO agent instead. I built the game as a custom Gymnasium environment and trained the agent with Ray RLlib.

- **Observation:** period number, health and balance
- **Action:** share of money spent on health, from 0% to 90% in steps of 10%
- **Reward:** life enjoyment gained that period

| File | Purpose |
| --- | --- |
| `Final_project/test.py` | Trains the agent for 250 iterations |
| `Final_project/get_action_60.py`, `get_action_70.py` | Load a trained agent and print its plan and score |
| `Final_project/Final project.pdf` | Presentation slides |

### Fantasy football draft simulator

`fantasy_football.ipynb` simulates a 12-team, 15-round snake draft. One team always takes the available player with the highest projected points, within position limits. The other 11 pick at random from players who had usually been drafted by that point in real Sleeper drafts.

I ran 100 drafts from each of the 12 draft positions:

| Team | Average projected points |
| --- | --- |
| Highest-projection strategy | 3,693 |
| Other teams | 2,495 |

Draft position made little difference: the strategy averaged between 3,676 and 3,702 from every spot. Teams are scored with the same projections the strategy drafts from, so this measures the strategy under those projections, not real season results.

### Pricing with a genetic algorithm

`cost_demand.ipynb` searches for the price and quantity that maximize profit, given a demand curve and a cost function. It converges to a price of about 40 and a quantity of about 20, for a profit of about 400.

## Homework and class exercises

| File | Topic |
| --- | --- |
| `hw1.ipynb` | Python functions and basic random simulation |
| `hw2.ipynb` | Monte Carlo simulation of craps, blackjack and baseball batting orders |
| `hw3.ipynb` | Clock auctions and the effect of a reserve price on revenue |
| `hw6.ipynb` | Stratified sampling and importance sampling |
| `hw10.ipynb` | Linear programming with OR-Tools |
| `090524.ipynb` | Dice and blackjack simulations |
| `100324-sampling.ipynb` | Simple and weighted polling samples |
| `pandas.ipynb` | Data exploration with pandas |
| `oop_python.ipynb` | Classes and objects |
| `CodingBasics.ipynb`, `python primer.ipynb`, `Python Accessment.ipynb` | Python practice |

## Running the code

You need Python 3.11 or later.

```bash
git clone https://github.com/phunguyen1195/cs532.git
cd cs532
python -m venv .venv
source .venv/bin/activate
pip install notebook numpy pandas matplotlib scipy seaborn ortools gymnasium
```

**Notebooks:** run `jupyter notebook` from the repo folder, so the data files are found. Some notebooks were built up out of order, so a cell may need a later one to run first.

**Genetic algorithm:** this takes a few seconds.

```bash
python project2_final_70.py
```

The best plan is printed after `best pattern is`, as `[health share, enjoyment share]` for each period. The last line is the score of a fixed comparison plan, not the best result. Each run overwrites `best_fitness_gens.npy` and `best_pattern.npy`.

**Reinforcement learning:**

```bash
pip install "ray[rllib]" torch
python Final_project/test.py
```

The trained agents are not in this repo. Before running, change `storage_path` in `test.py` to a folder on your computer. Then point the checkpoint path in the `get_action` script at your own training output. `test.py` is set up for the starting health of 60. The settings for 70 are in the file, commented out. RLlib changes between versions, and the version I used in December 2024 was not recorded.

## Data

| File | Contents |
| --- | --- |
| `2024_player_projections.csv` | Projected fantasy points for the 2024 season |
| `sleeper_draft_data.csv` | About 301,000 picks from Sleeper fantasy drafts |
| `fpts_scores.csv`, `scores.csv`, `scores.pickle` | Player scores used by the draft simulator |
| `outfile.pickle` | Saved results of the draft simulations |

`pandas.ipynb` also needs `Crime_Data_from_2020_to_Present.csv`, which is too large for GitHub (249 MB). Download the CSV from the City of Los Angeles dataset, now titled [Crime Data from 2020 to 2024](https://catalog.data.gov/dataset/crime-data-from-2020-to-present), and save it in the repo folder under that file name.
