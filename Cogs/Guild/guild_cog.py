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

# Import all Guild commands
from .Blacklist.blacklist import anumati_lo
from .Config.config import vinyaasa
from .Database.recreate_db import firse_banao
from .Database.delete_db import db_hatao
from .Welcome.welcome import swaagat_karo
from .Whitelist.whitelist import anumati_do


class Guild(commands.Cog):
    """Commands related to config, settings of a server."""

    # Initialise the cog class
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
    # End of __init__()

    # Bring functions in class scope by way of assignment
    blacklist = anumati_lo
    config = vinyaasa
    delete_db = db_hatao
    recreate_db = firse_banao
    welcome = swaagat_karo
    whitelist = anumati_do
# End of Guild class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Guild(bot))
# End of setup


# End of file
