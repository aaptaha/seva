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
import asyncio
from difflib import SequenceMatcher
from inspect import cleandoc
from io import StringIO
import pickle
from typing import Union

# Import external dependencies
import aiosqlite
import aiofiles.os as asyncos
import pendulum
from tabulate import tabulate

# Import discord.py stuff
import discord

# Import global helper functions
from Sahaayaka.remove_folder import aio_rmtree


# Mapping: Thread ID -> tuple[aiosqlite_conn, start_time, topic, guild_id]
debate_meta_dict = {}


async def set_up_debate(
    topic: str,
    thread_id: int,
    guild: discord.Guild,
    moderator: discord.Member,
    to_pwn: list[discord.Member]
) -> None:
    """Creates directory and the initial file, and saves current datetime."""

    path = f"./Dattaamshanidhi/{guild.id}/Debates/{thread_id}.db"

    # Make the SQLite database.
    conn = await aiosqlite.connect(path)

    await conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            msg_id          INTEGER    NOT NULL    PRIMARY KEY,

            author_name     TEXT       NOT NULL,
            author_id       INTEGER    NOT NULL,

            sent_after      TEXT       NOT NULL,
            original        TEXT       NOT NULL,

            edited_after    TEXT,
            edited          TEXT,

            attachments     TEXT
        );
    """)

    # Example: Sunday, 6th March 2022, 17:30 IST
    start_time = pendulum.now("Asia/Kolkata")
    start_time_str = start_time.format("dddd, Do MMMM YYYY, HH:mm zz")

    participants_table = tabulate(
        ((member.display_name, str(member), member.id) for member in to_pwn),
        headers=("Name", "Username", "User ID"),
        colalign=("center", "center", "center"),
        tablefmt="github"
    )

    mod_str = moderator.display_name + "(" + str(moderator) + ")"

    start_text = cleandoc(f"""
        # This debate was conducted using Aaptaha!

        It's a cool bot with many fun and useful features you'll love! :)

        Go to https://bit.ly/aaptaha and add it in your Discord servers now!

        ---

        # {topic}

        This debate was conducted at {guild.name} on {start_time_str}.

        A big thanks to {mod_str} for moderating the debate!

        ## Participants

        {chr(31)}

        ---

        Note:

        - All users are additionally referred with their user IDs.
        - The message timestamps are relative to the starting time of debate.
        - The edit timestamps are relative to the sending time of message.

        ---

        *Debate commences now.*
    """).replace(chr(31), participants_table)  # chr(31) is unit separator

    await conn.execute(
        "INSERT INTO messages VALUES (?, ?, ?, ?, ?, ?, ?, ?);",
        (0, "start_text", 0, start_time_str, start_text, None, None, None)
    )

    await conn.commit()
    await conn.close()

    debate_meta_dict[thread_id] = (path, start_time, topic, guild.id)
# End of set_up_debate()


async def message_logger(thread_id: int, msg: discord.Message) -> None:
    """Logs message in its own file."""

    start_time = debate_meta_dict[thread_id][1]
    created_at = pendulum.instance(msg.created_at)

    # Format message content such that it is shown like that on discord
    msg_content = msg.clean_content.replace("\n#", "\n\\#")
    msg_content = msg_content.replace("\n---", "\n\\---")
    if msg_content.startswith(("#", "---")):
        msg_content = "\\" + msg_content

    if msg.edited_at is None:
        # Message is fresh
        sent_after = created_at - start_time
        attachments_dict = {}
        for attachment in msg.attachments:
            attachments_dict[attachment.filename] = (
                attachment.url,
                attachment.description
            )

        SQL_CMD = "INSERT INTO messages VALUES(?, ?, ?, ?, ?, ?, ?, ?);"
        params = (
            msg.id,
            msg.author.display_name, msg.author.id,
            sent_after.in_words(), msg_content,
            None, None,
            pickle.dumps(attachments_dict)
        )

    else:
        # Message is edited
        edited_after = pendulum.instance(msg.edited_at) - created_at
        SQL_CMD = ("UPDATE messages SET edited_after=?, edited=? "
                   "WHERE msg_id=?;")
        params = (edited_after.in_words(), msg_content, msg.id)

    conn = await aiosqlite.connect(debate_meta_dict[thread_id][0])
    await conn.execute(SQL_CMD, params)
    await conn.commit()
    await conn.close()
# End of message_logger()


async def create_merged_file(thread_id: int) -> discord.File:
    """Create file which aggregates all messages, and returns discord.File."""

    # Note: We must use 2 newlines (i.e. "\n\n") in Markdown to make a distinct
    # newline.

    prev_author_id = ""
    conn = await aiosqlite.connect(debate_meta_dict[thread_id][0])

    cursor = await conn.execute("SELECT original FROM messages WHERE msg_id=0")
    combined_str = (await cursor.fetchall())[0][0] + "\n\n"
    await cursor.close()

    # Now get all remaining records
    cursor = await conn.execute("SELECT * from messages WHERE msg_id!=0 "
                                "ORDER BY msg_id ASC")
    records = await cursor.fetchall()
    await cursor.close()
    await conn.close()

    for record in records:
        msg_id = record[0]  # noqa: F841
        author_name = record[1]
        author_id = record[2]
        sent_after = record[3]
        original = record[4]
        edited_after = record[5]
        edited = record[6]
        attachments = pickle.loads(record[7])

        combined_str += "---\n\n"

        if author_id != prev_author_id:
            # Heading only when the author is different from the previous msg.
            combined_str += f"## {author_name} ({author_id})\n\n"

        prev_author_id = author_id  # Set for next iteration.

        # Only one \n here to accomodate "> Edited after" in case it is there.
        combined_str += f"> *Sent after: {sent_after}*\n"

        if edited_after is None:
            combined_str += "\n"
            if original:  # Not an empty string (In case only attachment given)
                combined_str += original + "\n\n"

        elif original in edited:
            combined_str += f"> *Edited after: {edited_after}*\n\n"
            combined_str += edited + "\n\n"

        else:
            # Check for percentage difference of the strings
            matcher_1 = SequenceMatcher(None, original, edited)
            matcher_2 = SequenceMatcher(None, edited, original)
            ratio_1 = await asyncio.to_thread(matcher_1.ratio)
            ratio_2 = await asyncio.to_thread(matcher_2.ratio)

            if max(ratio_1, ratio_2) > 0.7:
                # Okay edit, no need to log original message
                combined_str += f"> *Edited after: {edited_after}*\n\n"
                combined_str += edited + "\n\n"
            else:
                combined_str += "\n" + original + "\n\n"
                combined_str += "### This message was significantly "
                combined_str += "edited.\n\n"
                combined_str += f"> *Edited after: {edited_after}*\n\n"
                combined_str += edited + "\n\n"

        if attachments:  # Not an empty list
            combined_str += "### Attachments\n\n"
            for name, (url, description) in attachments.items():
                if description is None:
                    combined_str += f"- [{name}]({url})\n"
                else:
                    combined_str += f"- [{name}]({url}) : {description}\n"
            combined_str += "\n"
    # End of for loop over records

    combined_str += "---\n\n*End of debate.*\n\n---\n\n"

    topic = debate_meta_dict[thread_id][2]
    start_timestamp = int(debate_meta_dict[thread_id][1].timestamp())
    filename = f"{start_timestamp}_{topic}_aaptaha_debate.md"

    combined_file = discord.File(filename=filename, fp=StringIO(combined_str))

    return combined_file
# End of create_merged_file()


async def clean_up_debate(
    debate_thread: Union[discord.Thread, int],
    debate_channel: discord.TextChannel = None
) -> None:
    """
    Deletes debate file and internal dict entry, and archives the thread.

    Alternatively, you can give a guild's ID and it will force clean up the
    associated guild's debate data. It will try to, but sometimes may not,
    archive the threads.
    """

    if isinstance(debate_thread, discord.Thread):
        thread_id = debate_thread.id
        guild_id = debate_thread.guild.id

        # Delete the sqlite DB and internal dict entry
        await asyncos.remove(debate_meta_dict[debate_thread.id][0])
        del debate_meta_dict[debate_thread.id]

        # Archive the thread
        await debate_thread.archive(locked=True)

    else:
        guild_id = debate_thread

        to_remove_keys = set()
        for key, value in debate_meta_dict.items():
            if value[3] == guild_id:
                to_remove_keys.add(key)

        for thread_id in to_remove_keys:
            try:  # Try archiving the thread.
                if debate_channel is not None:
                    debate_thread = debate_channel.get_thread(thread_id)
                    if debate_thread is not None:
                        await debate_thread.archive(locked=True)
            except Exception:
                pass

            # Delete the dict entry.
            del debate_meta_dict[thread_id]

        await aio_rmtree(f"./Dattaamshanidhi/{guild_id}/Debates")
        await asyncos.makedirs(f"./Dattaamshanidhi/{guild_id}/Debates")
# End of clean_up_debate()


# End of file
