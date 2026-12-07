import random
import time

from i import Request, load_data, exhaustive_search, is_feasible, display
from ii import compute_predecessors, merge_sort_by_finish
from iii import activitySelector, selectAtMostQ


def earliest_finish_greedy(requests):
    """
    Task (iv): Greedy heuristic that sorts requests by finish time ascending
    and iteratively selects each compatible request.
    """
    sorted_reqs = list(requests)
    n = len(sorted_reqs)
    if n == 0:
        return 0, []

    if n > 1:
        merge_sort_by_finish(sorted_reqs, 0, n - 1)

    selected = []
    total_value = 0
    last_finish = float("-inf")

    for req in sorted_reqs:
        if req.start >= last_finish:
            selected.append(req)
            total_value += req.value
            last_finish = req.finish

    return total_value, selected


def run_dp(requests):
    if not requests:
        return 0, []

    sorted_reqs, predecessors = compute_predecessors(requests)
    values = [0] + [req.value for req in sorted_reqs]
    predecessor_indices = [0] + [index + 1 for index in predecessors]
    best_value, selected_indices = activitySelector(
        len(sorted_reqs), values, predecessor_indices
    )
    return best_value, [sorted_reqs[index - 1] for index in selected_indices]


def run_dp_at_most_q(requests, q):
    if not requests or q <= 0:
        return 0, []

    sorted_reqs, predecessors = compute_predecessors(requests)
    values = [0] + [req.value for req in sorted_reqs]
    predecessor_indices = [0] + [index + 1 for index in predecessors]
    best_value, selected_indices = selectAtMostQ(
        len(sorted_reqs), q, values, predecessor_indices
    )
    return best_value, [sorted_reqs[index - 1] for index in selected_indices]


if __name__ == "__main__":
    # Edge cases cover both greedy and the weighted DP implementation.
    assert earliest_finish_greedy([]) == (0, [])
    assert run_dp([]) == (0, [])
    assert run_dp_at_most_q([], 5) == (0, [])
    assert earliest_finish_greedy([Request("S1", 10, 50, 42)])[0] == 42
    assert run_dp([Request("S1", 10, 50, 42)])[0] == 42

    touching = [Request("T1", 10, 20, 15), Request("T2", 20, 30, 25)]
    val_t, sub_t = earliest_finish_greedy(touching)
    assert val_t == 40 and is_feasible(sub_t)
    assert run_dp(touching)[0] == 40
    q_val, q_sub = run_dp_at_most_q(touching, 1)
    assert q_val == 25 and len(q_sub) == 1 and is_feasible(q_sub)

    tied_finish = [
        Request("F1", 0, 30, 10),
        Request("F2", 10, 30, 50),
        Request("F3", 30, 60, 20),
    ]
    val_f, sub_f = earliest_finish_greedy(tied_finish)
    assert is_feasible(sub_f)
    assert run_dp(tied_finish)[0] == 70

    counterexample = [
        Request("A", 1, 2, 10),
        Request("B", 2, 3, 10),
        Request("C", 1, 3, 25),
    ]
    assert earliest_finish_greedy(counterexample)[0] == 20
    assert run_dp(counterexample)[0] == 25

    # Compare sorting, predecessor computation, and DP against exhaustive search.
    rng = random.Random(42)
    for _ in range(25):
        sample = []
        for index in range(12):
            start = rng.randint(0, 120)
            finish = start + rng.randint(5, 45)
            value = rng.randint(1, 100)
            sample.append(Request(f"R{index}", start, finish, value))

        dp_value, dp_subset = run_dp(sample)
        assert is_feasible(dp_subset)
        assert dp_value == sum(req.value for req in dp_subset)
        exact_value, _ = exhaustive_search(sample)
        assert dp_value == exact_value

    # Running on the actual dataset
    requests = load_data()
    t0 = time.perf_counter()
    greedy_val, greedy_sub = earliest_finish_greedy(requests)
    t_greedy = (time.perf_counter() - t0) * 1000

    opt_val, opt_sub = run_dp(requests)

    assert is_feasible(greedy_sub)
    assert greedy_val == sum(r.value for r in greedy_sub)
    assert is_feasible(opt_sub)
    assert opt_val == sum(r.value for r in opt_sub)

    print("Boundary, DP, and counterexample checks PASSED.")
    print("25/25 randomized trials: DP == exhaustive search.")
    print(f"Dataset size          : {len(requests)} requests")
    print(f"Earliest-Finish Greedy: Value = {greedy_val} ({len(greedy_sub)} items) | {t_greedy:.3f} ms")
    print(f"Greedy Schedule       : {display(greedy_sub)}")
    print(f"Optimal Value (DP)    : {opt_val} ({len(opt_sub)} items)")