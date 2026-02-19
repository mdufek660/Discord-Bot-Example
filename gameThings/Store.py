import random, json
from .Item import Item
from .Potion import Potion
from .Armour import Armour
from .Player import Player


class Store:
    def __init__(self, store_type="general store", title="Generic Store"):
        self.items = []
        self.populate_store_inventory(store_type)
        self.bank = 10000
        self.store_type = store_type
        self.title = title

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
            with open('gameThings/jsons/LootTables.json', 'r') as loot_file:
                loot_data = json.load(loot_file)
        except:
            print("Error loading loot tables. Store inventory will be empty.")

        item_catalog = {}
        try:
            with open('gameThings/jsons/ExistingItems.json', 'r') as items_file:
                item_catalog = json.load(items_file)
        except:
            print("Error loading item catalog. Store inventory will be empty.")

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
        if not isinstance(buyer, Player):
            print("Only players can buy items from the store.")
            return
        store_item = self.find_item(item_name)
        if store_item is None:
            print(f"Item '{item_name}' not found in store.")
            return

        if store_item['quantity'] < quantity:
            print(f"Not enough '{item_name}' in stock. Only {store_item['quantity']} available.")
            return

        total_cost = store_item['item'].cost * quantity
        if buyer.points < total_cost:
            print(
                f"You are a broke peasant, you only have {buyer.points} points, you need {total_cost} points. Get a job")
            return

        buyer.add_points(-total_cost)
        self.bank += total_cost
        buyer.add_item(store_item['item'], quantity)
        self.remove_items(store_item['item'], quantity)

    def person_sells_item(self, seller, item_name, quantity=1):
        seller_item = seller.retrieve_item(item_name)

        if seller_item is None:
            print(f"You don't have any '{item_name}'")
            return
        if seller_item['quantity'] < quantity:
            print(f"You don't have enough '{item_name}' to sell. You only have {seller_item['quantity']} available.")
            return

        total_cost = seller_item['item'].cost * quantity
        if self.bank < total_cost:
            print(
                f"The store doesn't have enough money to buy your items. The store only has {self.bank} out of {total_cost} points.")
            can_buy_quantity = self.bank // seller_item['item'].cost
            print(f"The store can afford to buy up to {can_buy_quantity} of your '{item_name}(s)'")
            return

        self.bank -= total_cost
        seller.add_points(total_cost)
        self.add_items(seller_item['item'], quantity)
        seller.remove_item(seller_item['item'], quantity)

    def get_inventory_as_formatted_string(self):
        if not self.items:
            return f"{self.title} is currently out of stock."

        inventory_str = f"--- {self.title} Inventory ---\n"
        for store_item in self.items:
            item = store_item['item']
            quantity = store_item['quantity']
            inventory_str += f"{item.name} x{quantity} (Cost: {item.cost} points)  - {item.description}\n"
        return inventory_str
