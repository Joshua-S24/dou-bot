import os
import discord
import logging
import json
from dotenv import load_dotenv
from scan import *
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
tree = discord.app_commands.CommandTree(client)

# settings.json
json_file_path : str = "src/settings.json"
bot_settings : dict # TODO: replace with a default dictionary if for some reason settings.json goes missing
# settings.json string key helpers (hopefully won't have to use these forever)
scanning_enabled = "scanning_enabled"
report_channel_enabled = "report_channel_enabled"
report_channel_id = "report_channel_id"
meeting_info_text = "meeting_info_text"
join_day_requirement = "join_day_requirement"
scan_score_threshold = "scan_score_threshold"
verified_roles = "verified_roles"

# Helper Functions

def save_data():
    """Saves data from bot_settings to settings.json. Always call this when modifying bot_settings."""
    with open(json_file_path, "w", encoding="utf-8") as file:
        json.dump(bot_settings, file, indent=4)

def member_server_age(member : discord.member) -> bool:
    if member.joined_at is None:
        return False

    # member.joined_at is timezone-aware (UTC), so compare with datetime.now(timezone.utc)
    time_in_server = datetime.now(timezone.utc) - member.joined_at
    return time_in_server >= timedelta(days=bot_settings[join_day_requirement])

def member_prev_message_count(member : discord.member) -> bool:
    # unusable right now, somewhat unnecessary when checking member age
    MESSAGE_THRESHOLD : int = 1 # if member had this many previous messages or more, return 

def private_channel_check(message : discord.message) -> bool:
    """Returns True if message is in a private channel."""
    # This function was made primarily to prevent scanning private channels that Dou cannot normally see.
    default_role = message.guild.default_role
    permissions = message.channel.permissions_for(default_role)

    return True if not permissions.view_channel else False

# Client Functions

@client.event
async def on_ready():
    #print([g.id for g in client.guilds])
    guild = client.get_guild(GUILD)
    if guild:
        print(
            f"{client.user} is connected to the following guild:\n"
            f"{guild.name}(id: {guild.id})"
        )
    else:
        print("guild not found")
    await tree.sync(guild=discord.Object(id=GUILD))

@client.event
async def on_message(message):
    if message.author == client.user: return # Dou should not scan its own messages
    if private_channel_check(message): return # Dou doesn't check private channels (for now)
    if message.author.guild_permissions.administrator == True: return # Dou doesn't scan messages from admins
    if member_server_age(message.author) and bot_settings[join_day_requirement] != 0: return # if author has been around for more than a day, skip
    
    print(f"Author: {message.author}")
    flagged, score = scan_text(message.content, bot_settings[scan_score_threshold])
    print(f"Flagged? {flagged}")

    if flagged:
        await message.delete()
        if bot_settings[report_channel_enabled]:
            channel = client.get_channel(bot_settings[report_channel_id]) #cache
            if channel is None: channel = await client.fetch_channel(bot_settings[report_channel_id]) #api
            await channel.send(f"## Flagged Message Report\n**Author:** {message.author.mention}\n**Content:** {message.content}\n**Score:** {score}")

    if "hi dou" in message.content.lower():
        await message.channel.send(f"Hello {message.author.mention}!")

# Public Commands

@tree.command(
    name="say_hi",
    description="Say hi to Dou",
    guild=discord.Object(id=GUILD)
)
async def say_hi(interaction):
    await interaction.response.send_message("Hello!", ephemeral=False)

@tree.command(
    name="meeting_info",
    description="Get information for VGDO meetings",
    guild=discord.Object(id=GUILD)
)
async def meeting_info(interaction):
    await interaction.response.send_message(bot_settings[meeting_info_text], ephemeral=True)

# Admin Commands

@tree.command(
    name="view_bot_settings", 
    description="View the bot's settings.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def view_bot_settings(interaction: discord.Interaction):
    await interaction.response.send_message(f"Settings:\n{bot_settings}", ephemeral=True)

@tree.command(
    name="view_flagged_words", 
    description="View the bot's flagged words.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def view_flagged_words(interaction: discord.Interaction):
    refresh_index()
    await interaction.response.send_message(f"Flagged words:\n{index}", ephemeral=True)

@tree.command(
    name="enable_scanning", 
    description="Enables message scanning in channels Dou has access to.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def enable_scanning(interaction: discord.Interaction):
    bot_settings[scanning_enabled] = True
    save_data()
    await interaction.response.send_message("Message scanning is now enabled.", ephemeral=True)

@tree.command(
    name="disable_scanning", 
    description="Enables message scanning in channels Dou has access to.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def disable_scanning(interaction: discord.Interaction):
    bot_settings[scanning_enabled] = False
    save_data()
    await interaction.response.send_message("Message scanning is now disabled.", ephemeral=True)

@tree.command(
    name="disable_reports", 
    description="Disable Dou from reporting flagged messages.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def disable_reports(interaction: discord.Interaction):
    if bot_settings[report_channel_enabled]:
        bot_settings[report_channel_enabled] = False
        save_data()
        message = "Dou will no longer report flagged messages."
    else:
        message = "Reporting flagged messages is already disabled."
    await interaction.response.send_message(message, ephemeral=False)

@tree.command(
    name="report_here", 
    description="Enable reports from Dou and send them in this channel.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def report_here(interaction: discord.Interaction):
    bot_settings[report_channel_enabled] = True
    bot_settings[report_channel_id] = interaction.channel_id
    save_data()
    await interaction.response.send_message(f"Dou will now report flagged messages in {interaction.channel}", ephemeral=False)

@tree.command(
    name="adjust_score_threshold", 
    description="Adjust the minimum score needed to flag & delete a message.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def test_scan(interaction: discord.Interaction, new_score : int):
    if new_score <= 0:
        await interaction.send_message("new_score must be above 0.", ephemeral=True)
    bot_settings[scan_score_threshold] = new_score
    await interaction.response.send_message(f"**Input:** {input_text}\n**Score:** {score}\n**Flagged:** {flagged}", ephemeral=True)

@tree.command(
    name="test_scan", 
    description="Test Dou's scanning with a test string input.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def test_scan(interaction: discord.Interaction, input_text : str):
    flagged, score = scan_text(input_text, bot_settings[scan_score_threshold])
    await interaction.response.send_message(f"**Input:** {input_text}\n**Score:** {score}\n**Flagged:** {flagged}", ephemeral=True)

@tree.command(
    name="add_keyword", 
    description="Add a flagged word to the scan algorithm.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def add_keyword(interaction: discord.Interaction, new_word : str, weight : int):
    # maybe allow negative weight
    append_index(new_word, weight)
    await interaction.response.send_message(f"Index updated.", ephemeral=True)

@tree.command(
    name="remove_keyword", 
    description="Remove a flagged word from the scan algorithm.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def remove_keyword(interaction: discord.Interaction, target_word : str):
    # maybe allow negative weight
    error = index_remove(target_word)
    if error:
        await interaction.response.send_message("Target word not found.", ephemeral=True)
    else:
        await interaction.response.send_message(f"Index updated.", ephemeral=True)

@tree.command(
    name="add_verified_role", 
    description="(TBD) Add a role to the list of verified roles. Verified roles aren't scanned.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def add_verified_role(interaction: discord.Interaction, role_id : int):
    # maybe allow negative weight
    append_index(new_word, weight)
    await interaction.response.send_message(f"Index updated.", ephemeral=True)

@tree.command(
    name="change_vgdo_meeting_info", 
    description="Change Dou's text when someone calls '/meeting_info'",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def change_info(interaction: discord.Interaction, new_text : str):
    if new_text == "":
        await interaction.response.send_message("new_text is empty!", ephemeral=True)
        return
    bot_settings[meeting_info_text] = new_text
    save_data()
    await interaction.response.send_message("Message from /meeting_info has now changed.", ephemeral=True)

@tree.command(
    name="change_day_requirement", 
    description="Change the membership days required to not scan messages. Set new_day to 0 to ignore join date.",
    guild=discord.Object(id=GUILD)
)
@discord.app_commands.default_permissions(administrator=True)
@discord.app_commands.checks.has_permissions(administrator=True)
async def change_day_requirement(interaction: discord.Interaction, new_day : int):
    if new_day < 0:
        #TODO: add custom error types
        await interaction.response.send_message("new_day is below 0!", ephemeral=True)
        return
    bot_settings[join_day_requirement] = new_day
    save_data()
    if day != 0:
        await interaction.response.send_message(f"Messages from users that have been in the server for less than {new_day} day{"s" if new_day != 1 else ""} will be scanned.", ephemeral=True)
    else:
        await interaction.response.send_message("All messages can be scanned regardless of join date.", ephemeral=True)

if __name__ == "__main__": 
    with open(json_file_path, "r", encoding="utf-8") as file:
        bot_settings = json.load(file)
    client.run(TOKEN)
