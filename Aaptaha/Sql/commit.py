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


async def commit_sql_transaction(self, guild_id: int) -> None:
    """Commit all changes in transaction."""
    # TODO: Currently, there's only one conn so everything is committed.

    try:
        await self._sqlite_conns[guild_id].commit()
    except KeyError:
        raise ValueError(f"No connection to guild ID {guild_id} found.")
# End of commit_sql_transaction()


# End of file
