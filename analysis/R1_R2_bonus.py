from mdp.exact_dp import solve
from analysis.single_token import E_single
from game.config import DICE_FACES as DICE
from collections import Counter


TOL = 1e-9

def canonical_successors(state, dice_roll, F):
    """
    Generate all distinct canonical successor states.

    Returns:
        dict: token_position -> canonical successor state
    """
    candidates = {}

    for idx, pos in enumerate(state):

        # Skip duplicate token positions
        if idx > 0 and state[idx] == state[idx - 1]:
            continue

        # Token already finished
        if pos == F:
            continue

        # Token in base
        if pos == 0:
            if dice_roll != 6:
                continue
            next_pos = 1

        # Token on board
        else:
            next_pos = pos + dice_roll

            if next_pos > F:
                continue

        next_state = tuple(
            sorted(
                state[:idx]
                + (next_pos,)
                + state[idx + 1:]
            )
        )

        candidates[pos] = next_state

    return candidates


def separable_score(next_state, F, E):
    """
    Sum of single-token costs in the successor state.

    Tokens in base are assigned cost:
        6 + E[F - 1]

    Tokens already on the board are assigned:
        E[F - position]
    """
    score = 0.0

    for pos in next_state:

        if pos == 0:
            score += 6 + E[F - 1]

        else:
            remaining = F - pos
            score += E[remaining]

    return score


def analyze(n, F):

    V, policy = solve(n, F)
    E = E_single(F)

    c = Counter()
    examples = []

    for state in V:

        # All tokens are finished
        if state[0] == F:
            continue

        for dice_roll in range(1, DICE + 1):

            candidates = canonical_successors(
                state,
                dice_roll,
                F
            )

            # No legal action
            if not candidates:
                continue

            c["choice"] += 1

            # Successor values
            values = {
                pos: V[next_state]
                for pos, next_state in candidates.items()
            }

            best_value = min(values.values())

            # All optimal actions (including ties)
            optimal_positions = sorted(
                pos
                for pos, value in values.items()
                if abs(value - best_value) <= TOL
            )

            # R1: Enter a token from the base on a 6
            if dice_roll == 6 and 0 in candidates:

                c["R1_n"] += 1

                if optimal_positions == [0]:
                    c["R1_ok"] += 1

                continue

            # R2: Finish a token whenever possible
            finishing_position = F - dice_roll

            if finishing_position in candidates:

                c["R2_n"] += 1

                if optimal_positions == [finishing_position]:
                    c["R2_ok"] += 1

                continue

            # R3: Remaining decisions
            c["R3_n"] += 1

            # H5: Separable single-token heuristic
            heuristic_scores = {
                pos: separable_score(next_state, F, E)
                for pos, next_state in candidates.items()
            }

            min_score = min(heuristic_scores.values())

            heuristic_positions = sorted(
                pos
                for pos, score in heuristic_scores.items()
                if abs(score - min_score) <= TOL
            )

            if heuristic_positions == optimal_positions:
                c["H5_ok"] += 1

            # Largest position (leader)
            positions = sorted(candidates)

            if optimal_positions == [positions[-1]]:
                c["leader_ok"] += 1

            # Smallest position (rearmost token)
            if optimal_positions == [positions[0]]:
                c["rear_ok"] += 1

            # Examples for n=3, F=39
            if (
                len(examples) < 6
                and len(candidates) >= 3
                and n >= 3
                and F == 39
            ):
                examples.append(
                    (
                        state,
                        dice_roll,
                        optimal_positions,
                        {
                            pos: round(value, 3)
                            for pos, value in sorted(values.items())
                        },
                        heuristic_positions
                    )
                )

    print(f"\nn={n}, F={F}")
    print(f"Real decisions: {c['choice']}")

    print(
        f"R1 enter-on-6: "
        f"{c['R1_ok']}/{c['R1_n']}"
    )

    print(
        f"R2 finish-if-possible: "
        f"{c['R2_ok']}/{c['R2_n']}"
    )

    N = c["R3_n"]

    if N > 0:
        print(
            f"R3 remaining decisions: {N}"
        )

        print(
            f"H5 separable heuristic: "
            f"{c['H5_ok']}/{N} "
            f"({c['H5_ok']/N:.2%})"
        )

        print(
            f"Leader heuristic: "
            f"{c['leader_ok']}/{N} "
            f"({c['leader_ok']/N:.2%})"
        )

        print(
            f"Rearmost heuristic: "
            f"{c['rear_ok']}/{N} "
            f"({c['rear_ok']/N:.2%})"
        )

    return examples


if __name__ == "__main__":

    for n, F in [
        (2, 39),
        (3, 39),
        (4, 39),
        (3, 57)
    ]:

        examples = analyze(n, F)

        if examples and (n, F) == (3, 39):

            print(
                "\nSample decisions "
                "(state, dice, optimal positions, "
                "{position: V(next)}, heuristic):"
            )

            for example in examples:
                print("   ", example)