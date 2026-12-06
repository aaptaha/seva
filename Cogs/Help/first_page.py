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
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def send_first_page(self, ctx: Context) -> None:
    _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)

    title = "**" + _("Aaptaha help page") + "**"

    # Tell how to get help on a category, then list the categories.
    description = _("Use `/help category` to get help on a category.")
    description += "\n" + _("Following are the categories available:")

    first_page = create_embed(ctx, title=title, description=description)

    for cog in self.bot.cogs.values():
        if (
            cog.qualified_name not in ("Owner", "Listing", "Help")
            and cog.get_commands()  # Check if list isn't empty => cmds exist
        ):
            first_page.add_field(name=cog.qualified_name, inline=False,
                                 value=cog.description)

    await ctx.send(embed=first_page)
# End of send_first_page()


# End of file
