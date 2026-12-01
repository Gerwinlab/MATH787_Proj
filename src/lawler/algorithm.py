from src.models import KnapsackInstance
from src.preprocessing import remove_infeasible_items
from src.lawler.lower_bound import compute_p0


def lawer(bag: KnapsackInstance, epsilon)->KnapsackInstance:
    solution = bag.copy()
    solution.items = None
    bag = remove_infeasible_items(bag) 
    p0 = compute_p0(bag)
    T = epsilon*p0/2
    K = epsilon*T/2


    return solution