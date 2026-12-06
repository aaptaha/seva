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

# Import discord.py stuff
from discord.ext.commands import Context

# Import factory functions
from Factory.translator import anuvaadak


async def mute_validation_str_dict(ctx: Context, fool: str) -> dict[str, str]:
    """
    Strings which will be used in validation.py.
    These are basically the error strings shown when the command is validated.
    """
    _ = anuvaadak(source=__file__, ctx=ctx)

    owner = ctx.guild.owner
    if owner is None:
        owner = await ctx.guild.fetch_member(ctx.guild.owner_id)

    return {
        "action":
            "mute",  # For legacy reasons

        "str_action":
            "mut",  # For legacy reasons

        "who are you actioning":
            _("Who are you muting, {fool}?").format(fool=fool),

        "not actioning myself":
            _("Not muting myself. Why mute me :("),

        "req action on self":
            _("{owner}, {member} wanna get muted. I've got no perms.").format(
                owner=owner.mention, member=ctx.author.mention
            ),

        "action yourself":
            _("Why?...... Okay, mute yourself."),

        "i cannot action":
            _("I cannot mute {member}, promote me."),

        "you cannot action":
            _("You cannot mute {member}, get a promotion."),

        "cannot action anyone":
            _("Cannot mute anyone mentioned! :("),

        "reason_audit":
            _("{user} gave no reason for muting.")
    }
# End of mute_validation_str_dict()


async def unmute_validation_str_dict(
    ctx: Context,
    fool: str
) -> dict[str, str]:
    """
    Strings which will be used in validation.py.
    These are basically the error strings shown when the command is validated.
    """
    _ = anuvaadak(source="Cogs/Moderation/Mute/validation_strings.py",
                  ctx=ctx)

    owner = ctx.guild.owner
    if owner is None:
        owner = await ctx.guild.fetch_member(ctx.guild.owner_id)

    return {
        "action":
            "unmute",  # For legacy reasons

        "str_action":
            "unmut",  # For legacy reasons

        "who are you actioning":
            _("Who are you unmuting, {fool}?").format(fool=fool),

        "not actioning myself":
            _("I am not gonna change my permissions myself."),

        "req action on self":
            _("{owner}, {member} wanna get unmuted. "
              "I've got no perms.").format(
                owner=owner.mention, member=ctx.author.mention
            ),

        "action yourself":
            _("Why?...... Okay, unmute yourself."),

        "i cannot action":
            _("I cannot unmute {member}, promote me."),

        "you cannot action":
            _("You cannot unmute {member}, get a promotion."),

        "cannot action anyone":
            _("Cannot unmute anyone mentioned! :("),

        "reason_audit":
            _("{user} gave no reason for unmuting.")
    }
# End of unmute_validation_str_dict()


# End of file
