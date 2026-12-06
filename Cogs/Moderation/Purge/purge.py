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
from datetime import timedelta
from typing import Optional

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.numbers import format_number
from Factory.translator import anuvaadak


# Define strings to use later
DESCRIPTION_PG = """
Purge last X messages. You can specify optional users.

You cannot delete more than 1000 messages or messages older than 14 days.
The 1k message limit is to avoid nuking the channel by trigger happy mods.

We both need to have manage messages and read message history permissions.

Syntax: /aa purge <number of messages> [users]
Example:
    /aa purge 100  --> Purges last 100 messages in the current channel.
    /aa purge 100 @user1 @user2  --> Purge TOTAL of 100 messages of those two

Note that the number of messages you supply is an upper limit.
Lesser messages will be deleted in case other messages being old, etc.

Any pinned messages won't be deleted.
If more than 100 messages are to be purged, bot checks them in batches of 100.
In case users are specified, it will look for at most the past 2000 messages.

Cooldown: 10 seconds serverwide (as Discord's ratelimits are per server)
"""


# Command decorators
@commands.cooldown(1, 10, commands.BucketType.guild)
@commands.command(
    name="purge",
    description=DESCRIPTION_PG,
    brief="Purge that cringe now. Swachhbharat abhiyan.",
    aliases=[
        "prune", "निरसन", "सफाई", "सफ़ाई", "નિરસન", "સફાઈ",
        "ನಿರಸನ", "ಸ್ವಚ್ಛತೆ"
    ]
)
@commands.has_permissions(manage_messages=True, read_message_history=True)
@commands.guild_only()
# Command definition starts
async def safai(
    self, ctx: commands.Context,
    number_of_messages: Optional[int],
    members: commands.Greedy[discord.Member] = None,
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Check for required permissions
    if not ctx.channel.permissions_for(ctx.guild.me).manage_messages:
        fail = _("{fool} mod, give `manage messages` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if not ctx.channel.permissions_for(ctx.guild.me).read_message_history:
        fail = _("{fool} mod, give `read message history` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Checks for number of messages
    if number_of_messages is None:
        fail = _("How many messages to delete?\nWhy do you have the perms?")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return
    elif number_of_messages > 1000:
        fail = _("Avoid nuking. Use after 1000 msg purge.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if members is None:
        # Delete messages from everyone
        def member_check(author_id: int) -> bool:
            return True
        # End of member_check()

        if number_of_messages < 100:
            limit = number_of_messages
            number_of_iterations = 1
        else:
            limit = 100
            number_of_iterations = int(number_of_messages/100)
            number_of_iterations += int(bool(number_of_messages % 100))
            # +1 because int is flooring the division
    else:
        # Passed people only whose msgs should be purged
        member_ids = set(member.id for member in members)

        def member_check(author_id: int) -> bool:
            return author_id in member_ids
        # End of member_check()

        limit = 100                # Since we do not know the true limit,
        number_of_iterations = 10  # we choose to do maximum of 10 iterations

    # Check function for purge()
    def check(msg: discord.Message) -> bool:
        if (
            not msg.pinned
            and check.count < number_of_messages
            and member_check(msg.author.id)
        ):
            check.count += 1
            return True
        else:
            return False
    # End of check()

    check.count = 0  # Count attribute for check()
    deleted = 0  # Number of messages actually deleted

    # To avoid deleting messages older than 14 days, or those after command use
    before = ctx.message.created_at
    after = before - timedelta(days=14)

    # Delete the user's command message (delay=0.0 will silently ignore errors)
    if ctx.interaction is None:
        await ctx.message.delete(delay=0.0)

    # Start the purge (in batches, since in one go seems to take too much time)
    while number_of_iterations > 0:
        try:
            deleted += len(await ctx.channel.purge(limit=limit, check=check,
                                                   before=before, after=after))
        except discord.errors.NotFound:
            # No messages were found
            break

        number_of_iterations -= 1

        if number_of_iterations > 0:
            if members is not None:
                if deleted == number_of_messages:
                    break

            # Get the latest message (history() is an async iterator)
            msg_list = [msg async for msg in ctx.channel.history(limit=1)]

            if msg_list:  # The channel still has messages
                if msg_list[0].created_at < after:
                    break  # Break from the while-loop
            else:  # No messages in channel
                break  # Break from the while-loop

    title = _("Purged succesfully!")

    if members is None:
        if deleted == 1:
            description = _("Purged {deleted} msg.")
        else:
            description = _("Purged {deleted} msgs.")

        description = description.format(
            deleted=format_number(deleted, ctx=ctx, commas=False)
        )

    else:
        if deleted == 1:
            description = _("Purged a total of {deleted} msg from {members}.")
        else:
            description = _("Purged a total of {deleted} msgs from {members}.")

        description = description.format(
            deleted=format_number(deleted, ctx=ctx, commas=False),
            members=", ".join(member.mention for member in members)
        )

    purged = create_embed(ctx, title=title, description=description,
                          footer_action=_("Purged"))

    await ctx.send(embed=purged)
# End of safai()


# End of file
