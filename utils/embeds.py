import discord

def success_embed(title: str, description: str = None):
    embed = discord.Embed(title=title, description=description, color=discord.Color.green())
    return embed

def error_embed(title: str, description: str = None):
    embed = discord.Embed(title=title, description=description, color=discord.Color.red())
    return embed

def info_embed(title: str, description: str = None):
    embed = discord.Embed(title=title, description=description, color=discord.Color.blue())
    return embed
