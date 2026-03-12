import random, json, os
from gameThings.itemThings.Item import Item
from gameThings.itemThings.Potion import Potion
from gameThings.itemThings.Armour import Armour
from gameThings.peopleThings.Player import Player

# Get the directory where this file is located
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_JSONS_DIR = os.path.join(_THIS_DIR, 'jsons')


class Store:
    def __init__(self, store_type="general store", title="Generic Store", founder=None):
        self.items = []
        self.populate_store_inventory(store_type)
        self.bank = 10000
        self.store_type = store_type
        self.title = title
        self.founder = founder

    def create_json(self):
        """Convert store to a JSON-serializable dict."""
        items_data = []
        for entry in self.items:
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

            items_data.append({'item': item_data, 'quantity': entry['quantity']})

        return {
            'store_type': self.store_type,
            'title': self.title,
            'founder': self.founder,
            'bank': self.bank,
            'items': items_data
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Create a Store instance from a dictionary (e.g., from JSON)."""
        # Create store without populating (we'll load items manually)
        store = cls.__new__(cls)
        store.store_type = data.get('store_type', 'general store')
        store.title = data.get('title', 'Generic Store')
        store.founder = data.get('founder')
        store.bank = data.get('bank', 10000)
        store.items = []

        # Reconstruct items
        for entry in data.get('items', []):
            item_data = entry.get('item', {})
            item_type = item_data.get('type', 'item')

            if item_type == 'potion':
                item = Potion.from_dict(item_data)
            elif item_type == 'armour':
                item = Armour.from_dict(item_data)
            else:
                item = Item.from_dict(item_data)

            store.items.append({'item': item, 'quantity': entry.get('quantity', 1)})

        return store

    def add_items(self, item, quantity=1):
        already_in_store = False
        for store_item in self.items:
            if store_item['item'].compare_items(item):
                already_in_store = True
                store_item['quantity'] += quantity
                break

        if not already_in_store:
            self.items.append({'item': item, 'quantity': quantity})

    def remove_items(self, item, quantity=1):
        item_removed = False
        for store_item in self.items:
            if store_item['item'].compare_items(item) and store_item['quantity'] >= quantity:
                item_removed = True
                store_item['quantity'] -= quantity
                if store_item['quantity'] == 0:
                    self.items.remove(store_item)  #Maybe out of stock instead of removing from store?
                break

        if not item_removed:
            print(f"Item '{item.name}' not found in store or insufficient quantity.")

    def stock_item(self, item, chance=1.0, min=1, max=0):
        if max > min:
            quantity = random.randint(min, max)
        else:
            quantity = min
        if random.random() <= chance:
            self.add_items(item, quantity)

    def populate_store_inventory(self, store_type):
        loot_data = {}
        try:
            with open(os.path.join(_JSONS_DIR, 'LootTables.json'), 'r') as loot_file:
                loot_data = json.load(loot_file)
        except:
            print("Store Object: Error loading loot tables. Store inventory will be empty.")

        item_catalog = {}
        try:
            with open(os.path.join(_JSONS_DIR, 'ExistingItems.json'), 'r') as items_file:
                item_catalog = json.load(items_file)
        except Exception as e:
            print("Store Object: Error loading item catalog. Store inventory will be empty.")
            print(e.__str__())

        if store_type in loot_data:
            store_loot = loot_data[store_type]
            for possible_item in store_loot:
                item_info = item_catalog.get(possible_item['item'])
                if item_info:
                    if item_info['type'] == 'potion':
                        item_instance = Potion.from_dict(item_info)
                    elif item_info['type'] == 'armour':
                        item_instance = Armour.from_dict(item_info)
                    else:
                        item_instance = Item.from_dict(item_info)
                    self.stock_item(item_instance, possible_item.get('chance', 1.0),
                                    possible_item.get('min', 1), possible_item.get('max', 0))
                else:
                    print(f"Item '{possible_item['item']}' not found in item catalog.")
        else:
            print(f"Store type '{store_type}' not found in loot data.")


    def find_item(self, item_name):
        for store_item in self.items:
            if store_item['item'].name == item_name:
                return store_item
        return None

    def person_buys_item(self, buyer, item_name, quantity=1):
        """
        Process a purchase. Returns a dict with:
        - 'success': bool
        - 'message': str
        """
        if not isinstance(buyer, Player):
            return {'success': False, 'message': "Only players can buy items from the store."}

        store_item = self.find_item(item_name)
        if store_item is None:
            return {'success': False, 'message': f"Item '{item_name}' not found in store."}

        if store_item['quantity'] < quantity:
            return {'success': False, 'message': f"Not enough '{item_name}' in stock. Only {store_item['quantity']} available."}

        total_cost = store_item['item'].cost * quantity
        if buyer.points < total_cost:
            return {'success': False, 'message': f"You are a broke peasant, you only have {buyer.points} points, you need {total_cost} points. Get a job"}

        buyer.add_points(-total_cost)
        self.bank += total_cost
        buyer.add_item(store_item['item'], quantity)
        self.remove_items(store_item['item'], quantity)
        return {'success': True, 'message': f"You bought {quantity}x {item_name} for {total_cost} points!"}

    def person_sells_item(self, seller, item_name, quantity=1):
        """
        Process a sale. Returns a dict with:
        - 'success': bool
        - 'message': str
        """
        seller_item = seller.retrieve_item(item_name)

        if seller_item is None:
            return {'success': False, 'message': f"You don't have any '{item_name}'"}

        if seller_item['quantity'] < quantity:
            return {'success': False, 'message': f"You don't have enough '{item_name}' to sell. You only have {seller_item['quantity']} available."}

        total_cost = seller_item['item'].cost * quantity
        if self.bank < total_cost:
            can_buy_quantity = self.bank // seller_item['item'].cost
            return {'success': False, 'message': f"The store doesn't have enough money to buy your items. The store only has {self.bank} out of {total_cost} points. The store can afford to buy up to {can_buy_quantity} of your '{item_name}(s)'"}

        self.bank -= total_cost
        seller.add_points(total_cost)
        self.add_items(seller_item['item'], quantity)
        seller.remove_item(seller_item['item'], quantity)
        return {'success': True, 'message': f"You sold {quantity}x {item_name} for {total_cost} points!"}

    def get_inventory_as_formatted_string(self):
        if not self.items:
            return f"{self.title} is currently out of stock."

        inventory_str = f"--- {self.title} Inventory ---\n"
        for store_item in self.items:
            item = store_item['item']
            quantity = store_item['quantity']
            inventory_str += f"{item.name} x{quantity} (Cost: {item.cost} points)  - {item.description}\n"
        return inventory_str

    def player_repopulates_store(self, player):
        """Allows a player to restock a store in exchange for points"""
