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
import locale
import math
from typing import Optional, Union

# Import external dependencies
from fastnumbers import fast_real
from pandas import isnull

# Import discord.py stuff
from discord.ext.commands import Context

# Import checks for hindi, gujarati and kannada
from Factory.gujarati import is_gujarati, numerals_to_gujarati
from Factory.hindi import is_hindi, numerals_to_devanagari
from Factory.kannada import is_kannada, numerals_to_kannada


# Set the locale
locale.setlocale(locale.LC_ALL, 'en_IN')


def native_numerals(number: Union[int, float, str], ctx: Context) -> str:
    """The number in the numerals of the language of ctx."""
    if is_hindi(ctx):
        return numerals_to_devanagari(number)
    elif is_gujarati(ctx):
        return numerals_to_gujarati(number)
    elif is_kannada(ctx):
        return numerals_to_kannada(number)
    else:
        return str(number)
# End of native_numerals()


def format_number(
    number: Union[int, float, str],
    *,
    ctx: Context = None,
    sign_req: bool = False,
    commas: bool = True
) -> str:
    """
    This can be used for the following reasons:
        - Add commas to the number strings, Indian numbering style. The number
          is truncated (not rounded) to 2 places after the decimal point.
        - Optionally change the numeral script to Devanagari, Gujarati or
          Kannada, based on context.

    Either or both behaviours can be achieved using the appropriate params.
    """

    if not commas:  # Don't process further if we don't need commas
        return native_numerals(number, ctx)

    # Convert the string to appropriate type (typehints don't work like C)
    if type(number) not in (int, float):

        # Return if empty string
        if not number:
            return ""

        number = fast_real(number, raise_on_invalid=True, coerce=True,
                           allow_underscores=True, on_fail=lambda x: None)

        if number is None:
            raise ValueError("Cannot convert to int or float")

    # Truncate, not round, to 2 decimal places, if the number is a float
    if isinstance(number, float):
        if isnull(number):
            return "NaN"
        else:
            number = int(number * 1e2) / 1e2

    formatted_num = locale.currency(number, symbol=False, grouping=True)

    # Check if sign is requested
    if sign_req:
        if number > 0:
            formatted_num = "+" + formatted_num
        elif number == 0:
            formatted_num = "±" + formatted_num
        # else negative sign is already there

    if formatted_num[-3:] == ".00":  # [:-3] to remove .00 from end
        formatted_num = formatted_num[:-3]

    return native_numerals(formatted_num, ctx)
# End of format_number()


def to_paise(rupees: Optional[float]) -> Optional[int]:
    """
    Convert rupees given to a command (like 12.34) to paise (like 1234).
    Returns None if not given, or if it isn't a finite number (like "inf").
    """
    # Floats can be "inf" and "nan" too, but they aren't money
    if rupees is None or not math.isfinite(rupees):
        return None

    # Round after multiplying, as floats aren't exact (0.29 * 100 is 28.99...)
    return round(rupees * 100)
# End of to_paise()


# End of file
