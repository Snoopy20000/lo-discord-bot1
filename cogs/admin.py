import discord
from discord.ext import commands
import asyncio

class Admin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name="eval")
    @commands.is_owner()
    async def eval_cmd(self, ctx: commands.Context, *, code: str):
        """Evaluate Python code (Owner only)"""
        import io
        import contextlib

        code = code.strip("` ")

        local_vars = {
            "bot": self.bot,
            "ctx": ctx,
            "discord": discord,
            "commands": commands
        }

        stdout = io.StringIO()
        try:
            with contextlib.redirect_stdout(stdout):
                exec(f"async def __eval():
" + "
".join(f"    {line}" for line in code.split("
")), local_vars)
                result = await local_vars["__eval"]()

            output = stdout.getvalue()
            if result:
                output += str(result)

            if len(output) > 1990:
                output = output[:1990] + "..."

            embed = discord.Embed(
                title="Eval Result",
                description=f"```py
{output}
```",
                color=discord.Color.green()
            )
            await ctx.send(embed=embed)
        except Exception as e:
            embed = discord.Embed(
                title="Eval Error",
                description=f"```py
{e}
```",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)

    @commands.hybrid_command(name="status")
    @commands.is_owner()
    async def status(self, ctx: commands.Context, *, text: str):
        """Set bot status"""
        await self.bot.change_presence(activity=discord.Activity(type=discord.ActivityType.playing, name=text))
        await ctx.send(f"Status updated to: {text}", delete_after=5)

    @commands.hybrid_command(name="announce")
    @commands.has_permissions(administrator=True)
    async def announce(self, ctx: commands.Context, channel: discord.TextChannel, *, message: str):
        """Send an announcement to a channel"""
        embed = discord.Embed(
            title="📢 Announcement",
            description=message,
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"By {ctx.author.display_name}")
        await channel.send(embed=embed)
        await ctx.send("Announcement sent!", delete_after=5)

async def setup(bot):
    await bot.add_cog(Admin(bot))
