import discord
from discord.ext import commands
import wavelink
from config import Config

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.queue = {}
        self.now_playing = {}

    async def cog_load(self):
        node = wavelink.Node(
            uri=f"http://{Config.LAVALINK_HOST}:{Config.LAVALINK_PORT}",
            password=Config.LAVALINK_PASSWORD
        )
        await wavelink.NodePool.connect(client=self.bot, nodes=[node])

    @commands.Cog.listener()
    async def on_wavelink_node_ready(self, node: wavelink.Node):
        print(f"Wavelink node ready: {node.uri}")

    @commands.Cog.listener()
    async def on_wavelink_track_end(self, player: wavelink.Player, track: wavelink.Track, reason):
        guild_id = player.guild.id
        if guild_id in self.queue and self.queue[guild_id]:
            next_track = self.queue[guild_id].pop(0)
            await player.play(next_track)
            self.now_playing[guild_id] = next_track
        else:
            self.now_playing.pop(guild_id, None)

    @commands.hybrid_command(name="join", aliases=["connect", "j"])
    async def join(self, ctx: commands.Context):
        """Join your voice channel"""
        if not ctx.author.voice:
            return await ctx.send("You need to be in a voice channel!", delete_after=10)

        channel = ctx.author.voice.channel
        if ctx.voice_client:
            await ctx.voice_client.move_to(channel)
        else:
            await channel.connect(cls=wavelink.Player)

        embed = discord.Embed(
            description=f"Connected to {channel.mention}",
            color=discord.Color.green()
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="play", aliases=["p"])
    async def play(self, ctx: commands.Context, *, query: str):
        """Play a song from YouTube or URL"""
        if not ctx.voice_client:
            await ctx.invoke(self.join)

        player = ctx.voice_client
        if not player:
            return

        tracks = await wavelink.Playable.search(query)
        if not tracks:
            return await ctx.send("No results found.", delete_after=10)

        track = tracks[0]
        guild_id = ctx.guild.id

        if player.playing:
            if guild_id not in self.queue:
                self.queue[guild_id] = []
            self.queue[guild_id].append(track)
            embed = discord.Embed(
                title="Added to Queue",
                description=f"[{track.title}]({track.uri})",
                color=discord.Color.blue()
            )
            embed.add_field(name="Duration", value=f"{track.length // 60000}:{(track.length // 1000) % 60:02d}")
            embed.add_field(name="Requested by", value=ctx.author.mention)
            await ctx.send(embed=embed)
        else:
            await player.play(track)
            self.now_playing[guild_id] = track
            embed = discord.Embed(
                title="Now Playing",
                description=f"[{track.title}]({track.uri})",
                color=discord.Color.green()
            )
            embed.add_field(name="Duration", value=f"{track.length // 60000}:{(track.length // 1000) % 60:02d}")
            embed.add_field(name="Requested by", value=ctx.author.mention)
            await ctx.send(embed=embed)

    @commands.hybrid_command(name="pause")
    async def pause(self, ctx: commands.Context):
        """Pause the current song"""
        player = ctx.voice_client
        if not player or not player.playing:
            return await ctx.send("Nothing is playing.", delete_after=10)

        await player.pause(True)
        await ctx.send("Paused.", delete_after=5)

    @commands.hybrid_command(name="resume")
    async def resume(self, ctx: commands.Context):
        """Resume the paused song"""
        player = ctx.voice_client
        if not player or not player.paused:
            return await ctx.send("Nothing is paused.", delete_after=10)

        await player.pause(False)
        await ctx.send("Resumed.", delete_after=5)

    @commands.hybrid_command(name="skip", aliases=["s", "next"])
    async def skip(self, ctx: commands.Context):
        """Skip the current song"""
        player = ctx.voice_client
        if not player or not player.playing:
            return await ctx.send("Nothing is playing.", delete_after=10)

        await player.stop()
        await ctx.send("Skipped.", delete_after=5)

    @commands.hybrid_command(name="queue", aliases=["q"])
    async def queue(self, ctx: commands.Context):
        """Show the current queue"""
        guild_id = ctx.guild.id
        if guild_id not in self.queue or not self.queue[guild_id]:
            return await ctx.send("Queue is empty.", delete_after=10)

        tracks = self.queue[guild_id][:10]
        description = ""
        for i, track in enumerate(tracks, 1):
            duration = f"{track.length // 60000}:{(track.length // 1000) % 60:02d}"
            description += f"`{i}.` [{track.title}]({track.uri}) | `{duration}`
"

        embed = discord.Embed(
            title="Music Queue",
            description=description,
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"{len(self.queue[guild_id])} songs in queue")
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="nowplaying", aliases=["np"])
    async def nowplaying(self, ctx: commands.Context):
        """Show what's currently playing"""
        guild_id = ctx.guild.id
        if guild_id not in self.now_playing:
            return await ctx.send("Nothing is playing.", delete_after=10)

        track = self.now_playing[guild_id]
        embed = discord.Embed(
            title="Now Playing",
            description=f"[{track.title}]({track.uri})",
            color=discord.Color.green()
        )
        embed.add_field(name="Duration", value=f"{track.length // 60000}:{(track.length // 1000) % 60:02d}")
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="volume", aliases=["vol"])
    async def volume(self, ctx: commands.Context, vol: int):
        """Set volume (0-150)"""
        if vol < 0 or vol > Config.MAX_VOLUME:
            return await ctx.send(f"Volume must be between 0 and {Config.MAX_VOLUME}.", delete_after=10)

        player = ctx.voice_client
        if not player:
            return await ctx.send("Not connected to a voice channel.", delete_after=10)

        await player.set_volume(vol)
        await ctx.send(f"Volume set to {vol}%.", delete_after=5)

    @commands.hybrid_command(name="leave", aliases=["disconnect", "dc"])
    async def leave(self, ctx: commands.Context):
        """Leave the voice channel"""
        player = ctx.voice_client
        if not player:
            return await ctx.send("Not in a voice channel.", delete_after=10)

        guild_id = ctx.guild.id
        self.queue.pop(guild_id, None)
        self.now_playing.pop(guild_id, None)

        await player.disconnect()
        await ctx.send("Disconnected.", delete_after=5)

    @commands.hybrid_command(name="shuffle")
    async def shuffle(self, ctx: commands.Context):
        """Shuffle the queue"""
        guild_id = ctx.guild.id
        if guild_id not in self.queue or len(self.queue[guild_id]) < 2:
            return await ctx.send("Not enough songs to shuffle.", delete_after=10)

        import random
        random.shuffle(self.queue[guild_id])
        await ctx.send("Queue shuffled.", delete_after=5)

    @commands.hybrid_command(name="remove")
    async def remove(self, ctx: commands.Context, index: int):
        """Remove a song from the queue by index"""
        guild_id = ctx.guild.id
        if guild_id not in self.queue or not self.queue[guild_id]:
            return await ctx.send("Queue is empty.", delete_after=10)

        if index < 1 or index > len(self.queue[guild_id]):
            return await ctx.send("Invalid index.", delete_after=10)

        removed = self.queue[guild_id].pop(index - 1)
        await ctx.send(f"Removed: {removed.title}", delete_after=5)

    @commands.hybrid_command(name="loop")
    async def loop(self, ctx: commands.Context):
        """Toggle loop mode for current song"""
        player = ctx.voice_client
        if not player or not player.playing:
            return await ctx.send("Nothing is playing.", delete_after=10)

        player.queue.mode = wavelink.QueueMode.loop if player.queue.mode != wavelink.QueueMode.loop else wavelink.QueueMode.normal
        mode = "enabled" if player.queue.mode == wavelink.QueueMode.loop else "disabled"
        await ctx.send(f"Loop {mode}.", delete_after=5)

async def setup(bot):
    await bot.add_cog(Music(bot))
