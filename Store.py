import random
import Item as it
from Player import Player


class Store:
    def __init__(self):
        self.items = []
        self.populate_store_inventory()
        self.bank = 10000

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

    def stock_item_chance(self, item, quantity=1, chance=1.0):
        if random.random() <= chance:
            self.add_items(item, quantity)

    def populate_store_inventory(self):
        self.items = []
        self.stock_item_chance(it.Item("Health Potion", 50, True, "Restores 50 HP"), random.randint(5, 10))
        self.stock_item_chance(it.Item("Mana Potion", 75, True, "Restores 50 MP"), 2)
        self.stock_item_chance(it.Item("Mana Potion", 75, True, "Restores 50 MP"), 1, 0.1)
        self.stock_item_chance(it.Item("Supplies", 25, True, "A day's worth of food, heals 10 HP and 10 MP"), 10)
        self.stock_item_chance(it.Item("Sword", 200, False, "A basic sword with no special properties"), 2, 0.5)
        self.stock_item_chance(it.Item("Shield", 100, False, "A basic shield with no special properties"), 2, 0.33)
        self.stock_item_chance(it.Item("Tent", 400, False, "Shelter from the elements"), 3, 0.15)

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
        seller.remove_items(seller_item['item'], quantity)
