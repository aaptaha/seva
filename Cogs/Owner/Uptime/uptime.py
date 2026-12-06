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
import pendulum

# Import discord.py stuff
from discord import File
from discord.ext import commands

# Import embed factory and the number of error embeds generated (module var)
from Factory.embed import create_embed


# Command decorators
@commands.command(description="Bot uptime and number of commands ran")
# Command definition starts
async def kab_se(self, ctx: commands.Context, file: bool = False) -> None:
    uptime = create_embed(title="Ye rahe aankde:")

    when_boot = self.bot.get_boot_time()
    uptime.add_field(name="When", value=when_boot.to_day_datetime_string())

    delta = pendulum.now() - when_boot
    uptime.add_field(name="Uptime", value=delta.in_words(), inline=False)

    total = self.bot.get_commands_ran()
    uptime.add_field(name="Total calls", value=total, inline=False)

    successes = self.bot.get_command_successes()
    uptime.add_field(name="Completed invokes", value=successes, inline=False)

    errors = total - successes
    uptime.add_field(name="Errors", value=errors, inline=False)

    # Since error embeds are also made for on_command_error events
    invalid = create_embed.errors_generated - errors
    uptime.add_field(name="Completed but invalid invokes", value=invalid)

    await ctx.send(embed=uptime)

    if file:
        pretty = ""
        for key, value in self.bot.get_command_stats().items():
            pretty += f"{key} : {value}\n"
        await ctx.send(file=File(StringIO(pretty), filename="stats.txt"))
# End of kab_se()


# End of file
