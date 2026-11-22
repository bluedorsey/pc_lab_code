# Matrix Multiplication - Sequential vs Multiprocessing
# Matrix size 500 x 500

import random
import time
from multiprocessing import Pool, cpu_count

N = 500


def make_matrix(n):
    # create n x n matrix filled with random numbers
    return [[random.random() for _ in range(n)] for _ in range(n)]


def multiply_rows(args):
    # multiplies the given rows of A with the full matrix B
    # if we pass all rows -> it becomes normal sequential multiplication
    rows, B = args
    n = len(B)
    result = []
    for i in range(len(rows)):
        new_row = [0] * n
        for j in range(n):
            total = 0
            for k in range(n):
                total += rows[i][k] * B[k][j]
            new_row[j] = total
        result.append(new_row)
    return result


def sequential(A, B):
    return multiply_rows((A, B))


def parallel(A, B, workers):
    # divide the rows of A into equal parts, one part for each process
    chunk = len(A) // workers
    tasks = []
    for p in range(workers):
        start = p * chunk
        end = len(A) if p == workers - 1 else start + chunk
        tasks.append((A[start:end], B))

    with Pool(workers) as pool:
        parts = pool.map(multiply_rows, tasks)

    # join all the row blocks back into one matrix
    C = []
    for part in parts:
        C += part
    return C


if __name__ == "__main__":
    workers = cpu_count()
    print("Matrix size :", N, "x", N)
    print("CPU cores   :", workers)
    print()

    A = make_matrix(N)
    B = make_matrix(N)

    t1 = time.time()
    C1 = sequential(A, B)
    seq_time = time.time() - t1
    print("Sequential time      : %.2f sec" % seq_time)

    t2 = time.time()
    C2 = parallel(A, B, workers)
    par_time = time.time() - t2
    print("Multiprocessing time : %.2f sec" % par_time)

    print()
    print("Speedup   : %.2fx" % (seq_time / par_time))
    print("Efficiency: %.2f%%" % (seq_time / par_time / workers * 100))

    # both answers must be same
    assert C1 == C2, "results do not match!"
    print("Result verified : both matrices are same")

    sizes = [N * k // 4 for k in (1, 2, 3)]
    seq_t, par_t = [], []
    for n in sizes:
        a = make_matrix(n); b = make_matrix(n)
        t0 = time.time()
        sequential(a, b)
        seq_t.append(time.time() - t0)
        t0 = time.time()
        parallel(a, b, workers)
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
    plt.suptitle("matmul")
    plt.tight_layout()
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "graphs")
    os.makedirs(out, exist_ok=True)
    plt.savefig(os.path.join(out, "matmul.png"))
    print("Graphs saved in graphs/matmul.png")
