"""
Copyright (C) 2020  Gouenji Shuuya <aaptaha@gmail.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published
by the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>.
"""

###############################################################################

# Import standard library dependencies
import os

# Import discord.py stuff
from discord.ext import commands, tasks

# Import all listing POST tasks
from .DiscordBotList.update import discordbotlist_dot_com_update
from .DiscordBots.update import discord_dot_bots_dot_gg_update
from .BotsOnDiscord.update import bots_dot_ondiscord_dot_xyz_update
from .BotsForDiscord.update import botsfordiscord_dot_com_update
from .DiscordExtremeList.update import discord_extreme_list_dot_xyz_update
from .Topgg.update import top_gg_update


class Listing(commands.Cog):
    """Handles interactions with the bot listing websites"""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

        # For top.gg
        try:
            self.TOKEN_TOP_GG = os.environ["TOKEN_TOP_GG"]
        except KeyError:
            print("top.gg token not found.")

        # For discordbotlist.com
        try:
            self.TOKEN_DISCORD_BOT_LIST = os.environ["TOKEN_DISCORD_BOT_LIST"]
        except KeyError:
            print("discordbotlist.com token not found.")

        # For discord.bots.gg
        try:
            self.TOKEN_DISCORD_BOTS_GG = os.environ["TOKEN_DISCORD_BOTS_GG"]
        except KeyError:
            print("discord.bots.gg token not found.")

        # For bots.ondiscord.xyz
        try:
            self.TOKEN_BOTS_ONDISCORD = os.environ["TOKEN_BOTS_ONDISCORD"]
        except KeyError:
            print("bots.ondiscord.xyz token not found.")

        # For discordextremelist.xyz
        try:
            self.TOKEN_DISCORD_EXTREME_LIST = os.environ[
                                                  "TOKEN_DISCORD_EXTREME_LIST"]
        except KeyError:
            print("discordextremelist.xyz token not found.")

        # For botsfordiscord.com
        try:
            self.TOKEN_BOTS_FOR_DISCORD = os.environ["TOKEN_BOTS_FOR_DISCORD"]
        except KeyError:
            print("botsfordiscord.com token not found.")

        # Start the update loops
        self.count_update.start()
        self.send_updated_data.start()
    # End of __init__()

    @tasks.loop(minutes=15)
    async def count_update(self) -> None:
        """Task loop for updating guild and user count data every 15 minutes"""
        self.guild_count = len(self.bot.guilds)
        self.user_count = len(self.bot.users)
    # End of count_update()

    @tasks.loop(minutes=30)
    async def send_updated_data(self) -> None:
        """Task loop for sending guild and user count data every 30 minutes"""
        if self.guild_count == 0:
            return  # When bot starts, counts will be 0 until cache populates

        await top_gg_update(self)
        await discordbotlist_dot_com_update(self)
        await discord_dot_bots_dot_gg_update(self)
        await bots_dot_ondiscord_dot_xyz_update(self)
        await discord_extreme_list_dot_xyz_update(self)
        await botsfordiscord_dot_com_update(self)
    # End of send_updated_data()
# End of Listing class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Listing(bot))
# End of setup()


# End of file
