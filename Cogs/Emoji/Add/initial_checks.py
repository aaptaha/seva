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
import re
from typing import Optional, Union

# Import discord.py stuff
import discord
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def initial_checks(
    ctx: Context,
    name: Optional[str],
    emoji: Optional[Union[discord.Emoji, discord.PartialEmoji, int, str]],
    fool: str
) -> tuple[bool, Optional[str]]:

    _ = anuvaadak(source=__file__, ctx=ctx)

    # Check if we can actually add emojis
    if not ctx.guild.me.guild_permissions.manage_emojis:
        fail = _("{fool} mod, give `manage emojis` first.")
        fail = fail.format(fool=fool.title())
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return False, None

    # Check if emote name supplied
    if name is None:
        fail = _("How would we use your emote?\nWe need a name!")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return False, None

    # name should be at least 2 characters long, otherwise 50035 error
    if len(name) < 2:
        fail = _("Name too short!\nEmoji name length >= 2 chars.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return False, None

    check_failed = False  # For below checks

    # Nothing supplied i.e., no emoji, attachment, or URL
    if emoji is None and not ctx.message.attachments:
        check_failed = True

    # Library's internal converter changes name to emoji objects if possible.
    # So in case it happens, check if the user is in the emoji's guild, and
    # whether he has access to the emoji or not
    if not check_failed and isinstance(emoji, discord.Emoji):
        member = emoji.guild.get_member(ctx.author.id)
        if member is None:
            check_failed = True
        # No roles means that anyone can use it
        elif emoji.roles and not any(role in emoji.roles
                                     for role in member.roles):
            check_failed = True

    if check_failed:
        fail = _("Where's the emoji to add?\nWhy you have manage emoji perms?")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return False, None

    # Check if supplied name is alphanumeric (including underscore)
    # First remove the : emoji delimiter if someone has added
    name = name.replace(":", "")
    name_pattern = re.compile("[a-zA-Z0-9_]+")
    if name_pattern.fullmatch(name) is None:
        fail = _("Emoji name must be alphanum!\nAllowed chars [a-zA-Z0-9_]+.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return False, None

    # All checks passed
    return True, name
# End of initial_checks()


# End of life
