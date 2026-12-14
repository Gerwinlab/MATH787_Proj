from src.lian.functional_knapsack import approx_fofof
from src.lian.reduce_problem import reduce_problem, two_approx
from src.lian.solve_rp import solve_rp
from src.models import Item, KnapsackInstance
from src.preprocessing import remove_infeasible_items


def lian(bag: KnapsackInstance, epsilon) -> KnapsackInstance:
    if not 0 < epsilon < 1:
        raise ValueError("epsilon must be in (0, 1)")
    bag = remove_infeasible_items(bag)
    reduced_problems = reduce_problem(bag, epsilon)
    solved_rps = []
    for i, rp in enumerate(reduced_problems):
        solved_rps.append(solve_rp(rp, epsilon, 2 ** i))
    combined_rp = approx_fofof(solved_rps, epsilon, 1, 1/epsilon**2)
    approx = two_approx(bag)
    max_profit = 0
    max_weight = 0
    for (y, x) in combined_rp.points.items():
        if x <= bag.capacity and y > max_profit:
            max_profit = y
            max_weight = x
    # undo the scaling done earlier
    max_profit *= 2 / (approx * epsilon ** (5/2))
    # guess who forgot to track the items used
    return KnapsackInstance(bag.capacity, (Item(1, max_profit, max_weight),))