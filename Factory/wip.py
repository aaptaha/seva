"""
Copyright (C) 2026  Gouenji Shuuya <aaptaha@gmail.com>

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
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def send_wip(ctx: Context) -> None:
    """Tell that the command isn't made yet, for commands still being made."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    wip = _("`{command}` is a work in progress, coming soon!")
    wip = "🚧 " + wip.format(command=ctx.invoked_with)

    await ctx.send(embed=create_embed(ctx, description=wip))
# End of send_wip()


# End of file
