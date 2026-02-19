import os
from dotenv import load_dotenv
from botThings.DiscordBot import bot

# Load environment variables
load_dotenv()
TOKEN = os.getenv('DISCORD_BOT_TOKEN')

def main():
    if TOKEN:
        print("Starting Discord bot...")
        bot.run(TOKEN)
    else:
        print("Error: DISCORD_TOKEN not found in .env file")

if __name__ == '__main__':
    main()
