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
from inspect import cleandoc
import re

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


DESCRIPTION_VIG = cleandoc("""
    Decrypt or encrypt using Vigenère cipher.

    Syntax: /aa vigenere <plaintext> <key> [--encrypt (default) or --decrypt]

    Each argument has to be enclosed in quotes (double or single).

    Each argument is converted to lowercase letters.

    Note that by formulation, only ASCII is supported.
""")


# Command decorators
@commands.command(
    name="vigenere",
    description=DESCRIPTION_VIG,
    brief="Encrypt/decrypt using Vigenère cipher",
    aliases=["विजिनीयर", "વિજિનીયર", "ವಿಜಿನೀಯರ್"]
)
@commands.guild_only()
# Command definition starts
async def vigenere(
    self, ctx: commands.Context,
    text: str = None,
    key: str = None,
    mode: str = "--encrypt"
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

    only_alpha = re.compile("[a-zA-Z]+")

    if only_alpha.fullmatch(key) is None:
        fail = _("Vigenère cipher supports only ASCII alphabetical key.")
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    text = text.lower()
    key = key.lower()
    mode = mode.lower()

    decrypt = mode == "--decrypt"

    alpha_text = re.sub("[^a-z]+", "", text)  # Text containing just alphabets

    len_alpha_text = len(alpha_text)
    len_key = len(key)

    if len_key < len_alpha_text:  # Repeat the key
        for i in range(len_alpha_text - len_key):
            key += key[i % len_key]
    elif len_key > len_alpha_text:  # We don't consider the extra part
        key = key[:len_alpha_text]

    # For Vigenère cipher, the plaintext(P) and key(K) are added modulo 26.
    # Encryption: (P_i + K_i) mod 26
    # Decryption: (E_i - K_i + 26) mod 26
    # https://www.geeksforgeeks.org/vigenere-cipher/

    # As we are using lowercase ASCII alphabet, we subtract by 97 (ord("a"))

    out_alpha_text = ""

    for i in range(len_alpha_text):
        # Implement the above
        text_converted = ord(alpha_text[i]) - 97
        key_converted = ord(key[i]) - 97
        if decrypt:
            key_converted = 26 - key_converted

        # Add to the string
        out_alpha_text += chr(97 + (text_converted + key_converted) % 26)

    out_text = ""  # Text with non-ASCII and non-alphabet characters as it is

    # If any non-ASCII/alphabet is added, then for getting the correct char
    # from out_alpha_text, we need to offset it back
    offset = 0

    for i in range(len(text)):
        if only_alpha.fullmatch(text[i]):
            out_text += out_alpha_text[i - offset]
        else:
            out_text += text[i]
            offset += 1

    footer_action = _("Decrypted") if decrypt else _("Encrypted")

    # Send in a file if too long for the embed (slash commands allow long text)
    try:
        out_text, out_file = await self.get_sendable_ciphertext(ctx, out_text)
    except self.NoAttachFilePerms:
        return

    await ctx.send(embed=create_embed(ctx, title="👀", description=out_text,
                                      footer_action=footer_action),
                   file=out_file)
# End of vigenere()


# End of file
