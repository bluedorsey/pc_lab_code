# Factorial of a big number - Sequential vs Multiprocessing
# Idea : factorial is just 1*2*3*...*N
# So we can break the range into parts, let each process find its own
# partial product, and then multiply all the partial products at the end.

import time
from multiprocessing import Pool, cpu_count

N = 200000


def partial_product(args):
    # multiplies all the numbers between start and end
    # if we pass the full range -> it becomes normal sequential factorial
    start, end = args
    result = 1
    for i in range(start, end):
        result *= i
    return result


def sequential(n):
    return partial_product((1, n + 1))


def parallel(n, workers):
    # divide 1..N into equal parts, one part for each process
    chunk = n // workers
    tasks = []
    for p in range(workers):
        start = 1 + p * chunk
        end = n + 1 if p == workers - 1 else start + chunk
        tasks.append((start, end))

    with Pool(workers) as pool:
        parts = pool.map(partial_product, tasks)

    # multiply all the partial products together to get the final answer
    result = 1
    for x in parts:
        result *= x
    return result


if __name__ == "__main__":
    workers = cpu_count()
    print("Factorial of :", N)
    print("CPU cores    :", workers)
    print()

    t1 = time.time()
    f1 = sequential(N)
    seq_time = time.time() - t1
    print("Sequential time      : %.2f sec" % seq_time)

    t2 = time.time()
    f2 = parallel(N, workers)
    par_time = time.time() - t2
    print("Multiprocessing time : %.2f sec" % par_time)

    print()
    # a 200000! number is huge, so we just estimate how many digits it has
    digits = int(f1.bit_length() * 0.30103) + 1
    print("Total digits in answer :", digits)
    print()
    print("Speedup   : %.2fx" % (seq_time / par_time))
    print("Efficiency: %.2f%%" % (seq_time / par_time / workers * 100))

    assert f1 == f2, "results do not match!"
    print("Result verified : both methods give same factorial")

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
    plt.suptitle("factorial")
    plt.tight_layout()
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "graphs")
    os.makedirs(out, exist_ok=True)
    plt.savefig(os.path.join(out, "factorial.png"))
    print("Graphs saved in graphs/factorial.png")
