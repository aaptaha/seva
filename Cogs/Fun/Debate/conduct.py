"""
Copyright (C) 2021  Gouenji Shuuya <aaptaha@gmail.com>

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
import itertools
from typing import Optional, Union

# Import external dependencies

# Import discord.py stuff
import discord
from discord.ext.commands import Bot, Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import helper functions
from .file_handler import message_logger, create_merged_file


async def conduct_debate(
    bot: Bot,
    ctx: Context,
    moderator: discord.Member,
    debaters: list[discord.Member],
    debate_thread: discord.Thread
) -> None:
    """
    Conduct the debate by giving chances to people one by one to type.
    One can choose to leave the debate, and moderator can force stop it, or
    kick someone out of the debate.
    """
    _ = anuvaadak(source=__file__, ctx=ctx)

    end = "@@end"    # When you end your argument
    bye = "@@bye"    # When you want to exit/leave the debate
    shoo = "@@shoo"  # When moderator wants to kick someone out of the debate
    stop = "@@stop"  # When moderator wants to force stop the debate

    # We will cycle for all members, giving them chance one by one
    # Since we can't mutate a cycle, we will check for left people in generator
    number_of_debaters = len(debaters)
    debaters = itertools.cycle(debaters)
    pwned_ids = set()  # IDs of people who left / are removed from the debate.

    # Store the person who spoke; If the current guy is the same as previous,
    # that means everyone has left, and the debate should end.
    previous_debater = None
    current_debater = None

    # Messages sent by the debater during the current chance, for edit check.
    current_debater_messages_id = set()

    def get_next_debater():
        """Generator for yeilding members, which will skip people who left"""
        for debater in debaters:
            if len(pwned_ids) == number_of_debaters:
                return None
            elif debater.id in pwned_ids:
                continue
            else:
                yield debater
    # End of get_next_debater()

    def turn_message() -> str:
        """Tell the current debater that it's their turn."""
        turn = _("{debater}, it's your turn now!")
        return turn.format(debater=current_debater.mention)
    # End of turn_message()

    def disallow_person(message: discord.Message) -> bool:
        """
        When the moderator uses @@shoo @user, add the user to pwned_ids set.
        Returns True when current debater is removed.
        """
        current_debater_removed = False  # To return this
        embed = None

        if shooed_users := message.mentions:  # Not an empty list
            pwned_ids.update(map(lambda user: user.id, shooed_users))
            done = _("Successfully shoo'ed the mentioned people from "
                     "debate!")
            embed = create_embed(description=done)
            if current_debater.id in pwned_ids:
                current_debater_removed = True

        else:
            fail = _("{moderator}, shoo whom? Mention them.")
            fail = fail.format(moderator=moderator.mention)
            embed = create_embed(error=True, description=fail)

        bot.loop.create_task(debate_thread.send(embed=embed))
        return current_debater_removed
    # End of disallow_person()

    async def set_channel_perms(
        target: Union[discord.Member, discord.Role],
        to_allow: Optional[bool]
    ) -> None:
        """For setting channel permissions"""
        if to_allow is None:
            await debate_thread.parent.set_permissions(target, overwrite=None)
        else:
            await debate_thread.parent.set_permissions(
                target,
                send_messages=to_allow,
                send_messages_in_threads=to_allow
            )
    # End of set_channel_perms()

    def msg_check_and_manage(message: discord.Message) -> bool:
        """
        Check for the on_message event in wait_for found in the loop below.

        Also deletes any interfering message, i.e., messages from people other
        than the moderator and the guy's whose turn is there.

        Also records messages in a file.
        """

        if message.channel != debate_thread:
            return False

        elif message.author not in (current_debater, moderator, ctx.guild.me):
            bot.loop.create_task(message.delete())
            return False

        elif message.author == ctx.guild.me:
            if message.content == turn_message():
                return False  # To not log this message

        else:
            bot.loop.create_task(message_logger(debate_thread.id, message))

            if message.author == current_debater:
                current_debater_messages_id.add(message.id)
                return message.content.lower() in (end, bye)

            elif message.author == moderator:
                if message.content == stop:
                    return True
                elif message.content.startswith(shoo):
                    return disallow_person(message)  # Returns bool
                else:
                    return False

            else:
                return False
    # End of check_and_manage()

    def edit_check_and_manage(
        before: discord.Message,
        after: discord.Message
    ) -> bool:
        """
        Check for the on_message_edit event in wait_for found in the loop
        below.

        This just basically logs the edits of current debater in current
        chance.

        Always returns False, in order to not trigger asyncio.FIRST_COMPLETED.
        """
        if after.author != current_debater:
            return False

        if after.id not in current_debater_messages_id:
            return False

        # else, log it
        bot.loop.create_task(message_logger(debate_thread.id, after))
        return False
    # End of edit_check_and_manage()

    everyone_role = ctx.guild.default_role
    previous_debater = everyone_role  # Disallow @everyone to send at start

    for debater in get_next_debater():
        if debater is None or debater == previous_debater:
            break

        current_debater = debater

        # Remove perms from previous debater and give to the current one
        await set_channel_perms(previous_debater, False)
        await set_channel_perms(current_debater, True)

        await debate_thread.send(turn_message())

        while True:
            msg = None

            done, pending = await asyncio.wait(
                    [
                        bot.loop.create_task(
                            bot.wait_for("message", timeout=300,  # 5 minutes
                                         check=msg_check_and_manage)
                        ),

                        bot.loop.create_task(  # >5m to not cause timeout first
                            bot.wait_for("message_edit", timeout=310,
                                         check=edit_check_and_manage)
                        )
                    ],

                    return_when=asyncio.FIRST_COMPLETED
                )

            try:
                msg = done.pop().result()

            except asyncio.TimeoutError:
                mention = current_debater.mention

                fail = _("5 minutes up, {mention}! End in 30 seconds.")
                fail = fail.format(mention=mention)
                fail_embed = create_embed(error=True, description=fail)
                fail_message = await debate_thread.send(embed=fail_embed)

                done, pending = await asyncio.wait(
                    [
                        bot.loop.create_task(
                            bot.wait_for("message", timeout=30,
                                         check=msg_check_and_manage)
                        ),

                        bot.loop.create_task(
                            bot.wait_for("message_edit", timeout=35,
                                         check=edit_check_and_manage)
                        ),
                    ],

                    return_when=asyncio.FIRST_COMPLETED
                )

                try:
                    msg = done.pop().result()
                except asyncio.TimeoutError:
                    # Strike the above text and move on to next person
                    struck = "~~" + fail + "~~"
                    blockhead = _("{mention} is a blockhead. Moving on...")
                    struck += "\n\n**" + blockhead.format(mention=mention)
                    fail_embed.description = struck + "**"
                    await fail_message.edit(content=None, embed=fail_embed)

            if msg is None:
                break  # Didn't send message
            else:
                if msg.content == end:
                    break

                elif msg.content == bye:
                    pwned_ids.add(current_debater.id)
                    break

                elif msg.author == moderator:
                    if (
                        msg.content == shoo
                        and current_debater.id not in pwned_ids
                    ):
                        continue
                    else:
                        break
        # End of while loop

        if msg is not None and msg.content == stop:
            break

        # We are moving to the next debater now
        previous_debater = current_debater
        current_debater_messages_id.clear()
    # End of for loop

    await debate_thread.send(_("Okay, packing up..."))

    await debate_thread.send(
        content=_("Here's a markdown-formatted log of this debate. Nice "
                  "debate!"),
        file=(await create_merged_file(debate_thread.id))
    )

    # Remove channel overwrites for individual members

    back_to_first = False
    first = next(debaters)
    debater = first

    while not back_to_first:
        await set_channel_perms(debater, False)
        debater = next(debaters)
        back_to_first = debater == first  # There are distinct values in cycle
# End of conduct_debate()


# End of file
