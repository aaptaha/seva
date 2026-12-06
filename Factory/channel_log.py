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

# Import standard library dependencies
import logging


###############################################################################


# Messages logged with this are for the bot's devs. They go to stderr, the log
# file, and once the bot is up, its log channel on Discord. For example:
#     channel_log.warning("Something is wrong, have a look.")
channel_log = logging.getLogger("Aaptaha.channel")

# Print them to stderr, like the other errors of the bot.
channel_log.addHandler(logging.StreamHandler())


###############################################################################


# End of file
