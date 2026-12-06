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
import re

# Import discord.py stuff
from discord.ext.commands import Bot, Context
from discord.ext.commands.view import StringView

# Import factory functions
from Factory.language import language_of


###############################################################################


# Arguments which show help for a command, like `/aa say --help`, and the
# language of each.
HELP_FLAGS = {
    "--help": "en_IN",
    "--सहायता": "hi_IN",
    "--સહાયતા": "gu_IN",
    "--ಸಹಾಯ": "kn_IN",
}

# The help command's name or alias in each language.
HELP_ALIASES = {
    "en_IN": "help",
    "hi_IN": "सहायता",
    "gu_IN": "સહાયતા",
    "kn_IN": "ಸಹಾಯ",
}

# Code (between the same number of backticks), and text in double quotes
# (also the curly ones which phones type). Help flags in these are left alone.
QUOTED = re.compile(r'(`+).+?\1|"[^"]*"|“[^”]*”', re.DOTALL)


def redirect_help_flag(self: Bot, ctx: Context) -> None:
    """
    Make `command --help` run `help command` instead, for any command.

    The flag can be anywhere in the arguments, but not in quotes or code, so
    that text like `say use "--help"` is still said as it is.
    """
    help_command = self.get_command("help")

    # Unknown commands stay unknown, help needs the help command, and help
    # itself reads its argument as it is.
    if help_command is None or ctx.command in (None, help_command):
        return

    # Peek at the arguments (without reading them from the view), and get
    # the words outside quotes and code.
    rest = ctx.view.buffer[ctx.view.index:]
    words = QUOTED.sub(" ", rest).split()

    # Run the command as usual if no help flag is given.
    if not any(flag in words for flag in HELP_FLAGS):
        return

    # Keep the language of the command (from its prefix or alias), or else use
    # that of a Hindi, Gujarati or Kannada flag. The language comes from the
    # invoked word, so invoke the help alias in that language.
    language = language_of(ctx)
    if language == "en_IN":
        flags = [HELP_FLAGS[word] for word in words if word in HELP_FLAGS]
        language = next((lang for lang in flags if lang != "en_IN"), language)
    ctx.invoked_with = HELP_ALIASES[language]

    # Run help for the command, as if it was typed after help.
    ctx.view = StringView(ctx.command.name)
    ctx.command = help_command
# End of redirect_help_flag()


###############################################################################


# End of file
