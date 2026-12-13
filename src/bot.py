import os
import discord
import logging
from dotenv import load_dotenv
from scan import scan_text
from datetime import datetime, timedelta, timezone

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
GUILD = int(os.getenv("DISCORD_GUILD_ID"))

#discord.utils.setup_logging(level=logging.DEBUG)

intents = discord.Intents.none()
intents.members = True
intents.messages = True 
intents.message_content = True
intents.guilds = True
client = discord.Client(intents=intents)

def member_server_age(member : discord.member) -> bool:
    DAY_THRESHOLD : int = 1
    if member.joined_at is None:
        return False

    # member.joined_at is timezone-aware (UTC), so compare with datetime.now(timezone.utc)
    time_in_server = datetime.now(timezone.utc) - member.joined_at
    return time_in_server >= timedelta(days=DAY_THRESHOLD)

def member_prev_message_count(member : discord.member) -> bool:
    # unusable right now, somewhat unnecessary when checking member age
    MESSAGE_THRESHOLD : int = 1 # if member had this many previous messages or more, return 

@client.event
async def on_ready():
    print([g.id for g in client.guilds])
    guild = client.get_guild(GUILD)
    if guild:
        print(
            f"{client.user} is connected to the following guild:\n"
            f"{guild.name}(id: {guild.id})"
        )
    else:
        print("guild not found")

@client.event
async def on_message(message):
    if message.author == client.user: return
    if member_server_age(message.author): return # if author has been around for more than a day, skip
    print(f"Author: {message.author}")
    flagged = scan_text(message.content)
    print(f"Flagged? {flagged}")

    if flagged:
        await message.delete()

    if "hi dou" in message.content.lower():
        await message.channel.send(f"Hello {message.author.mention}!")


client.run(TOKEN)