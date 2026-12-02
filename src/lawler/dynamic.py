"""
Solve the scaled large-item knapsack using dynamic
Input: Groups of large items, scaled profits, and knapsack capacity.
Output: profit-weight states
"""
from src.models import KnapsackInstance, Item
from math import floor

def solve_large(large_bucket:dict[int,list[Item]], capacity:float, p0:float,epsilon:float) -> dict[tuple, tuple[Item,...]]:
    """
    returns a dictionary of states, where each state is a tuple of (profit, weight) and the value is a tuple of items that achieve that state.
    keys are (scaled profit, total weight)
    values are tuples of items that achieve that state.
    """
    K = epsilon**2*p0/4
    max_profit = floor(2*p0/K)+1 # 8/epsilon^2
    states = {(0,0):tuple()}
    for q in sorted(large_bucket,reverse=True):
        items = sorted(large_bucket[q],key=lambda item: (item.weight,item.id))#sorted by weight, then by id to break ties
        # Since r is bounded by 1/epsilon^2, then O(1\epsilon^2 log(1/epsilon)) section 9. Write about this in report/presentation.
        temp = [(0.0, ())]
        total_weight = 0
        for count,item in enumerate(items,1):
            total_weight += item.weight
            if total_weight > capacity:
                break
            temp.append((total_weight, tuple(items[:count])))
        best = [None]*(max_profit+1) #dp matrix for memoization
        for (previous_profit, previous_weight),previous_items in states.items():
            for count, (weight, item_tuple) in enumerate(temp):
                new_weight = previous_weight +weight
                if new_weight > capacity:
                    break
                new_profit = previous_profit + count*q
                current = best[new_profit]
                if current is None or new_weight < current[0]:
                    best[new_profit] = (new_weight, previous_items + item_tuple)#always replace same profit if lighter, part of pruning
        new_states = {}
        #Since best has length 8/epsilon^2 and there are atmost O(1/epsilon^2) buckets, then this scales O(1/epsilon^4)
        for profit, candidate in enumerate(best):#best is ordered by profit, so we can iterate through and prune as we go.
            if candidate is None:
                continue
            weight, item_tuple = candidate
            while new_states:
                last_state = next(reversed(new_states))
                #if the new state is heavier than we just add to new_states, otherwise if lighter we remove because no reason to keep the heavier state with same or less profit.
                if weight > last_state[1]:
                    break
                del new_states[last_state]
            new_states[(profit, weight)] = item_tuple

        states = new_states
    return states

