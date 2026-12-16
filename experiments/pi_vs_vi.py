# from game.states import GameState
# from mdp.value_iteration import value_iteration
# from mdp.policy_iteration import policy_iteration
# from game.actions import get_legal_actions 
# import random
# import numpy as np

# def simulation():
#     initial_state_VI = GameState()
#     initial_state_PI = GameState()

#     # Perform value iteration to get the optimal policy
#     _, policy_vi, iteration_vi = value_iteration(initial_state_VI.get_all_states())
#     _, policy_pi, iteration_pi = policy_iteration(initial_state_PI.get_all_states())

#     # Simulate the game using the optimal policy
#     current_state_VI = initial_state_VI
#     current_state_PI = initial_state_PI

#     total_rolls_VI = 0
#     total_rolls_PI = 0

#     while not current_state_VI.is_final_state() or not current_state_PI.is_final_state():
#         dice_roll_VI = random.randint(1, 6)
#         dice_roll_PI = random.randint(1, 6)
#         if not current_state_VI.is_final_state():
#             total_rolls_VI += 1
#             action_VI = policy_vi.get(current_state_VI, {}).get(dice_roll_VI)
#             if action_VI is not None:
#                 current_state_VI = current_state_VI.move_token(action_VI, dice_roll_VI)
#         if not current_state_PI.is_final_state():
#                     total_rolls_PI += 1
#                     action_PI = policy_pi.get(current_state_PI, {}).get(dice_roll_PI)
#                     if action_PI is not None:
#                         current_state_PI = current_state_PI.move_token(action_PI, dice_roll_PI)
            
#     return total_rolls_VI, total_rolls_PI


# def monte_carlo_simulation(num_simulations=100):
#     vi_rolls = []
#     pi_rolls = []

#     for _ in range(num_simulations):
#         rounds_VI, rounds_PI = simulation()
#         vi_rolls.append(rounds_VI)
#         pi_rolls.append(rounds_PI)

#     return np.array(vi_rolls), np.array(pi_rolls)



# def main():
#     num_simulations = 100
#     print(f'running the {num_simulations} simulations')
#     vi_rolls, pi_rolls = monte_carlo_simulation(num_simulations=num_simulations)
#     average_rounds_VI = np.mean(vi_rolls)
#     average_rounds_PI = np.mean(pi_rolls)
#     print(f"After {num_simulations} simulations:")
#     print(f"Average rounds to reach final state using Value Iteration: {average_rounds_VI}")
#     print(f"Average rounds to reach final state using Random Policy: {average_rounds_PI}")
#     improvement = ((average_rounds_PI - average_rounds_VI) / average_rounds_PI) * 100
#     print(f"Improvement using Value Iteration over Policy Iteration: {improvement:.2f}%")


# if __name__ == "__main__":
#     main()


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

    while (not current_state_VI.is_final_state()
           or not current_state_PI.is_final_state()):

        dice = random.randint(1, 6)

        if not current_state_VI.is_final_state():
            total_rolls_VI += 1
            action = policy_vi.get(current_state_VI, {}).get(dice)
            if action is not None:
                current_state_VI = current_state_VI.move_token(action, dice)

        if not current_state_PI.is_final_state():
            total_rolls_PI += 1
            action = policy_pi.get(current_state_PI, {}).get(dice)
            if action is not None:
                current_state_PI = current_state_PI.move_token(action, dice)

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
