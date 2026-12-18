<div align="center">

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:0f2027,50:203a43,100:2c5364&height=200&section=header&text=Parallel%20Computing%20Lab&fontSize=52&fontColor=ffffff&animation=fadeIn&desc=Sequential%20vs%20Multiprocessing%2C%20measured&descSize=20&descAlignY=72" alt="Parallel Computing Lab banner" width="100%"/>

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&size=21&duration=2600&pause=800&color=36BCF7&center=true&vCenter=true&width=720&lines=1+core+vs+16+cores%2C+who+wins%3F;9+classic+algorithms%2C+2+implementations+each;Speedup.+Efficiency.+Verified+results.;Run+one+script+and+get+all+the+graphs" alt="Typing animation"/>

<br/><br/>

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![multiprocessing](https://img.shields.io/badge/multiprocessing-Pool-2c5364?style=for-the-badge)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557c?style=for-the-badge)
![Programs](https://img.shields.io/badge/Programs-9-success?style=for-the-badge)

</div>

---

## ⚡ What is this?

Lab programs for **Parallel Computing**. Each one solves the same problem twice, once **sequentially** and once with Python's **`multiprocessing.Pool`**. It then times both, checks that the answers match, and reports speedup and efficiency, plus a chart.

## 🧪 The nine experiments

| # | Program | Problem | Parallel idea |
|---|---|---|---|
| 1 | `arraysum.py` | Sum a 40-million element array | Each process adds its own slice (array in shared memory), then partial sums are combined |
| 2 | `factorial.py` | Factorial of 200,000 | Each process multiplies a sub-range, then the partial products are multiplied together |
| 3 | `bubblesort.py` | Bubble sort on 12,000 items (O(n²)) | Each process bubble-sorts its own piece, then the sorted pieces are merged |
| 4 | `fibonacci.py` | N Fibonacci numbers | The "fast doubling" formula makes every term an independent job, so terms are divided among processes |
| 5 | `matmul.py` | 500 × 500 matrix multiplication | Each process multiplies a block of rows of A with the full matrix B |
| 6 | `maxmin.py` | Max and min of a big array | Each process scans a piece (shared memory); only a few values are compared at the end |
| 7 | `oddeven.py` | Count odd and even numbers from 0 to 100 million | Count chunks in parallel and add up the results |
| 8 | `prime.py` | Primes in the first 2,000,000 numbers | Every number is checked independently, so the range is cut into pieces |
| 9 | `transpose.py` | Matrix transpose | Each process takes a block of columns and writes them as rows (shared memory) |

## 📊 Sample results

From a 16-core run, recorded in [`all_outputs.txt`](all_outputs.txt):

| Program | Sequential | Multiprocessing | Speedup |
|---|---|---|---|
| Array sum (40M) | 2.76 s | 1.34 s | **2.06×** |
| Factorial (200,000) | 9.69 s | 1.27 s | **7.6×** |

Every run prints `Speedup` and `Efficiency` (speedup divided by cores), and confirms **both methods return the same answer**.
Your numbers will differ with your CPU.

## 🖼️ Graphs

Each program saves a comparison chart to [`graphs/`](graphs): `arraysum.png`, `bubblesort.png`, `factorial.png`, `fibonacci.png`, `matmul.png`, `maxmin.png`, `oddeven.png`, `prime.png`, `transpose.png`.

## 🚀 Quick start

```bash
git clone https://github.com/bluedorsey/pc_lab_code.git
cd pc_lab_code
pip install matplotlib

# run one experiment
python3 matmul.py

# or run all nine and collect the output into all_outputs.txt
python3 run_all.py
```

## 🗂️ Layout

```text
pc_lab_code/
├── arraysum.py  factorial.py  bubblesort.py
├── fibonacci.py matmul.py     maxmin.py
├── oddeven.py   prime.py      transpose.py
├── run_all.py        # Runs every program, captures stdout/stderr
├── all_outputs.txt   # Output of the last full run
├── graphs/           # One performance chart per experiment
└── test.py           # Small 3×3 matrix demo with simulated work (sequential vs threads/processes)
```

## 🧠 Takeaways

- Parallel speedup depends on how much of the work can be split; **combining the partial results adds overhead**
- Heavy compute (factorial, sorting) benefits more than cheap operations (sum)
- Shared memory matters: sending a big array to every process can cost more than scanning it
- Efficiency falls as cores increase: more workers don't mean linear gains

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:2c5364,50:203a43,100:0f2027&height=100&section=footer" alt="footer" width="100%"/>

<sub>Made with ☕ and a lot of CPU cores</sub>

</div>
