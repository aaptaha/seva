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
from itertools import cycle

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="xor",
    description="Provide a text and key enclosed in quotes. Returns binary.",
    brief="Encrypt a plaintext using XOR cipher",
    aliases=[
        "otp", "ऐक्सौर", "ऍक्सॉर", "जौर", "ज़ॉर", "ઍક્સૉર", "ઝૉર",
        "ಎಕ್ಸಾರ್"
    ]
)
@commands.guild_only()
# Command definition starts
async def xor(
    self, ctx: commands.Context,
    text: str = None,
    key: str = None
) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    if text is None:
        fail = _("Give something to encrypt, {fool}.").format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    if key is None:
        fail = _("Give the key to encrypt, {fool}.").format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    ciphertext = " ".join(format(ord(c) ^ ord(k), "b")
                          for c, k in zip(text, cycle(key)))

    try:
        ciphertext, cipherfile = await self.get_sendable_ciphertext(ctx,
                                                                    ciphertext)
    except self.NoAttachFilePerms:
        return

    cipher_embed = create_embed(ctx, title="👀", description=ciphertext,
                                footer_action=_("Encrypted"))

    await ctx.send(embed=cipher_embed, file=cipherfile)
# End of xor()


# End of file
