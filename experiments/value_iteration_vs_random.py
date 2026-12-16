from game.states import GameState
from mdp.value_iteration import value_iteration
from game.actions import get_legal_actions 
import random
import numpy as np
from scipy.stats import wilcoxon

def simulation(policy):
    # Simulate the game using the optimal policy
    current_state_VI =  GameState()
    current_state_random =  GameState()
    total_rolls_VI = 0
    total_rolls_random = 0

    while not current_state_VI.is_final_state() or not current_state_random.is_final_state():
        dice = random.randint(1, 6)
        if not current_state_VI.is_final_state():
            total_rolls_VI += 1
            action_VI = policy.get(current_state_VI, {}).get(dice)
            if action_VI is not None:
                current_state_VI = current_state_VI.move_token(action_VI, dice)
        if not current_state_random.is_final_state():
            total_rolls_random += 1
            legal_actions_random = get_legal_actions(current_state_random, dice)
            if legal_actions_random:
                action_random = random.choice(legal_actions_random)
            else:
                action_random = None
            if action_random is not None:
                current_state_random = current_state_random.move_token(action_random, dice)

    return total_rolls_VI, total_rolls_random


def monte_carlo_simulation(policy_vi, num_simulations=100):
    vi_rolls = []
    random_rolls = []

    for _ in range(num_simulations):
        rounds_VI, rounds_random = simulation(policy_vi)
        vi_rolls.append(rounds_VI)
        random_rolls.append(rounds_random)

    return np.array(vi_rolls), np.array(random_rolls)



def main():
    num_simulations = 1000
    initial_state =  GameState()
    states = initial_state.get_all_states()

    _, policy_vi, iteration_vi = value_iteration(states)
    vi_rolls, random_rolls = monte_carlo_simulation(policy_vi, num_simulations=num_simulations)
    average_rounds_VI = np.mean(vi_rolls)
    average_rounds_random = np.mean(random_rolls)
    print(f"After {num_simulations} simulations:")
    print(f"Average rounds to reach final state using Value Iteration: {average_rounds_VI}")

    print(f"Average rounds to reach final state using Random Policy: {average_rounds_random}")
    improvement = ((average_rounds_random - average_rounds_VI) / average_rounds_random) * 100
    print(f"Improvement using Value Iteration over Random Policy: {improvement:.2f}%")



    #### Statistics :
    print("\nWilcoxon TEST :")
    differences = random_rolls - vi_rolls

    # Wilcoxon signed-rank test
    statistic, p_value = wilcoxon(
        random_rolls,
        vi_rolls,
        alternative="greater"
    )

    print(f"Mean improvement: {differences.mean():.2f} rolls")
    print(f"Median improvement: {np.median(differences):.2f} rolls")
    print(f"Wilcoxon statistic: {statistic:.2f}")
    print(f"P-value: {p_value:.5f}")    


if __name__ == "__main__":
    main()