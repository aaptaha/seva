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

# Import discord.py stuff
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


# Command decorators
@commands.command(
    name="reverse",
    description="Reverse the string supplied",
    brief="Reverse a text",
    aliases=["उल्टा", "ઊલટું", "ઉલટું", "ವಿಲೋಮ"]
)
@commands.guild_only()
# Command definition starts
async def ulta(self, ctx: commands.Context, *, plaintext: str = None) -> None:

    _ = anuvaadak(source=__file__, ctx=ctx)
    fool = self.bot.get_mock_str(ctx)

    if plaintext is None:
        fail = _("Give something to reverse, {fool}.").format(fool=fool)
        await ctx.send(embed=create_embed(ctx, error=True, description=fail))
        return

    # Send in a file if too long for the embed (slash commands allow long text)
    try:
        reversed_text, file = await self.get_sendable_ciphertext(
            ctx, plaintext[::-1]
        )
    except self.NoAttachFilePerms:
        return

    await ctx.send(embed=create_embed(ctx, title=_("Reversed"),
                                      description=reversed_text),
                   file=file)
# End of ulta()


# End of file
