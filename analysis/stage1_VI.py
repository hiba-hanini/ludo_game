
"""Section 3.1 : Stage 1 Classical VI"""

from analysis.common import *
import itertools, time
from mdp.value_iteration import value_iteration
from mdp.exact_dp import solve
import matplotlib.pyplot as plt


"""Stopping criterion"""
# for (F, n) in [(39, 2), (10, 4)]:
#     configure(F, n)
#     states = [states_mod.GameState(p) for p in itertools.product(range(F+1), repeat=n)]
#     t = time.perf_counter()
#     V, pol, it = value_iteration(states)
#     dt = time.perf_counter() - t
#     Vex, _ = solve(n, F)
#     s0 = states_mod.GameState()
#     print(f"F={F} n={n} |S|={len(states)}  VI iterations={it}  time={dt:.2f}s  "
#           f"V_VI(s0)={V[s0]:.6f}  V_exact(s0)={Vex[(0,)*n]:.6f}  "
#           f"max |V_VI - V_exact| over states={max(abs(V[states_mod.GameState(p)]-Vex[tuple(sorted(p))]) for p in itertools.product(range(F+1), repeat=n)):.2e}")


"""Nb of iterations"""
# for (n, F) in [(2, 9), (2, 39), (3,12), (3,21), (4,10)]:
#     configure(F, n)
#     states = [states_mod.GameState(p) for p in itertools.product(range(F+1), repeat=n)]
#     print(f"For F={F} n={n} |S|={len(states)} ")
#     t = time.perf_counter()
#     V, pol, it = value_iteration(states)
#     dt = time.perf_counter() - t
#     s0 = states_mod.GameState()
#     print(f" VI iterations={it}  time={dt:.2f}s  "
#           f"V_VI(s0)={V[s0]:.6f}")


n = [2, 2, 3, 3, 4]
F = [9, 39, 12, 21, 10]
iterations = [110, 121, 124, 127, 136]

plt.figure(figsize=(6, 4))

for ni, Fi, it in zip(n, F, iterations):
    plt.scatter(ni, it)
    plt.annotate(
        f"$F={Fi}$",
        (ni, it),
        xytext=(5, 5),
        textcoords="offset points",
        fontsize=9
    )

plt.xlabel("Number of tokens $n$")
plt.ylabel("Number of VI iterations")
plt.xticks([2, 3, 4])
plt.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig("figures/vi_iterations.png", bbox_inches="tight")
plt.show()
