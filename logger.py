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
import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

# Import external dependencies
import pendulum


def set_logging(boot_time: pendulum.DateTime) -> None:
    """Set logging (One file per day; retain for 7 days)"""

    # Make dir if it does not exist, and log to file with boot datetime.
    log_dir = Path("../logs/main")
    log_dir.mkdir(parents=True, exist_ok=True)
    now = boot_time.to_datetime_string().replace(" ", "_")

    day_handler = TimedRotatingFileHandler(
        filename=(log_dir / (now + "_.log")),
        when="d",        # _ for appending after the timed rotation of the logs
        interval=1,
        backupCount=7
    )

    formatter = logging.Formatter(
        fmt=("Time: {asctime} || Logger: {name} || Module: {module} || "
             "Level: {levelname} || Message:\n{message}\n\n"),
        style="{"
    )

    day_handler.setFormatter(formatter)

    """
    Debug level logs for all except:
    - discord.gateway: It will spam every command call, user and guild info,
                       and every event in the logs, which we don't need. Plus,
                       since user messages trigger an event, we do NOT want to
                       log it.
    - discord.client: Dispatching event spam
    """

    logging.basicConfig(handlers=[day_handler], level=logging.DEBUG)
    logging.getLogger("discord.gateway").setLevel(logging.WARN)
    logging.getLogger("discord.client").setLevel(logging.WARN)
    logging.getLogger("aiosqlite").setLevel(logging.WARN)
# End of set_logging()


# End of file
