import discord
from discord.ext import commands
import aiosqlite
import random
from datetime import datetime, timedelta
from config import Config

class Economy(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db_path = Config.DB_PATH

    async def get_balance(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT balance, bank FROM economy WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return row
                else:
                    await db.execute("INSERT INTO economy (user_id) VALUES (?)", (user_id,))
                    await db.commit()
                    return (0, 0)

    @commands.hybrid_command(name="balance", aliases=["bal", "money"])
    async def balance(self, ctx: commands.Context, member: discord.Member = None):
        """Check your or someone else's balance"""
        target = member or ctx.author
        wallet, bank = await self.get_balance(target.id)

        embed = discord.Embed(
            title=f"{target.display_name}'s Balance",
            color=discord.Color.gold()
        )
        embed.add_field(name="Wallet", value=f"🪙 {wallet:,}")
        embed.add_field(name="Bank", value=f"🏦 {bank:,}")
        embed.add_field(name="Total", value=f"💰 {wallet + bank:,}")
        embed.set_thumbnail(url=target.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="daily")
    async def daily(self, ctx: commands.Context):
        """Claim your daily reward"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT daily_timestamp FROM economy WHERE user_id = ?", (ctx.author.id,)) as cursor:
                row = await cursor.fetchone()

                if row and row[0]:
                    last = datetime.fromisoformat(row[0])
                    if datetime.now() - last < timedelta(days=1):
                        remaining = timedelta(days=1) - (datetime.now() - last)
                        return await ctx.send(f"Come back in {remaining.seconds // 3600}h {(remaining.seconds // 60) % 60}m.", delete_after=10)

            await db.execute(
                "INSERT INTO economy (user_id, balance, daily_timestamp) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET balance = balance + ?, daily_timestamp = ?",
                (ctx.author.id, Config.DAILY_REWARD, datetime.now().isoformat(), 
                 Config.DAILY_REWARD, datetime.now().isoformat())
            )
            await db.commit()

        embed = discord.Embed(
            title="Daily Reward Claimed!",
            description=f"You received 🪙 {Config.DAILY_REWARD}!",
            color=discord.Color.green()
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="work")
    async def work(self, ctx: commands.Context):
        """Work for some coins"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT work_timestamp FROM economy WHERE user_id = ?", (ctx.author.id,)) as cursor:
                row = await cursor.fetchone()

                if row and row[0]:
                    last = datetime.fromisoformat(row[0])
                    if datetime.now() - last < timedelta(hours=1):
                        remaining = timedelta(hours=1) - (datetime.now() - last)
                        return await ctx.send(f"Come back in {remaining.seconds // 60}m.", delete_after=10)

            earnings = random.randint(Config.WORK_MIN, Config.WORK_MAX)
            jobs = ["programmer", "chef", "mechanic", "artist", "writer", "hacker"]
            job = random.choice(jobs)

            await db.execute(
                "INSERT INTO economy (user_id, balance, work_timestamp) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET balance = balance + ?, work_timestamp = ?",
                (ctx.author.id, earnings, datetime.now().isoformat(), 
                 earnings, datetime.now().isoformat())
            )
            await db.commit()

        embed = discord.Embed(
            title="Work Complete!",
            description=f"You worked as a {job} and earned 🪙 {earnings}!",
            color=discord.Color.green()
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="deposit", aliases=["dep"])
    async def deposit(self, ctx: commands.Context, amount: int):
        """Deposit money to your bank"""
        if amount <= 0:
            return await ctx.send("Amount must be positive.", delete_after=10)

        wallet, bank = await self.get_balance(ctx.author.id)
        if amount > wallet:
            return await ctx.send("You don't have that much in your wallet!", delete_after=10)

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE economy SET balance = balance - ?, bank = bank + ? WHERE user_id = ?",
                (amount, amount, ctx.author.id)
            )
            await db.commit()

        await ctx.send(f"Deposited 🪙 {amount:,} to your bank.", delete_after=5)

    @commands.hybrid_command(name="withdraw", aliases=["with"])
    async def withdraw(self, ctx: commands.Context, amount: int):
        """Withdraw money from your bank"""
        if amount <= 0:
            return await ctx.send("Amount must be positive.", delete_after=10)

        wallet, bank = await self.get_balance(ctx.author.id)
        if amount > bank:
            return await ctx.send("You don't have that much in your bank!", delete_after=10)

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE economy SET balance = balance + ?, bank = bank - ? WHERE user_id = ?",
                (amount, amount, ctx.author.id)
            )
            await db.commit()

        await ctx.send(f"Withdrew 🪙 {amount:,} from your bank.", delete_after=5)

    @commands.hybrid_command(name="gamble")
    async def gamble(self, ctx: commands.Context, amount: int):
        """Gamble your money (50/50 chance)"""
        if amount <= 0:
            return await ctx.send("Amount must be positive.", delete_after=10)

        wallet, _ = await self.get_balance(ctx.author.id)
        if amount > wallet:
            return await ctx.send("You don't have enough money!", delete_after=10)

        if random.choice([True, False]):
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("UPDATE economy SET balance = balance + ? WHERE user_id = ?", (amount, ctx.author.id))
                await db.commit()
            await ctx.send(f"🎰 You won 🪙 {amount:,}!", delete_after=5)
        else:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("UPDATE economy SET balance = balance - ? WHERE user_id = ?", (amount, ctx.author.id))
                await db.commit()
            await ctx.send(f"🎰 You lost 🪙 {amount:,}!", delete_after=5)

    @commands.hybrid_command(name="leaderboard", aliases=["lb"])
    async def leaderboard(self, ctx: commands.Context):
        """Show the richest users"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT user_id, balance + bank as total FROM economy ORDER BY total DESC LIMIT 10"
            ) as cursor:
                rows = await cursor.fetchall()

        embed = discord.Embed(
            title="🏆 Richest Users",
            color=discord.Color.gold()
        )

        for i, (user_id, total) in enumerate(rows, 1):
            user = self.bot.get_user(user_id)
            name = user.display_name if user else f"Unknown ({user_id})"
            embed.add_field(name=f"{i}. {name}", value=f"🪙 {total:,}", inline=False)

        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Economy(bot))
