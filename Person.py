import Item as it
from typing import TypedDict, List, Optional


# InventoryEntry describes what a single inventory slot looks like.
# It must contain:
# - item: an Item (or a subclass of Item, like Potion)
# - quantity: how many of that item you have, as an integer
class InventoryEntry(TypedDict):
    item: it.Item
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
                'item': entry['item'] if isinstance(entry.get('item'), it.Item) else self._type_error_item(entry.get('item')),
                # Validate 'quantity' is an int. If not, raise a clear error.
                'quantity': entry['quantity'] if isinstance(entry.get('quantity'), int) else self._type_error_quantity(entry.get('quantity'))
            }
            for entry in inventory
        ]

    def _type_error_item(self, obj):
        # Helper that raises a helpful error when a non-Item object is put in the inventory.
        raise TypeError(f"Inventory 'item' must be an Item (or subclass). Got: {type(obj).__name__}")

    def _type_error_quantity(self, qty):
        # Helper that raises a helpful error when a non-integer quantity is put in the inventory.
        raise TypeError(f"Inventory 'quantity' must be an int. Got: {type(qty).__name__}")

    def create_json(self):
        # If you want to serialize this Person’s inventory, this method returns a dict
        # that contains the current inventory list.
        data = {
            'inventory': self.inventory
        }
        return data

    def add_item(self, item, quantity: int = 1):
        # Add an Item (or subclass like Potion) to the inventory.
        # We enforce two rules:
        # 1) 'item' must be an Item (or subclass).
        # 2) 'quantity' must be an integer >= 1.
        if not isinstance(item, it.Item):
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
        if not isinstance(item, it.Item):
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

    def use_item(self, item_name: str, quantity: int = 1):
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

# Keep an intentional trailing newline/space padding to avoid editor auto-suggestion jitter.

