import random
import time

from i import Request, load_data, exhaustive_search, is_feasible, display
from ii import compute_predecessors
from iii import activitySelector, selectAtMostQ
from iv import earliest_finish_greedy


def run_counterexample():
    """Show that earliest-finish greedy can miss the optimal weighted set."""
    requests = [
        Request("A", 1, 2, 10),
        Request("B", 2, 3, 10),
        Request("C", 1, 3, 25),
    ]

    greedy_value, greedy_subset = earliest_finish_greedy(requests)
    dp_value, dp_subset = run_dp(requests)

    assert greedy_value == 20
    assert dp_value == 25
    assert is_feasible(greedy_subset)
    assert is_feasible(dp_subset)


def run_dp(requests):
    if not requests:
        return 0, []
    sorted_reqs, P = compute_predecessors(requests)
    n = len(sorted_reqs)
    # Map 0-based P (where -1 means none) to 1-based p (where 0 is F[0] = 0 base case)
    v = [0] + [r.value for r in sorted_reqs]
    p = [0] + [idx + 1 for idx in P]
    best_val, chosen_indices = activitySelector(n, v, p)
    return best_val, [sorted_reqs[idx - 1] for idx in chosen_indices]


def run_dp_at_most_q(requests, q):
    if not requests or q <= 0:
        return 0, []
    sorted_reqs, P = compute_predecessors(requests)
    n = len(sorted_reqs)
    v = [0] + [r.value for r in sorted_reqs]
    p = [0] + [idx + 1 for idx in P]
    best_val, chosen_indices = selectAtMostQ(n, q, v, p)
    return best_val, [sorted_reqs[idx - 1] for idx in chosen_indices]


def main():
    print("=== 1. EDGE CASES & COUNTEREXAMPLE (v.py) ===")
    assert run_dp([]) == (0, [])
    assert earliest_finish_greedy([]) == (0, [])

    # Touching intervals [10, 20) and [20, 30) -> compatible
    touching = [Request("T1", 10, 20, 15), Request("T2", 20, 30, 25)]
    assert run_dp(touching)[0] == 40
    assert earliest_finish_greedy(touching)[0] == 40

    # Tied finish times -> stability & compatibility
    tied = [
        Request("F1", 0, 30, 10),
        Request("F2", 10, 30, 50),
        Request("F3", 30, 60, 20),
    ]
    assert run_dp(tied)[0] == 70

    run_counterexample()
    print("All boundary & counterexample checks PASSED.\n")

    print("=== 2. RANDOMIZED EQUIVALENCE (DP == EXHAUSTIVE SEARCH) ===")
    rng = random.Random(42)
    for _ in range(25):
        sample = []
        for k in range(12):
            s = rng.randint(0, 120)
            f = s + rng.randint(5, 45)
            v = rng.randint(1, 100)
            sample.append(Request(f"R{k}", s, f, v))

        ex_val, _ = exhaustive_search(sample)
        dp_val, dp_sub = run_dp(sample)
        assert is_feasible(dp_sub)
        assert dp_val == ex_val == sum(r.value for r in dp_sub)
    print("25/25 random trials (n=12): DP == Exhaustive Search & is_feasible() PASSED.\n")

    print("=== 3. FACILITY DATASET BENCHMARK (data.csv) ===")
    requests = load_data()

    t0 = time.perf_counter()
    ex_val, ex_sub = exhaustive_search(requests)
    t_ex = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    dp_val, dp_sub = run_dp(requests)
    t_dp = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    gr_val, gr_sub = earliest_finish_greedy(requests)
    t_gr = (time.perf_counter() - t0) * 1000

    q_val, q_sub = run_dp_at_most_q(requests, 5)

    print(f"Dataset size          : n = {len(requests)} requests")
    print(f"Exhaustive Search (i) : Value = {ex_val} ({len(ex_sub)} items) | {t_ex:.2f} ms")
    print(f"Weighted DP (ii+iii)  : Value = {dp_val} ({len(dp_sub)} items) | {t_dp:.3f} ms -> {display(dp_sub)}")
    print(f"Earliest Greedy (iv)  : Value = {gr_val} ({len(gr_sub)} items) | {t_gr:.3f} ms -> {display(gr_sub)}")
    print(f"At-Most-5 DP (ext)    : Value = {q_val} ({len(q_sub)} items) -> {display(q_sub)}")


if __name__ == "__main__":
    main()