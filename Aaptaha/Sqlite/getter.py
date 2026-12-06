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

# Import external dependencies
import aiofiles.os as asyncos
import aiosqlite


async def get_sqlite_conn(
    self,
    guild_id: int,
    *,
    create_db: bool = False
) -> Optional[aiosqlite.Connection]:
    """Return the connection to guild's DB after making sure it's active"""

    # Path to SQLite3 database
    db = f"./Dattaamshanidhi/{guild_id}/SQL/database.db"

    if guild_id not in self._sqlite_conns:  # If no exisiting connection
        if create_db or await asyncos.path.isfile(db):
            try:
                self._sqlite_conns[guild_id] = await aiosqlite.connect(db)
            except aiosqlite.OperationalError:
                print(f"Cannot connect to DB for {guild_id}.")
                return None
            else:
                return self._sqlite_conns[guild_id]
        else:
            return None  # DB doesn't exist

    # Now, connection is there, verify it's active, & return appropriately
    try:
        conn = self._sqlite_conns[guild_id]
        await conn.execute("SELECT 1;")
    except ValueError as e:
        if str(e) == "no active connection" and await asyncos.path.isfile(db):
            self._sqlite_conns[guild_id] = await aiosqlite.connect(db)
            return self._sqlite_conns[guild_id]
        else:
            try:
                await self._sqlite_conns[guild_id].close()
            except Exception as e:
                print(f"In get_sqlite_conn while closing conn:\n{e}")
            finally:
                del self._sqlite_conns[guild_id]
            # This will call the function again and the first block under
            # `if` will be executed, which makes the connection again if db
            # is there or will return None otherwise.
            return await self.get_sqlite_conn(guild_id)
    else:
        return self._sqlite_conns[guild_id]
# End of get_sqlite_conn()
