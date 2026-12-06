"""
Copyright (C) 2026  Gouenji Shuuya <aaptaha@gmail.com>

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


async def open_bank_accounts(self, guild_id: int, *user_ids: int) -> None:
    """
    Open bank accounts (with ₹0) for the users who don't have one, like those
    who joined while the bot was offline. Else reading their money finds
    nothing, and adding to it does nothing.

    Raises aiosqlite.Error if it fails, like other SQL functions.
    """
    # Add a row for each user, unless they already have one
    await self.executemany_sql(
        "INSERT OR IGNORE INTO bank VALUES(?, 0);",
        params=[(user_id,) for user_id in user_ids], guild_id=guild_id
    )

    # Save them
    await self.commit_sql_transaction(guild_id)
# End of open_bank_accounts()


# End of file
