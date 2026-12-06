"""
Copyright (C) 2019  Gouenji Shuuya <aaptaha@gmail.com>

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
import traceback
import sys

# Import external dependencies
import pendulum

# Import discord.py stuff
from discord.ext.commands import (
    Bot, Context, CommandError, CommandOnCooldown, MissingPermissions,
    CheckFailure, ConversionError, UserInputError, CommandNotFound,
    DisabledCommand
)

# Import factory functions
from Factory.embed import create_embed
from Factory.gujarati import gujarati_duration, is_gujarati
from Factory.hindi import hindi_duration, is_hindi
from Factory.kannada import is_kannada, kannada_duration
from Factory.translator import anuvaadak


async def ye_nahi_chalega(
    self: Bot,
    ctx: Context,
    error: CommandError
) -> None:
    """On command error, send message. If exception, send it in a channel."""
    try:
        await _handle_command_error(self, ctx, error)
    finally:
        if (done := getattr(ctx, "_slash_error_done", None)) is not None:
            done.set()
# End of ye_nahi_chalega()


async def _handle_command_error(
    self: Bot,
    ctx: Context,
    error: CommandError
) -> None:
    """Dispatch user-facing error responses or log unexpected tracebacks."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    # If user uses command before cooldown gets over
    if isinstance(error, CommandOnCooldown):
        retry_time = pendulum.duration(seconds=error.retry_after).in_words()
        if is_hindi(ctx):
            retry_time = hindi_duration(retry_time)
        elif is_gujarati(ctx):
            retry_time = gujarati_duration(retry_time)
        elif is_kannada(ctx):
            retry_time = kannada_duration(retry_time)

        title = "**" + _("Have patience!") + "**"
        retry = _("Retry `{command}` after {time}.")
        retry = retry.format(command=ctx.invoked_with, time=retry_time)
        await ctx.send(embed=create_embed(ctx, error=True, title=title,
                                          description=retry))

    # If missing permissions for executing commands (typically moderation)
    elif isinstance(error, MissingPermissions):
        title = "**" + _("Prohibited") + "**"
        not_allowed = _("You are not allowed to use `{command}`.")
        not_allowed = not_allowed.format(command=ctx.invoked_with)
        await ctx.send(embed=create_embed(ctx, error=True, title=title,
                                          description=not_allowed))

    # If the command is disabled
    elif isinstance(error, DisabledCommand):
        title = "**" + _("Prohibited") + "**"
        not_allowed = _("`{command}` is disabled for use.")
        not_allowed = not_allowed.format(command=ctx.invoked_with)
        await ctx.send(embed=create_embed(ctx, error=True, title=title,
                                          description=not_allowed))

    elif isinstance(error, (ConversionError, UserInputError,
                            CommandNotFound, CheckFailure)):
        if ctx.interaction is not None and not getattr(
            ctx, "_slash_replied", False
        ):
            if isinstance(error, CommandNotFound):
                title = "**" + _("Not found!") + "**"
                desc = _("No command named `{command}` found.").format(
                    command=ctx.invoked_with
                )
                await ctx.send(embed=create_embed(ctx, error=True, title=title,
                                                  description=desc))
            else:
                await ctx.send(embed=create_embed(ctx, error=True,
                                                  description=str(error)))

    else:
        # Print the exceptions to stderr as well as send to a Discord channel

        cmd_name = ctx.command.name if ctx.command else ctx.invoked_with
        except_str = f"\nIgnoring exception in command {cmd_name}\n\n"
        except_str += "".join(traceback.format_exception(type(error), error,
                                                         error.__traceback__))

        print(except_str + "-"*79, file=sys.stderr)

        # Log failures to a channel

        error_embeds = [
            create_embed(
                title="Invocation", color=0xffffff,
                description=f"```\n{ctx.message.clean_content}\n```"
            ),  # This will be < 4096, due to client's limit of 4000 chars.

            create_embed(
                title="Error", color=0xe74c3c,  # Red colour
                description=f"```\n{except_str}\n```"
            )
        ]

        for i in range(1, 9):  # We can send at most 10 embeds
            if len(error_embeds[i]) <= 6000:
                break
            else:
                og_description = error_embeds[i].description
                error_embeds[i].description = og_description[:4092] + "\n```"
                error_embeds.append(
                    create_embed(
                        title="Error (continued)", color=0xe74c3c,
                        description=f"```\n{og_description[4092:]}\n```"
                    )
                )
        else:
            # If break not encountered, implies we have 10 embeds
            error_embeds[9].description = (error_embeds[9].description[:4088]
                                           + "\n...\n```")

        await self.send_log(error_embeds)

        if ctx.interaction is None or not getattr(
            ctx, "_slash_replied", False
        ):
            # Inform to the user that an error occurred and has been logged.
            oh_no = _("Error occurred and command logged. Please report.")
            await ctx.send(embed=create_embed(ctx, error=True,
                                              description=oh_no,
                                              no_donate_str=True))
# End of _handle_command_error()


# End of file
