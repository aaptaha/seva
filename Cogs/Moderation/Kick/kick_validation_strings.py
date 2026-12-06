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


async def kick_validation_str_dict(ctx: Context, fool: str) -> dict[str, str]:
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
            "kick",  # For legacy reasons

        "str_action":
            "kick",  # For legacy reasons

        "who are you actioning":
            _("Who are you kicking, {fool}?").format(fool=fool),

        "not actioning myself":
            _("Not kicking myself. Why kick me :("),

        "req action on self":
            _("{owner}, {member} wanna get kicked. I've got no perms.").format(
                owner=owner.mention, member=ctx.author.mention
            ),

        "action yourself":
            _("Why?...... Okay, kick yourself."),

        "i cannot action":
            _("I cannot kick {member}, promote me."),

        "you cannot action":
            _("You cannot kick {member}, get a promotion."),

        "cannot action anyone":
            _("Cannot kick anyone mentioned! :("),

        "reason_audit":
            _("{user} gave no reason for kicking.")
    }
# End of kick_validation_str_dict()


# End of file
