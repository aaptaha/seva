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

# Import discord.py stuff
from discord.ext.commands import Bot

# Import factory functions
from Factory.embed import create_embed


###############################################################################


class LogChannelHandler(logging.Handler):
    """Logging handler which sends the messages in the bot's log channel."""

    def __init__(self, bot: Bot) -> None:
        super().__init__()
        self.bot = bot
    # End of __init__()

    def emit(self, record: logging.LogRecord) -> None:
        # Channels can't be found before the bot is ready, so skip till then.
        if not self.bot.is_ready():
            return

        try:
            # Red for errors, yellow for warnings and below.
            color = 0xe74c3c if record.levelno >= logging.ERROR else 0xf1c40f

            # Same size limit as the error log (4096 chars in a description).
            message = self.format(record)[:4000]
            embed = create_embed(title=record.levelname.title(), color=color,
                                 description=f"```\n{message}\n```")

            # emit() can't wait, so send in the background.
            self.bot.loop.create_task(self.bot.send_log([embed]))
        except Exception:
            self.handleError(record)
    # End of emit()
# End of LogChannelHandler class


###############################################################################


# End of file
