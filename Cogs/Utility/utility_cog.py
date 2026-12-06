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

# Import standard library dependencies
from datetime import datetime

# Import external dependencies
import pendulum

# Import discord.py stuff
from discord.utils import format_dt
from discord.ext import commands

# Import factory functions
from Factory.gujarati import gujarati_duration, is_gujarati
from Factory.hindi import hindi_duration, is_hindi
from Factory.kannada import is_kannada, kannada_duration
from Factory.translator import anuvaadak

# Import all utility commands
from .Avatar.avatar import chhavi
from .Maths.calculate import ganita
from .Ping.ping import spanda
from .Say.say import bolo
from .Server.server import sangh
from .Team.team import toli
from .User.user import vyakti
from .Wikipedia.wikipedia import wiki

from .fetch_member import fetch_member_or_send_fail


class Utility(commands.Cog):
    """Useful utility commands for multipurpose uses."""

    # Initialise the cog class
    def __init__(
        self,
        bot: commands.Bot,
        fetch_member=fetch_member_or_send_fail
    ):
        self.bot = bot
        self.fetch_member_or_send_fail = fetch_member
    # End of __init__()

    def get_formatted_timestamp_str(self, dt: datetime) -> str:
        """To send in the format "01 Janurary 1970, 00:00:00"."""
        return (format_dt(dt, style="D") + ", " + format_dt(dt, style="T"))
    # End of get_formatted_timestamp_str()

    def get_roughly_relative_str(
        self,
        ctx: commands.Context,
        dt: datetime,
        ago_only: bool = False
    ) -> str:
        """To send the rough relative time, for human consumption."""
        _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)

        ago_str = pendulum.instance(dt).diff_for_humans()
        ago_str = ago_str.replace("ago", _("ago")).replace("a few", _("a few"))

        if is_hindi(ctx):
            ago_str = hindi_duration(ago_str)
        elif is_gujarati(ctx):
            ago_str = gujarati_duration(ago_str)
        elif is_kannada(ctx):
            ago_str = kannada_duration(ago_str)

        if ago_only:
            return ago_str
        else:
            return ("〈 " + _("Roughly") + " " + ago_str + " 〉")
    # End of get_roughly_relative_str()

    # Bring functions in the class scope by way of assignment
    avatar = chhavi
    maths = ganita
    ping = spanda
    say = bolo
    server = sangh
    team = toli
    user = vyakti
    wikipedia = wiki
# End of Utility class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Utility(bot))
# End of setup


# End of file
