
import sys
import time
import resource
import subprocess
import json
import platform
import os
from math import comb

import matplotlib.pyplot as plt

from analysis.common import *
from mdp.exact_dp import solve


configs = [
    (1, 6),
    (2, 4), (2, 6),
    (3, 4), (3, 6),
    (4, 4), (4, 5), (4, 6), (4, 8), (4, 10)
]


# --------------------------------------------------
# Worker: run one configuration in a separate process
# --------------------------------------------------
if len(sys.argv) == 4 and sys.argv[1] == "--worker":

    n = int(sys.argv[2])
    L = int(sys.argv[3])
    F = 9 * L + 3

    configure(F, n)

    t = time.perf_counter()
    V, pol = solve(n, F)
    dt = time.perf_counter() - t

    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024

    print(json.dumps({
        "n": n,
        "L": L,
        "F": F,
        "states": len(V),
        "C": comb(F + n, n),
        "time_s": dt,
        "peak_rss_MB": rss,
        "V0": V[(0,) * n]
    }))

    sys.exit(0)


# --------------------------------------------------
# Computer information
# --------------------------------------------------
cpu = platform.processor()

if not cpu:
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if "model name" in line:
                    cpu = line.split(":")[1].strip()
                    break
    except Exception:
        cpu = "Unknown CPU"

ram_total = (
    os.sysconf("SC_PAGE_SIZE") *
    os.sysconf("SC_PHYS_PAGES") / (1024 ** 3)
)

print("\nCOMPUTER INFORMATION")
print("-" * 60)
print(f"Computer       : {platform.node()}")
print(f"CPU            : {cpu}")
print(f"Logical cores  : {os.cpu_count()}")
print(f"RAM            : {ram_total:.2f} GB")
print(f"OS             : {platform.system()} {platform.release()}")
print("-" * 60)


# --------------------------------------------------
# Run all configurations
# --------------------------------------------------
results = []

for n, L in configs:

    result = subprocess.run(
    [
        sys.executable,
        "-m",
        "analysis.scalability_exact_dp",
        "--worker",
        str(n),
        str(L)
    ],
    capture_output=True,
    text=True,
    cwd=os.getcwd()
    )

    data = json.loads(result.stdout.strip())
    results.append(data)

    print(f"\nn={n}, L={L}, F={data['F']}")
    print("-" * 60)
    print(f"States       : {data['states']:,}")
    print(f"C(F+n,n)     : {data['C']:,}")
    print(f"Time         : {data['time_s']:.2f} s")
    print(f"Peak memory  : {data['peak_rss_MB']:.0f} MB")
    print(f"V*(s0)       : {data['V0']:.4f}")


# --------------------------------------------------
# Plot 1: Execution time vs number of states
# --------------------------------------------------
states = [r["states"] for r in results]
times = [r["time_s"] for r in results]

plt.figure(figsize=(10, 6))

plt.scatter(states, times)

for r in results:
    plt.annotate(
        f"n={r['n']}, L={r['L']}",
        (r["states"], r["time_s"]),
        xytext=(5, 5),
        textcoords="offset points",
        fontsize=8
    )

plt.xlabel("Number of states")
plt.ylabel("Execution time (s)")
plt.title("Exact Backward Induction: Execution Time vs State Space")
plt.grid(True)
plt.tight_layout()
plt.savefig("figures/time_states.png")
plt.show()


# --------------------------------------------------
# Plot 2: Peak memory vs number of states
# --------------------------------------------------
memory = [r["peak_rss_MB"] for r in results]

plt.figure(figsize=(10, 6))

plt.scatter(states, memory)

for r in results:
    plt.annotate(
        f"n={r['n']}, L={r['L']}",
        (r["states"], r["peak_rss_MB"]),
        xytext=(5, 5),
        textcoords="offset points",
        fontsize=8
    )

plt.xlabel("Number of states")
plt.ylabel("Peak memory (MB)")
plt.title("Exact Backward Induction: Peak Memory vs State Space")
plt.grid(True)
plt.tight_layout()
plt.savefig("figures/memory_states.png")
plt.show()
