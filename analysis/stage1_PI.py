import random
import time
import numpy as np

from game.states import GameState
from mdp.value_iteration import value_iteration
from mdp.policy_iteration import policy_iteration
from scipy.stats import wilcoxon


def simulation(policy_vi, policy_pi, max_rolls=10000):
    current_state_VI = GameState()
    current_state_PI = GameState()

    total_rolls_VI = 0
    total_rolls_PI = 0

    while (not current_state_VI.is_final_state() # type: ignore
           or not current_state_PI.is_final_state()): # type: ignore

        dice = random.randint(1, 6)

        if not current_state_VI.is_final_state(): # type: ignore
            total_rolls_VI += 1
            action = policy_vi.get(current_state_VI, {}).get(dice)
            if action is not None:
                current_state_VI = current_state_VI.move_token(action, dice) # type: ignore

        if not current_state_PI.is_final_state(): # type: ignore
            total_rolls_PI += 1
            action = policy_pi.get(current_state_PI, {}).get(dice)
            if action is not None:
                current_state_PI = current_state_PI.move_token(action, dice) # type: ignore

    return total_rolls_VI, total_rolls_PI


def monte_carlo_simulation(policy_vi, policy_pi, num_simulations=100):
    vi_rolls = []
    pi_rolls = []
    for _ in range(num_simulations):
        rolls_vi, rolls_pi = simulation(policy_vi, policy_pi)
        vi_rolls.append(rolls_vi)
        pi_rolls.append(rolls_pi)
    return np.array(vi_rolls), np.array(pi_rolls)


def main():
    num_simulations = 1000
    initial_state = GameState()
    states = initial_state.get_all_states()

    # Value Iteration
    start = time.perf_counter()
    _, policy_vi, iteration_vi = value_iteration(states)
    time_vi = time.perf_counter() - start

    # Policy Iteration
    start = time.perf_counter()
    _, policy_pi, iteration_pi = policy_iteration(states)
    time_pi = time.perf_counter() - start

    vi_rolls, pi_rolls = monte_carlo_simulation(
        policy_vi, policy_pi, num_simulations
    )

    print(f"\nAfter {num_simulations} simulations:")

    print("\nVI :")
    print(f"Execution time: {time_vi:.4f} seconds")
    print(f"Average rolls: {np.mean(vi_rolls):.2f}")

    print("\nPI")
    print(f"Execution time: {time_pi:.4f} seconds")
    print(f"Average rolls: {np.mean(pi_rolls):.2f}")

    speedup = time_vi / time_pi
    print(f"\nPI speedup relative to VI: {speedup:.2f}x")

    ### STATTSS
    print("Policies identical ? ", policy_vi == policy_pi)



if __name__ == "__main__":
    main()
