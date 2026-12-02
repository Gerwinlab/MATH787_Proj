from src.models import KnapsackInstance, Item
from src.lawler.dynamic import solve_large

def test_solve_large():
    buckets = {
        16: [Item(1,125,7)],
        12: [Item(2,92,3),Item(3,96,4)],
        8: [Item(6,65,5),Item(7,65,5)]
    }
    states = solve_large(buckets, capacity=10, p0=120, epsilon=0.5)
    assert list(states.keys()) == [(0, 0), (12, 3), (24, 7), (28, 10)]
    assert {item.id for item in states[(28, 10)]} == {1, 2}