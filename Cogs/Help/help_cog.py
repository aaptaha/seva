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
import discord
from discord.ext import commands

# Import factory functions
from Factory.embed import create_embed
from Factory.translator import anuvaadak

# Import all help command helpers
from .first_page import send_first_page
from .cog_help import send_cog_help
from .command_help import send_command_help


class Help(commands.Cog, command_attrs=dict(hidden=True)):
    """The help command cog."""

    # Initialise the cog class
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
    # End of __init__()

    # Command decorators
    @commands.cooldown(1, 5, commands.BucketType.member)
    @commands.command(name="help", brief="Show help", aliases=[
        "सहायता",
        "સહાયતા",
        "ಸಹಾಯ"
    ])
    # Command definition starts
    async def sahayata(self, ctx, *, for_what: str = None) -> None:
        _ = anuvaadak(source=__file__, cog_root=True, ctx=ctx)

        if for_what is None:  # Didn't specify help for what cog or command
            await send_first_page(self, ctx)
        else:

            # Make error message to send later
            not_found = _("No command or category named `{name}` found.")
            error = create_embed(
                ctx, error=True, title=_("Not found!"),
                description=not_found.format(name=for_what)
            )

            # Lowercase the argument
            for_what = for_what.lower()

            blacklist = ("Owner", "Listing", "Help")  # Cogs which not to show

            # Doing title() as Cog names are CamelCase
            if (cog_name := for_what.title()) in self.bot.cogs:
                # Don't show help for Owner, Listing, and Help cogs
                # As well as those cogs which don't have any commands in them
                if (
                    cog_name in blacklist
                    and not (await self.bot.is_owner(ctx.author))
                    or not self.bot.cogs[cog_name].get_commands()  # Empty list
                ):
                    await ctx.send(embed=error)
                else:
                    await send_cog_help(self, ctx, self.bot.cogs[cog_name])

            # else check if it is a command
            else:
                cmd = discord.utils.get(self.bot.commands, name=for_what)

                # If no command with that name found, try alias
                if cmd is None:
                    for command in self.bot.commands:
                        if for_what in command.aliases:
                            cmd = command
                            break

                # If alias not found, cmd would be none
                # Also avoid showing owner etc. cog commands
                if cmd is None:
                    await ctx.send(embed=error)
                elif (
                    cmd.cog_name in blacklist
                    and ctx.author.id != self.bot.owner_id
                ):
                    await ctx.send(embed=error)
                else:
                    await send_command_help(self, ctx, cmd)
    # End of sahayata()
# End of Help class


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Help(bot))
# End of setup


# End of file
