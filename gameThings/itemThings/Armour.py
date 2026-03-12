import math

from .Item import Item

class Armour(Item):
    def __init__(self, name, cost, description="Placeholder description", slot=None,
                 defense=0, condition=100, material=None, damage_reduction=0):
        super().__init__(name=name, cost=cost, description=description, consumable=False, slot=slot)
        self.defense = defense
        self.condition = condition
        self.material = material
        self.damage_reduction = damage_reduction

    @classmethod
    def from_dict(cls, data: dict):
        """Create an Armour instance from a dictionary (e.g., from JSON)."""
        return cls(
            name=data.get('name', 'Unknown'),
            cost=data.get('cost', 0),
            description=data.get('description', 'Placeholder description'),
            slot=data.get('slot', None),
            defense=data.get('defense', 0),
            condition=data.get('condition', 100),
            material=data.get('material', None),
            damage_reduction=data.get('damage_reduction', 0)
        )

    def __str__(self):
        base = super().__str__()
        extras = []
        if self.defense:
            extras.append(f"Defense: {self.defense}")
        if self.condition != 100:
            extras.append(f"Condition: {self.condition}%")
        if self.material:
            extras.append(f"Material: {self.material}")
        if self.damage_reduction:
            extras.append(f"Damage Reduction: {self.damage_reduction}")
        if extras:
            return f"{base} | " + ", ".join(extras)
        return base

    def absorb_damage(self, damage):
        """Calculates the effective damage after applying defense and damage reduction."""
        effective_damage = math.floor(max(0, (damage - self.defense) * (1- self.damage_reduction/100)))
        # Optionally, reduce condition based on damage taken
        self.condition = max(0, self.condition - math.floor((damage * (1-self.damage_reduction/100))))  # Example: condition degrades by 10% of incoming damage
        return effective_damage