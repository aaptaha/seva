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
from io import BytesIO
from typing import Optional

# Import external dependencies
from PIL import Image  # Pillow


def get_image_format(image_bytes: bytes) -> Optional[str]:
    """
    Returns the format of the image (like "PNG") by checking the file itself,
    since the type told by Discord or a website can be wrong. Returns None if
    it isn't an image.
    """
    try:
        with Image.open(BytesIO(image_bytes)) as image:
            return image.format
    except Exception:  # Not an image (or a broken one)
        return None
# End of get_image_format()


# End of file
