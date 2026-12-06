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

# Import standard library dependencies
import asyncio
from typing import Callable, Optional

# Import discord.py stuff
import discord
from discord import app_commands
from discord.ext.commands import Bot, Context
from discord.ext.commands.view import StringView

# Import factory functions
from Factory.embed import create_embed
from Factory.language import PREFIX_LANGUAGES
from Factory.translator import anuvaadak


# Slash command names, with the prefix to use when the text doesn't have one.
# The prefix decides the language of the replies (see Factory/language.py).
SLASH_COMMANDS = {
    # English commands.
    "aa": "@@",
    "aaptaha": "@@",
    "help": "@@",

    # Hindi commands.
    "आ": "आ.",
    "आप्तः": "आ.",
    "सहायता": "आ.",

    # Gujarati and Kannada commands. Discord allows the vowel signs (and
    # virama, visarga) of Devanagari and Thai in names, but not Gujarati or
    # Kannada ones, so there can't be /આપ્તઃ, /સહાયતા, /ಆಪ್ತಃ or /ಸಹಾಯ.
    # Their help is `/આ સહાયતા` and `/ಆ ಸಹಾಯ`.
    "આ": "આ.",
    "ಆ": "ಆ.",
}

# The commands above which show help, instead of running any command.
HELP_COMMANDS = ("help", "सहायता")


def _parse_slash_input(
    command: str,
    default_prefix: str
) -> tuple[str, str, str, StringView]:
    """
    Extract prefix, normalized command text, invoked word, and view.
    The default prefix is used when the command text doesn't have one, and
    always when it isn't the English one.
    """
    text = command.lstrip()
    prefix = default_prefix
    for text_prefix in PREFIX_LANGUAGES:
        if text.startswith(text_prefix):
            prefix = text_prefix
            text = text[len(text_prefix):].lstrip()
            break

    # Hindi, Gujarati and Kannada commands reply in their language even if
    # the text has another prefix.
    if PREFIX_LANGUAGES[default_prefix] != "en_IN":
        prefix = default_prefix

    view = StringView(text)
    invoked_with = view.get_word()
    return prefix, text, invoked_with, view
# End of _parse_slash_input()


async def _run_slash_command(
    interaction: discord.Interaction,
    command: str,
    file: Optional[discord.Attachment] = None,
    file_2: Optional[discord.Attachment] = None,
) -> None:
    """Parse and invoke an existing prefix command from a slash interaction."""
    await interaction.response.defer()

    ctx = await Context.from_interaction(interaction)

    # Commands like say read attachments from the message, so give the files
    # there (in the order of the options).
    ctx.message.attachments = [
        attachment for attachment in (file, file_2) if attachment is not None
    ]

    ctx._slash_replied = False
    ctx._slash_error_done = asyncio.Event()
    orig_send = ctx.send

    async def tracked_send(*args, **kwargs):
        ctx._slash_replied = True
        return await orig_send(*args, **kwargs)

    ctx.send = tracked_send

    # Hindi, Gujarati and Kannada commands always reply in their language,
    # English ones only if asked to.
    default_prefix = SLASH_COMMANDS[interaction.command.name]
    prefix, text, invoked_with, view = _parse_slash_input(
        command, default_prefix
    )
    bot: Bot = interaction.client  # type: ignore[assignment]

    ctx.prefix = prefix
    ctx.invoked_with = invoked_with
    ctx.view = view
    ctx.command = bot.get_command(invoked_with) if invoked_with else None
    ctx.message.content = f"{prefix}{text}"

    # The language is decided from the prefix set above.
    _ = anuvaadak(source=__file__, ctx=ctx)

    if not invoked_with:
        await ctx.send(embed=create_embed(
            ctx, error=True,
            description=_("Please provide a command, e.g. `help`.")
        ))
        return

    await bot.invoke(ctx)

    if ctx.command is None or ctx.command_failed:
        await ctx._slash_error_done.wait()

    if not ctx._slash_replied:
        await ctx.send(embed=create_embed(
            ctx, error=True, description=_("Command could not be completed.")
        ))
# End of _run_slash_command()


async def _run_slash_help(
    interaction: discord.Interaction,
    for_what: Optional[str] = None,
) -> None:
    """Run the help command from a slash interaction."""
    await _run_slash_command(interaction, f"help {for_what or ''}")
# End of _run_slash_help()


def _create_run_command(
    name: str,
    _: Callable[[str], str]
) -> app_commands.Command:
    """Create a slash command to run any command, like `/aa daily`."""
    # Create the command.
    slash_command = app_commands.Command(
        name=name,
        description=_("Run an Aaptaha command (e.g. help, daily, ping)."),
        callback=_run_slash_command,
    )

    # Name the options for the command text, and for files for commands which
    # use them. Discord always shows options as a box with the name, so keep
    # the names short.
    app_commands.rename(
        command=_("cmd"), file=_("file"), file_2=_("file_2")
    )(slash_command)

    # Describe all options in one go, since describe() resets the rest.
    app_commands.describe(
        command=_("Command and arguments (e.g. help ping, daily, आ.daily)."),
        file=_("A file, for commands like say, add_emoji, or welcome."),
        file_2=_("A second file, for commands which use more than one.")
    )(slash_command)

    return slash_command
# End of _create_run_command()


def _create_help_command(
    name: str,
    _: Callable[[str], str]
) -> app_commands.Command:
    """Create a slash command to show help, like `/help daily`."""
    # Create the command.
    slash_command = app_commands.Command(
        name=name,
        description=_("Show help for my commands."),
        callback=_run_slash_help,
    )

    # Name and describe the option for what to show help for.
    app_commands.rename(for_what=_("for_what"))(slash_command)
    option_description = _("Command or category to get help for (e.g. daily).")
    app_commands.describe(for_what=option_description)(slash_command)

    return slash_command
# End of _create_help_command()


def register_slash_commands(bot: Bot) -> None:
    """Register the slash commands in SLASH_COMMANDS on `bot.tree`."""
    for name, prefix in SLASH_COMMANDS.items():
        # Show the command in the language it replies in.
        _ = anuvaadak(source=__file__, language=PREFIX_LANGUAGES[prefix])

        # Create the help command, or the one to run any command.
        if name in HELP_COMMANDS:
            slash_command = _create_help_command(name, _)
        else:
            slash_command = _create_run_command(name, _)

        bot.tree.add_command(slash_command)
# End of register_slash_commands()


# End of file
