import math

from src.lian.functional_knapsack import (
    Segment,
    StepFunction,
    approx_fofof,
    approx_fofof_psc,
    bounded_fog,
)
from src.models import Item, KnapsackInstance


def handle_low(items: list[Item], break_list: list[int], cap: float, epsilon: float, tau: int, alpha: float) -> list[StepFunction]:
    limit = int(1/epsilon ** (3/2))
    adjusted_items = []
    for item in items:
        adjusted_items.append(Item(item.id, int(item.profit * alpha * epsilon ** (1/2)), item.weight))
    profit_groups = {}
    for item in adjusted_items:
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
    I_j_func = function_list[-1]
    IjL_list = []
    hash_break_list = set(break_list)
    if len(function_list) - 1 in hash_break_list:
        IjL_list.append(I_j_func)
    for i in range(len(function_list) - 2, -1, -1):
        I_j_func = bounded_fog(I_j_func, function_list[i], profit_list[i], alpha/epsilon, limit_to_B=True)
        if i in hash_break_list:
            IjL_list.append(I_j_func)
    return IjL_list.reverse()

def handle_high(items: list[Item], break_list: list[int], cap: float, epsilon: float, tau: int, alpha: float) -> list[StepFunction]:
    limit = int(1/epsilon ** (3/2))
    adjusted_items = []
    for item in items:
        adjusted_items.append(Item(item.id, math.ceil(item.profit * alpha * epsilon ** (1/2)), item.weight))
    profit_groups = {}
    for item in adjusted_items:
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
    # TODO: actually do this correctly (currently uses bounded_fog instead of the proper function)
    # the proper function would calculate functions for the counterpart of knapsack instead of knapsack
    IjH_list = []
    hash_break_list = set(break_list)
    for i in range(1, len(function_list)):
        if i in hash_break_list:
            IjH_list.append(I_j_func)
        I_j_func = bounded_fog(I_j_func, function_list[i], profit_list[i], alpha/epsilon, limit_to_B=True)
    return IjH_list

# TODO: fix this for accuracy
def combine_low_high(IjL_list: list[StepFunction], IjH_list: list[StepFunction], cap: float, epsilon: float, tau: int, alpha: float) -> list[StepFunction]:
    combined_func = []
    if alpha >= 1/epsilon ** (1/2):
        for i in range(min(len(IjL_list), len(IjH_list))):
            combined_func.append(approx_fofof([IjL_list[i], IjH_list[i]], epsilon, 1, 1/epsilon ** 2))
        return combined_func
    else:
        for i in range(min(len(IjL_list), len(IjH_list))):
            combined_func.append(approx_fofof([IjL_list[i], IjH_list[i]], epsilon, 1, 1/epsilon ** 2))
        return combined_func

def handle_middle(items: list[Item], break_list: list[int], cap: float, epsilon: float, tau: int, alpha: float) -> list[StepFunction]:
    limit = int(1/epsilon ** (3/2))
    adjusted_items = []
    for item in items:
        adjusted_items.append(Item(item.id, math.ceil(item.profit * alpha * epsilon ** (1/2)), item.weight))
    profit_groups = {}
    for item in adjusted_items:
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
    # TODO: actually do this correctly (currently uses bounded_fog instead of the proper function)
    # the proper function would calculate functions for the counterpart of knapsack instead of knapsack
    IjH_list = []
    hash_break_list = set(break_list)
    for i in range(1, len(function_list)):
        if i in hash_break_list:
            IjH_list.append(I_j_func)
        I_j_func = bounded_fog(I_j_func, function_list[i], profit_list[i], alpha/epsilon, limit_to_B=True)
    return IjH_list

def head(bag: KnapsackInstance, epsilon, alpha) -> KnapsackInstance:
    #c_p = 1208320
    c_p = 1
    tau = math.ceil(c_p/math.sqrt(epsilon) * math.log2(1/epsilon))
    profits_used = {} # use set for O(1) lookup
    num_profits_used = 0
    #i_j = []
    break_list = [1]
    weight_list = [0]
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
    # deal with low
    # deal with high
    # deal with median