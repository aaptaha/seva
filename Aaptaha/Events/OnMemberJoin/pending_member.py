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

# Import discord.py stuff
import discord
from discord.ext.commands import Bot


async def wait_for_acceptance(
    bot: Bot,
    member: discord.Member,
    guild: discord.Guild
) -> bool:
    """
    In case member.pending is True, wait while he accepts rules etc.

    Waits for multiple events. We don't need to welcome when
        (1) member.pending stays True for an extended period of time.
        (2) member has left the server, probably didn't want to accept rules.
    """

    # The multiple wait_for idea is courtesy discord.py server's R. Danny bot's
    # command `?tag wait_for multiple`.

    def member_update_check(_, after: discord.Member) -> bool:
        return (
            after.id == member.id
            and after.guild.id == guild.id
            and not after.pending
        )
    # End of member_update_check()

    def member_remove_check(mem: discord.Member) -> bool:
        return (mem.id == member.id and mem.guild.id == guild.id)
    # End of member_remove_check()

    done_set, pending_set = await asyncio.wait(
        [
            bot.loop.create_task(
                bot.wait_for("member_update", timeout=300,
                             check=member_update_check)
            ),
            bot.loop.create_task(
                bot.wait_for("member_remove", check=member_remove_check)
            )
        ],
        return_when=asyncio.FIRST_COMPLETED
    )

    for future in pending_set:
        future.cancel()  # We don't need these anymore

    try:
        first_finished_task = done_set.pop()
        result = first_finished_task.result()
    except asyncio.TimeoutError:
        # If first finished task == timeout exception of member_update wait_for
        return False
    else:
        # Check the params of the first finished event
        # If it is a tuple, it means member.pending is now False
        # If it is a discord.Member object, it means member has left
        # Since there are just two possibilities, we can just check for one.
        return isinstance(result, tuple)

    # We don't need to check for other done tasks, used asyncio.FIRST_COMPLETED
# End of wait_for_acceptance()


# End of file
