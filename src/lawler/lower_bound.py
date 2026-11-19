from src.models import KnapsackInstance
from fractions import Fraction
#TODO before passing instance into compute_p0 that preoprocessing needs to happen
#TODO modify this to be in linear-time with median helper
def compute_p0(bag: KnapsackInstance) -> float:
    """Computer Lawler's lowerbound P0 such that
    p0 <= p* <= 2p0
    """

    if any(item.weight > bag.capacity for item in bag.items):
        raise ValueError("remove infeasible items")

    if not bag.items:
        return 0

    sorted_items = sorted( bag.items,key=lambda item: Fraction(item.profit) / Fraction(item.weight),reverse=True)
    maximum_item = max(item.profit for item in bag.items)

    remaining_capacity = bag.capacity
    profit = 0
    for item in sorted_items:
        if item.weight <= remaining_capacity:
            remaining_capacity -= item.weight
            profit += item.profit
        else:
            break
    return max(maximum_item,profit)
