import discord
from discord.ext import commands
import yt_dlp
import asyncio

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="/", intents=intents)

# Helper to get YouTube URL from a search query
async def yt_search(query):
    ydl_opts = {
        "quiet": True,
        "format": "bestaudio/best",
        "noplaylist": True,
        "default_search": "ytsearch1",
        "extract_flat": "in_playlist"
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(query, download=False)
        if "entries" in info:
            video = info["entries"][0]
        else:
            video = info
        return f"https://www.youtube.com/watch?v={video['id']}"

# Helper to create FFmpeg audio source from URL
def create_source(url):
    return discord.FFmpegPCMAudio(
        url,
        before_options="-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
        options="-vn"
    )

@bot.event
async def on_ready():
    print(f"Bot is ready as {bot.user}")

@bot.command(name="play")
async def play(ctx, *, query):
    if not ctx.author.voice:
        await ctx.send("You must be in a voice channel to play music!")
        return
    voice_channel = ctx.author.voice.channel
    if ctx.voice_client is None:
        await voice_channel.connect()
    elif ctx.voice_client.channel != voice_channel:
        await ctx.voice_client.move_to(voice_channel)

    await ctx.send(f"Searching for: {query}")
    url = await yt_search(query)
    await ctx.send(f"Playing: {url}")

    if ctx.voice_client.is_playing():
        ctx.voice_client.stop()

    ffmpeg_options = {
        "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
        "options": "-vn"
    }
    ydl_opts = {"format": "bestaudio"}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        audio_url = info["url"]
    source = discord.FFmpegPCMAudio(audio_url, **ffmpeg_options)
    ctx.voice_client.play(source)

@bot.command(name="leave")
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("Left the voice channel.")
    else:
        await ctx.send("I'm not in a voice channel.")

# Replace "YOUR_BOT_TOKEN" with your bot token
bot.run("YOUR_BOT_TOKEN")
