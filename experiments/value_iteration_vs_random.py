from game.config import FINAL_POSITION, INITIAL_POSITION, NUMBER_OF_TOKENS
from game.states import GameState
from mdp.value_iteration import value_iteration
from game.actions import get_legal_actions 
import random

def simulation():
    initial_state_VI = GameState()
    initial_state_random = GameState()

    # Perform value iteration to get the optimal policy
    _, policy, iteration = value_iteration(initial_state_VI.get_all_states())

    # Simulate the game using the optimal policy
    current_state_VI = initial_state_VI
    current_state_random = initial_state_random
    total_rolls_VI = 0
    total_rolls_random = 0

    while not current_state_VI.is_final_state() or not current_state_random.is_final_state():
        dice_roll_VI = random.randint(1, 6)
        dice_roll_random = random.randint(1, 6)
        if not current_state_VI.is_final_state():
            total_rolls_VI += 1
            action_VI = policy.get(current_state_VI, {}).get(dice_roll_VI)
            if action_VI is not None:
                current_state_VI = current_state_VI.move_token(action_VI, dice_roll_VI)
        if not current_state_random.is_final_state():
            total_rolls_random += 1
            legal_actions_random = get_legal_actions(current_state_random, dice_roll_random)
            if legal_actions_random:
                action_random = random.choice(legal_actions_random)
            else:
                action_random = None
            if action_random is not None:
                current_state_random = current_state_random.move_token(action_random, dice_roll_random)

    return total_rolls_VI, total_rolls_random


def monte_carlo_simulation(num_simulations=100):
    total_rounds_VI = 0
    total_rounds_random = 0

    for _ in range(num_simulations):
        rounds_VI, rounds_random = simulation()
        total_rounds_VI += rounds_VI
        total_rounds_random += rounds_random

    average_rounds_VI = total_rounds_VI / num_simulations
    average_rounds_random = total_rounds_random / num_simulations

    return average_rounds_VI, average_rounds_random



def main():
    num_simulations = 100
    average_rounds_VI, average_rounds_random = monte_carlo_simulation(num_simulations=num_simulations)
    print(f"After {num_simulations} simulations:")
    print(f"Average rounds to reach final state using Value Iteration: {average_rounds_VI}")
    print(f"Average rounds to reach final state using Random Policy: {average_rounds_random}")
    improvement = ((average_rounds_random - average_rounds_VI) / average_rounds_random) * 100
    print(f"Improvement using Value Iteration over Random Policy: {improvement:.2f}%")


if __name__ == "__main__":
    main()