import math

from src.lian.functional_knapsack import (
    Segment,
    StepFunction,
    approx_fofof,
    approx_fofof_psc,
    bounded_fog,
)
from src.models import Item, KnapsackInstance


def handle_I_0(items: list[Item], cap: float, epsilon: float) -> StepFunction:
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
        segment_list = []
        if len(weights) > 1:
            sorted_weights = sorted(weights)
        for item_num, weight in enumerate(sorted_weights):
            segment_list.append(Segment(total_weight, total_weight + weight, item_num * profit))
            total_weight += weight
        segment_list.append(Segment(total_weight, cap, len(sorted_weights) * profit))
        function_list.append(StepFunction(tuple(segment_list)))
        profit_list.append(profit)
        max_profit = max(max_profit, len(sorted_weights) * profit)
        min_profit = min(min_profit, profit)
    return approx_fofof_psc(function_list, profit_list, epsilon, min_profit, max_profit)

def handle_I_j(items: list[Item], j: int, cap: float, epsilon: float, tau: int) -> StepFunction:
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
        segment_list = []
        if len(weights) > 1:
            sorted_weights = sorted(weights)
        for item_num, weight in enumerate(sorted_weights):
            if item_num * profit <= limit:
                segment_list.append(Segment(total_weight, total_weight + weight, item_num * profit))
                total_weight += weight
            else:
                break
        if len(sorted_weights) * profit <= limit:
            segment_list.append(Segment(total_weight, cap, len(sorted_weights) * profit))
        function_list.append(StepFunction(tuple(segment_list)))
        profit_list.append(profit)
        max_profit = max(max_profit, len(sorted_weights) * profit)
        min_profit = min(min_profit, profit)
    I_j_func = function_list[0]
    for i in range(1, len(function_list)):
        I_j_func = bounded_fog(I_j_func, function_list[i], profit_list[i], limit, limit_to_B=True)
    return I_j_func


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
    I_0_func = handle_I_0(I_j[0], bag.capacity, epsilon)
    I_j_func = [I_0_func]
    for i, items in enumerate(I_j):
        I_j_func.append(handle_I_j(items, i + 1, bag.capacity, epsilon, tau))
    return approx_fofof(I_j_func, epsilon, 1, 2/(epsilon ** 2))
