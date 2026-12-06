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
import sys

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.asset_url import asset_url
from Factory.embed import create_embed
from Factory.numbers import format_number
from Factory.translator import anuvaadak

# Import validation strings
from .kick_validation_strings import kick_validation_str_dict


# Command decorators
@commands.command(
    name="kick",
    description="/aa kick @User#0001 @User#0001 Bye bye",
    brief="Kick that shit now",
    aliases=[
        "gtfo", "bhaag", "भाग", "निकल", "ભાગ", "નીકળ",
        "ಉಚ್ಚಾಟನೆ", "ತೊಲಗು"
    ]
)
@commands.has_permissions(kick_members=True)
@commands.guild_only()
# Command definition starts
async def bhaag(
    self, ctx: commands.Context,
    members: commands.Greedy[discord.Member] = None,
    *, reason_embed: str = "No reason given."
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    # Check for required permissions
    if not ctx.guild.me.guild_permissions.kick_members:
        fail = _("{fool} mod, give `kick members` perm.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Validate the arguments and get back sanitised data
    try:
        members, reason_embed, reason_audit = await self.validate(
            ctx, (await kick_validation_str_dict(ctx, fool)), members,
            reason_embed, fool=fool
        )
    except self.ValidationFailed:
        return
    except Exception as e:
        print(e, file=sys.stderr)
        return

    # Tell the human member before kicking, so as to benefit from mutual server
    kicked_dm = _("You have been kicked from {guild} for:\n{reason}")
    kicked_dm = kicked_dm.format(guild=ctx.guild.name, reason=reason_embed)
    kicked_dm = create_embed(description=kicked_dm)
    memb_names, memb_ids = "", ""

    for member in members:
        # If not bot, send message
        if not member.bot:
            try:
                await member.send(embed=kicked_dm)
            except discord.Forbidden:
                pass

        # Kickkkk
        try:
            await member.kick(reason=reason_audit)
        except discord.Forbidden:
            no = _("{fool}, why take away kick perm from me?")
            no = no.format(fool=fool.title())
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return
        except discord.HTTPException as e:
            no = _("Kicking failed. Please report in the Meta server!")
            no += "\n```\n" + str(e) + "\n```"
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            raise
        else:
            # Populate member mention and id strings to send later
            memb_names += str(member) + "\n"
            memb_ids += format_number(member.id, ctx=ctx, commas=False) + "\n"

    memb_names, memb_ids = memb_names.strip(), memb_ids.strip()

    # Send confirmation
    plural = len(members) > 1
    thumbnail = None if plural else members[0].display_avatar.url

    bhaaga = create_embed(ctx, title=_("Kicked successfully!"),
                          footer_action=_("Kicked"), thumbnail=thumbnail,
                          image=asset_url(source=__file__,
                                          path="Assets/kick.gif"))

    # Max length of value of a field in an embed is 1024
    if len(memb_names) > 1024 or len(memb_ids) > 1024:
        # Since exceeded limit, we will put the info in embed description.
        # We will prefer usernames over IDs if possible.
        # Max length of embed description is 4096.
        header_user_str = "**" + _("Kicked users:") + "**\n"
        header_id_str = "**" + _("Kicked user IDs:") + "**\n"

        if len(memb_names) <= 4096 - len(header_user_str):
            bhaaga.description = header_user_str + memb_names
        elif len(memb_ids) <= 4096 - len(header_id_str):
            bhaaga.description = header_id_str + memb_ids
        else:
            bhaaga.description = _("Too many people kicked!")
    else:
        bhaaga.add_field(name=(_("Users") if plural else _("User")),
                         value=memb_names, inline=True)

        bhaaga.add_field(name=(_("IDs") if plural else _("ID")),
                         value=memb_ids, inline=True)

    bhaaga.add_field(name=_("Reason"), value=reason_embed, inline=False)

    await ctx.send(embed=bhaaga)
# End of bhaag()


# End of file
