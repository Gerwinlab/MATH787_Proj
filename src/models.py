#This file defines the dataclasses so that we can store the knapsack instances and items

from dataclasses import dataclass

@dataclass(frozen=True)#so when we modify it doesn't overwrite
class Item:
    id: int
    profit: float
    weight: float

    def __post_init__(self):
        if self.profit < 0:
            raise ValueError("Item profit cannot be negative")
        if self.weight <= 0:
            raise ValueError("Item weight must be positive")

@dataclass(frozen=True)
class KnapsackInstance:
    capacity: float
    items: tuple[Item, ...]

    def __post_init__(self):
        if self.capacity < 0:
            raise ValueError("Capacity cannot be negative")
        if len({item.id for item in self.items}) != len(self.items):
            raise ValueError("Item IDs must be unique")