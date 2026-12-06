"""
Copyright (C) 2019  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import discord.py stuff
from discord.ext import commands

# Import all moderation commands
from .Ban.ban import pratibandha
from .Ban.unban import apratibandhita
from .Kick.kick import bhaag
from .Mute.mute import chup
from .Mute.unmute import bol
from .Purge.purge import safai
from .validation import validation_check, ValidationFailed


class Moderation(commands.Cog):
    """All moderation commands to be used by moderators in a guild."""

    # Initialise the cog class
    def __init__(
        self,
        bot: commands.Bot,
        validation_check=validation_check,
        ValidationFailed=ValidationFailed
    ):
        self.bot = bot
        self.validate = validation_check
        self.ValidationFailed = ValidationFailed
    # End of __init__()

    # Bring functions in class scope by way of assignment
    ban = pratibandha
    kick = bhaag
    unban = apratibandhita
    mute = chup
    purge = safai
    unmute = bol
# End of Moderation class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Moderation(bot))
# End of setup


# End of file
