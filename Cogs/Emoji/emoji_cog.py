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

# Import external dependencies
from cachetools import TTLCache

# Import discord.py stuff
from discord.ext import commands

# Import all emoji commands
from .Add.add_emoji import emoji_daalo
from .Copy.copy_emojis import emoji_pratilipi
from .Delete.delete_emoji import emoji_hatao
from .Enlarge.emoji import enlarge_emote
from .Limit.limit_emoji import seemit_karo


class Emoji(commands.Cog):
    """All commands related to emoji use and management."""

    # Initialise the cog class
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot                                         # 1.5 min
        self.copy_emoji_cache = TTLCache(maxsize=float('inf'), ttl=90)  # 1 hr
        self.copy_emoji_user_cache = TTLCache(maxsize=float('inf'), ttl=3600)
    # End of __init__()

    # Bring functions in class scope by way of assignment
    add_emoji = emoji_daalo
    copy_emojis = emoji_pratilipi
    delete_emoji = emoji_hatao
    enlarge_emoji = enlarge_emote
    limit_emoji = seemit_karo
# End of Emoji class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Emoji(bot))
# End of setup


# End of file
