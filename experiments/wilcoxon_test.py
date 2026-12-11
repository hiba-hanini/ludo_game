import numpy as np
from scipy.stats import wilcoxon, ttest_rel
from experiments.value_iteration_vs_random import monte_carlo_simulation

# One value per paired simulation
N = 100
vi_results, random_results = monte_carlo_simulation(num_simulations=N)

# Difference: positive means VI is better
differences = random_results - vi_results

# Wilcoxon signed-rank test
statistic, p_value = wilcoxon(
    random_results,
    vi_results,
    alternative="greater"
)

print(f"Mean improvement: {differences.mean():.2f} rolls")
print(f"Median improvement: {np.median(differences):.2f} rolls")
print(f"Wilcoxon statistic: {statistic:.2f}")
print(f"P-value: {p_value:.5f}")