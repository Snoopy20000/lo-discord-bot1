import discord
from discord.ext import commands
import aiosqlite
import random
from datetime import datetime, timedelta
from config import Config

class Leveling(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.cooldowns = {}

    def get_xp_for_level(self, level: int):
        return 5 * (level ** 2) + 50 * level + 100

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return

        user_id = message.author.id
        now = datetime.now()

        if user_id in self.cooldowns:
            if now - self.cooldowns[user_id] < timedelta(seconds=Config.XP_COOLDOWN):
                return

        self.cooldowns[user_id] = now

        xp_gain = random.randint(Config.XP_MIN, Config.XP_MAX)

        async with aiosqlite.connect(Config.DB_PATH) as db:
            async with db.execute("SELECT xp, level FROM levels WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()

            if not row:
                await db.execute(
                    "INSERT INTO levels (user_id, xp, messages) VALUES (?, ?, 1)",
                    (user_id, xp_gain)
                )
                await db.commit()
                return

            current_xp, current_level = row
            new_xp = current_xp + xp_gain
            xp_needed = self.get_xp_for_level(current_level)

            leveled_up = False
            new_level = current_level

            while new_xp >= xp_needed:
                new_xp -= xp_needed
                new_level += 1
                xp_needed = self.get_xp_for_level(new_level)
                leveled_up = True

            await db.execute(
                "UPDATE levels SET xp = ?, level = ?, messages = messages + 1 WHERE user_id = ?",
                (new_xp, new_level, user_id)
            )
            await db.commit()

            if leveled_up:
                embed = discord.Embed(
                    title="Level Up! 🎉",
                    description=f"{message.author.mention} reached level **{new_level}**!",
                    color=discord.Color.green()
                )
                await message.channel.send(embed=embed, delete_after=15)

    @commands.hybrid_command(name="rank")
    async def rank(self, ctx: commands.Context, member: discord.Member = None):
        """Check your or someone else's rank"""
        target = member or ctx.author

        async with aiosqlite.connect(Config.DB_PATH) as db:
            async with db.execute(
                "SELECT xp, level, messages FROM levels WHERE user_id = ?", (target.id,)
            ) as cursor:
                row = await cursor.fetchone()

            if not row:
                return await ctx.send("No data found. Start chatting!", delete_after=10)

            xp, level, messages = row
            xp_needed = self.get_xp_for_level(level)

            async with db.execute(
                "SELECT COUNT(*) FROM levels WHERE (level > ?) OR (level = ? AND xp > ?)",
                (level, level, xp)
            ) as cursor:
                rank = (await cursor.fetchone())[0] + 1

        embed = discord.Embed(
            title=f"{target.display_name}'s Rank",
            color=discord.Color.blue()
        )
        embed.add_field(name="Rank", value=f"#{rank}")
        embed.add_field(name="Level", value=level)
        embed.add_field(name="XP", value=f"{xp}/{xp_needed}")
        embed.add_field(name="Messages", value=messages)
        embed.set_thumbnail(url=target.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="levelboard", aliases=["lb"])
    async def levelboard(self, ctx: commands.Context):
        """Show the top leveled users"""
        async with aiosqlite.connect(Config.DB_PATH) as db:
            async with db.execute(
                "SELECT user_id, level, xp FROM levels ORDER BY level DESC, xp DESC LIMIT 10"
            ) as cursor:
                rows = await cursor.fetchall()

        embed = discord.Embed(
            title="🏆 Level Leaderboard",
            color=discord.Color.blue()
        )

        for i, (user_id, level, xp) in enumerate(rows, 1):
            user = self.bot.get_user(user_id)
            name = user.display_name if user else f"Unknown ({user_id})"
            embed.add_field(name=f"{i}. {name}", value=f"Level {level} | {xp} XP", inline=False)

        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Leveling(bot))
