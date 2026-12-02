#Test Lawler's FPTAS against the exact optimum, make sure the solution is feasible and within (1-epsilon) of optimal

import random
import pytest
from src.models import Item, KnapsackInstance
from src.lawler.algorithm import lawer

# I wrote this
def brute_force_optimum(bag: KnapsackInstance) -> float:
    #https://www.geeksforgeeks.org/dsa/0-1-knapsack-problem-dp-10/

    W = bag.capacity
    items = bag.items
    n = len(items)
    matrix = [[None] * (W+1) for _ in range(n+1)]
    def solve(n,capacity):
        if n==0 or capacity==0:
            return 0.0
        if matrix[n][capacity] is not None:
            return matrix[n][capacity]
        item = items[n-1]
        previous = solve(n-1,capacity)
        current = 0.0
        if item.weight <= capacity:
            current = item.profit + solve(n-1,capacity-item.weight)
        matrix[n][capacity] = max(previous,current)
        return matrix[n][capacity]

    return solve(n, W)


def check_approximation(bag: KnapsackInstance, epsilon: float):
    optimum = brute_force_optimum(bag)
    solution = lawer(bag, epsilon)
    ids = [item.id for item in solution.items]
    profit = sum(item.profit for item in solution.items)
    weight = sum(item.weight for item in solution.items)
    assert weight <= bag.capacity
    assert profit <= optimum + 1e-9
    assert profit >= (1-epsilon)*optimum - 1e-9

#-----------------------------
# This part of the code was generated using chatGPT.
# I asked it to generate random knapsack instances that would be difficult for greedy and scaling algorithms to solve, using my data structure.

KINDS = ["near_equal", "tight", "greedy_trap", "equal_ratios", "mixed"]

def random_item(rng: random.Random, i: int, kind: str) -> tuple[int,int]:
    """returns (weight, profit) for item i, each kind is chosen to make greedy/scaling struggle"""
    if kind == "near_equal":#nearly identical ratios
        weight = rng.randint(5,100)
        return weight, 10*weight + rng.randint(-5,5)
    if kind == "tight":#many competing items
        return rng.randint(20,100), rng.randint(80,250)
    if kind == "greedy_trap":#every third item is heavy with a slightly better ratio
        if i%3 == 0:
            weight = rng.randint(70,100)
            return weight, 3*weight + rng.randint(1,20)
        weight = rng.randint(5,40)
        return weight, 3*weight - rng.randint(0,10)
    if kind == "equal_ratios":
        weight = rng.randint(1,100)
        return weight, 5*weight
    if kind == "mixed":#wide range of profits
        return rng.randint(1,100), rng.choice([rng.randint(1,20), rng.randint(20,100), rng.randint(100,500)])
    raise ValueError(f"Unknown kind: {kind}")


def make_instance(n: int, seed: int, kind: str) -> KnapsackInstance:
    rng = random.Random(seed)
    items = []
    for i in range(n):
        weight, profit = random_item(rng, i, kind)
        items.append(Item(i, max(1,profit), weight))
    total = sum(item.weight for item in items)
    if kind == "greedy_trap":
        capacity = max(item.weight for item in items) + total//8
    elif kind == "tight":
        capacity = total//3
    else:
        capacity = total//2
    return KnapsackInstance(capacity=capacity, items=tuple(items))



@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("epsilon", [0.2, 0.5])
def test_randomized(kind, seed, epsilon):
    check_approximation(make_instance(18, seed, kind), epsilon)
@pytest.mark.parametrize("n,kind,seed,epsilon", [
    (24, "near_equal", 100, 0.25),
    (24, "greedy_trap", 101, 0.25),
    (30, "tight", 102, 0.25),
    (30, "equal_ratios", 103, 0.25),
    (36, "mixed", 104, 0.25),
    (36, "greedy_trap", 105, 0.25),
    (16, "near_equal", 200, 0.1),
    (16, "greedy_trap", 201, 0.1),
    (16, "mixed", 202, 0.1),
    (16, "equal_ratios", 203, 0.1),
])
def test_stress(n, kind, seed, epsilon):
    check_approximation(make_instance(n, seed, kind), epsilon)
