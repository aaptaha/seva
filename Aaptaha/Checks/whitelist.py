"""
Copyright (C) 2024  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import external dependencies
import aiofiles.os as asyncos

# Import discord.py stuff
from discord.ext.commands import Bot, Context


###############################################################################


async def is_channel_whitelisted(
    bot: Bot,
    *,
    ctx: Context = None,
    guild_id: int = None,
    channel_id: int = None,
) -> bool:
    """Check if channel is whitelisted or not for non-mod/owner commands"""

    if ctx is None:
        if guild_id is None or channel_id is None:
            raise ValueError("Need either ctx, or guild and channel IDs.")
    elif ctx.command.cog_name in ("Moderation", "Owner"):
        return True
    else:
        guild_id = ctx.guild.id
        channel_id = ctx.channel.id

    if (
        guild_id in bot.guild_under_debate
        and bot.guild_under_debate[guild_id] == channel_id
    ):  # Debate is happening in the channel, don't allow commands.
        return False

    whitelist_folder = f"./Dattaamshanidhi/{guild_id}/Whitelist"
    whitelist_file = whitelist_folder + f"/{channel_id}"

    # If whitelisted_file exists, it implies whitelisting, else blacklist
    if await asyncos.path.isdir(whitelist_folder):
        if os.listdir(whitelist_folder):
            if not await asyncos.path.isfile(whitelist_file):
                return False  # Channel not whitelisted
        else:
            # We don't need empty folders
            await asyncos.rmdir(whitelist_folder)

    return True
# End of is_whitelisted()


###############################################################################


# End of file
