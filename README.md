# Dou (Discord Bot)

This is a Discord bot for the VGDO UTA public server.

## Features

One of Dou's main features is to scan messages from new users. If a user's message is suspected to be spam, then it is deleted. If reports are enabled, information about the deleted message can be sent in a chosen channel.

Dou also has public commands for users and private commands for admins.

### Public Commands

#### `/say_hi`

Say hi to Dou.

#### `/where_meeting`

Have Dou send a message with information about VGDO meetings like where and when meetings are. The message Dou sends can be changed with the admin command `/change_vgdo_meeting_info`.

### Admin Commands

#### `/view_bot_settings`

Posts a message containing the bot's current settings from settings.json.

#### `/enable_scanning`

Enables Dou to scan messages from users.

#### `/disable_scanning`

Disables Dou from scanning messages from users.

#### `/report_here`

Enables reports from Dou and sends them to the channel where this command is called.

#### `/disable_reports`

Disables reports from Dou.
