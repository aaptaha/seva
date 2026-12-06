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
import asyncio
from typing import Callable, Optional

# Import external dependencies
import aiohttp

# Import discord.py stuff
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def get_from_url(
    ctx: Context,
    url: str,
    sanitize_error: Callable[[str], str],
    *,
    check_size: bool = True,
    id_provided: bool = False
) -> tuple[bool, Optional[bytes]]:
    """
    Returns a tuple of

    - bool : Indicating if fetching asset was successful. True if didn't
             encounter any error, else False. It will be False also if
             check_size is True and the asset was greater than 256 kiB)

    - Optional[bytes] : The read asset if successful.
    """
    _ = anuvaadak(source=__file__, ctx=ctx)

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url, timeout=20) as resp:

                if resp.status != 200:
                    if id_provided:
                        fail = _("Cannot find emoji for the given ID!")
                    else:
                        fail = _("Check your URL!")
                    fail += f"\n({resp.status} {resp.reason})"
                    await ctx.send(embed=create_embed(ctx, error=True,
                                                      description=fail))
                    return False, None
                # End of if-block

                # Check the mime type first (Discord allows WebP emojis too)
                mime_types = ("image/jpeg", "image/png", "image/gif",
                              "image/webp")
                if resp.headers["Content-Type"] not in mime_types:
                    await ctx.send(embed=create_embed(
                        ctx, error=True,
                        description=_("URL has unsupported image type.")
                    ))
                    return False, None

                if not check_size:
                    # Request to not check for >256 kiB, probably because
                    # an emoji link of Discord is specified, and we will
                    # try to compress it later.
                    return True, await resp.content.read()
                # else: check for size

                try:
                    # 1 byte extra to identify file sizes > 256 kiB
                    size = 262145  # 256*1024 + 1
                    await resp.content.readexactly(size)

                except asyncio.IncompleteReadError as e:
                    # The partially read bytes (which can be <= 256kiB)
                    return True, e.partial

                else:
                    # If file size is greater than 256 kiB, then
                    # there would be at least 1 extra byte necessarily.
                    # We don't need files > 256 kiB.
                    oof = _("File size > 256 kiB!\nEmoji assets must be less.")
                    await ctx.send(embed=create_embed(ctx, error=True,
                                                      description=oof))
                    return False, None
                # End of try-except block which reads the response content

        except aiohttp.client_exceptions.InvalidURL:
            no = _("Invalid URL!\nDon't make me tread shady paths!")
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return False, None

        except Exception as e:
            no = _("An error occurred!") + f"\n```{sanitize_error(str(e))}```"
            await ctx.send(embed=create_embed(ctx, error=True, description=no))
            return False, None
        # End of try-except block having the GET request context
    # End of session context manager
# End of get_from_url()


# End of file
