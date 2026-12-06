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

# Import external dependencies
import aiofiles.os as asyncos

# Import external dependencies
import aiosqlite


async def populate_sqlite_conns(self) -> None:
    """Open SQLite connection for every guild and store them in a dict."""

    for guild in self.guilds:
        # Skip if already connected (this runs again on reconnecting), so that
        # the connection isn't replaced and left open.
        if guild.id in self._sqlite_conns:
            continue

        # Path for SQLite DB
        db = f"./Dattaamshanidhi/{guild.id}/SQL/database.db"

        # If the DB file is not there, don't bother connecting
        if not await asyncos.path.isfile(db):
            continue

        try:
            self._sqlite_conns[guild.id] = await aiosqlite.connect(db)
        except aiosqlite.OperationalError:
            print(f"Cannot connect to DB for {guild.id} ({guild.name}).")
# End of populate_sqlite_conns()


# End of file
