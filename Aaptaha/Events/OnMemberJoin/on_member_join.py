"""
Copyright (C) 2019  Gouenji Shuuya <aaptaha@gmail.com>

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
import discord
from discord.ext.commands import Bot

# Import helper functions
from .add_to_db import add_member_to_db
from .evasion import curb_mute_evasion
from .pending_member import wait_for_acceptance
from .send_message import send_welcome_message


async def swaagat_hai(self: Bot, member: discord.Member) -> None:
    """When a member joins, add him to database."""
    guild = member.guild

    # Wait if member is pending (must accept rules before getting in).
    if member.pending:
        accepted = await wait_for_acceptance(self, member, guild)
        if not accepted:  # Didn't accept for too long, or removed from guild.
            return

    await send_welcome_message(member, guild)
    await add_member_to_db(self, member, guild)
    await curb_mute_evasion(self, member, guild)
# End of swaagat_hai()


# End of file
