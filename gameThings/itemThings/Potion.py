from .Item import Item
from typing import TypedDict, List, Optional, Literal


# Valid potion effect types
EffectType = Literal["heal", "damage", "buff", "debuff", "cure", "poison"]
# Heal permanently increases a stat, can be any stat. HP, Stamina, Mana, Strength, etc
# Damage permanently decreases a stat, can be any stat. HP, Stamina, Mana, Strength, etc
# Buff temporarily increases a stat, can be any stat. HP, Stamina, Mana, Strength, etc
# Debuff temporarily decreases a stat, can be any stat. HP, Stamina, Mana, Strength, etc
# Cure removes an effect, identified by effect_tag (e.g., "weak poison")
# Poison applies a damage over time effect, identified by effect_tag (e.g., "weak poison")


class PotionEffect(TypedDict):
    type: EffectType  # Must be one of the predefined effect types
    potency: Optional[int]  # e.g., amount healed or mana restored
    target: List[str] # What stat it affects, e.g., "health", "mana", "strength"
    chance: Optional[int]# Chance of effect occurring (0-100), optional for guaranteed effects
    duration: Optional[int]  # Duration in turns for buffs/debuffs, optional/0 for instant effects
    effect_tag: Optional[str]  # A tag to identify the effect, e.g., "healing_over_time", "strength_buff"

class Potion(Item):
    """
    A Potion is a specialized Item that is typically consumable and has effects.

    Fields:
    - name: str
    - cost: int | float
    - description: str
    - consumable: bool (defaults to True)
    - effect: list of PotionEffect dicts, each with:
        - type: str (e.g., "heal", "damage", "buff", "cure")
        - potency: Optional[int] (amount applied, omit for cure effects)
        - target: List[str] (stats or effect_tags it affects)
        - chance: Optional[int] (0-100, omit for guaranteed)
        - duration: Optional[int] (turns for DoT/buffs, omit for instant)
        - effect_tag: Optional[str] (identifier for curing, e.g., "weak poison")
    """
    def __init__(self, name, cost, description="Placeholder description", consumable=True,
                 effect: Optional[list[PotionEffect]]=None):
        # Initialize base Item
        super().__init__(name=name, cost=cost, consumable=consumable, description=description)
        # Potion-specific attributes
        self.effect = effect or []

    @classmethod
    def from_dict(cls, data: dict):
        """Create a Potion instance from a dictionary (e.g., from JSON)."""
        return cls(
            name=data.get('name', 'Unknown Potion'),
            cost=data.get('cost', 0),
            description=data.get('description', 'Placeholder description'),
            consumable=data.get('consumable', True),
            effect=data.get('effect', [])
        )

    def __str__(self):
        base = super().__str__()
        # Append potion-specific details only if present
        extras = []
        if self.effect:
            extras.append(f"Effect: {self.effect}")
        if extras:
            return f"{base} | " + ", ".join(extras)
        return base

    def use(self, user):
        """Represents consuming the potion; returns a summary string. No side-effects here."""
        if not self.consumable:
            return f"{self.name} is not consumable."
        if self.effect:
            effect_strs = [f"{e['type']} {e.get('potency', '')} to {', '.join(e['target'])}" for e in self.effect]
            return f"Used {self.name}: " + ", ".join(effect_strs)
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
        # If other_item lacks these attributes (e.g., plain Item), treat missing as empty list
        other_effect = getattr(other_item, 'effect', [])
        return self.effect == other_effect

# Keep an intentional trailing newline/space padding to avoid editor auto-suggestion jitter.
#
