import discord
from discord.ext import commands
import datetime

class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name="userinfo")
    async def userinfo(self, ctx: commands.Context, member: discord.Member = None):
        """Get info about a user"""
        target = member or ctx.author

        roles = [role.mention for role in target.roles if role != ctx.guild.default_role]
        roles = ", ".join(roles) if roles else "None"

        embed = discord.Embed(
            title=f"{target.display_name}'s Info",
            color=target.color if target.color != discord.Color.default() else discord.Color.blue()
        )
        embed.set_thumbnail(url=target.display_avatar.url)
        embed.add_field(name="ID", value=target.id)
        embed.add_field(name="Nickname", value=target.nick or "None")
        embed.add_field(name="Created", value=discord.utils.format_dt(target.created_at, style="R"))
        embed.add_field(name="Joined", value=discord.utils.format_dt(target.joined_at, style="R"))
        embed.add_field(name="Roles", value=roles[:1024], inline=False)
        embed.add_field(name="Top Role", value=target.top_role.mention)
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="serverinfo")
    async def serverinfo(self, ctx: commands.Context):
        """Get info about the server"""
        guild = ctx.guild

        embed = discord.Embed(
            title=guild.name,
            color=discord.Color.blue()
        )
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)

        embed.add_field(name="ID", value=guild.id)
        embed.add_field(name="Owner", value=guild.owner.mention)
        embed.add_field(name="Members", value=guild.member_count)
        embed.add_field(name="Channels", value=f"{len(guild.text_channels)} text, {len(guild.voice_channels)} voice")
        embed.add_field(name="Roles", value=len(guild.roles))
        embed.add_field(name="Boosts", value=guild.premium_subscription_count or 0)
        embed.add_field(name="Created", value=discord.utils.format_dt(guild.created_at, style="R"))
        embed.add_field(name="Verification", value=guild.verification_level.name)
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="ping")
    async def ping(self, ctx: commands.Context):
        """Check bot latency"""
        embed = discord.Embed(
            title="🏓 Pong!",
            description=f"Latency: `{round(self.bot.latency * 1000)}ms`",
            color=discord.Color.green()
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="say")
    async def say(self, ctx: commands.Context, *, message: str):
        """Make the bot say something"""
        await ctx.message.delete()
        await ctx.send(message)

    @commands.hybrid_command(name="embed")
    async def embed(self, ctx: commands.Context, title: str, *, description: str):
        """Create a custom embed"""
        embed = discord.Embed(title=title, description=description, color=discord.Color.random())
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Utility(bot))
