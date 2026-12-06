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
from typing import Union

# Import external dependencies
import aiosqlite

# Import discord.py stuff
import discord
from discord.ext.commands import Bot, Context

# Import factory functions
from Factory.translator import anuvaadak


async def get_mute_role(
    bot: Bot,
    guild: discord.Guild,
    ctx: Context = None
) -> Union[discord.Role, str]:
    """Get mute role for the guild, and return that role, or an error string"""
    _ = anuvaadak(source=__file__, ctx=ctx)

    error_msg = _("Pls set mute role! Server manager use `/aa config`.")

    # Get the mute role set in guild's database

    try:
        cursor = await bot.execute_sql(
            "SELECT value FROM config WHERE setting = 'mute';",
            params=None, guild_id=guild.id, cursor=True
        )

    except aiosqlite.Error:
        return error_msg

    else:
        # cursor.fetchall returns list of tuple, here like [(92385432743489,)]
        # where 92385432743489 is the role id
        # If mute role is not set, it returns 0
        stored_id = (await cursor.fetchall())[0][0]

        if stored_id == 0:
            return error_msg

        else:
            mute_role = discord.utils.get(guild.roles, id=stored_id)

            if mute_role is None:
                fail = _("Cannot find mute role with ID {stored_id}.") + "\n"
                fail = fail.format(stored_id=stored_id)
                return (fail + error_msg)
            else:
                return mute_role
# End of get_mute_role()


# End of file
