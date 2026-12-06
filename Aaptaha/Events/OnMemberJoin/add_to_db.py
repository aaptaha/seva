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
import aiosqlite

# Import discord.py stuff
import discord
from discord.ext.commands import Bot


async def add_member_to_db(
    bot: Bot,
    member: discord.Member,
    guild: discord.Guild
) -> None:
    """Add a member to server database."""

    # Path to database
    db_path = f"./Dattaamshanidhi/{guild.id}/SQL/database.db"

    # Add member to DB
    if await asyncos.path.isfile(db_path):
        try:
            # Open the member's bank account
            await bot.open_bank_accounts(guild.id, member.id)
        except aiosqlite.OperationalError:
            print(f"Member add to DB failed in {guild.id}, {guild.name}.")
# End of add_member_to_db()


# End of file
