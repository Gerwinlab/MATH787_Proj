from src.lawler.greedy import greedy
from src.models import KnapsackInstance, Item
from src.preprocessing import remove_infeasible_items
from src.lawler.lower_bound import compute_p0
from src.lawler.scaling import separate_and_scale, prune
from src.lawler.dynamic import solve_large

def lawer(bag: KnapsackInstance, epsilon)->KnapsackInstance:
    if not 0<epsilon<1:
        raise ValueError("epsilon must be in (0,1)")
    bag = remove_infeasible_items(bag) 
    p0 = compute_p0(bag)
    #divide error equally amongst greedy small item fill and large_buckets
    small_items, large_buckets = separate_and_scale(bag,epsilon=epsilon,p0=p0)
    large_buckets = prune(large_buckets,epsilon,p0)
    states = solve_large(large_buckets,bag.capacity,p0,epsilon)
    solution = greedy(small_items,states,bag.capacity,p0,epsilon)

    return solution