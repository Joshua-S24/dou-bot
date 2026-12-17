# Dou (Discord Bot)

This is a Discord bot for the VGDO UTA public server.

## Features

One of Dou's main features is to scan messages from new users. If a user's message is flagged as spam, then it is deleted. This is based on checking for keywords in the message based on the flag_words.csv file. If reports are enabled, information about the deleted message can be sent in a chosen channel. Server admins will not have their messages scanned. Additionally, messages from members who have been in the server for long enough will not be scanned. The number of days needed for this can be configured with `/change_day_requirement`.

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

#### `/change_day_requirement`

Change the number of membership days needed for a user to not have their messages scanned. If the parameter `new_day` is set to 0, then messages will be scanned regardless of the author's join date.
