"""
Copyright (C) 2021  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import standard library dependencies
from typing import Optional

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def valid_inputs(
    ctx: Context,
    to_pwn: Optional[list[discord.Member]],
    topic: Optional[str]
) -> bool:
    """Usual checks are placed here to shorten the main command function"""
    _ = anuvaadak(source=__file__, ctx=ctx)

    fail = ""
    aaptaha = ctx.guild.me  # Member object of self
    bold = True

    # Check for required permissions
    if not aaptaha.guild_permissions.manage_roles:
        fail = _("I need `manage roles` to manage the debate.")

    # Check if some other members to debate with are provided
    elif to_pwn is None or len(to_pwn) == 1:
        fail = _("Ping other members to debate with.")

    # Check for bots
    elif any(member.bot for member in to_pwn):
        if aaptaha in to_pwn:  # Mentioned Aaptaha
            fail = _("Yeah no, I'm not gonna waste time debating with you.")
        else:
            fail = _("Why do you want to debate with bots? Get a life!")

    # Check if Aaptaha is above all the members in hierarchy
    elif any(member.top_role >= aaptaha.top_role for member in to_pwn
             if not member.guild_permissions.administrator):
        fail = _("Promote me above the mentioned non-admins.")

    # Check if the debate topic is provided
    elif topic is None:
        fail = _("Give the topic of the debate.")

    # All checks successful if fail is empty, else something didn't validate
    if fail:
        await ctx.send(embed=create_embed(ctx, error=True, description=fail,
                                          bold_description=bold))
        return False
    else:
        return True
# End of valid_inputs()


# End of file
