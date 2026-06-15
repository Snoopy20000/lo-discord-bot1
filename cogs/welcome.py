import discord
from discord.ext import commands
import aiosqlite
from config import Config

class Welcome(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def get_settings(self, guild_id: int):
        async with aiosqlite.connect(Config.DB_PATH) as db:
            async with db.execute("SELECT * FROM welcome_settings WHERE guild_id = ?", (guild_id,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return {
                        "welcome_channel_id": row[1],
                        "welcome_message": row[2],
                        "leave_message": row[3],
                        "autorole_id": row[4],
                        "enabled": row[5]
                    }
                return None

    async def save_settings(self, guild_id: int, **kwargs):
        async with aiosqlite.connect(Config.DB_PATH) as db:
            await db.execute(
                """INSERT INTO welcome_settings (guild_id, welcome_channel_id, welcome_message, leave_message, autorole_id, enabled)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(guild_id) DO UPDATE SET
                welcome_channel_id = COALESCE(?, welcome_channel_id),
                welcome_message = COALESCE(?, welcome_message),
                leave_message = COALESCE(?, leave_message),
                autorole_id = COALESCE(?, autorole_id),
                enabled = COALESCE(?, enabled)""",
                (guild_id, kwargs.get("welcome_channel_id"), kwargs.get("welcome_message"), 
                 kwargs.get("leave_message"), kwargs.get("autorole_id"), kwargs.get("enabled", 1),
                 kwargs.get("welcome_channel_id"), kwargs.get("welcome_message"), 
                 kwargs.get("leave_message"), kwargs.get("autorole_id"), kwargs.get("enabled", 1))
            )
            await db.commit()

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        settings = await self.get_settings(member.guild.id)
        if not settings or not settings["enabled"]:
            return

        if settings["welcome_channel_id"]:
            channel = self.bot.get_channel(settings["welcome_channel_id"])
            if channel:
                msg = settings["welcome_message"] or "Welcome {member} to {server}!"
                embed = discord.Embed(
                    title="New Member!",
                    description=msg.format(member=member.mention, server=member.guild.name),
                    color=discord.Color.green()
                )
                embed.set_thumbnail(url=member.display_avatar.url)
                await channel.send(embed=embed)

        if settings["autorole_id"]:
            role = member.guild.get_role(settings["autorole_id"])
            if role:
                await member.add_roles(role)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        settings = await self.get_settings(member.guild.id)
        if not settings or not settings["enabled"]:
            return

        if settings["welcome_channel_id"]:
            channel = self.bot.get_channel(settings["welcome_channel_id"])
            if channel:
                msg = settings["leave_message"] or "{member} left {server}."
                embed = discord.Embed(
                    title="Member Left",
                    description=msg.format(member=member.mention, server=member.guild.name),
                    color=discord.Color.red()
                )
                await channel.send(embed=embed)

    @commands.hybrid_command(name="setwelcome")
    @commands.has_permissions(administrator=True)
    async def setwelcome(self, ctx: commands.Context, channel: discord.TextChannel):
        """Set the welcome channel"""
        await self.save_settings(ctx.guild.id, welcome_channel_id=channel.id)
        await ctx.send(f"Welcome channel set to {channel.mention}.", delete_after=5)

    @commands.hybrid_command(name="setwelcomemsg")
    @commands.has_permissions(administrator=True)
    async def setwelcomemsg(self, ctx: commands.Context, *, message: str):
        """Set welcome message ({member} and {server} placeholders)"""
        await self.save_settings(ctx.guild.id, welcome_message=message)
        await ctx.send("Welcome message updated.", delete_after=5)

    @commands.hybrid_command(name="setleavemsg")
    @commands.has_permissions(administrator=True)
    async def setleavemsg(self, ctx: commands.Context, *, message: str):
        """Set leave message"""
        await self.save_settings(ctx.guild.id, leave_message=message)
        await ctx.send("Leave message updated.", delete_after=5)

    @commands.hybrid_command(name="setautorole")
    @commands.has_permissions(administrator=True)
    async def setautorole(self, ctx: commands.Context, role: discord.Role):
        """Set auto-role for new members"""
        await self.save_settings(ctx.guild.id, autorole_id=role.id)
        await ctx.send(f"Auto-role set to {role.mention}.", delete_after=5)

    @commands.hybrid_command(name="togglewelcome")
    @commands.has_permissions(administrator=True)
    async def togglewelcome(self, ctx: commands.Context):
        """Toggle welcome system on/off"""
        settings = await self.get_settings(ctx.guild.id)
        current = settings["enabled"] if settings else 1
        new_state = 0 if current else 1
        await self.save_settings(ctx.guild.id, enabled=new_state)
        state = "enabled" if new_state else "disabled"
        await ctx.send(f"Welcome system {state}.", delete_after=5)

async def setup(bot):
    await bot.add_cog(Welcome(bot))
