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

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed, shorten
from Factory.numbers import format_number
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="unban",
    description="/aa unban 123457890 Sorry",
    brief="Unban dear user",
    aliases=[
        "अप्रतिबन्धित", "अप्रतिबंधित", "અપ્રતિબન્ધિત", "અપ્રતિબંધિત",
        "ನಿಷೇಧ_ತೆರವು"
    ]
)
@commands.has_permissions(ban_members=True)
@commands.guild_only()
# Command definition starts
async def apratibandhita(
    self, ctx: commands.Context,
    ids_to_unban: commands.Greedy[int] = None,
    *, reason_embed: str = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Check if member ID is given, otherwise its useless
    if ids_to_unban is None:
        fail = _("User ID(s)???\nGhosts cannot be unbanned.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Check if bot can actually ban
    if not ctx.guild.me.guild_permissions.ban_members:
        fail = _("{fool} mod, give `ban members` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    failed = ""
    had_multiple_ids = len(ids_to_unban) > 1

    # List of namedtuples to store users and the reason they were banned for.
    banned_entries = []

    # Fetch ban entry to get ban reason and proper discord.User objects
    for user_id in ids_to_unban:
        try:
            ban_entry = await ctx.guild.fetch_ban(discord.Object(id=user_id))
        except discord.HTTPException:
            # User not found, or not a valid ID (which Discord rejects)
            not_found = _("User with ID {user_id} is not banned / exist.")
            not_found = not_found.format(user_id=user_id)
            failed += not_found + "\n"
        else:
            banned_entries.append(ban_entry)

    if failed:
        if had_multiple_ids:
            # Add bullet points ([:-2] in the end to remove trailing chars)
            failed = "• " + failed.replace("\n", "\n• ")[:-2]

        failed_embed = create_embed(ctx, error=True, description=failed)

        if had_multiple_ids and not banned_entries:
            fail = _("Cannot find anyone who's banned out of the given IDs :(")
            await ctx.send(fail, embed=failed_embed)
        else:
            await ctx.send(embed=failed_embed)

        if not banned_entries:  # Empty list
            return

    # Check for reason to show in embed
    if reason_embed is None:
        await ctx.send(_("No reason, why? Bad mod. Apologise to the users."))
        reason_audit = _("{author} renders an unconditional apology on behalf "
                         "of {guild}.").format(author=ctx.author,
                                               guild=ctx.guild.name)
        reason_embed = reason_audit
    else:
        # The audit log allows at most 512 characters, so cut the reason to
        # fit there with the author's name. The embed shows the same reason.
        signature = f"\n~ {ctx.author}"
        reason_embed = shorten(reason_embed, 512 - len(signature) - 1)
        reason_audit = f"\n{reason_embed}" + signature

    user_names = ""
    user_ids = ""
    user_ban_reasons = ""

    for ban_entry in banned_entries:
        user = ban_entry.user
        ban_reason = ban_entry.reason

        if ban_reason is None:
            ban_reason = _("No reason given.")

        # Unban the user
        try:
            await ctx.guild.unban(user, reason=reason_audit)
        except discord.Forbidden:
            no = _("{fool}, why take away ban perm from me?")
            no = no.format(fool=fool.title())
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return
        except discord.HTTPException as e:
            no = _("Unbanning failed. Please report in the Meta server!")
            no += "\n```\n" + str(e) + "\n```"
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            raise
        else:
            user_names += str(user) + "\n"
            user_ids += format_number(user.id, ctx=ctx, commas=False) + "\n"
            if len(banned_entries) > 1:
                user_ban_reasons += f"{user}: {ban_reason}\n"
            else:
                user_ban_reasons = ban_reason

    user_names, user_ids = user_names.strip(), user_ids.strip()
    user_ban_reasons = user_ban_reasons.strip()

    # Send confirmation

    if len(banned_entries) == 1:
        thumbnail = banned_entries[0].user.display_avatar.url
        plural = False
    else:
        thumbnail = None
        plural = True

    aaya = create_embed(ctx, title=_("Unbanned successfully!"),
                        footer_action=_("Unbanned"), thumbnail=thumbnail)

    # Max length of value of a field in an embed is 1024
    if len(user_names) > 1024 or len(user_ids) > 1024:
        # Since exceeded limit, we will put the info in embed description.
        # We will prefer usernames over IDs if possible.
        # Max length of embed description is 4096.
        header_user_str = "**" + _("Unbanned users:") + "**\n"
        header_id_str = "**" + _("Unbanned user IDs:") + "**\n"

        if len(user_names) <= 4096 - len(header_user_str):
            aaya.description = header_user_str + user_names
        elif len(user_ids) <= 4096 - len(header_id_str):
            aaya.description = header_id_str + user_ids
        else:
            aaya.description = _("Too many people unbanned!")
    else:
        aaya.add_field(name=(_("Users") if plural else _("User")),
                       value=user_names, inline=True)

        aaya.add_field(name=(_("IDs") if plural else _("ID")),
                       value=user_ids, inline=True)

        if len(user_ban_reasons) <= 1024:
            aaya.add_field(
                name=(_("Reasons for ban") if plural else _("Reason for ban")),
                value=user_ban_reasons, inline=False
            )

    aaya.add_field(name=_("Reason for unban"), value=reason_embed,
                   inline=False)

    await ctx.send(embed=aaya)
# End of apratibandhita()


# End of file
