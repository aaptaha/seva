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
from Factory.numbers import format_number
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="about",
    description="Shows information about the bot",
    brief="About me",
    aliases=["परिचय", "પરિચય", "ಪರಿಚಯ"]
)
# Command definition starts
async def parichay(self, ctx: commands.Context) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)

    # Ritus for use in release name. Making variables so that translation file
    # won't have to change everytime the release name is changed.

    vasanta = _("Vasanta")       # noqa: F841 (It'll be unused if not in ver.)
    greeshma = _("Greeshma")     # noqa: F841
    varshaa = _("Varshaa")       # noqa: F841
    sharad = _("Sharad")         # noqa: F841
    hemanta = _("Hemanta")       # noqa: F841
    shishira = _("Shishira")     # noqa: F841

    title = _("**About me**")

    description = _("Namaste! Aaptaha caters with Indian tinge. Use `help`.")
    description += "\n\u200b"  # For adding a breathable space

    about = create_embed(ctx, title=title, description=description,
                         thumbnail=self.bot.user.display_avatar.url)

    release_season = hemanta
    release_year = 2026

    # Release version: <season> <year>
    release = release_season
    release += " " + format_number(release_year, ctx=ctx, commas=False)
    about.add_field(name=_("**Release**"), value=release)

    num_guilds = format_number(len(self.bot.guilds), ctx=ctx)
    about.add_field(name=_("**Servers serving**"), value=num_guilds)

    num_users = format_number(len(self.bot.users), ctx=ctx)
    about.add_field(name=_("**Unique users**"), value=num_users)

    server_link = "[" + _("Join here") + "](https://discord.gg/XEzy2Y5)"
    about.add_field(name=_("**Aaptaha (Meta)**"), value=server_link)

    # Link to the bot's source code, since it's under the AGPLv3+.
    source = "[" + _("Github") + "](https://github.com/aaptaha/seva)"
    source += " (AGPLv3+)"
    about.add_field(name=_("**Source**"), value=source)

    # Links to the terms of service and the privacy policy
    tos = "[" + _("ToS") + "](https://github.com/aaptaha/terms-of-service)"
    privacy = ("[" + _("Privacy") + "]"
               + "(https://github.com/aaptaha/privacy-policy)")
    about.add_field(name=_("**Policies**"), value=tos + " · " + privacy)

    await ctx.send(embed=about)
# End of parichay


# End of file
