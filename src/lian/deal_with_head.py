import math

from src.models import Item, KnapsackInstance


def head(bag: KnapsackInstance, epsilon) -> KnapsackInstance:
    #c_p = 1208320
    c_p = 1
    tau = math.ceil(c_p/math.sqrt(epsilon) * math.log2(1/epsilon))
    profits_used = {} # use set for O(1) lookup
    num_profits_used = 0
    #i_j = []
    break_list = []
    weight_list = []
    total_weight = 0
    for i, items in enumerate(bag.items):
        if items.profit not in profits_used:
            if num_profits_used % tau == 0:
                break_list.append(i)
                weight_list.append(total_weight)
            profits_used.add(items.profit)
            num_profits_used += 1
        total_weight += items.weight
    break_list.append(len(bag.items))
    weight_list.append(total_weight)
    #i_j[j] = len(bag.items) + 1
    # split I_0 into tau groups (grouped by profits) so each group has the same profit within
    # calculate f_I_0
    # compute leq(f_I_j, 1/(2 ** (j - 1) * epsilon ** (3/2)))