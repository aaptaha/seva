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

# Import standard library stuff
import asyncio

# Import discord.py stuff
import discord
from discord.ext import commands


# Command decorators
@commands.command(description="Change presence")
# Command definition starts
async def kya_hai(
    self, ctx: commands.Context,
    *, ye_hai: str = None
) -> None:
    if ye_hai is None:
        await ctx.send("Kehna kya chaahte ho??")
        return

    if ye_hai == "--default":
        await self.bot.change_presence(activity=self.bot.WASSUP)
        return

    if ye_hai[0].isdigit():
        activity_type = int(ye_hai[0])
        ye_hai = ye_hai[2:]
    else:
        activity_type = None

    if ye_hai.startswith("--day "):
        day = True
        ye_hai = ye_hai[6:]
    else:
        day = False

    if activity_type is None:
        activity = discord.Activity(name=ye_hai,
                                    type=discord.ActivityType.watching)
    elif activity_type == 1:
        activity = discord.Game(name=ye_hai)
    elif activity_type == 2:
        activity = discord.Activity(name=ye_hai,
                                    type=discord.ActivityType.listening)
    elif activity_type == 3:
        activity = discord.CustomActivity(name=ye_hai)
    else:
        await ctx.send("Which type??")
        return

    await self.bot.change_presence(activity=activity)
    await ctx.send("Set the activity" + (" for the day" if day else "") + "!")

    if day:
        await asyncio.sleep(86400)
        await self.bot.change_presence(activity=self.bot.WASSUP)
# End of kya_hai()


# End of file
