from src.models import Item, KnapsackInstance
from itertools import combinations
import random
import pytest
from src.preprocessing import remove_infeasible_items
from src.lawler.lower_bound import compute_p0

def brute_force_optimum(bag: KnapsackInstance) -> float:
    best = 0

    for size in range(len(bag.items) + 1):
        for subset in combinations(bag.items, size):
            weight = sum(item.weight for item in subset)
            profit = sum(item.profit for item in subset)

            if weight <= bag.capacity:
                best = max(best, profit)
    return best


def test_p0_factor_two_guarantee():
    rng = random.Random(42)

    for _ in range(100):
        items = tuple(
            Item(
                id=i,
                profit=rng.uniform(1, 100),
                weight=rng.uniform(1, 20),
            )
            for i in range(8)
        )
        bag = KnapsackInstance(
            capacity=rng.uniform(5, 30),
            items=items,
        )
        bag = remove_infeasible_items(bag)
        result = compute_p0(bag)
        optimum = brute_force_optimum(bag)

        assert result <= optimum or result == pytest.approx(optimum)
        assert optimum <= 2 * result or optimum == pytest.approx(2 * result)
