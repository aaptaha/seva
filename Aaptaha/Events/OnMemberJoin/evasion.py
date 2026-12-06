"""
Copyright (C) 2022  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import external dependencies
import aiofiles.os as asyncos

# Import discord.py stuff
import discord
from discord.ext.commands import Bot

# Import helper function
from Cogs.Moderation.Mute.get_config import get_mute_role


async def curb_mute_evasion(
    bot: Bot,
    member: discord.Member,
    guild: discord.Guild
):
    """If member was muted, add mute him. Must not be allowed to evade mute."""

    # Path to pre-mute role files
    mute_path = f"./Dattaamshanidhi/{guild.id}/Mutes/{member.id}.pickle"

    if not (await asyncos.path.isfile(mute_path)):
        return

    mute_role = await get_mute_role(bot, guild)  # Can also be an error str

    if isinstance(mute_role, discord.Role) and mute_role < guild.me.top_role:
        evade = ("This user was muted earlier, and subsequently left the "
                 "server. Muting again in order to curb mute evasion by"
                 "rejoining.")
        await member.edit(roles=[mute_role], reason=evade)
# End of curb_mute_evasion()


# End of file
