import math

from src.models import Item, KnapsackInstance


def two_approx(bag: KnapsackInstance) -> tuple[float, Item | None]:
    # sort by efficiency
    sorted_items = sorted(bag.items, key = lambda item: (item.profit / item.weight, item.id), reverse=True)
    total_weight = 0
    total_profit = 0
    break_item = None
    for item in sorted_items:
        total_weight += item.weight
        total_profit += item.profit
        if total_weight > bag.capacity:
            break_item = item
            break
    if break_item is not None:
        return max(break_item.profit, total_profit - break_item.profit), break_item
    return total_profit, break_item

def scale_profits(bag: KnapsackInstance, epsilon) -> KnapsackInstance:
    scale_factor = two_approx(bag) * epsilon ** 2
    adjusted_items = []
    for item in bag.items:
        adjusted_items.append(Item(item.id, item.profit * scale_factor, item.weight))
    return KnapsackInstance(bag.capacity, tuple(adjusted_items))

def deal_with_tiny_items(bag: KnapsackInstance, epsilon) -> KnapsackInstance:
    tiny_items = tuple(item for item in bag.items if (item.profit <= 1/epsilon))
    sorted_tiny_items = sorted(tiny_items, key = lambda item: (item.profit / item.weight, item.id), reverse=True)
    meta_items = []
    total_weight = 0
    total_profit = 0
    for item in sorted_tiny_items:
        total_weight += item.weight
        total_profit += item.profit
        if total_profit > 1/epsilon:
            meta_items.append(Item(item.id, total_profit, total_weight))
        total_weight, total_profit = 0, 0
    non_tiny_items = [item for item in bag.items if (item.profit > 1/epsilon and item.profit <= 2/epsilon**2)]
    non_tiny_items.extend(meta_items)
    return KnapsackInstance(bag.capacity, tuple(non_tiny_items))

def group_items(bag: KnapsackInstance, epsilon) -> list[KnapsackInstance]:
    rp_list = []
    sorted_items = sorted(bag.items, key = lambda item: (item.profit, item.id))
    current_rp = []
    j = 1
    for item in sorted_items:
        if item.profit <= 2 ** j / epsilon:
            current_rp.append(Item(item.id, math.ceil(item.profit / 2 ** j), item.weight))
        else:
            while item.profit > 2 ** j / epsilon:
                j += 1
                rp_list.append(KnapsackInstance(bag.capacity, tuple(current_rp)))
                current_rp = []
            current_rp.append(Item(item.id, math.ceil(item.profit), item.weight))
    rp_list.append(KnapsackInstance(bag.capacity, tuple(current_rp)))
    return rp_list

def reduce_problem(bag: KnapsackInstance, epsilon) -> list[KnapsackInstance]:
    adjusted_bag = scale_profits(bag, epsilon)
    adjusted_bag = deal_with_tiny_items(adjusted_bag, epsilon)
    return group_items(adjusted_bag, epsilon)