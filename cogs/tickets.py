import discord
from discord.ext import commands

class TicketView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(label="Create Ticket", style=discord.ButtonStyle.primary, emoji="🎫", custom_id="create_ticket")
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        category = discord.utils.get(guild.categories, name="Tickets")

        if not category:
            category = await guild.create_category("Tickets")

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True, manage_channels=True)
        }

        mod_role = discord.utils.get(guild.roles, name="Moderator") or discord.utils.get(guild.roles, name="Mod")
        if mod_role:
            overwrites[mod_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

        channel = await guild.create_text_channel(
            f"ticket-{interaction.user.name}",
            category=category,
            overwrites=overwrites
        )

        embed = discord.Embed(
            title="Ticket Created",
            description=f"Support will be with you shortly, {interaction.user.mention}.",
            color=discord.Color.blue()
        )
        embed.add_field(name="Close Ticket", value="Use `/close` to close this ticket.")

        await channel.send(embed=embed)
        await interaction.response.send_message(f"Ticket created: {channel.mention}", ephemeral=True)

class Tickets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name="ticketpanel")
    @commands.has_permissions(administrator=True)
    async def ticketpanel(self, ctx: commands.Context):
        """Send the ticket creation panel"""
        embed = discord.Embed(
            title="Support Tickets",
            description="Click the button below to create a support ticket.",
            color=discord.Color.blue()
        )
        await ctx.send(embed=embed, view=TicketView(self.bot))

    @commands.hybrid_command(name="close")
    async def close(self, ctx: commands.Context):
        """Close a ticket channel"""
        if "ticket-" not in ctx.channel.name:
            return await ctx.send("This is not a ticket channel!", delete_after=10)

        embed = discord.Embed(
            title="Closing Ticket",
            description="This ticket will be closed in 5 seconds...",
            color=discord.Color.red()
        )
        await ctx.send(embed=embed)
        await discord.utils.sleep(5)
        await ctx.channel.delete()

async def setup(bot):
    await bot.add_cog(Tickets(bot))
