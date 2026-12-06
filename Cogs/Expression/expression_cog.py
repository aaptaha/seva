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

# Import all Expression commands
from .Abhijeet.abhijeet_expression import jaanch
from .Angry.angry_expression import aagbabulaa
from .Bully.bully_expression import dabang
from .Chappal.chappal_expression import chappalastra
from .Cry.cry_expression import rondu
from .Foot.foot_expression import laat
from .Hug.hug_expression import jhappi
from .Kill.kill_expression import maaro
from .Pat.pat_expression import thapthap
from .Pout.pout_expression import tunak
from .Punch.punch_expression import dhishoom
from .Slap.slap_expression import kantaap
from .Smile.smile_expression import muskaan


class Expression(commands.Cog):
    """Express yourself or your mood for someone!"""

    # Initialise the cog class
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
    # End of __init__()

    # Bring functions in class scope by way of assignment
    abhijeet = jaanch
    angry = aagbabulaa
    bully = dabang
    chappal = chappalastra
    cry = rondu
    foot = laat
    hug = jhappi
    kill = maaro
    pat = thapthap
    pout = tunak
    punch = dhishoom
    slap = kantaap
    smile = muskaan
# End of Expression class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Expression(bot))
# End of setup


# End of file
