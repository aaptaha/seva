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

# Import all owner commands
from .AddMoney.add_money import paisa_do
from .ChangePresence.change_presence import kya_hai
from .Execute.execute_command import chalao
from .GuildsInfo.guilds_info import kahan_kahan
from .LeaveGuild.leave_guild import gaddi_lele
from .Restart.restart import on_off
from .Shutdown.shutdown import band_hoja
from .Update.update import naveentam
from .Uptime.uptime import kab_se


class Owner(commands.Cog):
    """All general bot-owner only commands affecting bot run & maintanence."""

    # Initialise the cog class
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
    # End of __init__()

    # Checks before executing any command of this cog
    async def cog_check(self, ctx):
        # Disallow those who are not me
        return await self.bot.is_owner(ctx.author)
    # End of cog_check()

    # Bring functions in class scope by way of assignment
    add_money = paisa_do
    change_presence = kya_hai
    execute_command = chalao
    guilds_info = kahan_kahan
    leave_guild = gaddi_lele
    restart = on_off
    shutdown = band_hoja
    update = naveentam
    uptime = kab_se
# End of Owner class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Owner(bot))
# End of setup


# End of file
