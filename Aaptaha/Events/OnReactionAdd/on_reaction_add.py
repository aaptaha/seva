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

# Import external dependencies
import aiofiles.os as asyncos

# Import discord.py stuff
import discord
from discord.ext.commands import Bot

# Import boards (deletboard and anyboard)
from .Boards.boards import (
    ANYBOARD, DELETBOARD, DELETBOARD_MAX_AGE, already_on_anyboard, board_path,
    deleted_by_deletboard, emote_of, fetch_message, first_time_on_anyboard,
    get_board, reaction_count
)
from .Boards.board_post import get_board_channel, post_to_board


async def pratikriyaa(
    self: Bot,
    payload: discord.RawReactionActionEvent
) -> None:
    """
    Check for boards on a reaction. It's the raw event, so that reactions on
    old messages (not in the cache, like from before a restart) work too.
    """

    # We only proceed if it is a *guild* "TextChannel"
    channel = self.get_channel(payload.channel_id)
    if not isinstance(channel, discord.TextChannel):
        return

    # Allow only SFW text channels in a guild to post to the boards
    if channel.is_nsfw():
        return

    # Check both the boards
    for board in (DELETBOARD, ANYBOARD):

        # If the board is enabled, then the file exists
        path = board_path(payload.guild_id, board)
        if not await asyncos.path.isfile(path):
            continue

        # Get the settings object (pickle dump) from the file
        settings = await get_board(path)
        if settings is None:
            continue

        # Messages in the board's own channel aren't sent to it again
        if payload.channel_id == settings.get_channel_id():
            continue

        # Proceed only if the reaction matches with the set one
        if emote_of(payload.emoji) != settings.get_emote_id():
            continue

        # Skip messages already sent to the board, before getting the message
        if board == DELETBOARD:
            if payload.message_id in deleted_by_deletboard:
                return  # It's deleted, so nothing more to do

            # Deletboard is only for recent messages. The message's ID tells
            # when it was sent, so the message isn't needed for this.
            sent_at = discord.utils.snowflake_time(payload.message_id)
            if discord.utils.utcnow() - sent_at > DELETBOARD_MAX_AGE:
                continue

        elif await already_on_anyboard(self, payload.guild_id,
                                       payload.message_id):
            continue

        # Get the message, which can be old and so not in the cache
        message = await fetch_message(self, channel, payload.message_id)
        if message is None:
            continue

        # The author's own reaction doesn't count
        if message.author.id == payload.user_id:
            try:
                await message.remove_reaction(
                    payload.emoji, discord.Object(id=payload.user_id)
                )
            except discord.HTTPException:
                pass  # Like if I can't manage messages there
            return

        # Trigger when the reactions reach the set number. It can be more if
        # some were added together, like before getting the message.
        if (
            reaction_count(message, settings.get_emote_id())
            < settings.get_number()
        ):
            continue

        # Deletboard deletes the message and sends it in its channel, once
        if board == DELETBOARD:
            if message.id not in deleted_by_deletboard:
                deleted_by_deletboard[message.id] = None
                await post_to_board(message, payload.emoji,
                                    settings.get_channel_id(), delete=True)
            return  # The message is gone, so nothing more to do

        # Anyboard only sends it, and only once. It's remembered as sent
        # before sending, so first check that it can be sent.
        if (
            get_board_channel(message.guild, settings.get_channel_id())
            is not None
            and await first_time_on_anyboard(self, message)
        ):
            await post_to_board(message, payload.emoji,
                                settings.get_channel_id(), delete=False)
# End of pratikriyaa()


# End of file
