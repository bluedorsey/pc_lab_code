# Odd / Even Counting - Sequential vs Multiprocessing
# Counts how many odd and even numbers are there from 0 to N

import time
from multiprocessing import Pool, cpu_count

N = 100000000  # 10 crore numbers


def count_range(args):
    # counts odd and even numbers between start and end
    # if we pass the full range -> it becomes normal sequential counting
    start, end = args
    odd = 0
    even = 0
    for i in range(start, end):
        if i % 2 == 0:
            even += 1
        else:
            odd += 1
    return odd, even


def sequential(n):
    return count_range((0, n))


def parallel(n, workers):
    # divide the range into equal parts, one part for each process
    chunk = n // workers
    tasks = []
    for p in range(workers):
        start = p * chunk
        end = n if p == workers - 1 else start + chunk
        tasks.append((start, end))

    with Pool(workers) as pool:
        parts = pool.map(count_range, tasks)

    # add up the counts returned by all the processes
    odd = 0
    even = 0
    for o, e in parts:
        odd += o
        even += e
    return odd, even


if __name__ == "__main__":
    workers = cpu_count()
    print("Numbers   :", N)
    print("CPU cores :", workers)
    print()

    t1 = time.time()
    r1 = sequential(N)
    seq_time = time.time() - t1
    print("Sequential time      : %.2f sec" % seq_time)

    t2 = time.time()
    r2 = parallel(N, workers)
    par_time = time.time() - t2
    print("Multiprocessing time : %.2f sec" % par_time)

    print()
    print("Odd numbers  :", r1[0])
    print("Even numbers :", r1[1])
    print()
    print("Speedup   : %.2fx" % (seq_time / par_time))
    print("Efficiency: %.2f%%" % (seq_time / par_time / workers * 100))

    assert r1 == r2, "results do not match!"
    print("Result verified : both methods give same count")

    sizes = [N * k // 4 for k in (1, 2, 3)]
    seq_t, par_t = [], []
    for n in sizes:
        t0 = time.time()
        sequential(n)
        seq_t.append(time.time() - t0)
        t0 = time.time()
        parallel(n, workers)
        par_t.append(time.time() - t0)

    # ---- graphs : execution time and speedup for different input sizes ----
    import matplotlib
    matplotlib.use("Agg")  # only save the picture, plt.show() would block run_all.py
    import matplotlib.pyplot as plt

    sizes.append(N)
    seq_t.append(seq_time)
    par_t.append(par_time)
    speedup = [s / p for s, p in zip(seq_t, par_t)]
    x = range(len(sizes))
    color = plt.cm.tab10.colors  # every bar gets its own colour

    fig, (g1, g2) = plt.subplots(1, 2, figsize=(13, 5))
    for i in x:
        b1 = g1.bar(i - 0.2, seq_t[i], 0.4, color=color[2 * i])
        b2 = g1.bar(i + 0.2, par_t[i], 0.4, color=color[2 * i + 1])
        g1.bar_label(b1, fmt="%.2f", fontsize=8)
        g1.bar_label(b2, fmt="%.2f", fontsize=8)
        b3 = g2.bar(i, speedup[i], 0.5, color=color[i])
        g2.bar_label(b3, fmt="%.2fx", fontsize=8)
    for g in (g1, g2):
        g.set_xticks(list(x))
        g.set_xticklabels(sizes)
        g.set_xlabel("Input size")
    g1.set_ylabel("Time (sec)")
    g1.set_title("Execution time (left bar = sequential, right bar = multiprocessing)")
    g2.set_ylabel("Speedup (x)")
    g2.set_title("Speedup")
    plt.suptitle("oddeven")
    plt.tight_layout()
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "graphs")
    os.makedirs(out, exist_ok=True)
    plt.savefig(os.path.join(out, "oddeven.png"))
    print("Graphs saved in graphs/oddeven.png")
