import json
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Import game classes
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gameThings import Player, Store, Item, Potion, Armour

# Load environment variables
load_dotenv()
TOKEN = os.getenv('DISCORD_BOT_TOKEN')

# Bot setup
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# In-memory storage for players and stores
players = {}  # {discord_user_id: Player}
stores = {}  # {store_type: Store}

# File paths for saving data
PLAYERS_DIR = r'C:\Python\TestDir\players'
STORES_DIR = r'C:\Python\TestDir\stores'


def allowed_channels(*channel_names):
    """Decorator to restrict command usage to specific channels."""

    async def predicate(ctx):
        if ctx.channel.name not in channel_names:
            channels_list = ', '.join(f'#{c}' for c in channel_names)
            await ctx.send(f"This command can only be used in: {channels_list}")
            return False
        return True

    return commands.check(predicate)


# ============ PLAYER PERSISTENCE ============

def save_player(user_id):
    """Save a single player to their own JSON file."""
    os.makedirs(PLAYERS_DIR, exist_ok=True)

    if user_id not in players:
        return

    player = players[user_id]
    file_path = os.path.join(PLAYERS_DIR, f'{user_id}.json')

    try:
        with open(file_path, 'w') as f:
            json.dump(player.create_json(), f, indent=2, default=str)
    except Exception as e:
        print(f"Error saving player {user_id}: {e}")


def load_players():
    """Load all players from individual JSON files."""
    global players
    if not os.path.exists(PLAYERS_DIR):
        print("No saved player data found. Starting fresh.")
        return

    for filename in os.listdir(PLAYERS_DIR):
        if filename.endswith('.json'):
            file_path = os.path.join(PLAYERS_DIR, filename)
            try:
                with open(file_path, 'r') as f:
                    player_data = json.load(f)

                user_id = int(filename.replace('.json', ''))

                # Reconstruct inventory items
                inventory = []
                for entry in player_data.get('inventory', []):
                    item_data = entry.get('item', {})

                    # Skip corrupted items (saved as strings instead of dicts)
                    if isinstance(item_data, str):
                        print(f"Warning: Skipping corrupted item in {filename}: {item_data[:50]}...")
                        continue

                    item_type = item_data.get('type', 'item')

                    if item_type == 'potion':
                        item = Potion.from_dict(item_data)
                    elif item_type == 'armour':
                        item = Armour.from_dict(item_data)
                    else:
                        item = Item.from_dict(item_data)

                    inventory.append({'item': item, 'quantity': entry.get('quantity', 1)})

                # Create player with reconstructed inventory
                players[user_id] = Player(
                    twitch_name=player_data.get('twitch_name'),
                    discord_name=player_data.get('discord_name'),
                    points=player_data.get('points', 100),
                    level=player_data.get('level', 0),
                    xp=player_data.get('xp', 0),
                    inventory=inventory
                )

                # Reconstruct equipment
                for slot, item_data in player_data.get('equipment', {}).items():
                    if item_data is not None:
                        item_type = item_data.get('type', 'item')
                        if item_type == 'potion':
                            item = Potion.from_dict(item_data)
                        elif item_type == 'armour':
                            item = Armour.from_dict(item_data)
                        else:
                            item = Item.from_dict(item_data)
                        players[user_id].equipment[slot] = item

                # Restore stats
                if 'stats' in player_data:
                    players[user_id].stats = player_data['stats']

            except Exception as e:
                print(f"Error loading player from {filename}: {e}")

    print(f"Loaded {len(players)} players.")


# ============ STORE PERSISTENCE ============

def save_store(store_key):
    """Save a single store to its own JSON file."""
    os.makedirs(STORES_DIR, exist_ok=True)

    if store_key not in stores:
        return

    store = stores[store_key]
    file_path = os.path.join(STORES_DIR, f'{store_key}.json')

    try:
        with open(file_path, 'w') as f:
            json.dump(store.create_json(), f, indent=2, default=str)
    except Exception as e:
        print(f"Error saving store {store_key}: {e}")


def load_stores():
    """Load all stores from individual JSON files."""
    global stores
    if not os.path.exists(STORES_DIR):
        print("No saved store data found. Creating default stores.")
        return False

    for filename in os.listdir(STORES_DIR):
        if filename.endswith('.json'):
            file_path = os.path.join(STORES_DIR, filename)
            try:
                with open(file_path, 'r') as f:
                    store_data = json.load(f)

                store_key = filename.replace('.json', '')
                stores[store_key] = Store.from_dict(store_data)
            except Exception as e:
                print(f"Error loading store from {filename}: {e}")

    print(f"Loaded {len(stores)} stores.")
    return len(stores) > 0


# ============ BOT EVENTS ============

@bot.event
async def on_ready():
    """Called when the bot is ready and connected."""
    print(f'{bot.user} has connected to Discord!')
    # Load saved data
    load_players()
    # Load stores or create defaults if none exist
    if not load_stores():
        print('Creating new stores')
        stores['general'] = Store('store_general', title="Starter General Store")
        stores['apothecary'] = Store('store_apothecary', title="My First Apothecary")
        stores['blacksmith'] = Store('store_blacksmith', title="Novice Gear")
        save_store('general')
        save_store('apothecary')
        save_store('blacksmith')
    print('Stores initialized!')


# ============ PLAYER COMMANDS ============

@bot.command(name='register')
@allowed_channels('admin-channel', 'profile-checks')
async def register(ctx):
    """Register a new player."""
    user_id = ctx.author.id
    if user_id in players:
        await ctx.send(f"You're already registered, {ctx.author.display_name}!")
        return

    # Create new player with their Discord name
    new_player = Player(discord_name=ctx.author.display_name, points=100, inventory=make_starter_inventory())
    players[user_id] = new_player
    save_player(user_id)
    await ctx.send(f"Welcome, {ctx.author.display_name}! You've been registered with 100 starting points.")


def make_starter_inventory():
    item_catalog = {}
    # Use absolute path relative to gameThings package
    json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gameThings', 'jsons',
                             'ExistingItems.json')
    try:
        with open(json_path, 'r') as items_file:
            item_catalog = json.load(items_file)
    except:
        print("Error loading item catalog. Starter inventory will be empty.")

    starter_items = [
        {"item": Armour.from_dict(item_catalog.get('leather_armor')), "quantity": 1},
        {"item": Armour.from_dict(item_catalog.get('leather_boots')), "quantity": 1},
        {"item": Item.from_dict(item_catalog.get('normal_clothes')), "quantity": 3},
        {"item": Item.from_dict(item_catalog.get('rations')), "quantity": 5},
        {"item": Potion.from_dict(item_catalog.get('health_potion')), "quantity": 3},
        {"item": Potion.from_dict(item_catalog.get('mana_potion')), "quantity": 1},
        {"item": Potion.from_dict(item_catalog.get('stamina_potion')), "quantity": 1}
    ]
    return starter_items


@bot.command(name='claimaccount')
@allowed_channels('claim-twitch-name')
async def claimaccount(ctx, twitch_name: str):
    """Claim your Twitch name for your player profile. Usage: !claimaccount <twitch_name>"""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return

    player = players[user_id]

    if player.twitch_name is not None:
        await ctx.send(
            f"You've already claimed the Twitch name '{player.twitch_name}'. Use `!unclaimaccount` to unclaim it first if you want to change it.")
        return

    # Check if twitch_name is already claimed by another player
    for pid, p in players.items():
        if p.twitch_name and p.twitch_name.lower() == twitch_name.lower() and pid != user_id:
            await ctx.send(
                f"The Twitch name '{twitch_name}' is already claimed by Discord user '{p.discord_name}' (ID: {pid}). If this is fraudulent, contact an admin.")
            return
    player.twitch_name = twitch_name
    save_player(user_id)
    await ctx.send(f"Your Twitch name has been set to '{twitch_name}'!")


@bot.command(name='unclaimaccount')
@allowed_channels('claim-twitch-name')
async def unclaimaccount(ctx):
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return
    player = players[user_id]
    player.twitch_name = None
    save_player(user_id)
    await ctx.send("Your Twitch name has been unclaimed. You can claim a new one")


@bot.command(name='forceunclaimname')
@allowed_channels('admin-channel')
async def forceunclaimname(ctx, member: discord.Member):
    """[Admin] Force unclaim a player's Twitch name. Usage: !forceunclaimname @user"""
    user_id = member.id
    if user_id not in players:
        await ctx.send(f"{member.display_name} is not registered!")
        return

    player = players[user_id]
    old_name = player.twitch_name
    player.twitch_name = None
    save_player(user_id)
    await ctx.send(
        f"Twitch name '{old_name}' has been removed from {member.display_name} (Discord: {player.discord_name}).")


@bot.command(name='lookuptwitchname')
@commands.has_permissions(administrator=True)
@allowed_channels('admin-channel')
async def lookuptwitchname(ctx, twitch_name: str):
    """[Admin] Look up who owns a Twitch name. Usage: !lookuptwitchname <twitch_name>"""
    for pid, p in players.items():
        if p.twitch_name and p.twitch_name.lower() == twitch_name.lower():
            await ctx.send(
                f"Twitch name '{twitch_name}' is claimed by Discord user '{p.discord_name}' (ID: {pid}, <@{pid}>)")
            return
    await ctx.send(f"Twitch name '{twitch_name}' is not claimed by anyone.")


@bot.command(name='stats')
@allowed_channels('admin-channel', 'profile-checks')
async def stats(ctx):
    """Show your player stats."""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return

    player = players[user_id]
    stats_msg = (
        f"**{player.twitch_name}'s Stats**\n"
        f"Points: {player.points}\n"
        f"Level: {player.level}\n"
        f"XP: {player.xp}"
    )
    await ctx.send(stats_msg)


@bot.command(name='inventory')
@allowed_channels('admin-channel', 'inventory-management')
async def inventory(ctx):
    """Show your inventory."""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return

    player = players[user_id]
    if not player.inventory:
        await ctx.send("Your inventory is empty.")
        return

    inv_msg = f"**{player.twitch_name}'s Inventory**\n"
    for entry in player.inventory:
        inv_msg += f"- {entry['quantity']}x {entry['item'].name}\n"
    await ctx.send(inv_msg)


@bot.command(name='equipment')
@allowed_channels('admin-channel', 'inventory-management')
async def equipment(ctx):
    """Show your equipped items."""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return

    player = players[user_id]
    equip_msg = f"**{player.twitch_name}'s Equipment**\n"
    for slot, item in player.equipment.items():
        item_name = item.name if item else "Empty"
        equip_msg += f"- {slot}: {item_name}\n"
    await ctx.send(equip_msg)


# ============ STORE COMMANDS ============

@bot.command(name='liststores')
@allowed_channels('admin-channel', 'store')
async def liststores(ctx):
    """List available stores."""
    store_list = ""
    found_stores = False
    for store in stores.values():
        found_stores = True
        store_list += f"{store.title}, "
    if found_stores: store_list = store_list.rstrip(', ')

    await ctx.send(f"Available stores: {store_list}")


@bot.command(name='storeinventory')
@allowed_channels('admin-channel', 'store')
async def store(ctx, store_name: str = "Starter General Store"):
    """Show store inventory. Usage: !storeinventory [store_name]"""
    store_to_list = None
    for s in stores.values():
        if s.title == store_name:
            store_to_list = s
            break

    if not store_to_list:
        await ctx.send(f"Store '{store_name}' not found. Use `!liststores` to see available stores.")
        return

    store_inv = store_to_list.get_inventory_as_formatted_string()
    await ctx.send(store_inv)


@bot.command(name='buy')
@allowed_channels('admin-channel', 'inventory-management', 'store')
async def buy(ctx, store_name: str = "Starter General Store", item_name: str = "", quantity: int = 1):
    """Buy an item from a store. Usage: !buy <store_name> <item_name> [quantity]"""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return

    if not item_name:
        await ctx.send("Please specify an item name. Usage: `!buy \"Store Name\" \"Item Name\" [quantity]`")
        return

    player = players[user_id]
    store_to_buy_from = None
    for s in stores.values():
        if s.title == store_name:
            store_to_buy_from = s
            break

    if not store_to_buy_from:
        await ctx.send(f"Store '{store_name}' not found. Use `!liststores` to see available stores.")
        return

    result = store_to_buy_from.person_buys_item(player, item_name, quantity)
    save_player(user_id)  # Save player data after purchase
    # Find store key and save
    for key, s in stores.items():
        if s.title == store_name:
            save_store(key)
            break
    await ctx.send(result['message'])


@bot.command(name='sell')
@allowed_channels('admin-channel', 'inventory-management', 'store')
async def sell(ctx, store_name: str = "Starter General Store", item_name: str = "", quantity: int = 1):
    """Sell an item to the general store. Usage: !sell <item_name> [quantity]"""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return

    if not item_name:
        await ctx.send("Please specify an item name. Usage: `!buy \"Store Name\" \"Item Name\" [quantity]`")
        return

    store_to_sell_to = None
    for s in stores.values():
        if s.title == store_name:
            store_to_sell_to = s
            break

    if not store_to_sell_to:
        await ctx.send(f"Store '{store_name}' not found. Use `!liststores` to see available stores.")
        return

    player = players[user_id]

    result = store_to_sell_to.person_sells_item(player, item_name, quantity)
    save_player(user_id)  # Save player data after sale
    # Find store key and save
    for key, s in stores.items():
        if s.title == store_name:
            save_store(key)
            break
    await ctx.send(result['message'])


# ============ EQUIP COMMANDS ============

@bot.command(name='equipitem')
@allowed_channels('admin-channel', 'inventory-management')
async def equipitem(ctx, *, item_name: str):
    """Equip an item from your inventory. Usage: !equip <item_name>"""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return

    player = players[user_id]

    # Find item in inventory
    inv_entry = player.retrieve_item(item_name)
    if not inv_entry:
        await ctx.send(f"You don't have '{item_name}' in your inventory.")
        return

    item = inv_entry['item']
    result = player.equip_item(item)
    await ctx.send(result['message'])


@bot.command(name='unequipitem')
@allowed_channels('admin-channel', 'inventory-management')
async def unequipitem(ctx, slot: str):
    """Unequip an item from a slot. Usage: !unequip <slot>"""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return

    player = players[user_id]
    result = player.unequip_item(slot)
    await ctx.send(result['message'])


@bot.command(name='rerollstore')
@allowed_channels('admin-channel', 'store')
async def rerollstore(ctx, store_title: str = 'Starter General Store'):
    """Reroll a store's inventory for 250 points. Usage: !rerollstore [store_title]"""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return
    player = players[user_id]
    if player.points < 250:
        await ctx.send("You don't have enough points to reroll the store. You need 250 points.")
        return

    # Find store by title
    found_key = None
    for key, store_obj in stores.items():
        if store_obj.title == store_title:
            found_key = key
            break

    if not found_key:
        await ctx.send(
            f"Store '{store_title}' not found. Available stores: {', '.join(s.title for s in stores.values())}")
        return

    # Deduct points and reroll the store
    player.points -= 250
    old_store = stores[found_key]
    stores[found_key] = Store(old_store.store_type, title=store_title)
    save_player(user_id)
    save_store(found_key)
    await ctx.send(f"Store '{store_title}' has been rerolled! You now have {player.points} points.")


@bot.command(name='fundstore')
@allowed_channels('admin-channel', 'store')
async def fundstore(ctx, store_title: str = "New Custom Store Placeholder Text", store_type: str = 'store_general'):
    """Fund a new store with 1000 points. Usage: !fundstore [store_title]"""
    user_id = ctx.author.id
    if user_id not in players:
        await ctx.send("You're not registered! Use `!register` first.")
        return
    player = players[user_id]

    if store_title == "New Custom Store Placeholder Text":
        store_title = f"{user_id}'s Custom Store"

    if player.points < 1000:
        await ctx.send("You don't have enough points to fund a new store. You need 1000 points.")
        return

    if not store_type.startswith('store_'):
        store_type = f"store_{store_type}"
    # Check if store title already exists
    for store_obj in stores.values():
        if store_obj.title == store_title:
            await ctx.send(f"A store with the title '{store_title}' already exists. Please choose a different title.")
            return

    # Deduct points and create the new store
    player.points -= 500
    clean = ''.join(c for c in store_title if c.isalnum())
    new_store_key = f"custom_store_{clean}_{user_id}"
    stores[new_store_key] = Store(store_type=store_type, title=store_title, founder=user_id)
    save_player(user_id)
    save_store(new_store_key)
    await ctx.send(f"New store '{store_title}' has been created! You now have {player.points} points.")


# ============ ADMIN COMMANDS ============

@bot.command(name='giveitem')
@commands.has_permissions(administrator=True)
@allowed_channels('admin-channel')
async def giveitem(ctx, member: discord.Member, item_name: str, quantity: int = 1):
    """[Admin] Give an item to a player. Usage: !give @user <item_name> [quantity]"""
    user_id = member.id
    if user_id not in players:
        await ctx.send(f"{member.display_name} is not registered!")
        return

    # Find item in any store
    item = None
    for store in stores.values():
        found = store.find_item(item_name)
        if found:
            item = found['item']
            break

    if not item:
        await ctx.send(f"Item '{item_name}' not found in any store catalog.")
        return

    players[user_id].add_item(item, quantity)
    await ctx.send(f"Gave {quantity}x {item_name} to {member.display_name}!")


@bot.command(name='givepoints')
@commands.has_permissions(administrator=True)
@allowed_channels('admin-channel')
async def givepoints(ctx, member: discord.Member, amount: int):
    """[Admin] Give points to a player. Usage: !givepoints @user <amount>"""
    user_id = member.id
    if user_id not in players:
        await ctx.send(f"{member.display_name} is not registered!")
        return

    players[user_id].add_points(amount)
    save_player(user_id)
    await ctx.send(f"Gave {amount} points to {member.display_name}! They now have {players[user_id].points} points.")


@bot.command(name='resetplayer')
@commands.has_permissions(administrator=True)
@allowed_channels('admin-channel')
async def resetplayer(ctx, member: discord.Member):
    """[Admin] Reset a player's data. Usage: !resetplayer @user"""
    user_id = member.id
    if user_id not in players:
        await ctx.send(f"{member.display_name} is not registered!")
        return

    players[user_id] = Player(member.display_name, points=100)
    await ctx.send(f"{member.display_name}'s data has been reset.")


@bot.command(name='restockallstores')
@commands.has_permissions(administrator=True)
@allowed_channels('admin-channel', 'store')
async def restockstores(ctx):
    """[Admin] Restock all stores with fresh inventory."""
    for key, store_obj in stores.items():
        stores[key] = Store(store_obj.store_type, title=store_obj.title)
        save_store(key)
    await ctx.send("All stores have been restocked!")


# Moderator-level commands (kick/ban permissions or specific role)
@bot.command(name='viewplayer')
@commands.has_permissions(administrator=True, moderate_members=True)
@allowed_channels('admin-channel')
async def viewplayer(ctx, member: discord.Member):
    """[Mod] View another player's stats. Usage: !viewplayer @user"""
    user_id = member.id
    if user_id not in players:
        await ctx.send(f"{member.display_name} is not registered!")
        return

    player = players[user_id]
    stats_msg = (
        f"**{player.twitch_name}'s Stats**\n"
        f"Points: {player.points}\n"
        f"Level: {player.level}\n"
        f"XP: {player.xp}\n"
        f"Inventory: {len(player.inventory)} items"
    )
    await ctx.send(stats_msg)


# Error handler for permission errors
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("You don't have permission to use this command.")
    elif isinstance(error, commands.MissingAnyRole):
        await ctx.send("You don't have the required role to use this command.")
    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("Could not find that member.")
    else:
        raise error


# ============ RUN THE BOT ============

if __name__ == '__main__':
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("Error: DISCORD_TOKEN not found in environment variables.")
