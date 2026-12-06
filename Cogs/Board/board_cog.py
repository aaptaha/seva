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

# Import all Board commands
from .Anyboard.anyboard import anyboard_toggle
from .Deletboard.deletboard import deletboard_toggle


class Board(commands.Cog):
    """Boards (deletboard and anyboard), set up using `config`."""

    # Initialise the cog class
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
    # End of __init__()

    # Bring functions in class scope by way of assignment
    anyboard = anyboard_toggle
    deletboard = deletboard_toggle
# End of Board class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Board(bot))
# End of setup


# End of file
