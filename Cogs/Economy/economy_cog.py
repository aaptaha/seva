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

# Import external dependencies
import aiofiles.os as asyncos

# Import discord.py stuff
from discord.ext import commands

# Import all economy commands
from .Balance.balance import paisaa
from .Daily.daily import praataha
from .Give.give import denaa
from .Leaderboard.leaderboard import shreni
from .Take.take import lenaa

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


class Economy(commands.Cog):
    """All commands related to economy and money management."""

    # Initialise the cog class
    def __init__(self, bot: commands.Context) -> None:
        self.bot = bot
    # End of __init__()

    # Checks if database file exists before executing any command of this cog
    async def cog_check(self, ctx: commands.Context) -> bool:
        db_path = f"./Dattaamshanidhi/{ctx.guild.id}/SQL/database.db"
        if await asyncos.path.isfile(db_path):
            return True
        else:
            _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)

            await ctx.send(embed=create_embed(
                ctx, error=True, no_donate_str=True,
                description=_("No DB\nRecreate/reinvite\nJoin meta server")))

            return False
    # End of cog_check()

    def db_error(self, ctx: commands.Context) -> str:
        """Return a string saying there is database error."""
        _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)
        return _("Problem with economy db.\nReinvite\nUse recreate cmd")
    # End of db_error()

    # Bring functions in the class scope by way of assignment
    balance = paisaa
    daily = praataha
    give = denaa
    leaderboard = shreni
    take = lenaa
# End of Economy class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Economy(bot))
# End of setup


# End of file
