import discord

def format_duration(seconds: int):
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes}:{secs:02d}"

def format_number(num: int):
    return f"{num:,}"
