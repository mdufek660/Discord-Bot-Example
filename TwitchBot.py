import os
from dotenv import load_dotenv
from twitchio.ext import commands

# Load environment variables from .env file
load_dotenv()

class Bot(commands.Bot):

    def __init__(self):
        super().__init__(
            token=os.environ['TMI_TOKEN'],
            prefix='!',
            initial_channels=[os.environ['CHANNEL']]
        )

    async def event_ready(self):
        """Called once when the bot goes online."""
        print(f'Logged in as | {self.nick}')
        print(f'User id is | {self.user_id}')

    async def event_message(self, message):
        """Runs every time a message is sent in chat."""
        # Ignore messages from the bot itself
        if message.echo:
            return

        # Print the message to console
        print(f'{message.author.name}: {message.content}')

        # Handle commands
        await self.handle_commands(message)

    @commands.command()
    async def hello(self, ctx: commands.Context):
        """Simple command that responds with a greeting."""
        await ctx.send(f'Hello {ctx.author.name}!')

    @commands.command()
    async def ping(self, ctx: commands.Context):
        """Responds with pong to test if the bot is working."""
        await ctx.send('Pong!')


if __name__ == '__main__':
    bot = Bot()
    bot.run()
