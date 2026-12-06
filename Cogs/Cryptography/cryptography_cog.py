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
from io import StringIO

# Import discord.py stuff
import discord
from discord.ext import commands

# Import all crypto commands
from .Base64.base_64 import base_sixty_four
from .Caesar.caesar import rot
from .Reverse.reverse import ulta
from .Vigenere.vigenere import vigenere
from .Xor.xor import xor

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


class Cryptography(commands.Cog):
    """All commands related to crypto."""

    # Initialise the cog class
    def __init__(self, bot: commands.Context) -> None:
        self.bot = bot
    # End of __init__()

    class NoAttachFilePerms(Exception):
        pass  # Exception raised when the below determines we can't send files
    # End of NoAttachFilePerms

    async def get_sendable_ciphertext(
        self,
        ctx: commands.Context,
        ciphertext: str
    ) -> tuple[str, discord.File]:
        """
        If the output is longer than embed's limits on description, we should
        send a file.

        If we cannot attach files, this sends an error message to the user
        and raises NoAttachFilePerms
        """
        _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)

        if len(ciphertext) <= 4096:
            return ciphertext, None  # No need for file, we're under the limits
        else:
            # Check if we can attach files
            if not ctx.channel.permissions_for(ctx.guild.me).attach_files:
                fail = _("Too long output, need `attach files` permission")
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  description=fail))
                raise self.NoAttachFilePerms
            else:
                cipherfile = discord.File(StringIO(ciphertext),
                                          filename="ciphertext.txt")
                ciphertext = _("Output is too long... Check the file!")
                return ciphertext, cipherfile
    # End of get_sendable_ciphertext()

    # Bring functions in the class scope by way of assignment
    base64 = base_sixty_four
    caesar_cipher = rot
    reverse = ulta
    vigenere_cipher = vigenere
    xor_cipher = xor
# End of Cryptography class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Cryptography(bot))
# End of setup()


# End of file
