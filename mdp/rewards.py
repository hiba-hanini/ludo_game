from game.config import FINAL_POSITION, INITIAL_POSITION

def reward_function(state):
    if state.is_final_state():
        return 0  # Reward for reaching the final state
    
    return -1  # Penalty for other transitions to minimize nb of rounds