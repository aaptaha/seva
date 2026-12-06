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


# Define strings to use later
DESCRIPTION_AB = """
Anyboard sends a message to the anyboard channel when enough people react to \
it with the set emoji (normal emojis like ⭐ work too), with a link to the \
message. Each message is sent only once.

The author's own reaction doesn't count, and messages in the anyboard \
channel aren't sent again.

Server managers can set it up or disable it using the `config` command.
"""


@commands.command(
    name="anyboard",
    description=DESCRIPTION_AB,
    brief="Send messages to a channel when enough people react",
    aliases=["कुछपट्ट", "કંઈપટ્ટ", "ಯಾವುದೇಫಲಕ"]
)
@commands.has_permissions(administrator=True)
@commands.guild_only()
# Command definition starts
async def anyboard_toggle(
    self,
    ctx: commands.Context,
    toggle: str = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Boards are set up in the config command
    use_config_vro = _("Please use the `config` command for the time being!")
    await ctx.send(embed=create_embed(ctx, description=use_config_vro))
# End of anyboard_toggle()


# End of file
