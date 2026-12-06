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
from Factory.asset_url import asset_url
from Factory.embed import create_embed

# Import factory functions
from Factory.translator import anuvaadak


# Command decorators
@commands.cooldown(1, 30, commands.BucketType.user)
@commands.command(
    name="credits",
    description="Credits for different parts of bot.",
    brief="Self-explanatory name.",
    aliases=["श्रेय", "શ્રેય", "ಶ್ರೇಯ"]
)
@commands.guild_only()
# Command definition starts
async def shreya(self, ctx: commands.Context) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)

    credits = create_embed(ctx, title=_("**Credits**"),
                           thumbnail=asset_url(source=__file__,
                                               path="../Assets/namaste.png"))

    gouenji = _("Gouenji Shuuya")
    credits.add_field(name=_("**Developer**"), value=gouenji)

    # Who translated each language, one per line
    llm = _("LLM skilled by {name}").format(name=gouenji)
    translators = ((_("English"), gouenji), (_("Hindi"), gouenji),
                   (_("Gujarati"), llm), (_("Kannada"), llm))
    translated_by = "\n".join(language + ": " + translator
                              for language, translator in translators)
    credits.add_field(name=_("**Translator**"), inline=False,
                      value=translated_by)

    await ctx.send(embed=credits)
# End of shreya()


# End of file
