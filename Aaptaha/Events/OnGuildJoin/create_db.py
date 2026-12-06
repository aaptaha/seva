"""
Copyright (C) 2019  Gouenji Shuuya <aaptaha@gmail.com>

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

# Import function to check which channel has perms so as to send messages
from .get_channel import get_channel_with_perms

# Import SQL command to make anyboard's table
from ..OnReactionAdd.Boards.boards import SQL_CMD_ANYBOARD


async def panjikrta(
    bot: Bot,
    guild: discord.Guild,
    recreate: bool = False
) -> None:
    """Create server's database if not already existing."""

    # BINGINT, SMALLINT, etc. are all part of INTEGER
    # See the following link on how SQLite treats normal datatypes:
    # https://www.sqlite.org/draft/datatype3.html#affinity_name_examples

    SQL_CMD_BANK = """
        CREATE TABLE IF NOT EXISTS bank (
        user     INTEGER    NOT NULL    PRIMARY KEY,
        paise    INTEGER    NOT NULL    DEFAULT 0
        );
    """

    SQL_CMD_CONFIG = """
        CREATE TABLE IF NOT EXISTS config (
        setting    TEXT       NOT NULL   PRIMARY KEY,
        value      INTEGER    NOT NULL   DEFAULT 0
        );
    """

    SQL_CMD_SETTINGS = """
        INSERT OR IGNORE INTO config VALUES
            ('mute', 0),

            ('deletboard_emote', 0),
            ('deletboard_number', 7),
            ('deletboard_channel', 0),

            ('debate_text', 0),
            ('debate_mod_role', 0)
        ;
    """

    # Create server's directory structure
    # (see Dattaamshanidhi/Server_structure)
    paths = [
        f"./Dattaamshanidhi/{guild.id}/Anyboard",
        f"./Dattaamshanidhi/{guild.id}/Debates",
        f"./Dattaamshanidhi/{guild.id}/Deletboard",
        f"./Dattaamshanidhi/{guild.id}/Mutes",
        f"./Dattaamshanidhi/{guild.id}/RSS",
        f"./Dattaamshanidhi/{guild.id}/SQL"
    ]
    for path in paths:
        await asyncos.makedirs(path, exist_ok=True)

    # Flag to check if SQL commands failed later
    fail_inserting = False

    try:
        await bot.execute_sql(SQL_CMD_BANK, params=None,
                              guild_id=guild.id, create_db=True)
        await bot.execute_sql(SQL_CMD_CONFIG, params=None, guild_id=guild.id)
        await bot.execute_sql(SQL_CMD_SETTINGS, params=None, guild_id=guild.id)
        await bot.execute_sql(SQL_CMD_ANYBOARD, params=None, guild_id=guild.id)
        await bot.commit_sql_transaction(guild.id)  # Commit the transaction

    except Exception as e:
        print(f"{e} for {guild.id}")
        fail_inserting = True

    else:
        # Open bank accounts for the members (bots don't get money)
        try:
            await bot.open_bank_accounts(
                guild.id,
                *(member.id for member in guild.members if not member.bot)
            )
        except Exception as e:
            print(f"Adding members to DB failed for {guild.id}:\n{e}")
            fail_inserting = True

    if fail_inserting:
        error = ("Failed to make the database. Please reinvite the bot, "
                 "or use `recreate_db`, or ask in the bot's server "
                 "(use `about` for invite link).")
        if recreate:
            raise ValueError(error)
        else:
            # It's a generator, which gives None if there's no channel
            channel = next(get_channel_with_perms(guild))
            if channel is not None:
                await channel.send(error)
            return

    await bot.commit_sql_transaction(guild.id)
# End of panjikrta()


# End of file
