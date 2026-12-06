"""
Copyright (C) 2026  Gouenji Shuuya <aaptaha@gmail.com>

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
from discord.ext.commands import Context

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak


###############################################################################


# Thumbnail of the embed asking to use slash commands.
SLASH_THUMBNAIL = ("https://gist.github.com/user-attachments/assets/"
                   "909b392e-93fb-4e29-beb7-103008e61e00")


async def upsarga_chalega_kya(ctx: Context) -> bool:
    """
    Check if a text command can run, else ask to use slash commands instead.

    Discord's policy no longer allows text commands. But Discord still gives
    the text of messages pinging the bot, so those can still run.
    """
    # Slash commands, and messages starting with a ping can run.
    if ctx.interaction is not None or getattr(ctx, "_pinged", False):
        return True

    # Reply in the language of the command (from its prefix or alias).
    _ = anuvaadak(source=__file__, ctx=ctx)

    # Show the same command run in each way, with the other slash commands
    # which can be used instead. Commands are typed inside the slash commands
    # just like before, so tell that the known command line style stays,
    # which is faster once you know a command than clicking through the
    # options of slash commands.
    title = _("Please use slash commands!")
    description = _(
        "Text commands are forbidden. Use `/aa {command}` or {mention} "
        "{command}."
    ).format(command=ctx.invoked_with, mention=ctx.me.mention)

    await ctx.send(embed=create_embed(ctx, title=title,
                                      description=description,
                                      thumbnail=SLASH_THUMBNAIL))

    # Don't run the text command.
    return False
# End of upsarga_chalega_kya()


###############################################################################


# End of file
