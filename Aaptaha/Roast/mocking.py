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
from random import choice

# Import discord.py stuff
from discord.ext.commands import Context

# Import translator function
from Factory.translator import anuvaadak


def get_mock_str(self, ctx: Context) -> str:
    """Returns stuff like `dimwit`, `stupid`, etc. for use in commands."""
    _ = anuvaadak(source=__file__, ctx=ctx)

    return choice((
        _("airhead"),
        _("bruh"),
        _("buddhu"),
        _("dimwit"),
        _("silly"),
        _("sleepy"),
        _("stupid")
    ))
# End of get_foolish_str()


# End of file
