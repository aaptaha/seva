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

# Import standard library dependencies
import asyncio
from typing import List, Optional, Tuple

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed, shorten
from Factory.translator import anuvaadak


class ValidationFailed(Exception):
    """Exception raised when validation fails."""
    pass
# End of ValidationFailed class


async def validation_check(
    ctx: Context,
    validation_str_dict: dict[str, str],  # Contains error str
    members: Optional[List[discord.Member]],
    reason_embed: str,
    *,
    sanitise_members: bool = True,  # Allow for skipping the sanitsation loop
    raise_exception: bool = True,  # If to raise ValidationFailed
    return_set: bool = False,  # Return set instead of list
    fool: str = "fool"
) -> Tuple[List[discord.Member], str]:
    """Common checks for moderation commands, like ban, kick, mute."""
    _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)

    # For legacy reasons (too lazy to change the exception strings)
    action = validation_str_dict["action"]
    str_action = validation_str_dict["str_action"]

    # Using ban example for validation_str_dict comments

    # Check if there is any member
    # Usually None if no member, but an empty list can also be passed
    if (members is None or not members) and raise_exception:
        # "Who are you banning, fool?"
        fail = validation_str_dict["who are you actioning"]
        fail += "\n" + _("Are you trigger-happy?")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        raise ValidationFailed(f"No discord.Member supplied for {action}.")

    had_multiple_members = len(members) > 1
    failed = ""  # String to store why executing action failed
    filtered_members = set(members)  # Filtered list; Removed duplicates

    if sanitise_members:
        # Some sanitisation checks removing members which can't be acted upon
        for member in members:
            # We will check if member is actually in the set too
            # to avoid KeyError on remove() and also to avoid duplicate strs

            if member == ctx.guild.me and member in filtered_members:
                # "Not banning myself. Why ban me? :("
                failed += validation_str_dict["not actioning myself"] + "\n"
                filtered_members.remove(member)

            elif member == ctx.author and member in filtered_members:

                if ctx.author == ctx.guild.owner:
                    no = _("Pass ownership to someone else, {fool}.") + "\n"
                    no = no.format(fool=fool)
                    failed += no
                    filtered_members.remove(member)

                elif member.top_role >= ctx.guild.me.top_role:
                    # "@owner, @author wanna get banned. I've got no perms"
                    await ctx.send(validation_str_dict["req action on self"])
                    filtered_members.remove(member)

                else:
                    # "Why?...... Okay, ban yourself."
                    no = "**" + validation_str_dict["action yourself"] + "**\n"
                    failed = no + failed
                    # NO removal

    # Old list is useless now and now we have to iterate on the new set again
    members = filtered_members.copy()

    # Can't act on members equal to or above in role hierarchy
    for member in members:
        if (
            member.top_role >= ctx.guild.me.top_role
            or member == ctx.guild.owner
        ):
            # "I cannot ban {member}, promote me."
            no = validation_str_dict["i cannot action"] + "\n"
            no = no.format(member=member.name)
            failed += no
            filtered_members.remove(member)

        elif (
            member.top_role >= ctx.author.top_role
            and member != ctx.author
            and ctx.author != ctx.guild.owner
        ):
            # "You cannot ban {member}, get a promotion."
            no = validation_str_dict["you cannot action"] + "\n"
            no = no.format(member=member.name)
            failed += no
            filtered_members.remove(member)

    # Tell the failures in actioning people
    if failed:
        if had_multiple_members:
            # Add bullet points ([:-3] in the end to remove trailing chars)
            failed = "• " + failed.replace("\n", "\n• ")[:-3]

        failed_embed = create_embed(ctx, error=True, description=failed)

        # Check if list isn't empty
        if not filtered_members and had_multiple_members:
            # "Cannot ban anyone mentioned! :("
            await ctx.send(validation_str_dict["cannot action anyone"],
                           embed=failed_embed)
        else:
            await ctx.send(embed=failed_embed)

        # Raise will cause return
        if not filtered_members and raise_exception:
            raise ValidationFailed(f"Cannot {action} anyone from the list.")
    elif not members and raise_exception:
        # There is only one case when failed string won't be there and someone
        # would be removed from list - when acting on self. See around line 60.
        # List will become empty when used solely on oneself.
        raise ValidationFailed(f"Failed attempt by {ctx.author} at "
                               f"{str_action}ing themselves .")

    # Check for reason to show in embed; `reason_audit` shows up in audit log
    if reason_embed == "No reason given.":
        await ctx.send(_("No reason... Why? Bad mod."))
        # "{user} gave no reason for banning."
        reason_audit = validation_str_dict["reason_audit"]
        reason_audit = reason_audit.format(user=str(ctx.author))
        reason_embed = _("No reason given.")
    else:
        # The audit log allows at most 512 characters, so cut the reason to
        # fit there with the author's name. The embed shows the same reason.
        signature = f"\n~ {ctx.author}"
        reason_embed = shorten(reason_embed, 512 - len(signature) - 1)
        reason_audit = f"\n{reason_embed}" + signature

    if ctx.author in filtered_members:
        # Give them a chance to read they actioned upon themselves XD
        await asyncio.sleep(5)

    if not return_set:
        filtered_members = list(filtered_members)

    return filtered_members, reason_embed, reason_audit
# End of validation_check()


# End of file
