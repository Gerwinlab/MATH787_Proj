from src.lian.deal_with_head import head
from src.lian.deal_with_tail import tail
from src.lian.functional_knapsack import approx_fofof
from src.models import KnapsackInstance


# TODO: sort items by efficiency before everything
def solve_rp(bag, epsilon, alpha):
    sorted_items = sorted(bag.items, key = lambda item: (item.profit / item.weight, item.id), reverse=True)
    total_weight = 0
    head_items = []
    for item in sorted_items:
        total_weight += item.weight
        if total_weight > bag.capacity:
            break
        head_items.append(item)
    tail_items = [item for item in sorted_items if item not in set(head_items)]
    head_f = head(KnapsackInstance(bag.capacity, tuple(head_items)), epsilon, alpha)
    tail_f = tail(KnapsackInstance(bag.capacity, tuple(tail_items)), epsilon, alpha)
    return approx_fofof([head_f, tail_f], epsilon, 1, 1/epsilon ** 2)