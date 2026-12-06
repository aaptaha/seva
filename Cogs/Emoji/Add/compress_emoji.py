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
from typing import Optional

# Import external dependencies
import aiofiles
import aiofiles.os as asyncos

# Import discord.py stuff
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


async def compress_emoji(
    ctx: Context,
    static_emoji: bool,
    emoji_asset: bytes
) -> tuple[bool, Optional[bytes]]:
    """
    Returns a tuple of
    - bool : Indicating if the compression to <= 256 kiB was successful or not.
    - Optional[bytes]: The compressed image.
    """
    _ = anuvaadak(source=__file__, ctx=ctx)
    success = False

    # Optimise using pngquant if not animated, else use gifsicle
    if static_emoji:
        uncomp_name = f"/tmp/aaptaha_{ctx.message.id}.png"
        comp_name = f"/tmp/aaptaha_{ctx.message.id}_comp.png"
        cmd_args = ("pngquant", "--quality", "80", "--strip", uncomp_name,
                    "--output", comp_name)
    else:
        uncomp_name = f"/tmp/aaptaha_{ctx.message.id}.gif"
        comp_name = f"/tmp/aaptaha_{ctx.message.id}_comp.gif"
        cmd_args = ("gifsicle", "-O3", uncomp_name, "--output", comp_name)

    # First write the emoji to file
    async with aiofiles.open(uncomp_name, "wb") as f:
        await f.write(emoji_asset)

    # Now process it
    process = await asyncio.create_subprocess_exec(
        *cmd_args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    output, error = await process.communicate()
    error = error.decode(errors="replace")  # Bytes to str, to check below

    # Wait for the process to complete and check the return code
    if process.returncode != 0:
        if "file not in GIF format" in error:
            fail = _("You used `--static` instead of `--animated`!")
        elif "error: Not a PNG file (libpng failed)" in error:
            fail = _("You used `--animated` instead of `--static`!")
        else:
            fail = _("Discord sent > 256 kiB, and compression failed.")

        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        emoji_image = None

    elif not error and (await asyncos.stat(comp_name)).st_size > 262144:
        fail = _("Discord sent > 256 kiB. tried compressing lightly in vain.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        emoji_image = None

    else:  # We are done
        async with aiofiles.open(comp_name, "rb") as f:
            emoji_image = await f.read()
        success = True

    # Delete the temporary files
    try:
        await asyncos.remove(uncomp_name)
        await asyncos.remove(comp_name)
    except FileNotFoundError:
        pass

    return success, emoji_image
# End of compress_emoji()


# End of file
