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


# Command decorators
@commands.command(description="Shutdown bot")
# Command definition starts
async def band_hoja(self, ctx: commands.Context) -> None:

    await ctx.send("Shutting down...." + "\n" + "बंद हो रहा है.... ")

    # Create a file to explicitly signal to caller that we should stop.
    open(".shutdown", "w+").close()  # Fast operation

    await self.bot.close()
# End of band_hoja()


# End of file
