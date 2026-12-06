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
    name="name",
    description="Want to know what my name means?",
    brief="Get a link to the dictionary for meaning of \"Aaptaha\"",
    aliases=["name_change", "नाम", "નામ", "ಹೆಸರು", "ನಾಮ"]
)
@commands.guild_only()
# Command definition starts
async def naam(self, ctx: commands.Context) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)

    title = _("About my name :)")

    name_info = _("Go to the following link to know the meaning of my name :")
    name_info += "\n https://www.wisdomlib.org/definition/apta#sanskrit \n"
    name_info += _("||I'm a good friend, ain't I? :)||")

    await ctx.send(embed=create_embed(
        ctx, title=title, description=name_info,
        thumbnail=self.bot.user.display_avatar.url
    ))
# End of naam


# End of file
