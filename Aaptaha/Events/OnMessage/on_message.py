"""
Copyright (C) 2024  Gouenji Shuuya <aaptaha@gmail.com>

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
import discord
from discord.ext.commands import Bot


###############################################################################


async def sandesh_dekho(self: Bot, message: discord.Message) -> None:

    if message.author.bot:  # Do not respond to bots
        return

    # Fail silently if no perms to send messages in a guild
    if message.guild is not None:
        if not message.channel.permissions_for(message.guild.me).send_messages:
            return

    if message.content.startswith((*self.UPSARGA, self.user.mention)):
        # Text commands can run only if they ping the bot (see text_commands).
        pinged = message.content.startswith(self.user.mention)

        if pinged:
            message.content = message.content.split(self.user.mention, 1)[1]
            message.content = message.content.lstrip()

            # Use the default prefix, unless the command has one (like when
            # pasting an old command, which can have the Hindi prefix).
            if not message.content.startswith(self.UPSARGA):
                message.content = self.UPSARGA[0] + message.content

        # Same as process_commands(), but also notes if the bot was pinged.
        ctx = await self.get_context(message)
        ctx._pinged = pinged
        await self.invoke(ctx)
# End of on_message()


###############################################################################


# End of file
