import matplotlib.pyplot as plt

def E_single(F):
    """
    Exact single-token cost-to-go.
    E[r] = expected rolls to finish a token already on the board,
    with remaining distance r.
    """
    E = {0: 0.0}

    for r in range(1, F + 1):
        k = max(0, 6 - r)

        total = sum(
            E[r - d]
            for d in range(1, 7)
            if r - d >= 0
        )

        E[r] = (6 + total) / (6 - k)

    return E


if __name__ == "__main__":

    F = 57
    E = E_single(F)  # utilise ta fonction déjà définie

    r_values = range(1, F + 1)

    plt.figure(figsize=(8, 4.5))

    plt.plot(
        r_values,
        [E[r] for r in r_values],
        color="tab:blue",
        linewidth=2.2,
        label=r"exact $E(r)$"
    )

    plt.plot(
        r_values,
        [2 * r / 7 + 100 / 21 for r in r_values],
        color="tab:orange",
        linestyle="--",
        linewidth=1.8,
        label=r"asymptote $2r/7 + 100/21$"
    )

    plt.xlabel(r"remaining distance $r = F - x$")
    plt.ylabel("expected rolls to finish (one token)")
    plt.grid(axis="y", alpha=0.3)
    plt.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig("figures/single_token_asymptote.png", dpi=300)
    plt.show()