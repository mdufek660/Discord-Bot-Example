class Item:
    def __init__(self, name, cost, consumable=False,
                 description="Placeholder description", slot = None):
        self.name = name
        self.cost = cost
        self.description = description
        self.consumable = consumable
        self.slot = slot

    @classmethod
    def from_dict(cls, data: dict):
        """Create an Item instance from a dictionary (e.g., from JSON)."""
        return cls(
            name=data.get('name', 'Unknown'),
            cost=data.get('cost', 0),
            description=data.get('description', 'Placeholder description'),
            consumable=data.get('consumable', False),
            slot=data.get('slot', None)
        )

    def __str__(self):
        return f"{self.name} (Cost: {self.cost} points) - {self.description}"

    def compare_items(self, other_item):
        if (self.cost == other_item.cost and self.name == other_item.name
                and self.description == other_item.description and self.consumable == other_item.consumable):
            return True
        return False
