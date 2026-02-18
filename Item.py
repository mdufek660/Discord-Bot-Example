class Item:
    def __init__(self, name, cost, consumable=True, description="Placeholder description"):
        self.name = name
        self.cost = cost
        self.description = description
        self.consumable = consumable

    def __str__(self):
        return f"{self.name} (Cost: {self.cost} points) - {self.description}"

    def compare_items(self, other_item):
        if (self.cost == other_item.cost and self.name == other_item.name
                and self.description == other_item.description and self.consumable == other_item.consumable):
            return True
        return False
