import discord
from discord.ext import commands
from datetime import timedelta
import aiosqlite
from config import Config

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def log_action(self, guild_id, moderator, action, target, reason=None):
        async with aiosqlite.connect(Config.DB_PATH) as db:
            await db.execute(
                "INSERT INTO moderation_logs (guild_id, moderator_id, moderator_name, action, target_id, target_name, reason) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (guild_id, moderator.id, str(moderator), action, target.id if target else 0, str(target) if target else "Unknown", reason)
            )
            await db.commit()

    @commands.hybrid_command(name="kick")
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx: commands.Context, member: discord.Member, *, reason: str = None):
        """Kick a member from the server"""
        if member.top_role >= ctx.author.top_role:
            return await ctx.send("You cannot kick this member.", delete_after=10)

        await member.kick(reason=reason)
        await self.log_action(ctx.guild.id, ctx.author, "KICK", member, reason)

        embed = discord.Embed(
            title="Member Kicked",
            description=f"{member.mention} has been kicked.",
            color=discord.Color.orange()
        )
        embed.add_field(name="Reason", value=reason or "No reason provided")
        embed.add_field(name="Moderator", value=ctx.author.mention)
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="ban")
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx: commands.Context, member: discord.Member, *, reason: str = None):
        """Ban a member from the server"""
        if member.top_role >= ctx.author.top_role:
            return await ctx.send("You cannot ban this member.", delete_after=10)

        await member.ban(reason=reason)
        await self.log_action(ctx.guild.id, ctx.author, "BAN", member, reason)

        embed = discord.Embed(
            title="Member Banned",
            description=f"{member.mention} has been banned.",
            color=discord.Color.red()
        )
        embed.add_field(name="Reason", value=reason or "No reason provided")
        embed.add_field(name="Moderator", value=ctx.author.mention)
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="unban")
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx: commands.Context, user_id: int):
        """Unban a user by ID"""
        user = await self.bot.fetch_user(user_id)
        await ctx.guild.unban(user)
        await self.log_action(ctx.guild.id, ctx.author, "UNBAN", user)

        embed = discord.Embed(
            title="Member Unbanned",
            description=f"{user.mention} has been unbanned.",
            color=discord.Color.green()
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="timeout")
    @commands.has_permissions(moderate_members=True)
    async def timeout(self, ctx: commands.Context, member: discord.Member, duration: int, *, reason: str = None):
        """Timeout a member for X minutes"""
        if member.top_role >= ctx.author.top_role:
            return await ctx.send("You cannot timeout this member.", delete_after=10)

        delta = timedelta(minutes=duration)
        await member.timeout(delta, reason=reason)
        await self.log_action(ctx.guild.id, ctx.author, "TIMEOUT", member, reason)

        embed = discord.Embed(
            title="Member Timed Out",
            description=f"{member.mention} timed out for {duration} minutes.",
            color=discord.Color.yellow()
        )
        embed.add_field(name="Reason", value=reason or "No reason provided")
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="purge")
    @commands.has_permissions(manage_messages=True)
    async def purge(self, ctx: commands.Context, amount: int):
        """Delete X messages from the channel"""
        if amount > 100:
            return await ctx.send("Maximum purge amount is 100.", delete_after=10)

        deleted = await ctx.channel.purge(limit=amount + 1)
        await self.log_action(ctx.guild.id, ctx.author, "PURGE", ctx.guild.me, f"{len(deleted)} messages")
        await ctx.send(f"Deleted {len(deleted)} messages.", delete_after=5)

    @commands.hybrid_command(name="slowmode")
    @commands.has_permissions(manage_channels=True)
    async def slowmode(self, ctx: commands.Context, seconds: int):
        """Set channel slowmode"""
        if seconds < 0 or seconds > 21600:
            return await ctx.send("Slowmode must be between 0 and 21600 seconds.", delete_after=10)

        await ctx.channel.edit(slowmode_delay=seconds)
        await self.log_action(ctx.guild.id, ctx.author, "SLOWMODE", ctx.guild.me, f"{seconds}s")
        if seconds == 0:
            await ctx.send("Slowmode disabled.", delete_after=5)
        else:
            await ctx.send(f"Slowmode set to {seconds} seconds.", delete_after=5)

    @commands.hybrid_command(name="warn")
    @commands.has_permissions(manage_messages=True)
    async def warn(self, ctx: commands.Context, member: discord.Member, *, reason: str):
        """Warn a member"""
        await self.log_action(ctx.guild.id, ctx.author, "WARN", member, reason)

        embed = discord.Embed(
            title="Warning Issued",
            description=f"{member.mention} has been warned.",
            color=discord.Color.yellow()
        )
        embed.add_field(name="Reason", value=reason)
        embed.add_field(name="Moderator", value=ctx.author.mention)
        await ctx.send(embed=embed)

        try:
            await member.send(f"You were warned in {ctx.guild.name}: {reason}")
        except:
            pass

    @commands.hybrid_command(name="nick")
    @commands.has_permissions(manage_nicknames=True)
    async def nick(self, ctx: commands.Context, member: discord.Member, *, nickname: str = None):
        """Change a member's nickname"""
        await member.edit(nick=nickname)
        await self.log_action(ctx.guild.id, ctx.author, "NICK", member, nickname or "Reset")
        if nickname:
            await ctx.send(f"Changed {member.mention}'s nickname to `{nickname}`.", delete_after=5)
        else:
            await ctx.send(f"Reset {member.mention}'s nickname.", delete_after=5)

    @commands.hybrid_command(name="role")
    @commands.has_permissions(manage_roles=True)
    async def role(self, ctx: commands.Context, member: discord.Member, role: discord.Role):
        """Add or remove a role from a member"""
        if role in member.roles:
            await member.remove_roles(role)
            await self.log_action(ctx.guild.id, ctx.author, "ROLE_REMOVE", member, role.name)
            await ctx.send(f"Removed {role.mention} from {member.mention}.", delete_after=5)
        else:
            await member.add_roles(role)
            await self.log_action(ctx.guild.id, ctx.author, "ROLE_ADD", member, role.name)
            await ctx.send(f"Added {role.mention} to {member.mention}.", delete_after=5)

async def setup(bot):
    await bot.add_cog(Moderation(bot))
