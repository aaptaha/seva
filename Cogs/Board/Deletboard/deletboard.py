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

# Import how old messages deletboard can delete
from Aaptaha.Events.OnReactionAdd.Boards.boards import DELETBOARD_MAX_AGE


# Define strings to use later
MINUTES = int(DELETBOARD_MAX_AGE.total_seconds() // 60)

DESCRIPTION_DB = f"""
Deletboard deletes a message when enough people react to it with the set \
emoji, within {MINUTES} minutes of it being sent. The message is then sent in \
the deletboard channel, with a link to where it was.

The author's own reaction doesn't count, and messages in the deletboard \
channel aren't deleted.

Server managers can set it up or disable it using the `config` command.
"""


@commands.command(
    name="deletboard",
    description=DESCRIPTION_DB,
    brief="Delete messages when enough people react",
    aliases=["विलुप्तपट्ट", "વિલુપ્તપટ્ટ", "ವಿಲುಪ್ತಫಲಕ"]
)
@commands.has_permissions(administrator=True)
@commands.guild_only()
# Command definition starts
async def deletboard_toggle(
    self,
    ctx: commands.Context,
    toggle: str = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Boards are set up in the config command
    use_config_vro = _("Please use the `config` command for the time being!")
    await ctx.send(embed=create_embed(ctx, description=use_config_vro))
# End of deletboard_toggle()


# End of file
