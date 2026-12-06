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

# Import standard library dependencies
from io import StringIO

# Import external dependencies
from tabulate import tabulate

# Import discord.py stuff
import discord
from discord.ext import commands


# Command decorators
@commands.command(description="Number of guilds (and users/file) the bot's in")
# Command definition starts
async def kahan_kahan(
    self, ctx: commands.Context,
    file: str = None,
    users: str = None
) -> None:

    await ctx.send("Okay, please wait...")

    await ctx.send(f"Bot is in {len(self.bot.guilds)} guilds!")

    if users == "--users":
        sum_members = sum(guild.member_count for guild in self.bot.guilds)
        await ctx.send(f"Users = {sum_members}")

    if file != "--file":
        return

    guilds = [(serv.name, serv.id, str(serv.owner), serv.member_count)
              for serv in self.bot.guilds]
    guilds.sort(reverse=True, key=(lambda x: x[3]))  # Sort by member count

    guilds_table = StringIO(tabulate(
        guilds,
        headers=["Name", "ID", "Owner", "Members"],
        maxcolwidths=[54, 20, 40, 6],  # Total width = 120 chars
        tablefmt="fancy_grid"
    ))

    await ctx.send(file=discord.File(guilds_table, filename="guilds.txt"))
# End of kahan_kahan()


# End of file
