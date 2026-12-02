import math

from src.models import Item, KnapsackInstance


def tail(bag: KnapsackInstance, epsilon) -> KnapsackInstance:
    #c_p = 1208320
    c_p = 1
    tau = math.ceil(c_p/math.sqrt(epsilon) * math.log2(1/epsilon))
    profits_used = {} # use set for O(1) lookup
    num_profits_used = 0
    #i_j = []
    I_j = []
    subgroup = []
    j = 0
    for i, items in enumerate(bag.items):
        if items.profit not in profits_used:
            if num_profits_used == 2 ** j * tau:
                #i_j.append(i)
                j += 1
                I_j.append(subgroup)
                subgroup = []
            profits_used.add(items.profit)
            num_profits_used += 1
        subgroup.append(items)
    #i_j[j] = len(bag.items) + 1
    I_j.append(subgroup)
    # split I_0 into tau groups (grouped by profits) so each group has the same profit within
    # calculate f_I_0
    # compute leq(f_I_j, 1/(2 ** (j - 1) * epsilon ** (3/2)))