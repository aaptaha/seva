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
from typing import Optional

# Import discord.py stuff
from discord.ext.commands import Context


# Text prefixes, and the language which each one replies in. The first one is
# the default. Typing a prefix inside a slash command (like `/aa आ.daily`)
# still picks its language.
PREFIX_LANGUAGES = {
    "@@": "en_IN",
    "आ.": "hi_IN",
    "આ.": "gu_IN",
    "ಆ.": "kn_IN",
}

# Unicode blocks of the scripts of the aliases, and their languages.
SCRIPT_LANGUAGES = (
    (("ऀ", "ॿ"), "hi_IN"),  # Devanagari
    (("઀", "૿"), "gu_IN"),  # Gujarati
    (("ಀ", "೿"), "kn_IN"),  # Kannada
)


def language_of(ctx: Optional[Context]) -> str:
    """
    The language to reply in: that of the prefix if it isn't English, else
    that of the script of the invoked word (like `/aa पैसा` or a ping with a
    Gujarati or Kannada alias), else English. English for no ctx.
    """
    if ctx is None:
        return "en_IN"

    language = PREFIX_LANGUAGES.get(ctx.prefix, "en_IN")
    if language != "en_IN":
        return language

    # Words in no script above (like ₹) stay English.
    word = ctx.invoked_with or ""
    for (first, last), script_language in SCRIPT_LANGUAGES:
        if any(first <= char <= last for char in word):
            return script_language

    return "en_IN"
# End of language_of()


# End of file
