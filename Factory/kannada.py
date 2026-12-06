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


def is_kannada(ctx: Optional[Context]) -> bool:
    """Check if Kannada is needed from context. False if ctx is None."""
    return language_of(ctx) == "kn_IN"
# End of is_kannada()


def numerals_to_kannada(
    number: Union[float, int, str],
    reverse: bool = False
) -> str:
    """Change Latin numerals to those in Kannada. For example: 1 --> ೧"""

    number = str(number)

    kannada_numerals = ("೦", "೧", "೨", "೩", "೪", "೫", "೬", "೭", "೮", "೯")

    for i in range(10):
        if reverse:
            number = number.replace(kannada_numerals[i], str(i))
        else:
            number = number.replace(str(i), kannada_numerals[i])

    return number
# End of numerals_to_kannada()


def kannada_duration(duration: str = None) -> str:
    """"Change duration strings (like 1 minute 25 seconds) to Kannada."""

    if duration is None:
        raise TypeError("The argument to kannada_duration must be str.")

    # Change numerals to Kannada
    duration = numerals_to_kannada(duration)

    replace_list = [
        ("years", "ವರ್ಷ"), ("year", "ವರ್ಷ"),
        ("months", "ಮಾಸ"), ("month", "ಮಾಸ"),
        ("weeks", "ವಾರ"), ("week", "ವಾರ"),
        ("days", "ದಿನ"), ("day", "ದಿನ"),
        ("hours", "ಗಣ್ಟೆ"), ("hour", "ಗಣ್ಟೆ"),
        ("minutes", "ನಿಮಿಷ"), ("minute", "ನಿಮಿಷ"),
        ("seconds", "ಸೆಕೆಣ್ಡು"), ("second", "ಸೆಕೆಣ್ಡು")
    ]

    for tuple in replace_list:
        duration = duration.replace(*tuple)

    return duration
# End of kannada_duration()


def kannada_date(date: str = None) -> str:
    """"Change date strings (like 25 December 2021) to Kannada."""

    if date is None:
        raise TypeError("The argument to kannada_date must be str.")

    # Change any duration to Kannada; will also change numerals
    date = kannada_duration(date)

    replace_list = [
        ("January", "ಜನವರಿ"), ("Jan", "ಜನ."),
        ("February", "ಫೆಬ್ರವರಿ"), ("Feb", "ಫೆಬ್ರ."),
        ("March", "ಮಾರ್ಚ್"), ("Mar", "ಮಾರ್ಚ್"),
        ("April", "ಏಪ್ರಿಲ್"), ("Apr", "ಏಪ್ರಿ."),
        ("May", "ಮೇ"), ("May", "ಮೇ"),
        ("June", "ಜೂನ್"), ("Jun", "ಜೂನ್"),
        ("July", "ಜುಲೈ"), ("Jul", "ಜುಲೈ"),
        ("August", "ಆಗಸ್ಟ್"), ("Aug", "ಆಗ."),
        ("September", "ಸೆಪ್ಟೆಮ್ಬರ್"), ("Sep", "ಸೆಪ್ಟೆ."),
        ("October", "ಅಕ್ಟೋಬರ್"), ("Oct", "ಅಕ್ಟೋ."),
        ("November", "ನವೆಮ್ಬರ್"), ("Nov", "ನವೆ."),
        ("December", "ಡಿಸೆಮ್ಬರ್"), ("Dec", "ಡಿಸೆ."),

        ("st", ""), ("nd", ""), ("rd", ""), ("th", "")  # Eg: Remove 1st -> 1
    ]

    for tuple in replace_list:
        date = date.replace(*tuple)

    return date
# End of kannada_date()


# End of file
