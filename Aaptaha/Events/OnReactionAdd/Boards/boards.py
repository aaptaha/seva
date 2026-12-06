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
import pickle
from datetime import timedelta
from typing import Optional, Union

# Import external dependencies
import aiofiles
from cachetools import TTLCache

# Import discord.py stuff
import discord
from discord.ext.commands import Bot

# Import class for board settings (kept there, as saved settings refer to it)
from ..Deletboard.deletboard_class import DeletboardSettings


###############################################################################


# The boards, named by the folder having their settings
DELETBOARD = "Deletboard"  # Deletes the message and sends it in its channel
ANYBOARD = "Anyboard"      # Only sends the message in its channel

# Anyboard remembers the messages it sent, so as to not send them again
SQL_CMD_ANYBOARD = """
    CREATE TABLE IF NOT EXISTS anyboard (
    message_id    INTEGER    NOT NULL    PRIMARY KEY
    );
"""

# Deletboard deletes only the messages sent within this long, since it's for
# things which shouldn't be there right now. Older ones are for moderators.
DELETBOARD_MAX_AGE = timedelta(minutes=5)

# Messages deleted by deletboard recently. Two reactions at the same time can
# both get the message before it's deleted, so this makes sure that it's sent
# only once. Kept for 10 minutes (600 seconds).
deleted_by_deletboard = TTLCache(maxsize=float('inf'), ttl=600)


###############################################################################


def board_path(guild_id: int, board: str) -> str:
    """Path of a board's settings file, which exists only if it's enabled."""
    return f"./Dattaamshanidhi/{guild_id}/{board}/settings.pickle"
# End of board_path()


async def get_board(path: str) -> Optional[DeletboardSettings]:
    """Return the board's settings object, or None if it isn't one."""
    async with aiofiles.open(path, "rb") as f:
        settings = pickle.loads(await f.read())

    return settings if isinstance(settings, DeletboardSettings) else None
# End of get_board()


def emote_of(
    emoji: Union[discord.Emoji, discord.PartialEmoji, str]
) -> Union[int, str]:
    """How an emoji is stored in settings: ID for custom ones, else itself."""
    if isinstance(emoji, str):
        return emoji

    # Normal emojis (like ⭐) in reaction events are PartialEmoji without ID
    return emoji.name if emoji.id is None else emoji.id
# End of emote_of()


###############################################################################


async def fetch_message(
    bot: Bot,
    channel: discord.TextChannel,
    message_id: int
) -> Optional[discord.Message]:
    """
    Get the message from the cache, or else from Discord (like if it was sent
    before the bot started). Returns None if it can't be got.
    """
    # Avoid calling Discord if possible
    message = discord.utils.get(bot.cached_messages, id=message_id)
    if message is not None:
        return message

    try:
        return await channel.fetch_message(message_id)
    except discord.HTTPException:  # Like if deleted, or no access
        return None
# End of fetch_message()


def reaction_count(message: discord.Message, emote: Union[int, str]) -> int:
    """Number of reactions on the message with the emoji (as in settings)."""
    reaction = discord.utils.find(
        lambda reaction: emote_of(reaction.emoji) == emote, message.reactions
    )

    return 0 if reaction is None else reaction.count
# End of reaction_count()


###############################################################################


async def already_on_anyboard(
    bot: Bot,
    guild_id: int,
    message_id: int
) -> bool:
    """
    Check if the message was sent to anyboard, without remembering it. If it
    can't be checked, it's taken as sent (so as to not send it).
    """
    try:
        cursor = await bot.execute_sql(
            "SELECT 1 FROM anyboard WHERE message_id = ?;",
            params=(message_id,), guild_id=guild_id, cursor=True
        )
    except Exception:  # Like if the database is missing or broken
        return True

    return (await cursor.fetchone()) is not None
# End of already_on_anyboard()


async def first_time_on_anyboard(bot: Bot, message: discord.Message) -> bool:
    """
    Remember that the message is sent to anyboard. Returns False if it
    already was, or if it can't be remembered.

    Nothing is inserted if the message is already there, which happens in one
    go, so two reactions at the same time can't both send it.
    """
    # Insert the message's ID
    try:
        cursor = await bot.execute_sql(
            "INSERT OR IGNORE INTO anyboard VALUES (?);",
            params=(message.id,), guild_id=message.guild.id, cursor=True
        )
    except Exception:  # Like if the database is missing or broken
        return False

    # Save it, and tell if it was inserted (i.e., wasn't there before)
    await bot.commit_sql_transaction(message.guild.id)
    return cursor.rowcount == 1
# End of first_time_on_anyboard()


###############################################################################


# End of file
