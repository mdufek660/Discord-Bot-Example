from .Person import Person
from gameThings.itemThings.Item import Item


class Monster(Person):
    def __init__(self, name, health, attack, description="A fearsome monster!", inventory=None):
        super().__init__(inventory)
        self.name = name
        self.health = health
        self.attack = attack
        self.description = description

    @classmethod
    def from_dict(cls, data: dict):
        """Create a Monster instance from a dictionary (e.g., from JSON)."""
        return cls(
            name=data.get('name', 'Unknown Monster'),
            health=data.get('health', 100),
            attack=data.get('attack', 10),
            description=data.get('description', 'A fearsome monster!'),
            inventory=[Item.from_dict(item_data) for item_data in data.get('inventory', [])]
        )