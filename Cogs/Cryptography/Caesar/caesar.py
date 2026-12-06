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
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="caesar",
    description="/aa caesar <optional offset> <plaintext>",
    brief="Encrypt using the most powerful caesar cipher",
    aliases=["rot", "सीज़र", "સીઝર", "ಸೀಸರ್"]
)
@commands.guild_only()
# Command definition starts
async def rot(
    self, ctx: commands.Context,
    offset: Optional[int] = 13,
    *, plaintext: str = None
) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    if plaintext is None:
        fail = _("Give something to encrypt, {fool}.").format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    ciphertext = ""

    for char in plaintext:
        if char.isascii() and char.isalpha():
            ord_a = ord("a") if char.islower() else ord("A")
            ciphertext += chr(((ord(char) + offset - ord_a) % 26) + ord_a)
        else:
            ciphertext += char

    # Send in a file if too long for the embed (slash commands allow long text)
    try:
        ciphertext, cipherfile = await self.get_sendable_ciphertext(ctx,
                                                                    ciphertext)
    except self.NoAttachFilePerms:
        return

    await ctx.send(embed=create_embed(ctx, title="👀", description=ciphertext,
                                      footer_action=_("Encrypted")),
                   file=cipherfile)
# End of rot()


# End of file
