"""
Greedily fill remaining knapsack capacity with small items

Input: Small items and remaining capacities from large-item states
Output: Optimal Solution
"""
from src.models import KnapsackInstance, Item
from src.lawler.lower_bound import kth

def greedy(small_items: list[Item], states: dict[tuple, tuple[Item,...]], capacity: float, p0: float, epsilon: float) -> KnapsackInstance:
    """
    Greedily fill remaining knapsack capacity with small items

    Input: Small items and remaining capacities from large-item states
    Output: Optimal Solution
    """
    
    K = epsilon**2 *p0/4
    # can't just sort them because not linear, have to use kth to find the cutoff weight for each state
    items = [((item.profit/item.weight,-item.id), item) for item in small_items]
    bigs = [(state,capacity - state[1]) for state in states]
    #three cases after getting median weight for each state:
    #1. all big item groups have too little capacity, so we discard lower-ratio items and recurse on higher
    #2. all big items have too much capacity, so we add all higher-ratio items and recurse on lower
    #3. Some big items have too little capacity and some have too much, split into two groups. Add all higher-ratio items and recurse on lower-ratio items.
    # Run other group through high ratio groups and hope.
    # need a recursion
    ans = {}

    #---------------------------
    def solve(items, bigs, profit, cutoff):
        if not bigs:# if no more big items, then we are done
            return
        if not items:# if no more small items, then we are done
            for state, _ in bigs:
                ans[state] = (profit,cutoff)
            return
        if len(items) == 1:# if only one small item, then we are done
            item = items[0][1]
            for state, cap in bigs:
                if item.weight <= cap:
                    ans[state] = (profit+item.profit,cutoff)
                else:
                    ans[state] = (profit,cutoff)
            return
        pivot = kth([key for key, _ in items], len(items)//2)

        high = []
        low = []
        high_weight = 0.0
        high_profit = 0.0
        for key, item in items:#O(n) separate off the items, if high_weight > capacity then discard
            if key >= pivot:# if the ratio is higher than pivot add to the bucket (J)
                high.append((key, item))
                high_weight += item.weight
                high_profit += item.profit
            else:# if the ratio is lower add to complement of J (potential deletion)
                low.append((key, item))

        high_bigs =[]
        low_bigs = []
        for state,remaining_capacity in bigs:
            if remaining_capacity < high_weight:
                high_bigs.append((state,remaining_capacity))
            else:
                low_bigs.append((state,remaining_capacity - high_weight))
        solve(high, high_bigs, profit, cutoff)
        solve(low, low_bigs, profit+high_profit,pivot)

    #----------------------------

    solve(items,bigs,0.0, None)
    best = max(states, key=lambda s: K*s[0] + ans[s][0])
    cutoff = ans[best][1]
    solution_items = tuple(item for key, item in items if cutoff is not None and key >= cutoff)+states[best]
    weight = sum(item.weight for item in solution_items)
    
    return KnapsackInstance(capacity = weight, items = solution_items)

