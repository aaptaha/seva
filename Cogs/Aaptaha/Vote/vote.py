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

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="vote",
    description="Vote for the bot on top.gg!",
    brief="Vote for the bot!",
    aliases=["मतदान", "મતદાન", "ಮತದಾನ"]
)
# Command definition starts
async def matdaan(self, ctx: commands.Context) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)

    vote = create_embed(ctx, title=_("Vote for me!"),
                        description=_("Vote on following links. Thanks!"))

    vote.add_field(name="top.gg", inline=False,
                   value="https://aaptaha.github.io/vote-topgg")

    vote.add_field(name=_("Discord Bot List"), inline=False,
                   value="https://aaptaha.github.io/vote-dbl")

    await ctx.send(embed=vote)
# End of matdaan()


# End of file
