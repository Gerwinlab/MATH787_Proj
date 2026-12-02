import pytest
from src.models import KnapsackInstance, Item
from src.lawler.scaling import separate_and_scale,prune

def test_prune():
    large_buckets = {
        16:[Item(1,125,7)],
        12:[Item(2,92,3),Item(3,96,4),Item(4,104,9)],
        8:[Item(6,65,5)]}
    result = prune(large_buckets,epsilon=0.5,p0=120)
    assert {item.id for item in result[12]} == {2,3}
    assert {item.id for item in result[16]} == {1}
    assert {item.id for item in result[8]} == {6}

def test_prune_all_same():
    buckets = {
        10:[Item(1,100,5),Item(2,100,5),Item(3,100,5),Item(4,100,5)]}
    result = prune(buckets,epsilon=0.5,p0=120)
    assert {item.id for item in result[10]} == {1,2,3}