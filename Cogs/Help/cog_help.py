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
from discord.ext.commands import Cog, Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def send_cog_help(self, ctx: Context, cog: Cog) -> None:
    _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)

    # Commands in the cog
    commands = cog.get_commands()  # List

    title = _("Category: {category}").format(category=cog.qualified_name)
    title = "**" + title + "**"

    # Tell how to get help on a command, then list the commands.
    description = _("Use `/help command` to get help on a command.")
    description += "\n" + _("Following are the commands available:")

    cog_help = create_embed(ctx, title=title, description=description)

    for command in commands:
        if not command.hidden:
            cog_help.add_field(name=command.name, value=str(command.brief),
                               inline=False)

    await ctx.send(embed=cog_help)
# End of send_cog_help()


# End of file
