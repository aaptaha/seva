"""
Copyright (C) 2020  Gouenji Shuuya <aaptaha@gmail.com>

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
import pendulum

# Import the subclassed bot class
from Aaptaha.aaptaha import Aaptaha

# Import logging function
from logger import set_logging


###############################################################################


# Time right now to set for bot's uptime calculation and logging.
boot_time = pendulum.now("Asia/Kolkata")

# Set up logging.
set_logging(boot_time)

# Run the bot with token.
Aaptaha(boot_time=boot_time).run(os.environ["TOKEN_BOT"])

# bot.run() ends when bot logs out.
print("Logged out.")


###############################################################################


# End of file
