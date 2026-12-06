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

# Import discord.py stuff
from discord.ext import commands

# Import all information commands
from .Credits.credits import shreya
from .Invite.invite import nimantran
from .About.about import parichay
from .Name.name import naam
from .Vote.vote import matdaan


class Aaptaha(commands.Cog):
    """Commands which give information about the bot."""

    # Initialise the cog class
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
    # End of __init__()

    # Bring functions in the class scope by way of assignment
    about = parichay
    credits_cmd = shreya  # To avoid conflict with `site` module's namespace
    invite = nimantran
    name = naam
    vote = matdaan
# End of Aaptaha class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Aaptaha(bot))
# End of setup


# End of file
