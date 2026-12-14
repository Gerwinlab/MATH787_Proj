import math

from src.lian.functional_knapsack import (
    Points,
    approx_fofof,
    approx_fofof_psc,
    bounded_fog,
)
from src.models import Item, KnapsackInstance


def handle_I_0(items: list[Item], epsilon: float) -> Points:
    profit_groups = {}
    for item in items:
        if item.profit not in profit_groups:
            profit_groups[item.profit] = [item.weight]
        else:
            profit_groups[item.profit].append(item.weight)
    function_list = []
    profit_list = []
    min_profit = float("inf")
    max_profit = 0
    for profit, weights in profit_groups.items():
        total_weight = 0
        sorted_weights = weights
        point_dict = {}
        if len(weights) > 1:
            sorted_weights = sorted(weights)
        for item_num, weight in enumerate(sorted_weights):
            total_weight += weight
            point_dict[(item_num + 1) * profit] = total_weight
        function_list.append(Points(point_dict))
        profit_list.append(profit)
        max_profit = max(max_profit, len(sorted_weights) * profit)
        min_profit = min(min_profit, profit)
    # TODO: fix A and B bounds
    return approx_fofof_psc(function_list, profit_list, epsilon, int(min_profit), max_profit)

def handle_I_j(items: list[Item], j: int, epsilon: float) -> Points:
    limit = int(1/(2 ** (j - 1) * epsilon ** (3/2)))
    profit_groups = {}
    for item in items:
        if item.profit not in profit_groups:
            profit_groups[item.profit] = [item.weight]
        else:
            profit_groups[item.profit].append(item.weight)
    function_list = []
    profit_list = []
    min_profit = float("inf")
    max_profit = 0
    for profit, weights in profit_groups.items():
        total_weight = 0
        sorted_weights = weights
        point_dict = {}
        if len(weights) > 1:
            sorted_weights = sorted(weights)
        for item_num, weight in enumerate(sorted_weights):
            if item_num * profit <= limit:
                total_weight += weight
                point_dict[(item_num + 1) * profit] = total_weight
            else:
                break
        function_list.append(Points(point_dict))
        profit_list.append(profit)
        max_profit = max(max_profit, len(sorted_weights) * profit)
        min_profit = min(min_profit, profit)
    I_j_func = function_list[0]
    for i in range(1, len(function_list)):
        I_j_func = bounded_fog(I_j_func, function_list[i], profit_list[i], limit, limit_to_B=True)
    return I_j_func


def tail(bag: KnapsackInstance, epsilon, alpha) -> Points:
    c_p = 1208320
    #c_p = 1
    tau = math.ceil(c_p/math.sqrt(epsilon) * math.log2(1/epsilon))
    profits_used = set() # use set for O(1) lookup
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
    I_0_func = handle_I_0(I_j[0], epsilon)
    I_j_func = [I_0_func]
    for i, items in enumerate(I_j):
        I_j_func.append(handle_I_j(items, i + 1, epsilon))
    combined = approx_fofof(I_j_func, epsilon, 1, 2/(epsilon ** 2))
    point_dict = {}
    for (y, x) in combined.points.items():
        point_dict[y * int(alpha * epsilon ** (1/2))] = x
    return Points(point_dict)
