from gameThings.itemThings.Item import Item
from typing import TypedDict, List, Optional


# InventoryEntry describes what a single inventory slot looks like.
# It must contain:
# - item: an Item (or a subclass of Item, like Potion)
# - quantity: how many of that item you have, as an integer
class InventoryEntry(TypedDict):
    item: Item
    quantity: int


class Person:

    # A Person has an inventory, which is a list of InventoryEntry dicts.
    # Each entry ensures we always track an Item + an integer quantity.
    def __init__(self, inventory: Optional[List[InventoryEntry]] = None):
        # You can optionally pass in an initial inventory.
        # We validate each entry so the list contains only Item + int pairs.
        # If no inventory is provided, start with an empty list.
        self.inventory: List[InventoryEntry] = [] if inventory is None else [
            {
                # Validate the 'item' is an Item (or Item subclass). If not, raise a clear error.
                'item': entry['item'] if isinstance(entry.get('item'), Item) else self._type_error_item(entry.get('item')),
                # Validate 'quantity' is an int. If not, raise a clear error.
                'quantity': entry['quantity'] if isinstance(entry.get('quantity'), int) else self._type_error_quantity(entry.get('quantity'))
            }
            for entry in inventory
        ]

        self.equipment = {
            "head": None,
            "chest": None,
            "legs": None,
            "feet": None,
            "hands": None,
            "back": None,
            "main_hand": None,
            "off_hand": None,
            "clothes": None,
            "cape": None
        }

        self.stats = {
            "strength": 1,
            "dexterity": 1,
            "defense": 1,
            "magic": 1,
            "faith": 1,
            "charisma": 1,
            "speed": 1,
            "hp": 100,
            "mp": 50,
            "stamina": 50
        }

        self.in_combat = False

    def _type_error_item(self, obj):
        # Helper that raises a helpful error when a non-Item object is put in the inventory.
        raise TypeError(f"Inventory 'item' must be an Item (or subclass). Got: {type(obj).__name__}")

    def _type_error_quantity(self, qty):
        # Helper that raises a helpful error when a non-integer quantity is put in the inventory.
        raise TypeError(f"Inventory 'quantity' must be an int. Got: {type(qty).__name__}")

    def create_json(self):
        # Serialize inventory items properly
        from gameThings.itemThings.Potion import Potion
        from gameThings.itemThings.Armour import Armour

        inventory_data = []
        for entry in self.inventory:
            item = entry['item']
            item_data = {
                'name': item.name,
                'cost': item.cost,
                'description': item.description,
                'consumable': item.consumable,
                'slot': getattr(item, 'slot', None),
                'type': 'item'
            }
            # Add type-specific fields
            if isinstance(item, Potion):
                item_data['type'] = 'potion'
                item_data['effect'] = item.effect
            elif isinstance(item, Armour):
                item_data['type'] = 'armour'
                item_data['defense'] = item.defense
                item_data['condition'] = item.condition
                item_data['material'] = item.material
                item_data['damage_reduction'] = item.damage_reduction

            inventory_data.append({'item': item_data, 'quantity': entry['quantity']})

        # Serialize equipment
        equipment_data = {}
        for slot, item in self.equipment.items():
            if item is None:
                equipment_data[slot] = None
            else:
                item_data = {
                    'name': item.name,
                    'cost': item.cost,
                    'description': item.description,
                    'consumable': item.consumable,
                    'slot': getattr(item, 'slot', None),
                    'type': 'item'
                }
                if isinstance(item, Potion):
                    item_data['type'] = 'potion'
                    item_data['effect'] = item.effect
                elif isinstance(item, Armour):
                    item_data['type'] = 'armour'
                    item_data['defense'] = item.defense
                    item_data['condition'] = item.condition
                    item_data['material'] = item.material
                    item_data['damage_reduction'] = item.damage_reduction
                equipment_data[slot] = item_data

        data = {
            'inventory': inventory_data,
            'equipment': equipment_data,
            'stats': self.stats
        }
        return data

    def add_item(self, item, quantity: int = 1):
        # Add an Item (or subclass like Potion) to the inventory.
        # We enforce two rules:
        # 1) 'item' must be an Item (or subclass).
        # 2) 'quantity' must be an integer >= 1.
        if not isinstance(item, Item):
            raise TypeError(f"add_item expects an Item (or subclass). Got: {type(item).__name__}")
        if not isinstance(quantity, int):
            raise TypeError(f"quantity must be an int. Got: {type(quantity).__name__}")
        if quantity < 1:
            raise ValueError("quantity must be >= 1")

        # If the exact same item (as defined by compare_items) is already in the inventory,
        # increase its quantity. Otherwise, create a new inventory entry.
        already_in_inventory = False
        for inv_item in self.inventory:
            if inv_item['item'].compare_items(item):
                already_in_inventory = True
                inv_item['quantity'] += quantity
                break

        if not already_in_inventory:
            self.inventory.append({'item': item, 'quantity': quantity})

    def remove_item(self, item, quantity: int = 1):
        # Remove some quantity of an item from the inventory.
        # Same validations: item must be an Item (or subclass), quantity must be an int >= 1.
        if not isinstance(item, Item):
            raise TypeError(f"remove_item expects an Item (or subclass). Got: {type(item).__name__}")
        if not isinstance(quantity, int):
            raise TypeError(f"quantity must be an int. Got: {type(quantity).__name__}")
        if quantity < 1:
            raise ValueError("quantity must be >= 1")

        # Find the matching item (using compare_items) and reduce its quantity.
        # If the quantity reaches zero, remove the entry entirely.
        item_removed = False
        for inv_item in self.inventory:
            if inv_item['item'].compare_items(item) and inv_item['quantity'] >= quantity:
                item_removed = True
                inv_item['quantity'] -= quantity
                if inv_item['quantity'] == 0:
                    self.inventory.remove(inv_item)
                break

        if not item_removed:
            print(f"Item '{item.name}' not found in inventory or insufficient quantity.")

    def retrieve_item(self, item_name: str) -> Optional[InventoryEntry]:
        # Look up an inventory entry by the item’s name and return the full entry.
        # Returns None if the item is not found.
        for inv_item in self.inventory:
            if inv_item['item'].name == item_name:
                return inv_item
        return None

    def consume_potion(self, item_name: str, quantity: int = 1):
        # "Use" an item by name, optionally using multiple at once.
        # Only consumable items reduce quantity. Non-consumables stay in inventory.
        if not isinstance(quantity, int):
            raise TypeError(f"quantity must be an int. Got: {type(quantity).__name__}")
        if quantity < 1:
            raise ValueError("quantity must be >= 1")

        item_used = False
        for inv_item in self.inventory:
            if inv_item['item'].name == item_name and inv_item['quantity'] >= quantity:
                item_used = True
                if inv_item['item'].consumable:
                    inv_item['quantity'] -= quantity
                    if inv_item['quantity'] == 0:
                        self.inventory.remove(inv_item)
                break

        if not item_used:
            print(f"Item '{item_name}' not found in inventory or insufficient quantity.")
        else:
            print(f"{quantity} x {item_name} used successfully.")

    def print_inventory(self):
        # Display a human-readable list of the inventory contents.
        # If a twitch_name attribute exists, we show it; otherwise, we fall back to 'Unknown'.
        if not self.inventory:
            print("Inventory is empty.")
        else:
            # twitch_name may be defined elsewhere; keep behavior as-is
            print(f"Inventory for {getattr(self, 'twitch_name', 'Unknown')}:")
            for item in self.inventory:
                # Each line prints: quantity x item string (uses item's __str__ for formatting)
                print(f"-{item['quantity']} x {item['item'].__str__()}")

    def equip_item(self, item, given=False):
        """
        Attempt to equip an item from inventory.

        If the slot is already occupied, the existing item is automatically
        unequipped and returned to inventory before equipping the new item.

        Args:
            item: The Item to equip (must have a 'slot' attribute).
            given: If True, equip directly without checking/removing from inventory.
                   Useful for rewards, starter gear, or gifted items.

        Returns a dict with:
        - 'success': bool - whether the item was equipped
        - 'message': str - human-readable result
        - 'needs_confirmation': bool - always False (kept for API consistency)
        - 'existing_item': Item or None - always None (kept for API consistency)
        """
        item_entry = self.retrieve_item(item.name)
        if (item_entry is None or item_entry['quantity'] < 1) and not given:
            return {
                'success': False,
                'message': f"Cannot equip {item.name}: not in inventory.",
                'needs_confirmation': False,
                'existing_item': None
            }

        # Check if item has a slot defined
        if not hasattr(item, 'slot') or item.slot is None:
            return {
                'success': False,
                'message': f"Cannot equip {item.name}: no slot defined.",
                'needs_confirmation': False,
                'existing_item': None
            }

        # Check if slot is valid
        if item.slot not in self.equipment:
            return {
                'success': False,
                'message': f"Cannot equip {item.name}: invalid slot '{item.slot}'.",
                'needs_confirmation': False,
                'existing_item': None
            }

        existing = self.equipment.get(item.slot)

        # If forcing and something is there, unequip it first (returns to inventory)
        if existing is not None:
            self.unequip_item(item.slot)

        # Equip the new item
        self.equipment[item.slot] = item

        if not given:
            self.remove_item(item, 1)

        return {
            'success': True,
            'message': f"Equipped {item.name} to {item.slot}.",
            'needs_confirmation': False,
            'existing_item': None
        }

    def unequip_item(self, slot: str):
        """
        Remove an item from an equipment slot and return it to inventory.

        Returns a dict with:
        - 'success': bool
        - 'message': str
        - 'item': the unequipped Item, or None
        """
        if slot not in self.equipment:
            return {
                'success': False,
                'message': f"Invalid slot: {slot}",
                'item': None
            }

        existing = self.equipment.get(slot)
        if existing is None:
            return {
                'success': False,
                'message': f"No item equipped in {slot}.",
                'item': None
            }

        # Return to inventory
        self.add_item(existing, 1)
        self.equipment[slot] = None
        return {
            'success': True,
            'message': f"Unequipped {existing.name} from {slot}.",
            'item': existing
        }

# Keep an intentional trailing newline/space padding to avoid editor auto-suggestion jitter.

