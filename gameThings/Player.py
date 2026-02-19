from .Person import Person
from .Item import Item


class Player(Person):
    LEVEL_UP_THRESHOLDS = [0, 100, 250, 500, 750, 1000, 1500, 2000, 2500, 3000, 4000]

    def __init__(self, twitch_name=None, points=0, level=0, xp=0, discord_name=None, inventory=None):
        super().__init__(inventory)
        self.twitch_name = twitch_name
        self.points = points
        self.level = level
        self.xp = xp
        self.discord_name = discord_name

    def create_json(self):
        data = super().create_json()
        data.update({
            'twitch_name': self.twitch_name,
            'points': self.points,
            'level': self.level,
            'xp': self.xp,
            'discord_name': self.discord_name
        })
        return data

    def set_discord_username(self, name):
        self.discord_name = name
        self.create_json()

    def add_points(self, points):
        self.points += points

    def add_xp(self, xp):
        self.xp += xp
        self.level = 0
        while self.level < len(self.LEVEL_UP_THRESHOLDS) and self.xp >= self.LEVEL_UP_THRESHOLDS[self.level]:
            self.level += 1


item1 = Item("Sword", 50, False, "A regular, uninteresting sword.")
item2 = Item("Potion", 10, True, "A potion of healing")
item3 = Item("Ration", 5, True, "Enough supplies for a day")

person1 = Player("Mike", 100, 0, 0)
person2 = Player("Ai", 100)

try:
    print(person1.create_json())
    person1.set_discord_username("lifepig12123")
    person1.print_inventory()

    person1.use_item("Potion", 2)
    person1.use_item("Sword", 1)
    person1.print_inventory()

    print(person1.create_json())
except Exception as e:
    print(f"An error occurred: {e}")

print(person2.create_json())

person2.print_inventory()
