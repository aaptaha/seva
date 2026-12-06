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
import pendulum


def set_boot_time(self, now: pendulum.DateTime = None) -> None:
    """Time when bot booted up. Useful for calculating uptime later."""
    if now is None:
        self._boot_time = pendulum.now("Asia/Kolkata")
    else:
        self._boot_time = now
# End of set_boot_time()


# End of file
