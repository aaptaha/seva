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
import pickle
import sys

# Import external dependencies
import aiofiles
import aiofiles.os as asyncos

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import helper function and validation strings
from .get_config import get_mute_role
from .validation_strings import mute_validation_str_dict


# Command decorators
@commands.command(
    name="mute",
    description="/aa mute @User#0001 Shhhhh!",
    brief="Mute that motormouth now",
    aliases=["चुप", "मूक", "chup", "ચૂપ", "મૂક", "ಮೂಕ", "ಸುಮ್ಮನಿರು"]
)
@commands.has_permissions(manage_roles=True)
@commands.guild_only()
# Command definition starts
async def chup(
    self, ctx: commands.Context,
    members: commands.Greedy[discord.Member] = None,
    *, reason_embed: str = "No reason given."
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Check for required permissions
    if not ctx.guild.me.guild_permissions.manage_roles:
        fail = _("{fool} mod, give `manage roles` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Check if --force (or equivalent in other language) flag used
    # TRANSLATORS: This is a command line flag, include -- at start
    force_flag = _("--force")  # प्रत्यादेश

    # The English flag works in every language too
    if reason_embed.startswith("--force"):
        force_flag = "--force"

    force_flag_len = len(force_flag)
    force_mute = (reason_embed[:force_flag_len] == force_flag)  # Boolean

    if force_mute:
        if reason_embed == force_flag:  # No reason given, just the flag used
            reason_embed = "No reason given."
        else:
            reason_embed = reason_embed[(force_flag_len + 1):]

    # get_mute_role() returns either discord.Role, or an error string
    mute_role = await get_mute_role(self.bot, ctx.guild)

    if isinstance(mute_role, str):  # If cannot fetch mute role, error is given
        await ctx.send(embed=create_embed(ctx, error=True,
                                          description=mute_role))
        return

    # Validate the arguments & get back sanitised data (there's no misspelling)
    try:
        members, reason_embed, reason_audit = await self.validate(
            ctx, (await mute_validation_str_dict(ctx, fool)), members,
            reason_embed, return_set=True, fool=fool
        )  # members will be a set and not a list
    except self.ValidationFailed:
        return
    except Exception as e:
        print(e, file=sys.stderr)
        return

    # Check if bot can add the role
    if mute_role >= ctx.guild.me.top_role:
        fail = _("I have perm, but can't add, as mute role is higher. "
                 "Promote me.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Check if ctx.author can add the role
    if mute_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        fail = _("You have perm, but can't add, as mute role is higher. "
                 "Ask for promotion.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Check if directory exists, if not then make it
    await asyncos.makedirs(
        f"./Dattaamshanidhi/{ctx.guild.id}/Mutes",
        exist_ok=True
    )

    # Save roles to file for future unmuting use (substitute for member_id)
    path = f"./Dattaamshanidhi/{ctx.guild.id}/Mutes/" + "{member_id}.pickle"

    already_muted_members = set()
    need_force_mute_members = set()

    # Now check if already muted
    for member in members:
        if await asyncos.path.isfile(path.format(member_id=member.id)):
            if len(member.roles) > 1 and member.roles[1] == mute_role:
                # We know we have muted them (@everyone role is always there)
                already_muted_members.add(member)

            elif not force_mute:
                # If --force not used, don't change their roles and tell the
                # moderator to use the flag if he is sure
                need_force_mute_members.add(member)

    fail = ""

    if already_muted_members:  # Not an empty set
        if len(already_muted_members) == 1:
            fail = _("{member} is already muted by me!")
            fail = fail.format(member=min(already_muted_members).mention)
        else:
            fail = _("{members} are already muted by me!")
            fail = fail.format(members=", ".join(member.mention for member in
                                                 already_muted_members))

        fail += " " + _("Perhaps you wanted to unmute?")

    if need_force_mute_members:  # Not an empty set
        fail += ("\n\n" if fail else "")
        fail += _("Use `--force` for {members} if sure, sometimes {fool} mod "
                  "manually unmutes instead of using `unmute`.")
        fail = fail.format(members=", ".join(member.mention for member in
                                             need_force_mute_members),
                           fool=fool)

    if fail:  # Not an empty string
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))

    members = members - already_muted_members - need_force_mute_members

    if not members:  # Empty set
        return

    for member in members:

        role_ids = []
        for role in member.roles:
            role_ids.append(role.id)

        async with aiofiles.open(path.format(member_id=member.id), "wb") as f:
            pickled_role_ids = pickle.dumps(role_ids)
            await f.write(pickled_role_ids)

        # We can't remove the booster role
        if member.premium_since is None:
            mute_roles = [mute_role]
        else:
            mute_roles = [mute_role, ctx.guild.premium_subscriber_role]

        # Disconnect member from voice channels
        # Do it before edit() as some bots like Auttaja have VC on_join roles
        await member.move_to(None, reason=reason_audit)

        # Remove roles from the member and give the mute role
        await member.edit(roles=mute_roles, reason=reason_audit)

    # Send the embed

    if len(members) == 1:
        title = "**" + _("Muted the motormouth!") + "**"
        description = _("{member} needs to shut up and relax!")
        description = description.format(member=min(members).mention)
    else:
        title = "**" + _("Muted the motormouths!") + "**"
        description = _("{members} need to shut up and relax!")
        description = description.format(
            members=", ".join(member.mention for member in members)
        )

    description += "\n\n__" + _("Reason:") + "__\n" + reason_embed

    if len(description) > 4096:
        description = "__" + _("Reason:") + "__\n" + reason_embed

    await ctx.send(embed=create_embed(
        ctx, title=title, description=description, footer_action=_("Muted"),
        thumbnail=asset_url(source=__file__, path="Assets/rashmika_shhh.png")
    ))
# End of chup()


# End of file
