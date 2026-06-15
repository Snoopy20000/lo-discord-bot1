import discord
from discord.ext import commands
import asyncio
import os
import logging
import threading
from config import Config
from web.dashboard import create_app
from utils.database import Database

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)

class LOBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(
            command_prefix=commands.when_mentioned_or(Config.PREFIX),
            intents=intents,
            case_insensitive=True,
            help_command=None
        )

    async def setup_hook(self):
        # Initialize database tables
        db = Database()
        await db.init_tables()
        print("Database initialized")

        # Load cogs
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py") and not filename.startswith("_"):
                await self.load_extension(f"cogs.{filename[:-3]}")
                print(f"Loaded cog: {filename[:-3]}")

        # Sync slash commands
        try:
            synced = await self.tree.sync()
            print(f"Synced {len(synced)} slash commands")
        except Exception as e:
            print(f"Failed to sync commands: {e}")

    async def on_ready(self):
        print(f"Logged in as {self.user} (ID: {self.user.id})")
        print(f"Connected to {len(self.guilds)} guilds")
        print(f"Latency: {round(self.latency * 1000)}ms")
        print(f"Dashboard: http://{Config.WEB_HOST}:{Config.WEB_PORT}")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.listening,
                name="your commands | /help"
            )
        )

    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            return
        elif isinstance(error, commands.MissingPermissions):
            embed = discord.Embed(
                title="Missing Permissions",
                description=f"You need `{error.missing_permissions[0]}` to use this command.",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed, delete_after=10)
        elif isinstance(error, commands.MissingRequiredArgument):
            embed = discord.Embed(
                title="Missing Argument",
                description=f"Please provide: `{error.param.name}`",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed, delete_after=10)
        elif isinstance(error, commands.BadArgument):
            embed = discord.Embed(
                title="Invalid Argument",
                description=str(error),
                color=discord.Color.red()
            )
            await ctx.send(embed=embed, delete_after=10)
        else:
            print(f"Unhandled error: {error}")
            embed = discord.Embed(
                title="Error",
                description="An unexpected error occurred.",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed, delete_after=10)

bot = LOBot()

@bot.command()
@commands.is_owner()
async def sync(ctx):
    synced = await bot.tree.sync()
    await ctx.send(f"Synced {len(synced)} commands globally.")

@bot.command()
@commands.is_owner()
async def reload(ctx, cog: str):
    try:
        await bot.reload_extension(f"cogs.{cog}")
        await ctx.send(f"Reloaded `{cog}` successfully.")
    except Exception as e:
        await ctx.send(f"Failed to reload `{cog}`: {e}")

@bot.command()
@commands.is_owner()
async def load(ctx, cog: str):
    try:
        await bot.load_extension(f"cogs.{cog}")
        await ctx.send(f"Loaded `{cog}` successfully.")
    except Exception as e:
        await ctx.send(f"Failed to load `{cog}`: {e}")

@bot.command()
@commands.is_owner()
async def unload(ctx, cog: str):
    try:
        await bot.unload_extension(f"cogs.{cog}")
        await ctx.send(f"Unloaded `{cog}` successfully.")
    except Exception as e:
        await ctx.send(f"Failed to unload `{cog}`: {e}")

@bot.command()
@commands.is_owner()
async def shutdown(ctx):
    await ctx.send("Shutting down...")
    await bot.close()

def run_web_dashboard():
    app = create_app()
    app.run(host=Config.WEB_HOST, port=Config.WEB_PORT, debug=False, use_reloader=False)

async def main():
    # Start web dashboard in background thread
    web_thread = threading.Thread(target=run_web_dashboard, daemon=True)
    web_thread.start()
    print(f"Web dashboard started at http://{Config.WEB_HOST}:{Config.WEB_PORT}")

    async with bot:
        await bot.start(Config.TOKEN)

if __name__ == "__main__":
    asyncio.run(main())
