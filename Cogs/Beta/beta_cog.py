"""
Copyright (C) 2021  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import all beta commands
# from .Time.time import samay


class Beta(commands.Cog):
    """Beta commands under development. Can change behaviour anytime."""

    # Initialise the cog class
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
    # End of __init__()

    # Bring functions in class scope by way of assignment
# End of Beta class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Beta(bot))
# End of setup


# End of file
