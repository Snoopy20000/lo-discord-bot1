import discord
from discord.ext import commands
import aiosqlite
from config import Config

class Logs(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def log_command(self, ctx, command, args, success=True):
        async with aiosqlite.connect(Config.DB_PATH) as db:
            await db.execute(
                "INSERT INTO command_logs (guild_id, user_id, username, command, args, success) VALUES (?, ?, ?, ?, ?, ?)",
                (ctx.guild.id if ctx.guild else 0, ctx.author.id, str(ctx.author), command, str(args), int(success))
            )
            await db.commit()

    @commands.Cog.listener()
    async def on_command(self, ctx):
        await self.log_command(ctx, ctx.command.name, ctx.args)

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        if not isinstance(error, commands.CommandNotFound):
            await self.log_command(ctx, ctx.command.name if ctx.command else "unknown", ctx.args, success=False)

    @commands.Cog.listener()
    async def on_message_delete(self, message):
        if message.author.bot:
            return
        async with aiosqlite.connect(Config.DB_PATH) as db:
            await db.execute(
                "INSERT INTO message_logs (guild_id, channel_id, user_id, username, message_content, action) VALUES (?, ?, ?, ?, ?, ?)",
                (message.guild.id if message.guild else 0, message.channel.id, message.author.id, str(message.author), message.content, "DELETE")
            )
            await db.commit()

    @commands.Cog.listener()
    async def on_message_edit(self, before, after):
        if before.author.bot or before.content == after.content:
            return
        async with aiosqlite.connect(Config.DB_PATH) as db:
            await db.execute(
                "INSERT INTO message_logs (guild_id, channel_id, user_id, username, message_content, action) VALUES (?, ?, ?, ?, ?, ?)",
                (before.guild.id if before.guild else 0, before.channel.id, before.author.id, str(before.author), f"Before: {before.content}
After: {after.content}", "EDIT")
            )
            await db.commit()

    @commands.hybrid_command(name="logs")
    @commands.has_permissions(administrator=True)
    async def logs(self, ctx: commands.Context, log_type: str = "commands", limit: int = 10):
        """View logs (commands/moderation/messages)"""
        if limit > 50:
            limit = 50

        async with aiosqlite.connect(Config.DB_PATH) as db:
            if log_type == "commands":
                async with db.execute(
                    "SELECT timestamp, username, command, args, success FROM command_logs ORDER BY id DESC LIMIT ?", (limit,)
                ) as cursor:
                    rows = await cursor.fetchall()

                embed = discord.Embed(title="📋 Command Logs", color=discord.Color.blue())
                for row in rows:
                    status = "✅" if row[4] else "❌"
                    embed.add_field(
                        name=f"{row[0]} — {row[1]}",
                        value=f"{status} `/{row[2]}` {row[3]}",
                        inline=False
                    )

            elif log_type == "moderation":
                async with db.execute(
                    "SELECT timestamp, moderator_name, action, target_name, reason FROM moderation_logs ORDER BY id DESC LIMIT ?", (limit,)
                ) as cursor:
                    rows = await cursor.fetchall()

                embed = discord.Embed(title="🛡️ Moderation Logs", color=discord.Color.red())
                for row in rows:
                    embed.add_field(
                        name=f"{row[0]} — {row[1]}",
                        value=f"**{row[2]}** → {row[3]}
Reason: {row[4] or 'N/A'}",
                        inline=False
                    )

            elif log_type == "messages":
                async with db.execute(
                    "SELECT timestamp, username, action, message_content FROM message_logs ORDER BY id DESC LIMIT ?", (limit,)
                ) as cursor:
                    rows = await cursor.fetchall()

                embed = discord.Embed(title="💬 Message Logs", color=discord.Color.purple())
                for row in rows:
                    embed.add_field(
                        name=f"{row[0]} — {row[1]} ({row[2]})",
                        value=row[3][:1000] if row[3] else "N/A",
                        inline=False
                    )
            else:
                return await ctx.send("Types: `commands`, `moderation`, `messages`", delete_after=10)

        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Logs(bot))
