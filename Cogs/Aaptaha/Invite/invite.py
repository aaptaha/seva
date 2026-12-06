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
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="invite",
    description=("Get the link to add me in your server!\n"
                 "For meta server invite, use the about command."),
    brief="Invite me!",
    aliases=[
        "inv", "add", "आमन्त्रण", "आमंत्रण", "निमन्त्रण", "निमंत्रण",
        "આમન્ત્રણ", "આમંત્રણ", "નિમન્ત્રણ", "નિમંત્રણ",
        "ಆಮನ್ತ್ರಣ", "ಆಮಂತ್ರಣ", "ನಿಮನ್ತ್ರಣ", "ನಿಮಂತ್ರಣ", "ಆಹ್ವಾನ"
    ]
)
# Command definition starts
async def nimantran(self, ctx: commands.Context) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)

    await ctx.send(embed=create_embed(
        ctx,
        title=_("Here's the invite link!"),
        description=("<a:hiii:757125964596772915>\n"  # Send animated emoji
                     + "[" + _("Click here to invite me!") + "]"
                     + "(" + self.bot.get_invite_link() + ")"),
        thumbnail=asset_url(source=__file__, path="../Assets/namaste.png")
    ))
# End of nimantran()


# End of file
