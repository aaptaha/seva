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
import pickle
from typing import Optional

# Import external dependencies
import aiofiles
import aiofiles.os as asyncos

# Import discord.py stuff
import discord


async def send_welcome_message(
    member: discord.Member,
    guild: discord.Guild
) -> None:
    """For sending welcome message when a user joins."""
    welcome_path = f"./Dattaamshanidhi/{guild.id}/welcome.pickle"

    if not (await asyncos.path.isfile(welcome_path)):
        return

    # Legacy fix...
    setattr(discord.embeds, "_EmptyEmbed", None)

    # Get the welcome message embed and channel
    async with aiofiles.open(welcome_path, "rb") as f:
        welcome_dict = pickle.loads(await f.read())

    # Get the channel
    channel = member.guild.get_channel(welcome_dict["channel_id"])

    if channel is None:  # In case the channel is deleted
        return

    # Check for required perms
    perms = channel.permissions_for(guild.me)
    if not (perms.send_messages and perms.embed_links):
        return

    # Get the embed
    embed = welcome_dict["embed"]
    content = None

    def substitute(embed_str: Optional[str]) -> Optional[str]:
        """For substituing placeholders."""
        nonlocal content

        if isinstance(embed_str, str):  # Can be None too
            embed_str = embed_str.replace("{server}", guild.name)
            if "{user}" in embed_str:
                content = member.mention
                embed_str = embed_str.replace("{user}", member.mention)

        return embed_str
    # End of substitute()

    embed.title = substitute(embed.title)
    embed.description = substitute(embed.description)

    try:
        await channel.send(content, embed=embed)
    except Exception as e:
        print(f"For {guild.name}, {guild.id} :\n{e}")
# End of send_welcome_message()


# End of file
