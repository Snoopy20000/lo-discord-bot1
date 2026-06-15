import discord
from discord.ext import commands
import random
import aiohttp

class Fun(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.eight_ball = [
            "It is certain.", "It is decidedly so.", "Without a doubt.",
            "Yes definitely.", "You may rely on it.", "As I see it, yes.",
            "Most likely.", "Outlook good.", "Yes.", "Signs point to yes.",
            "Reply hazy, try again.", "Ask again later.", "Better not tell you now.",
            "Cannot predict now.", "Concentrate and ask again.", "Don't count on it.",
            "My reply is no.", "My sources say no.", "Outlook not so good.",
            "Very doubtful."
        ]

    @commands.hybrid_command(name="roll")
    async def roll(self, ctx: commands.Context, dice: str = "1d6"):
        """Roll dice (format: XdY)"""
        try:
            count, sides = map(int, dice.lower().split('d'))
            if count > 100 or sides > 1000:
                return await ctx.send("Max 100 dice, 1000 sides.", delete_after=10)

            rolls = [random.randint(1, sides) for _ in range(count)]
            total = sum(rolls)

            embed = discord.Embed(
                title="🎲 Dice Roll",
                description=f"**{dice}**: {rolls}
**Total**: {total}",
                color=discord.Color.purple()
            )
            await ctx.send(embed=embed)
        except:
            await ctx.send("Format: `XdY` (e.g., `2d6`, `1d20`)", delete_after=10)

    @commands.hybrid_command(name="8ball")
    async def eightball(self, ctx: commands.Context, *, question: str):
        """Ask the magic 8-ball"""
        embed = discord.Embed(
            title="🎱 Magic 8-Ball",
            description=f"**Question**: {question}
**Answer**: {random.choice(self.eight_ball)}",
            color=discord.Color.purple()
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="coinflip", aliases=["flip"])
    async def coinflip(self, ctx: commands.Context):
        """Flip a coin"""
        result = random.choice(["Heads", "Tails"])
        embed = discord.Embed(
            title="🪙 Coin Flip",
            description=f"Result: **{result}**",
            color=discord.Color.gold()
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="meme")
    async def meme(self, ctx: commands.Context):
        """Get a random meme"""
        async with aiohttp.ClientSession() as session:
            async with session.get("https://meme-api.com/gimme") as resp:
                data = await resp.json()

        embed = discord.Embed(
            title=data["title"],
            url=data["postLink"],
            color=discord.Color.random()
        )
        embed.set_image(url=data["url"])
        embed.set_footer(text=f"👍 {data['ups']} | r/{data['subreddit']}")
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="joke")
    async def joke(self, ctx: commands.Context):
        """Get a random joke"""
        async with aiohttp.ClientSession() as session:
            async with session.get("https://v2.jokeapi.dev/joke/Any?type=single") as resp:
                data = await resp.json()

        embed = discord.Embed(
            title="😂 Joke",
            description=data["joke"],
            color=discord.Color.yellow()
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="avatar")
    async def avatar(self, ctx: commands.Context, member: discord.Member = None):
        """Get someone's avatar"""
        target = member or ctx.author
        embed = discord.Embed(title=f"{target.display_name}'s Avatar")
        embed.set_image(url=target.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="poll")
    async def poll(self, ctx: commands.Context, question: str, *options):
        """Create a poll (max 10 options)"""
        if len(options) < 2:
            return await ctx.send("Need at least 2 options!", delete_after=10)
        if len(options) > 10:
            return await ctx.send("Max 10 options!", delete_after=10)

        emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        description = ""
        for i, option in enumerate(options):
            description += f"{emojis[i]} {option}
"

        embed = discord.Embed(
            title=f"📊 Poll: {question}",
            description=description,
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"Poll by {ctx.author.display_name}")

        msg = await ctx.send(embed=embed)
        for i in range(len(options)):
            await msg.add_reaction(emojis[i])

async def setup(bot):
    await bot.add_cog(Fun(bot))
