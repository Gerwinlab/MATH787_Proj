#Test preprocessing, make sure items too big are removed and nothing else is. Also test the dataclasses

from src.models import Item, KnapsackInstance
from src.preprocessing import remove_infeasible_items
import pytest

def test_remove_items():
    bag = KnapsackInstance( capacity=10, items=(Item(1,40,2), Item(2,100,15),Item(3,60,6)),)
    result = remove_infeasible_items(bag)
    assert [item.id for item in result.items] == [1,3]

def test_all_items_infeasible():
    bag = KnapsackInstance(capacity=5,items=(Item(1,20,6),Item(2,30,8), Item(3,0,1)))
    result = remove_infeasible_items(bag)
    assert result.items == ()

def test_keep_item_equal_capacity():
    bag = KnapsackInstance(capacity=10,items=(Item(1,50,10),),)
    result = remove_infeasible_items(bag)
    assert len(result.items) == 1

def test_preprocessing_doesnt_modify():
    bag = KnapsackInstance(capacity=10,items=(Item(1,40,2),Item(2,100,15),),)
    result = remove_infeasible_items(bag)
    assert len(bag.items) == 2
    assert len(result.items) == 1
    assert result.capacity == bag.capacity

def test_item_profit_negative():
    with pytest.raises(ValueError):
        KnapsackInstance(capacity=10, items=(Item(1,-1,2),),)

def test_item_weight_negative():
    with pytest.raises(ValueError):
        KnapsackInstance(capacity=10,items=(Item(1,1,-2),),)


