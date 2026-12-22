"""Compare non-optimized GameState (states.py) vs symmetry-reduced GameState (states_optim.py)."""

from itertools import combinations_with_replacement, product
import sys
import time
# from pathlib import Path

# sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import game.actions as actions_mod
import game.config as config
import game.rules as rules_mod
import game.states as states_mod
import game.states_optim as states_optim_mod
from mdp.value_iteration import value_iteration


def configure_board(board_size: int, num_tokens: int) -> None:
    for mod in (config, rules_mod, states_mod, states_optim_mod, actions_mod):
        if hasattr(mod, "BOARD_SIZE"):
            mod.BOARD_SIZE = board_size

        final_position = 9*board_size+3
        if hasattr(mod, "FINAL_POSITION"):
            mod.FINAL_POSITION = final_position
        if hasattr(mod, "NUMBER_OF_TOKENS"):
            mod.NUMBER_OF_TOKENS = num_tokens


def run_benchmark(board_size: int, num_tokens: int) -> None:
    configure_board(board_size, num_tokens)
    print(f"\n Nb of tokens = {num_tokens}, board size = {board_size} ===")
    final_position = 9*board_size+3


    # Optimized :
    opt_states = [
        states_optim_mod.GameState(positions=pos)
        for pos in combinations_with_replacement(range(final_position + 1), num_tokens)
    ]

    t0 = time.perf_counter()
    _, _, _ = value_iteration(opt_states, epsilon=1e-6)
    t_vi_opt = time.perf_counter() - t0

    print(
            f"Optimized : {len(opt_states)} states | "
            f"VI={t_vi_opt:.4f}s"
        )
    

    # Non optomized :
    non_opt_states = [
        states_mod.GameState(positions=pos)
        for pos in product(range(final_position + 1), repeat=num_tokens)
    ]

    t0 = time.perf_counter()
    _, _, _ = value_iteration(non_opt_states, epsilon=1e-6)
    t_vi_non_opt = time.perf_counter() - t0


    print(
        f"Non-optimized : {len(non_opt_states)} states | "
        f"VI={t_vi_non_opt:.4f}s"
    )


    # ratio
    speedup = t_vi_non_opt / t_vi_opt
    ratio = len(non_opt_states) / len(opt_states)
    print(f"State set reduction: {ratio:.2f}x - VI speedup: {speedup:.2f}x")


def main() -> None:
    for board_size, num_tokens in [(4, 2), (5,2), (6,3) ]:
        run_benchmark(board_size, num_tokens)


if __name__ == "__main__":
    main()
