"""
Separate items by profit, adaptively scale large items, and prune unnecessary items.

Input: KnapsackInstance, epsilon, and lowerbound P0
Output: Small items and groups of retained large items indexed by scaled profit. 
"""
from src.models import KnapsackInstance, Item
from math import floor
from collections import defaultdict
from src.lawler.lower_bound import kth


def separate_and_scale(bag: KnapsackInstance, epsilon:float, p0:float) -> tuple[list,dict]:
    small_items =[]
    large_buckets = defaultdict(list)
    T = epsilon*p0/2
    K = epsilon*T/2
    for item in bag.items:
        if item.profit<=T:
            small_items.append(item)
            continue
        k = 0 #reset so we can create buckets
        stuff=2*T #2^kT < p_j < 2^{k+1}T
        while item.profit > stuff:
            stuff*=2
            k+=1
        fact = 2**k
        q = fact * floor(item.profit / (fact * K))
        large_buckets[q].append(item)

    return small_items, dict(large_buckets)


def prune(large_buckets: dict[int,list[Item]], epsilon:float, p0:float) -> dict[int,list[Item]]:
    """
    From lower_bound we have p0 <= p* <= 2p0. Since each bucket from scaling has p_j >= Kq
    then we must have rKq<=p*<=2p0, where r is the number of items in a bucket. Thus, each bucket
    can have at most 2p0/Kq items.

    place large items in at most max{n, 8/epsilon^2} buckets, each bucket containing items with the same q_j value.
    Then apply a median-finding routine to each bucket q_j to identify the n_j items with smallest weight. O(n).
    """
    K = epsilon**2*p0/4
    pruned_buckets = {}
    for q, items in large_buckets.items():
        r = floor(2 * p0 / (K * q))
        if len(items) <= r:
            pruned_buckets[q] = items.copy()
            continue
        #find the r items with smallest weight
        cutoff = kth([item.weight for item in items], r-1)
        lighter = [item for item in items if item.weight < cutoff]#These items are guaranteed to have lighter weight than the cutoff
        pruned_buckets[q] = lighter
        left = r-len(lighter)
        if left>0:
            cutoff_items = [item for item in items if item.weight == cutoff]
            pruned_buckets[q].extend(cutoff_items[:left])
    return pruned_buckets