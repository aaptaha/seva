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

# Import discord.py stuff
from discord import Embed
from discord.ext.commands import Bot


###############################################################################


# Log channels, in the order to try them: Aaptaha (Meta) server, then Guinea.
LOG_CHANNELS = (876686948801052683, 878198238916792350)


async def send_log(self: Bot, embeds: list[Embed]) -> None:
    """Send embeds in the first log channel which can be used."""
    for channel_id in LOG_CHANNELS:
        log_channel = self.get_channel(channel_id)

        # Skip channel which isn't there.
        if log_channel is None:
            continue

        # Skip channel where we can't send.
        if not log_channel.permissions_for(log_channel.guild.me).send_messages:
            continue

        await log_channel.send(embeds=embeds)
        return
# End of send_log()


###############################################################################


# End of file
