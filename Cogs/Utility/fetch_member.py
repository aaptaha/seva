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
from typing import Optional, Union

# Import external dependencies
from cachetools import TTLCache

# Import discord.py stuff
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def fetch_member_or_send_fail(
    self,
    ctx: commands.Context,
    member: Union[int, str]
) -> Optional[discord.Member]:
    """
    Fetch members not in cache from API if possible or needed,
    otherwise will send an error embed to the ctx's channel.
    """
    _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)

    # Remove expired items from TTLCache meant to prevent API abuse
    fetch_member_or_send_fail.api_member_fetches.expire()

    if ctx.guild.chunked:
        # All members of server in cache, and member not found in cache
        if isinstance(member, int):
            fail = _("No member found in the server with ID `{id}`.")
            fail = fail.format(id=member)
        elif isinstance(member, str):
            fail = _("No member found in the server with name `{name}`.")
            fail += "\n" + _("Note that names are case-sensitive!")
            fail = fail.format(name=member)
        else:
            fail = _("Unexpected. Unable to process. Kindly report.")
            await ctx.send(embed=create_embed(ctx, error=True,
                                              no_donate_str=True,
                                              description=fail))
            raise RuntimeError("Chunked guild, member arg not in (int, str).")

        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # else: Member potentially not cached

    elif isinstance(member, str):  # Cannot query API using name
        fail = (_("No member found in the server cache with name `{name}`.")
                + " " + _("Note that names are case-sensitive!") + "\n"
                + _("Use ID or just mention them."))
        fail = fail.format(name=member)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    elif isinstance(member, int):

        if ctx.guild.id in fetch_member_or_send_fail.api_member_fetches:
            fail = (_("Yall are spamming IDs not in server.") + "\n"
                    + _("Please try after some time to avoid API abuse."))
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=fail))
            return

        else:
            # Add to TTLCache to prevent API abuse
            fetch_member_or_send_fail.api_member_fetches[ctx.guild.id] = None

            try:
                member = await ctx.guild.fetch_member(member)

            except discord.Forbidden:
                fail = _("Discord not allowing access. Kindly report.")
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  no_donate_str=True,
                                                  description=fail))
                return

            except discord.HTTPException:
                fail = _("No member found in the server with ID `{id}`.")
                fail = fail.format(id=member)
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  description=fail))
                return

            except Exception:  # Should not happen
                fail = _("Unexpected. Unable to process. Kindly report.")
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  no_donate_str=True,
                                                  description=fail))
                raise

            else:
                return member

    else:  # Should not happen
        fail = _("Unexpected. Unable to process. Kindly report.")
        await ctx.send(embed=create_embed(ctx, error=True, no_donate_str=True,
                                          description=fail))
        raise RuntimeError("Unchunked guild, member arg not in (int, str).")
# End of fetch_member_or_send_fail()

# Attribute
fetch_member_or_send_fail.api_member_fetches = TTLCache(maxsize=2000, ttl=30)


# End of file
