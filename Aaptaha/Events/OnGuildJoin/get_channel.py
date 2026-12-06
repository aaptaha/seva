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
from typing import Optional

# Import discord.py stuff
from discord import Guild, TextChannel


def get_channel_with_perms(guild: Guild) -> Optional[TextChannel]:

    def has_perms(channel: TextChannel) -> bool:
        return channel.permissions_for(guild.me).send_messages

    def split_name_lower(name: str) -> list[str]:
        return name.lower().replace("_", "-").split("-")

    if guild.system_channel is not None and has_perms(guild.system_channel):
        yield guild.system_channel
        return  # Stop generator
    else:
        explicit_bot_channels = []
        maybe_bot_channels = []
        other_channels = []

        for channel in guild.text_channels:
            if any(i in split_name_lower(channel.name) for i in ("bot", "🤖")):
                explicit_bot_channels.append(channel)
            elif any(i in channel.name for i in ("bot", "🤖")):
                maybe_bot_channels.append(channel)
            else:
                other_channels.append(channel)

        arranged_channels_list = (explicit_bot_channels + maybe_bot_channels +
                                  other_channels)

        for channel in arranged_channels_list:
            if has_perms(channel):
                yield channel
        else:
            yield None
            return  # Stop generator
# End of get_channel_with_perms()


# End of file
