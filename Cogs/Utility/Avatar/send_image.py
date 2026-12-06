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

# Import external dependencies
from cachetools import TTLCache

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def send_display_avatar(
    ctx: commands.Context,
    member: discord.Member
) -> None:
    title = str(member)
    image = member.display_avatar.with_size(4096).url
    await ctx.send(embed=create_embed(ctx, title=title, image=image))
# End of send_display_avatar()


async def send_user_avatar(
    ctx: commands.Context,
    member: discord.Member
) -> None:
    title = str(member)
    # Users without an avatar have the default one
    avatar = member.avatar or member.default_avatar
    image = avatar.with_size(4096).url
    await ctx.send(embed=create_embed(ctx, title=title, image=image))
# End of send_user_avatar()


async def send_banner(
    bot: commands.Bot,
    ctx: commands.Context,
    member: discord.Member,
    fool: str
) -> None:
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Remove expired items from TTLCache meant to prevent API abuse
    send_banner.banner_cache.expire()

    if member.id in send_banner.banner_cache:
        banner = send_banner.banner_cache[member.id]
    else:
        user = await bot.fetch_user(member.id)
        banner = user.banner
        if banner is not None:  # None if the user has no banner
            banner = banner.with_size(4096).url
        send_banner.banner_cache[user.id] = banner

    if banner is not None:
        title = str(member)
        await ctx.send(embed=create_embed(ctx, title=title, image=banner))
    else:
        desc = _("{fool}, {member} has no banner set!")
        desc = desc.format(fool=fool.title(), member=member.mention)
        await ctx.send(embed=create_embed(ctx, error=True, description=desc))
# End of send_banner()

send_banner.banner_cache = TTLCache(maxsize=2000, ttl=30)


# End of file
