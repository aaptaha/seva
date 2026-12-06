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
from collections.abc import Iterable, Sequence
from typing import Any, Union

# Defining type for SQL execution statement's parameters here (since too long)
sql_params_type = Union[Sequence[Any], dict[str, Any]]
iterable_sql_params_type = Iterable[sql_params_type]
sequence_sql_params_type = Sequence[sql_params_type]


# End of file
