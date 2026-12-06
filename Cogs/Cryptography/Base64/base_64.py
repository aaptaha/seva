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
import base64
import sys
from typing import Optional

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="base64",
    description="/aa base64 <0/1> (default: 0 for encode) <text>",
    brief="Encode / decode a text using base64",
    aliases=["मान६४", "માન૬૪", "ಮಾನ೬೪"]
)
@commands.guild_only()
# Command definition starts
async def base_sixty_four(
    self, ctx: commands.Context,
    mode: Optional[int] = 0,
    *, text: str = None
) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    if text is None:
        # TRANSLATORS: {fool} is a placeholder for mocking str, dont translate
        fail = _("Give something to encode/decode, {fool}.").format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    text = text.encode()

    if mode == 1:
        operation = base64.b64decode
        # TRANSLATORS: This is for embed footer: `Decoded by user`
        footer_action = _("Decoded")
    else:
        operation = base64.b64encode
        footer_action = _("Encoded")

    try:
        ciphertext = operation(text)
    except Exception as e:
        print(e, file=sys.stderr)
        ciphertext = _("Failed!") + f"\n```\n{e}\n```"
        if mode == 1:
            footer_action = _("Decoding tried")
        else:
            footer_action = _("Encoding tried")
    else:
        # Bytes to text. Decoded ones can be any text (like Hindi), so keep
        # the bytes which aren't text as escapes (like \xff).
        ciphertext = ciphertext.decode(errors="backslashreplace")

    try:
        ciphertext, cipherfile = await self.get_sendable_ciphertext(ctx,
                                                                    ciphertext)
    except self.NoAttachFilePerms:
        return

    cipher_embed = create_embed(ctx, title="👀", description=ciphertext,
                                footer_action=footer_action)

    await ctx.send(embed=cipher_embed, file=cipherfile)
# End of base_sixty_four()


# End of file
