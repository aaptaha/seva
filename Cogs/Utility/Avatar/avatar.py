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
from typing import Optional

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import image sending functions
from .send_image import send_display_avatar, send_user_avatar, send_banner


# Flags for the user avatar, user banner, and server icon, in English,
# Hindi, Gujarati, and Kannada.
USER_FLAGS = ("--user", "--मूल", "--મૂળ", "--ಮೂಲ")
BANNER_FLAGS = ("--banner", "--प्रतिकृति", "--પતાકા", "--ಪತಾಕೆ")
SERVER_FLAGS = ("--server", "--सङ्घ", "--સઙ્ઘ", "--ಸಙ್ಘ")


# Help string
DESCRIPTION_AV = """
See the images of a person/server in the highest quality!

- Defaults to avatar seen by the server members.
- See user avatar with `--user`/`--मूल`/`--મૂળ`/`--ಮೂಲ` used at the end.
- See user banner with `--banner`/`--प्रतिकृति`/`--પતાકા`/`--ಪತಾಕೆ` used at \
the end.
- See server icon with `--server`/`--सङ्घ`/`--સઙ્ઘ`/`--ಸಙ್ಘ`.

Examples: ```
/aa av @User#1234
/aa av User --user
/aa av @User#1234 --banner
/aa av --server
``` \

You may use mentions, usernames, or user IDs.
For server banner and splashes, use the `server` command.

Cooldown: 5 seconds
"""


# Command decorators
@commands.cooldown(1, 5, commands.BucketType.member)
@commands.command(
    name="avatar",
    description=DESCRIPTION_AV,
    brief="See avatar of a person/server!",
    aliases=["av", "icon", "pfp", "छवि", "चित्र", "છબી", "ચિત્ર", "ಚಿತ್ರ"]
)
@commands.guild_only()
# Command definition starts
async def chhavi(
    self, ctx: commands.Context,
    member: Optional[discord.Member],
    *,
    identifier: str = None
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    if member is None:
        # Return image of the author
        if identifier in USER_FLAGS:
            await send_user_avatar(ctx, ctx.author)
            return
        elif identifier in BANNER_FLAGS:
            await send_banner(self.bot, ctx, ctx.author, fool)
            return
        elif identifier is None:  # Since not None can be name
            await send_display_avatar(ctx, ctx.author)
            return

    # discord.py's member converter INTERNALLY CONVERTS ids and names to the
    # appropriate member from the cache. That is, it essentially uses the
    # get_member() and get_member_named() functions internally if it can!

    # The problem happens when there is a space in between, it will take the
    # argument as string then if the str delimiting quotes aren't used.

    elif member is not None:
        if member.name in SERVER_FLAGS:
            # Prefer the flag instead of member. Go to the next block
            identifier = "--server"
        else:
            if identifier in USER_FLAGS:
                await send_user_avatar(ctx, member)
            elif identifier in BANNER_FLAGS:
                await send_banner(self.bot, ctx, member, fool)
            else:
                await send_display_avatar(ctx, member)
            # We return in any case
            return

    if identifier.startswith(SERVER_FLAGS):
        if ctx.guild.icon is None:
            no = (_("{fool}, this server has no icon.") + "\n"
                  + _("Those letters are the initials of server's name!"))
            no = no.format(fool=fool.title())
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
        else:
            title = str(ctx.guild)
            image = ctx.guild.icon.with_size(4096).url
            await ctx.send(embed=create_embed(ctx, title=title, image=image))
        # We return either way
        return

    # If it was ID then it would have already got resolved, so check name
    # First we will remove the flags

    user_av = False
    banner = False

    for flag in USER_FLAGS + BANNER_FLAGS:
        if identifier.endswith(flag):
            user_av = flag in USER_FLAGS
            banner = flag in BANNER_FLAGS
            identifier = identifier[:-len(flag)].strip()
            break

    member = ctx.guild.get_member_named(identifier)

    if member is not None:
        if user_av:
            await send_user_avatar(ctx, member)
        elif banner:
            await send_banner(self.bot, ctx, member, fool)
        else:
            await send_display_avatar(ctx, member)
        # We return in any case
        return

    fetched_member = await self.fetch_member_or_send_fail(
        self, ctx, (int(identifier) if identifier.isdigit() else identifier)
    )

    if fetched_member is not None:
        title = str(fetched_member)
        image = fetched_member.display_avatar.with_size(4096).url
        await ctx.send(embed=create_embed(ctx, title=title, image=image))
# End of chhavi()


# End of file
