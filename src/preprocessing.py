from src.models import KnapsackInstance

def remove_infeasible_items(bag: KnapsackInstance,) -> KnapsackInstance:
    """ We take in a knapsackInstance and check if it is feasible. Essentially, we 
    only remove items that individually exceed capacity."""
    #Maybe at a different point relabel instead of throwing a error for none unique ids.

    feasible_items = tuple(item for item in bag.items if (item.weight <= bag.capacity and item.profit > 0))

    return KnapsackInstance(capacity=bag.capacity, items=feasible_items)