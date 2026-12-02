from src.lian.reduce_problem import reduce_problem
from src.models import Item, KnapsackInstance
from src.preprocessing import remove_infeasible_items


def lian(bag: KnapsackInstance, epsilon) -> KnapsackInstance:
    if not 0 < epsilon < 1:
        raise ValueError("epsilon muse be in (0, 1)")
    bag = remove_infeasible_items(bag)
    reduced_problems = reduce_problem(bag, epsilon)