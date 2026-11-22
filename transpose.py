# Transpose of a matrix - Sequential vs Multiprocessing
# Idea : row j of the transpose is nothing but column j of the original matrix,
# and no column depends on any other column. So each process is given a block of
# columns and it writes those columns as rows of the answer.
#
# Note : both matrices are kept in SHARED MEMORY as one long line of numbers,
# element (i, j) is at position i * COLS + j. Transpose only moves data, it does
# no calculation, so if we send the matrix to the processes then the copying
# itself takes more time than the transpose and parallel becomes slower.

import os
import time
from multiprocessing import Pool, cpu_count, shared_memory

ROWS = 4000
COLS = 4000
ITEM = 8  # each number is stored in 8 bytes (unsigned long long)


def transpose_block(args):
    # takes the columns from start to end of matrix A
    # and writes them as rows of matrix T
    # if we pass all the columns -> it becomes normal sequential transpose
    src, dst, rows, cols, start, end = args
    a = shared_memory.SharedMemory(name=src)
    t = shared_memory.SharedMemory(name=dst)
    A = a.buf.cast("Q")
    T = t.buf.cast("Q")

    for j in range(start, end):
        row = j * rows            # row j of the transpose
        for i in range(rows):
            T[row + i] = A[i * cols + j]

    del A, T
    a.close()
    t.close()
    return end - start


def sequential(src, dst, rows, cols):
    return transpose_block((src, dst, rows, cols, 0, cols))


def parallel(src, dst, rows, cols, workers):
    # divide the columns into equal parts, one part for each process
    chunk = cols // workers
    tasks = []
    for p in range(workers):
        start = p * chunk
        end = cols if p == workers - 1 else start + chunk
        tasks.append((src, dst, rows, cols, start, end))

    with Pool(workers) as pool:
        pool.map(transpose_block, tasks)


if __name__ == "__main__":
    workers = cpu_count()
    print("Matrix size :", ROWS, "x", COLS)
    print("CPU cores   :", workers)
    print()

    size = ROWS * COLS * ITEM
    a = shared_memory.SharedMemory(create=True, size=size)   # matrix A
    t = shared_memory.SharedMemory(create=True, size=size)   # its transpose
    a.buf[:] = os.urandom(size)

    try:
        t1 = time.time()
        sequential(a.name, t.name, ROWS, COLS)
        seq_time = time.time() - t1
        print("Sequential time      : %.2f sec" % seq_time)

        # keep the sequential answer and clear the matrix before doing it again
        answer = bytes(t.buf)
        t.buf[:] = bytes(size)

        t2 = time.time()
        parallel(a.name, t.name, ROWS, COLS, workers)
        par_time = time.time() - t2
        print("Multiprocessing time : %.2f sec" % par_time)

        A = a.buf.cast("Q")
        T = t.buf.cast("Q")
        print()
        print("Size of transpose :", COLS, "x", ROWS)
        print("Check  A[0][1] :", A[1])
        print("       T[1][0] :", T[ROWS])
        del A, T

        print()
        print("Speedup   : %.2fx" % (seq_time / par_time))
        print("Efficiency: %.2f%%" % (seq_time / par_time / workers * 100))

        assert bytes(t.buf) == answer, "results do not match!"
        print("Result verified : both methods give same transpose")

        sizes = [ROWS * k // 4 for k in (1, 2, 3)]
        seq_t, par_t = [], []
        for n in sizes:
            t0 = time.time()
            sequential(a.name, t.name, n, n)
            seq_t.append(time.time() - t0)
            t0 = time.time()
            parallel(a.name, t.name, n, n, workers)
            par_t.append(time.time() - t0)

        # ---- graphs : execution time and speedup for different input sizes ----
        import matplotlib
        matplotlib.use("Agg")  # only save the picture, plt.show() would block run_all.py
        import matplotlib.pyplot as plt

        sizes.append(ROWS)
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
        plt.suptitle("transpose")
        plt.tight_layout()
        import os
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "graphs")
        os.makedirs(out, exist_ok=True)
        plt.savefig(os.path.join(out, "transpose.png"))
        print("Graphs saved in graphs/transpose.png")
    finally:
        a.close()
        a.unlink()
        t.close()
        t.unlink()
