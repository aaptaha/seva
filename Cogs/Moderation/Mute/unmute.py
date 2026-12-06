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
from .validation_strings import unmute_validation_str_dict


# Command decorators
@commands.command(
    name="unmute",
    description="/aa unmute @User#0001 Good boy.",
    brief="Unmute the user.",
    aliases=["बोल", "निर्मूक", "bol", "બોલ", "નિર્મૂક", "ನಿರ್ಮೂಕ", "ಮಾತಾಡು"]
)
@commands.has_permissions(manage_roles=True)
@commands.guild_only()
# Command definition starts
async def bol(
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

    # get_mute_role() returns either discord.Role, or an error string
    mute_role = await get_mute_role(self.bot, ctx.guild)

    if isinstance(mute_role, str):  # If cannot fetch mute role, error is given
        await ctx.send(embed=create_embed(ctx, error=True,
                                          description=mute_role))
        return

    # Validate the arguments & get back checked data (there's no misspelling)
    try:
        members, reason_embed, reason_audit = await self.validate(
            ctx, (await unmute_validation_str_dict(ctx, fool)), members,
            reason_embed, sanitise_members=False, return_set=True, fool=fool
        )
    except self.ValidationFailed:
        return
    except Exception as e:
        print(e, file=sys.stderr)
        return

    # Check if bot can remove the role
    if mute_role >= ctx.guild.me.top_role:
        fail = _("I have perm, but can't remove, as mute role is higher. "
                 "Promote me.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Check if ctx.author can remove the role
    if mute_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        fail = _("You have perm, but can't remove, as mute role is higher. "
                 "Ask for promotion.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Role which all boosters have by default, and we can't give/take it
    booster_role = ctx.guild.premium_subscriber_role

    # Roles are saved in file during muting (substitute for member_id)
    path = f"./Dattaamshanidhi/{ctx.guild.id}/Mutes/" + "{member_id}.pickle"

    not_muted = set()  # Filled if we haven't muted that person
    overwriting = set()  # Filled if some mod changes roles while we have muted

    # Check if not muted by us or if we are overwriting and setting old roles
    for member in members:
        if not await asyncos.path.isfile(path.format(member_id=member.id)):
            not_muted.add(member)
        else:
            # Maximum roles if muted (@everyone + mute role (+ booster))
            num_roles = 2 if member.premium_since is None else 3
            if mute_role not in member.roles or len(member.roles) != num_roles:
                overwriting.add(member)

    fail = ""

    if not_muted:  # Not an empty set
        if len(not_muted) == 1:
            fail = _("{member} is not muted by me!")
            fail = fail.format(member=min(not_muted).mention)
        else:
            fail = _("{members} are not muted by me!")
            fail = fail.format(members=", ".join(member.mention for member in
                                                 not_muted))

        fail += " " + _("Perhaps you wanted to mute?")

    if overwriting:  # Not an empty set
        fail += ("\n\n" if fail else "")
        fail += _("{fool} mod changed roles for {members}. I'll overwrite.")
        fail = fail.format(members=", ".join(member.mention for member in
                                             overwriting),
                           fool=fool)

    if fail:  # Not an empty string
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))

    members = members - not_muted

    if not members:  # Empty set
        return

    fail_unmuting = ""
    successfully_unmuted = set()

    for member in members:
        member_is_booster = member.premium_since is not None

        # Get the roles person was having
        async with aiofiles.open(path.format(member_id=member.id), "rb") as f:
            pickled_role_ids = await f.read()
            role_ids = pickle.loads(pickled_role_ids)

        roles = []
        was_booster = 0  # False
        cant_unmute = False

        for role_id in role_ids:
            role = ctx.guild.get_role(role_id)
            if role is None:
                continue

            # Check if Aaptaha can give the role
            if role >= ctx.guild.me.top_role:
                cant_unmute = True
                fail = _("I have perm, but can't unmute, as {member} had "
                         "higher role earlier. Promote me.")
                fail = fail.format(member=member.mention)
                fail_unmuting += "• " + fail + "\n"
                break

            # Check if ctx.author can give the role
            if role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
                cant_unmute = True
                fail = _("You have perm, but can't unmute, as {member} had "
                         "higher role earlier. Ask for promotion.")
                fail = fail.format(member=member.mention)
                fail_unmuting += "• " + fail + "\n"
                break

            # Don't try to add booster role if person is no longer a booster
            if role == booster_role and not member_is_booster:
                was_booster = 1  # True
                continue

            roles.append(role)
        # End of role_ids for loop

        if cant_unmute:
            continue    # Go for the next member in the list

        len_roles = len(roles)

        if len_roles == 0:
            no = _("All roles for {member} might be deleted, not unmuting.")
            no = no.format(member=member.mention)
            fail_unmuting += "• " + no + "\n"
            continue

        if len(roles) != len(role_ids) - was_booster:
            no = _("Some roles for {member} might be deleted, skipping those.")
            no = no.format(member=member.mention)
            fail_unmuting += "• " + no + "\n"

        # If person boosted after muting, they need to have the booster role
        if member_is_booster and booster_role not in roles:
            roles.append(booster_role)

        # Unmute member by giving back old roles
        await member.edit(roles=roles, reason=reason_audit)
        successfully_unmuted.add(member)

        # Remove file
        await asyncos.remove(path.format(member_id=member.id))
    # End of members for loop

    if fail_unmuting:  # Not an empty string
        title = None
        if not successfully_unmuted:  # Empty set
            title = "**" + _("Cannot unmute anyone!") + "**"

        await ctx.send(embed=create_embed(ctx, error=True, title=title,
                                          description=fail_unmuting))

    if successfully_unmuted:  # Not an empty set
        title = _("Successfully unmuted!")
        description = _("{members} can now chill with us!")
        description = description.format(
            members=", ".join(mem.mention for mem in successfully_unmuted)
        )
        description += "\n\n__" + _("Reason:") + "__\n" + reason_embed

        if len(description) > 4096:
            description = "__" + _("Reason:") + "__\n" + reason_embed

        await ctx.send(embed=create_embed(
            ctx, title=title, description=description,
            footer_action=_("Unmuted"),
            thumbnail=asset_url(source=__file__,
                                path="Assets/bhutia_happy.png")
        ))
# End of chup()


# End of file
