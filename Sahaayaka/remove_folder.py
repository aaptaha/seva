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

# Import standard library dependencies
import os

# Import external dependencies
import aiofiles.os as asyncos


async def aio_rmtree(path: str):
    """Asynchronously delete a non-empty directory."""

    for root, directories, files in os.walk(path, topdown=False):
        # First delete all files, then the remaining empty folders
        for file in files:
            await asyncos.remove(os.path.join(root, file))
        for directory in directories:
            await asyncos.rmdir(os.path.join(root, directory))

    # The directory has been emptied. Now delete it
    await asyncos.rmdir(path)
# End of aio_rmtree()


# End of file
