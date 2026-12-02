"""
compute Lawler's lowerbound P0.
Input: KnapsackInstance with infeasible items removed.
Output: A float P0 satisfying p0 <= p* <= 2p0
"""
from src.models import KnapsackInstance
from fractions import Fraction



def compute_p0_old(bag: KnapsackInstance) -> float:
    """Computer Lawler's lowerbound P0 such that
    p0 <= p* <= 2p0
    O(nlogn)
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


def compute_p0(bag: KnapsackInstance) -> float:
    """Computer Lawler's lowerbound P0 such that
    p0 <= p* <= 2p0
    O(n)
    """

    if any(item.weight > bag.capacity for item in bag.items):
        raise ValueError("remove infeasible items")

    if not bag.items:
        return 0

    maximum_item = max(item.profit for item in bag.items)#O(n)

    remaining_capacity = bag.capacity
    profit = 0
    candidates = [((item.profit/item.weight, -item.id),item) for item in bag.items]#-item.id is to prefer lower ids when sorting

    while candidates:
        pivot = kth([key for key, _ in candidates], len(candidates)//2)#O(n)
        high = []
        low = []
        pivot_item = None
        for key, item in candidates:#O(n)
            if key>pivot:
                high.append((key,item))#constant
            elif key< pivot:
                low.append((key,item))#constant
            else:
                pivot_item = item#constant
        higher_weight = sum(item.weight for _, item in high)#O(n)
        if higher_weight > remaining_capacity:#break must be in group
            candidates = high
            continue
        remaining_capacity -= higher_weight
        profit+= sum(item.profit for _, item in high)#sum together
        if pivot_item.weight > remaining_capacity:
            break
        remaining_capacity-=pivot_item.weight
        profit+=pivot_item.profit
        candidates=low
    return max(maximum_item,profit)
    
#useful: https://www.geeksforgeeks.org/dsa/kth-smallest-largest-element-in-unsorted-array-worst-case-linear-time/
def kth(values: list, k:int):
    """return kth smallest value in O(n) time"""
    if len(values) <= 5:
        return sorted(values)[k]

    medians = []
    for i in range(0,len(values),5):
        group = sorted(values[i:i+5])
        medians.append(group[len(group)//2])

    pivot = kth(medians,len(medians)//2)
    lower = [x for x in values if x<pivot]
    equal = [x for x in values if x==pivot]
    higher = [x for x in values if x>pivot]

    if k<len(lower):
        return kth(lower,k)
    if k<len(lower)+len(equal):
        return pivot
    return kth(higher,k-len(lower)-len(equal))