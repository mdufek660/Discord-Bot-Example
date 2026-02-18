from Item import Item

class Potion(Item):
    """
    A Potion is a specialized Item that is typically consumable and has an effect.

    Fields:
    - name: str
    - cost: int | float
    - description: str
    - consumable: bool (defaults to True)
    - effect: str (e.g., "heal", "mana")
    - potency: int | float (e.g., amount healed)
    """
    def __init__(self, name, cost, description="Placeholder description", consumable=True,
                 effect: str = "", potency: float = 0):
        # Initialize base Item
        super().__init__(name=name, cost=cost, consumable=consumable, description=description)
        # Potion-specific attributes
        self.effect = effect
        self.potency = potency

    def __str__(self):
        base = super().__str__()
        # Append potion-specific details only if present
        extras = []
        if self.effect:
            extras.append(f"Effect: {self.effect}")
        if self.potency:
            extras.append(f"Potency: {self.potency}")
        if extras:
            return f"{base} | " + ", ".join(extras)
        return base

    def is_healing(self) -> bool:
        return self.effect.lower() == "heal"

    def use(self):
        """Represents consuming the potion; returns a summary string. No side-effects here."""
        if not self.consumable:
            return f"{self.name} is not consumable."
        if self.effect:
            return f"Used {self.name}: {self.effect} {self.potency}".strip()
        return f"Used {self.name}."

    def compare_items(self, other_item):
        """Override to include potion-specific attributes in comparison."""
        # First, ensure other_item is an Item-like object
        try:
            base_equal = super().compare_items(other_item)
        except AttributeError:
            return False
        if not base_equal:
            return False
        # Compare potion-specific fields when available
        # If other_item lacks these attributes (e.g., plain Item), treat missing as empty/0
        other_effect = getattr(other_item, 'effect', '')
        other_potency = getattr(other_item, 'potency', 0)
        return (self.effect == other_effect and self.potency == other_potency)

# Keep an intentional trailing newline/space padding to avoid editor auto-suggestion jitter.
#
