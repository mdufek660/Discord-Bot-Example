import math
from .Item import Item


class Weapon(Item):
    def __init__(self, name, cost, description="Placeholder description", slot=None,
                 attack=1, condition=100, material=None, range=1):
        super().__init__(name=name, cost=cost, description=description, consumable=False, slot=slot)
        self.attack = attack
        self.condition = condition
        self.material = material
        self.range = range

    @classmethod
    def from_dict(cls, data: dict):
        """Create an Armour instance from a dictionary (e.g., from JSON)."""
        return cls(
            name=data.get('name', 'Unknown'),
            cost=data.get('cost', 0),
            description=data.get('description', 'Placeholder description'),
            slot=data.get('slot', None),
            attack=data.get('attack', 1),
            condition=data.get('condition', 100),
            material=data.get('material', None),
            range=data.get('range', 1)
        )

