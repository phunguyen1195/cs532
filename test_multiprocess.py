import multiprocessing

def worker_function(x):
    # Example worker function
    return x * x

if __name__ == "__main__":
    # Number of processes to match the number of high-performance cores (8 cores for M3 Max).
    num_processes = multiprocessing.cpu_count()
    with multiprocessing.Pool(processes=num_processes) as pool:
        results = pool.map(worker_function, range(10))
    print(results)
