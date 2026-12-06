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
import asyncio
import os
import pickle

# Import external dependencies
import aiofiles
import aiofiles.os as asyncos

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import factory functions
from Factory.ask import ask_channel, ask_text
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import the boards' settings class and helpers
from Aaptaha.Events.OnReactionAdd.Boards.boards import (
    ANYBOARD, DELETBOARD, DELETBOARD_MAX_AGE, SQL_CMD_ANYBOARD, board_path,
    emote_of, get_board
)
from Aaptaha.Events.OnReactionAdd.Deletboard.deletboard_class import (
    DeletboardSettings
)


# Settings of both deletboard and anyboard are asked in the same way, so the
# functions below take which board it is (DELETBOARD or ANYBOARD).


class NoUserResponse(ValueError):
    """To raise when the user doesn't react/respond."""
    pass
# End of SlowUser


async def get_board_config(ctx: Context, board: str) -> tuple[str, bool]:
    """Return how the board is set up (to show), and if it is set up."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    # The file exists only if the board is enabled
    path = board_path(ctx.guild.id, board)
    settings = None
    if await asyncos.path.isfile(path):
        settings = await get_board(path)

    # No settings means it's not set up
    if settings is None:
        return _("Not set."), False

    # If incorrect / outdated config, we will consider it as not set.

    emote = settings.get_emote_id()
    number = settings.get_number()
    channel_id = settings.get_channel_id()

    if emote is None or number is None or channel_id is None:
        return _("Not set properly."), False

    # Custom emojis are stored by ID, and normal ones (like ⭐) as they are
    if isinstance(emote, str):
        emoji = emote
    else:
        emoji = discord.utils.get(ctx.guild.emojis, id=emote)

    # The channel to send in
    channel = ctx.guild.get_channel(channel_id)

    # They can be deleted after setting up
    if emoji is None or channel is None:
        return _("Not set properly."), False

    # Tell what the board does (deletboard is only for recent messages)
    if board == DELETBOARD:
        config = _("{number} {emoji} within {minutes} min: delete, send in "
                   "{channel}.")
    else:
        config = _("{number} {emoji} reactions on a message will send it in "
                   "{channel}.")

    minutes = int(DELETBOARD_MAX_AGE.total_seconds() // 60)
    return config.format(emoji=emoji, number=number, minutes=minutes,
                         channel=channel.mention), True
# End of get_board_config()


async def board_emote(
    self,
    ctx: Context,
    settings: DeletboardSettings,
    board: str
) -> None:
    """Request for the emote"""
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Send message requesting a reaction with the required emote.
    # Anyboard can also use normal emojis (like ⭐).
    if board == DELETBOARD:
        react = _("React with this server's custom emoji for deletboard, "
                  "in 15s.")
    else:
        react = _("React with an emoji for anyboard, in 15s.")
    emote_request = await ctx.send(react)

    def check(reaction: discord.Reaction, user: discord.User) -> bool:
        emoji = reaction.emoji
        return (
            user == ctx.author
            and reaction.message.id == emote_request.id
            and (
                (board == ANYBOARD and isinstance(emoji, str))
                or (
                    isinstance(emoji, discord.Emoji)
                    and emoji.guild == reaction.message.guild
                    and emoji.is_usable()
                )
            )
        )
    # End of check()

    try:
        reaction, user = await self.bot.wait_for(
                             "reaction_add", timeout=15, check=check)
    except asyncio.TimeoutError:
        await emote_request.edit(content=_("Slomo can't even react."))
        raise NoUserResponse

    await emote_request.delete()
    emote = emote_of(reaction.emoji)

    # Both boards can't use the same emoji, or the message would be deleted
    # and sent at the same time.
    other = ANYBOARD if board == DELETBOARD else DELETBOARD
    other_path = board_path(ctx.guild.id, other)
    if await asyncos.path.isfile(other_path):
        other_settings = await get_board(other_path)
        if (
            other_settings is not None
            and other_settings.get_emote_id() == emote
        ):
            if other == DELETBOARD:
                fail = _("This emoji is already used by deletboard.")
            else:
                fail = _("This emoji is already used by anyboard.")
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=fail))
            raise NoUserResponse

    settings.set_emote_id(emote)
# End of board_emote


async def board_number(
    self,
    ctx: Context,
    settings: DeletboardSettings,
    board: str
) -> None:
    """Request for number of reacts"""
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Deletboard is only for recent messages
    if board == DELETBOARD:
        ask = _("Number of reactions for deletboard (within {minutes} min), "
                "in 30s?")
        ask = ask.format(minutes=int(DELETBOARD_MAX_AGE.total_seconds() // 60))
    else:
        ask = _("Number of reactions for anyboard, in 30s?")

    # Ask for the number of reacts in a pop-up form
    number = await ask_text(
        ctx,
        ask,
        label=_("Number of reactions"),
        timeout=30,
        timeout_content=_("Slomo can't even send numbers."),
        max_length=3
    )

    if number is None:
        raise NoUserResponse

    # The form can't allow only numbers, so check it here
    if not number.isdecimal() or int(number) < 1:
        fail = _("`{number}` is not a number of reactions.")
        fail = fail.format(number=number)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        raise NoUserResponse

    settings.set_number(int(number))
# End of board_number


async def board_channel(
    self,
    ctx: Context,
    settings: DeletboardSettings,
    board: str
) -> None:
    """Request for the channel"""
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Ask for the channel to send messages in, with a menu
    if board == DELETBOARD:
        where_to = _("Pick the deletboard channel, in 20s.")
    else:
        where_to = _("Pick the anyboard channel, in 20s.")

    channel = await ask_channel(
        ctx, where_to, timeout=20,
        timeout_content=_("Slomo can't even pick a channel.")
    )

    if channel is None:
        raise NoUserResponse

    settings.set_channel_id(channel.id)
# End of board_channel


async def disable_board(self, ctx: Context, board: str) -> bool:
    # Path for file
    path = board_path(ctx.guild.id, board)

    if await asyncos.path.isfile(path):
        await asyncos.remove(path)

    return True
# End of disable_board()


async def enable_board(self, ctx: Context, board: str) -> bool:
    """Function to make a file which is checked for in on_reaction_add"""
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Disable before enabling, so that bad configs can be deleted
    disabled = await disable_board(self, ctx, board)
    if not disabled:
        fail = _("This was unexpected... Please report in the meta server!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return False

    # Toggle on by writing a DeletboardSettings object in a file at the path

    path = board_path(ctx.guild.id, board)

    # Make the settings object
    settings = DeletboardSettings()

    # Functions modifying the settings obj
    configs = (board_emote, board_number, board_channel)

    # Execute each function, successfully
    for func in configs:
        try:
            await func(self, ctx, settings, board)
        except NoUserResponse:
            return False

    # Anyboard remembers the messages it sent in the server's database, so
    # make the table for it (servers made before anyboard don't have it).
    if board == ANYBOARD:
        try:
            await self.bot.execute_sql(SQL_CMD_ANYBOARD, params=None,
                                       guild_id=ctx.guild.id)
            await self.bot.commit_sql_transaction(ctx.guild.id)
        except Exception:
            fail = _("Error in database! Reinvite or use `recreate_db`.")
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=fail))
            return False

    # Make the folder, as servers made before anyboard don't have it
    await asyncos.makedirs(os.path.dirname(path), exist_ok=True)

    # Write the object to file
    async with aiofiles.open(path, "wb") as f:
        pickled_settings = pickle.dumps(settings)
        await f.write(pickled_settings)

    return True
# End of enable_board()


# End of file
