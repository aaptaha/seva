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
from typing import Optional, Union

# Import external dependencies
import aiosqlite

# Import custom types
from .types import iterable_sql_params_type, sequence_sql_params_type


async def executemany_sql(
    self,
    statement: str,
    *,
    params: Optional[
                Union[iterable_sql_params_type, sequence_sql_params_type]
            ],
    guild_id: int,
    cursor: bool = False,
    create_db: bool = False
) -> Optional[aiosqlite.cursor.Cursor]:
    """Execute many SQL statements and optionally return the cursor."""

    try:
        conn = await self.get_sqlite_conn(guild_id, create_db=create_db)

        # No database (like if it was deleted), so fail like SQLite does, as
        # the commands handle that.
        if conn is None:
            raise aiosqlite.OperationalError("No database for the server.")

        args = (statement,) if params is None else (statement, params)
        sql_cursor = await conn.executemany(*args)
        return sql_cursor if cursor else None
    except Exception:
        raise
# End of executemany_sql()


# End of file
