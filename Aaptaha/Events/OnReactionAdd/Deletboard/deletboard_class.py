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

# Import standard library dependencies
from typing import Optional


class DeletboardSettings():

    def __init__(self) -> None:
        # Emoji's ID which will trigger our methods
        self.__emote_id = None
        # Number of reactions required to delete message
        self.__number = None
        # Channel's ID in which to send the deleted message
        self.__channel_id = None

    def set_emote_id(self, id: int = None):
        self.__emote_id = id

    def set_number(self, number: int = None):
        self.__number = number

    def set_channel_id(self, id: int = None):
        self.__channel_id = id

    def get_emote_id(self) -> Optional[int]:
        return self.__emote_id

    def get_number(self) -> Optional[int]:
        return self.__number

    def get_channel_id(self) -> Optional[int]:
        return self.__channel_id
# End of DeletboardSettings()


# End of file
