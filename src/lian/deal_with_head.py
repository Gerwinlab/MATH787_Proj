import math

from src.lian.functional_knapsack import (
    Points,
    approx_fofof,
    approx_fofof_psc,
    bounded_fog,
    bounded_fog_inv,
    max_envelope,
)
from src.models import Item, KnapsackInstance


def handle_low(items: list[Item], break_list: list[int], cap: float, epsilon: float, tau: int, alpha: float) -> list[Points]:
    limit = int(1/epsilon ** (3/2))
    adjusted_items = []
    for item in items:
        adjusted_items.append(Item(item.id, int(item.profit * alpha * epsilon ** (1/2)), item.weight))
    hash_break_list = set(break_list[2:]) if len(break_list) > 2 else set()
    function_list = [Points({})]
    profit_list = []
    min_profit = float("inf")
    max_profit = 0
    profit_groups = []
    profit_group = {}
    for i, item in enumerate(adjusted_items):
        if i + 1 in hash_break_list:
            profit_groups.append(profit_group)
            profit_group = {}
        if item.profit not in profit_group:
            profit_group[item.profit] = [item.weight]
        else:
            profit_group[item.profit].append(item.weight)
    for group in profit_groups:
        for profit, weights in group.items():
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
    I_j_func = function_list[-1]
    IjL_list = []
    for i in range(2):
        IjL_list.append(Points({}))
    if len(function_list) - 1 in hash_break_list:
        IjL_list.append(I_j_func)
    for i in range(len(function_list) - 2, 0, -1):
        I_j_func = bounded_fog(I_j_func, function_list[i], profit_list[i], int(alpha/epsilon), limit_to_B=True)
        if i in hash_break_list:
            IjL_list.append(I_j_func)
    IjL_list.reverse()
    return IjL_list

def handle_high(items: list[Item], break_list: list[int], h_profit_list: list[int], h_weight_list: list[float], l: int, epsilon: float, tau: int, alpha: float) -> list[Points]:
    limit = int(1/epsilon ** (3/2))
    adjusted_items = []
    for item in items:
        adjusted_items.append(Item(item.id, math.ceil(item.profit * alpha * epsilon ** (1/2)), item.weight))
    hash_break_list = set(break_list)
    function_list = [Points({})]
    profit_list = []
    min_profit = float("inf")
    max_profit = 0
    profit_groups = []
    profit_group = {}
    for i, item in enumerate(adjusted_items):
        if i + 1 in hash_break_list:
            profit_groups.append(profit_group)
            profit_group = {}
        if item.profit not in profit_group:
            profit_group[item.profit] = [item.weight]
        else:
            profit_group[item.profit].append(item.weight)
    for group in profit_groups:
        for profit, weights in group.items():
            total_weight = 0
            sorted_weights = weights
            point_dict = {}
            if len(weights) > 1:
                sorted_weights = sorted(weights, reverse=True)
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
    IjH_list: list[Points] = []
    for i in range(3):
        IjH_list.append(Points({}))
    hash_break_list = set(break_list)
    for i in range(1, len(function_list)):
        if i in hash_break_list:
            IjH_list.append(I_j_func)
        I_j_func = bounded_fog_inv(I_j_func, function_list[i], profit_list[i], int(alpha/epsilon), limit_to_B=True)
    fIjH_list = []
    for j in range(l + 1):
        point_dict = {}
        for (y, x) in IjH_list[j].points.items():
            point_dict[h_profit_list[j] - y] = h_weight_list[j] - x
        fIjH_list[j] = Points(point_dict)
    return fIjH_list

def combine_low_high(IjL_list: list[Points], IjH_list: list[Points], h_profit_list: list[int], h_weight_list: list[float], l: int, epsilon: float, tau: int, alpha: float) -> list[Points]:
    combined_func = []
    if alpha >= 1/epsilon ** (1/2):
        for i in range(l + 1):
            combined_func.append(approx_fofof([IjL_list[i], IjH_list[i]], epsilon, 1, int(1/epsilon ** 2)))
        return combined_func
    else:
        gjL_list = []
        gjH_list = []
        for j in range(l + 1):
            point_dict = {}
            for (y, x) in IjL_list[j].points.items():
                point_dict[y + int(1 / epsilon ** (3/2))] = x
            gjL_list[j] = Points(point_dict)
        for j in range(l + 1):
            point_dict = {}
            for (y, x) in IjH_list[j].points.items():
                point_dict[y - h_profit_list[j] + int(2 / epsilon ** (3/2))] = x
            gjH_list[j] = Points(point_dict)
        for i in range(l + 1):
            combined_func.append(approx_fofof([gjL_list[i], gjH_list[i]], epsilon, 1, int(1/epsilon ** 2)))
        f_combined_func = []
        for j in range(l + 1):
            point_dict = {}
            for (y, x) in combined_func[j].points.items():
                point_dict[y + h_profit_list[j] - int(3 / epsilon ** (3/2))] = x
            f_combined_func[j] = Points(point_dict)
        return f_combined_func

def handle_middle(items: list[Item], break_list: list[int], cap: float, epsilon: float, tau: int, alpha: float) -> list[Points]:
    limit = int(1/epsilon ** (3/2))
    adjusted_items = []
    for item in items:
        adjusted_items.append(Item(item.id, math.ceil(item.profit * alpha * epsilon ** (1/2)), item.weight))
    hash_break_list = set(break_list)
    function_list = [Points({})]
    profit_list = []
    min_profit = float("inf")
    max_profit = 0
    profit_groups = []
    profit_group = {}
    for i, item in enumerate(adjusted_items):
        if i + 1 in hash_break_list:
            profit_groups.append(profit_group)
            profit_group = {}
        if item.profit not in profit_group:
            profit_group[item.profit] = [item.weight]
        else:
            profit_group[item.profit].append(item.weight)
    for group in profit_groups:
        for profit, weights in group.items():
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
    
    return function_list

def assemble_head(f_merged: list[Points], median: list[Points], break_list: list[int], h_profit_list: list[int],  l: int, epsilon: float, tau: int, alpha: float) -> Points:
    j_head = []
    g_merged = []
    for j in range(l + 1):
        point_dict = {}
        for (y, x) in f_merged[j].points.items():
            point_dict[y - h_profit_list[j] + int(2 / epsilon ** (3/2))] = x
        g_merged[j] = Points(point_dict)
    for j in range(l + 1):
        p_list = [1]
        mindex = break_list[max(1, j - 1)]
        maxdex = break_list[min(l + 1, j + 2)]
        for i in range(mindex, maxdex):
            p_list.append(next(iter(median[i].points)))
        j_head[j] = approx_fofof_psc([g_merged[j]] + median[mindex:maxdex], p_list, epsilon, \
            1, int((maxdex - mindex) / epsilon + 3 / epsilon ** (3/2)))
    head_merged = []
    for j in range(l + 1):
        point_dict = {}
        for (y, x) in j_head[j].points.items():
            point_dict[y + h_profit_list[j] - int(2 / epsilon ** (3/2))] = x
        head_merged[j] = Points(point_dict)
    return max_envelope(head_merged)
    

def head(bag: KnapsackInstance, epsilon, alpha) -> Points:
    c_p = 1208320
    #c_p = 1
    tau = math.ceil(c_p/math.sqrt(epsilon) * math.log2(1/epsilon))
    profits_used = set() # use set for O(1) lookup
    num_profits_used = 0
    #i_j = []
    break_list = [1]
    weight_list = [0.0]
    h_weight_list = [0.0, 0.0, 0.0]
    h_profit_list = [0, 0, 0]
    total_weight = 0
    total_profit = 0
    for i, items in enumerate(bag.items):
        if items.profit not in profits_used:
            if num_profits_used % tau == 0:
                break_list.append(i + 1)
                weight_list.append(total_weight)
                h_weight_list.append(total_weight)
                h_profit_list.append(total_profit)
                profits_used = set()
            profits_used.add(items.profit)
            num_profits_used += 1
        total_weight += items.weight
        total_profit += int(items.profit)
    break_list.append(len(bag.items) + 1)
    weight_list.append(total_weight)
    break_list.append(len(bag.items) + 1)
    weight_list.append(total_weight)
    
    IjL_list = handle_low(list(bag.items), break_list, bag.capacity, epsilon, tau, alpha)
    IjH_list = handle_high(list(bag.items), break_list, h_profit_list, h_weight_list, len(break_list) - 3, epsilon, tau, alpha)
    merged_list = combine_low_high(IjL_list, IjH_list, h_profit_list, h_weight_list, len(break_list) - 3, epsilon, tau, alpha)
    median_list = handle_middle(list(bag.items), break_list, bag.capacity, epsilon, tau, alpha)
    return assemble_head(merged_list, median_list, break_list, h_profit_list, len(break_list) - 3, epsilon, tau, alpha)