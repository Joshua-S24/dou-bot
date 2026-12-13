import os
import discord
import logging
from dotenv import load_dotenv
from scan import scan_text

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
    if message.author == client.user:
        return

    flagged = scan_text(message.content)
    print(f"Flagged? {flagged}")

    # TODO: Also check for server join date and number of previous messages
    if flagged:
        await message.delete()

    if "hi dou" in message.content.lower():
        await message.channel.send("Hello!")

client.run(TOKEN)