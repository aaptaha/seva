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

# Import standard library dependencies
from typing import Optional, Union

# Import discord.py stuff
from discord.ext.commands import Context

# Import the language check
from Factory.language import language_of


def is_hindi(ctx: Optional[Context]) -> bool:
    """Check if Hindi is needed from context. Returns False if ctx is None."""
    return language_of(ctx) == "hi_IN"
# End of is_hindi()


def numerals_to_devanagari(
    number: Union[float, int, str],
    reverse: bool = False
) -> str:
    """Change Latin numerals to those in Devanagari. For example: 1 --> १"""

    number = str(number)

    devanagari_numerals = ("०", "१", "२", "३", "४", "५", "६", "७", "८", "९")

    for i in range(10):
        if reverse:
            number = number.replace(devanagari_numerals[i], str(i))
        else:
            number = number.replace(str(i), devanagari_numerals[i])

    return number
# End of numerals_to_devanagari()


def hindi_duration(duration: str = None) -> str:
    """"Change duration strings (like 1 minute 25 seconds) to Hindi."""

    if duration is None:
        raise TypeError("The argument to hindi_duration must be str.")

    # Change numerals to Devanagri
    duration = numerals_to_devanagari(duration)

    replace_list = [
        ("years", "साल"), ("year", "साल"),
        ("months", "माह"), ("month", "माह"),
        ("weeks", "सप्ताह"), ("week", "सप्ताह"),
        ("days", "दिन"), ("day", "दिन"),
        ("hours", "घण्टे"), ("hour", "घण्टे"),
        ("minutes", "मिनट"), ("minute", "मिनट"),
        ("seconds", "सॅकण्ड"), ("second", "सॅकण्ड")
    ]

    for tuple in replace_list:
        duration = duration.replace(*tuple)

    return duration
# End of hindi_duration()


def hindi_date(date: str = None) -> str:
    """"Change duration strings (like 1 minute 25 seconds) to Hindi."""

    if date is None:
        raise TypeError("The argument to hindi_date must be str.")

    # Change any duration to Devanagri; will also change numerals
    date = hindi_duration(date)

    replace_list = [
        ("January", "जनवरी"), ("Jan", "जन॰"),
        ("February", "फरवरी"), ("Feb", "फर॰"),
        ("March", "मार्च"), ("Mar", "मार्च"),
        ("April", "अप्रैल"), ("Apr", "अप्रै॰"),
        ("May", "मई"), ("May", "मई"),
        ("June", "जून"), ("Jun", "जून"),
        ("July", "जुलाई"), ("Jul", "जुल॰"),
        ("August", "अगस्त"), ("Aug", "अग॰"),
        ("September", "सितम्बर"), ("Sep", "सित॰"),
        ("October", "अक्टूबर"), ("Oct", "अक्॰"),
        ("November", "नवम्बर"), ("Nov", "नव॰"),
        ("December", "दिसम्बर"), ("Dec", "दिस॰"),

        ("st", ""), ("nd", ""), ("rd", ""), ("th", "")  # Eg: Remove 1st -> 1
    ]

    for tuple in replace_list:
        date = date.replace(*tuple)

    return date
# End of hindi_duration()


# End of file
