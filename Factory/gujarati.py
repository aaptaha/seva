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
from typing import Optional, Union

# Import discord.py stuff
from discord.ext.commands import Context

# Import the language check
from Factory.language import language_of


def is_gujarati(ctx: Optional[Context]) -> bool:
    """Check if Gujarati is needed from context. False if ctx is None."""
    return language_of(ctx) == "gu_IN"
# End of is_gujarati()


def numerals_to_gujarati(
    number: Union[float, int, str],
    reverse: bool = False
) -> str:
    """Change Latin numerals to those in Gujarati. For example: 1 --> ૧"""

    number = str(number)

    gujarati_numerals = ("૦", "૧", "૨", "૩", "૪", "૫", "૬", "૭", "૮", "૯")

    for i in range(10):
        if reverse:
            number = number.replace(gujarati_numerals[i], str(i))
        else:
            number = number.replace(str(i), gujarati_numerals[i])

    return number
# End of numerals_to_gujarati()


def gujarati_duration(duration: str = None) -> str:
    """"Change duration strings (like 1 minute 25 seconds) to Gujarati."""

    if duration is None:
        raise TypeError("The argument to gujarati_duration must be str.")

    # Change numerals to Gujarati
    duration = numerals_to_gujarati(duration)

    replace_list = [
        ("years", "વર્ષ"), ("year", "વર્ષ"),
        ("months", "માસ"), ("month", "માસ"),
        ("weeks", "સપ્તાહ"), ("week", "સપ્તાહ"),
        ("days", "દિવસ"), ("day", "દિવસ"),
        ("hours", "કલાક"), ("hour", "કલાક"),
        ("minutes", "મિનિટ"), ("minute", "મિનિટ"),
        ("seconds", "સૅકણ્ડ"), ("second", "સૅકણ્ડ")
    ]

    for tuple in replace_list:
        duration = duration.replace(*tuple)

    return duration
# End of gujarati_duration()


def gujarati_date(date: str = None) -> str:
    """"Change date strings (like 25 December 2021) to Gujarati."""

    if date is None:
        raise TypeError("The argument to gujarati_date must be str.")

    # Change any duration to Gujarati; will also change numerals
    date = gujarati_duration(date)

    replace_list = [
        ("January", "જાન્યુઆરી"), ("Jan", "જાન્યુ."),
        ("February", "ફેબ્રુઆરી"), ("Feb", "ફેબ્રુ."),
        ("March", "માર્ચ"), ("Mar", "માર્ચ"),
        ("April", "એપ્રિલ"), ("Apr", "એપ્રિ."),
        ("May", "મે"), ("May", "મે"),
        ("June", "જૂન"), ("Jun", "જૂન"),
        ("July", "જુલાઈ"), ("Jul", "જુલા."),
        ("August", "ઑગસ્ટ"), ("Aug", "ઑગ."),
        ("September", "સપ્ટેમ્બર"), ("Sep", "સપ્ટે."),
        ("October", "ઑક્ટોબર"), ("Oct", "ઑક્ટો."),
        ("November", "નવેમ્બર"), ("Nov", "નવે."),
        ("December", "ડિસેમ્બર"), ("Dec", "ડિસે."),

        ("st", ""), ("nd", ""), ("rd", ""), ("th", "")  # Eg: Remove 1st -> 1
    ]

    for tuple in replace_list:
        date = date.replace(*tuple)

    return date
# End of gujarati_date()


# End of file
