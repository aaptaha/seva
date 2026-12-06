"""
Copyright (C) 2021  Gouenji Shuuya <aaptaha@gmail.com>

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
from functools import lru_cache
from gettext import translation
from typing import Callable

# Import discord.py stuff
from discord.ext.commands import Context

# Import the language check
from Factory.language import language_of


@lru_cache(maxsize=None)
def get_gettext_translation(
    source: str,
    cog_root: bool,
    language: str
) -> Callable[[str], str]:
    """
    Get the translator function for a given source file in this repo.
    Inspired from https://stackoverflow.com/a/63964035

    An example of `source` arg for the ping command is:
    /path/to/seva/Cogs/Utility/Ping/ping.py

    For on_command_error it would be:
    /path/to/seva/Aaptaha/Events/OnCommandError/on_command_error.py

    For main bot.py it would be:
    /path/to/seva/bot.py

    Some files can be in a Cog's root, so cog_root would be True then.

    Would use the ping example in comments to demonstrate working.
    """
    # "Cogs" must be at the first position in order to not clash with, say,
    # "Aaptaha" because there is a Cog of the same name
    top_dirs = ("/Cogs/", "/Events/", "/Factory/", "/Aaptaha/")
    top_dir = next((name for name in top_dirs if name in source), "/Root/")

    if top_dir == "/Root/":           # In the project's root folder
        path = source.split("/")[-1]  # Get "bot.py"
    else:
        path = source.split(top_dir)[1]        # Get "Utility/Ping/ping.py"

    name = path.split("/")[-1][:-3]            # Get "ping"
    domain = name + "_" + language             # For English: ping_en_US
    path = path[:(-1 * (len(name) + 4))]       # Remove "/ping.py" from path

    if cog_root and top_dir == "/Cogs/":  # In cog's root, like in mod cog
        path += "/Cog"                    # For eg., "validation.py"

    # Get the dir where translation is stored.
    # Anuvaada/0_generated/Cogs/Utility/Ping
    localedir = "Anuvaada/0_generated" + top_dir + path

    translator = translation(domain, localedir, [language], fallback=True)

    # Strings not translated yet fall back to English, which has the full
    # messages (the ones in the code can be short keys for them).
    if language != "en_IN":
        english = translation(name + "_en_IN", localedir, ["en_IN"],
                              fallback=True)
        translator.add_fallback(english)

    return translator.gettext
# End of get_gettext_translation()


def anuvaadak_safai():
    """Clear translation LRU cache."""
    get_gettext_translation.cache_clear()
# End of anuvaadak_safai()


def anuvaadak(
    *,
    source: str,
    cog_root: bool = False,
    ctx: Context = None,
    language: str = None
) -> Callable[[str], str]:
    """
    This determines language based on ctx and then calls the above method.

    Did this because LRU cache is based on arguments, and the Context object
    will naturally always be different.
    """
    if language is None:
        language = language_of(ctx)  # English on None

    return get_gettext_translation(source, cog_root, language)
# End of anuvaadak()


# End of file
