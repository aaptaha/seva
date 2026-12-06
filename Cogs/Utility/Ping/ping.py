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

# Import factory functions
from Factory.embed import create_embed
from Factory.numbers import format_number
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="ping",
    description="See the time it takes to reply ; bot latency",
    brief="Ping the bot!",
    aliases=["स्पन्द", "स्पंद", "સ્પન્દ", "સ્પંદ", "ಸ್ಪನ್ದ", "ಸ್ಪಂದ"]
)
@commands.guild_only()
# Command definition starts
async def spanda(self, ctx: commands.Context) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    latency = format_number(round((self.bot.latency * 1000), 2),
                            ctx=ctx, commas=False)

    title = _("Pong! 🏓")
    pong = (latency + " " + _("milliseconds.") + "\n"
            + _("(This doesn't indicate the speed of bot.)"))

    await ctx.send(embed=create_embed(ctx, title=title, description=pong))
# End of spanda()


# End of file
