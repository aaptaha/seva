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
from typing import Union

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.numbers import format_number
from Factory.translator import anuvaadak


# Command decorators
@commands.cooldown(1, 5, commands.BucketType.member)
@commands.command(
    name="user",
    description=("Get the information about a user.\n"
                 "Usage: `/aa user <user mention / name / ID>`\n"
                 "Optional perms: `Audit Logs` for searching who added a bot. "
                 "Note that this info is limited by Discord's audit logs, so "
                 "you might not see that info for all bots."
                 "Cooldown: 5 seconds"),
    brief="Get info on user!",
    aliases=["userinfo", "user_info", "व्यक्ति", "વ્યક્તિ", "ವ್ಯಕ್ತಿ"]
)
@commands.guild_only()
# Command definition starts
async def vyakti(
    self, ctx: commands.Context,
    *, member: Union[discord.Member, int, str] = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    if member is None:
        member = ctx.author

    # discord.py's member converter INTERNALLY CONVERTS ids and names to the
    # appropriate member from the cache. That is, it essentially uses the
    # get_member() and get_member_named() functions internally!

    elif not isinstance(member, discord.Member):
        fetched_member = await self.fetch_member_or_send_fail(self, ctx,
                                                              member)
        if fetched_member is None:
            return
        else:
            member = fetched_member

    # We have the member object, so we proceed to show their information

    info = create_embed(ctx, title=member.display_name,
                        thumbnail=member.display_avatar.url)

    info.description = _("Official Discord rep!") if member.system else None

    info.add_field(name=_("Username"), value=str(member), inline=False)

    info.add_field(name=_("Is a bot?"),
                   value=(_("Yes.") if member.bot else _("No!")))

    # Show who added the bot to server
    if member.bot:
        # We need to see audit logs to check who added the bot
        if ctx.guild.me.guild_permissions.view_audit_log:
            bot_added_by = None
            audit_log_action = discord.AuditLogAction.bot_add

            # Search the audit log
            async for entry in ctx.guild.audit_logs(action=audit_log_action):
                if entry.target.id == member.id:
                    if isinstance(entry.user, discord.Member):
                        bot_added_by = entry.user.mention
                    else:
                        bot_added_by = str(entry.user)

            if bot_added_by is not None:
                info.add_field(name=_("Added by"), value=bot_added_by)
            else:
                # Make the Username inline to make a compact embed
                info.set_field_at(0, name=_("Username"), value=str(member),
                                  inline=True)

    # If not bot
    elif member.premium_since is None:
        info.add_field(name=_("Is a server booster?"), value=_("No :-|"))
    else:
        info.add_field(name=_("Is a server booster?"), value=_("Yes!"))
        boost_str = _("Boosting since")
        since = self.get_formatted_timestamp_str(member.premium_since)
        since += self.get_roughly_relative_str(ctx, member.premium_since)
        info.add_field(name=boost_str, value=since, inline=False)

    join_str = _("Joined this server on")
    joined = self.get_formatted_timestamp_str(member.joined_at)
    joined += self.get_roughly_relative_str(ctx, member.joined_at)
    info.add_field(name=join_str, value=joined, inline=False)

    create_str = _("Created Discord account on")
    created = self.get_formatted_timestamp_str(member.created_at)
    created += self.get_roughly_relative_str(ctx, member.created_at)
    info.add_field(name=create_str, value=created, inline=False)

    role_count = len(member.roles) - 1  # Since the first element is @everyone
    if role_count != 0:
        roles = ", ".join([role.mention for role in member.roles[:0:-1]])

        # Fields can have at most 1024 characters, so leave out the rest
        if len(roles) > 1024:
            roles = roles[:roles.rfind(", ", 0, 1020)] + ", …"
        roles_str = _("Roles") if role_count > 1 else _("Role")
        roles_str += " (" + format_number(role_count, ctx=ctx) + ")"
        info.add_field(name=roles_str, value=roles, inline=False)

    info.add_field(name=_("ID"), value=format_number(member.id,
                                                     ctx=ctx, commas=False))

    await ctx.send(embed=info)
# End of vyakti()


# End of file
